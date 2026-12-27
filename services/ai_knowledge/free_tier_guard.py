"""Zero-Cost Free-Tier Quota Guard & Public-Only Response Cache for ZIM WEB.

Enforces:
1. Free-tier-only Gemini model allowlist (blocks accidental paid/pro models unless explicitly enabled).
2. Sliding-window RPM quota guard to stay safely within Gemini Free Tier limits.
3. Safe TTL cache ONLY for anonymous, non-personalized public consultation queries (never caches PII or user_context).
"""

import os
import time
import hashlib
import threading
from collections import deque, OrderedDict
from typing import Optional, Dict, Any

FREE_TIER_GENERATION_MODELS = frozenset({
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-3.5-flash",
    "gemini-flash-latest",
    "gemini-flash-lite-latest",
    "gemini-2.5-flash",
    "gemini-2.5-flash-lite",
    "gemini-2.0-flash",
    "gemini-1.5-flash",
})

LIVE_FREE_TIER_MODEL_CHAIN = (
    "gemini-3.5-flash-lite",
    "gemini-3.1-flash-lite",
    "gemini-flash-lite-latest",
    "gemini-flash-latest",
)


class QuotaGuardExceeded(Exception):
    """Raised when local free-tier RPM guard prevents exceeding Gemini Free Tier quota."""


def resolve_free_tier_model(requested_model: Optional[str] = None) -> str:
    """Return a validated free-tier Gemini model name unless ALLOW_PAID_GEMINI=true."""
    candidate = (requested_model or os.getenv("GEMINI_GENERATION_MODEL", "gemini-2.5-flash")).strip()
    # Guard against non-existent/typo model names in cloud env vars
    if candidate in ("", "gemini-3.0-flash"):
        return "gemini-2.5-flash"
    allow_paid = os.getenv("ALLOW_PAID_GEMINI", "false").lower() == "true"
    if not allow_paid and candidate not in FREE_TIER_GENERATION_MODELS:
        return "gemini-2.5-flash"
    return candidate


def resolve_live_free_tier_model(requested_model: Optional[str] = None) -> str:
    """Return the active working free-tier Gemini model (prefers gemini-3.5-flash-lite)."""
    if requested_model and requested_model.strip() in FREE_TIER_GENERATION_MODELS and requested_model.strip() != "gemini-2.5-flash":
        return requested_model.strip()
    env_candidate = os.getenv("GEMINI_GENERATION_MODEL", "").strip()
    if env_candidate in ("gemini-3.5-flash-lite", "gemini-3.1-flash-lite"):
        return env_candidate
    return LIVE_FREE_TIER_MODEL_CHAIN[0]


def generate_free_tier_text(
    client: Any,
    contents: str,
    system_instruction: str,
    temperature: float = 0.55,
    max_output_tokens: int = 450,
    preferred_model: Optional[str] = None,
    max_total_seconds: float = 11.0,
    failover_on_429: bool = False,
) -> tuple[str, str]:
    """Call Gemini free-tier models with automatic 404/503 (and optional 429) model failover.

    By default re-raises quota (429 / RESOURCE_EXHAUSTED) immediately so upstream
    QUOTA_EXCEEDED handlers stay exact; set failover_on_429=True for multi-model RPM resilience.
    """
    candidates = list(LIVE_FREE_TIER_MODEL_CHAIN)
    pref = resolve_live_free_tier_model(preferred_model)
    if pref in candidates:
        candidates.remove(pref)
    candidates.insert(0, pref)

    deadline = time.monotonic() + max_total_seconds
    last_exc: Optional[Exception] = None
    for model_name in candidates:
        if time.monotonic() > deadline and last_exc is not None:
            break
        try:
            resp = client.models.generate_content(
                model=model_name,
                contents=contents,
                config={
                    "system_instruction": system_instruction,
                    "temperature": temperature,
                    "max_output_tokens": max_output_tokens,
                },
            )
            text = (getattr(resp, "text", None) or "").strip()
            if text:
                return text, model_name
        except Exception as exc:
            last_exc = exc
            err_u = str(exc).upper()
            if any(k in err_u for k in ("429", "RESOURCE_EXHAUSTED")):
                if failover_on_429:
                    continue
                raise
            if any(k in err_u for k in ("TIMED OUT", "TIMEOUT", "CONNECTION")):
                raise
            if any(k in err_u for k in ("404", "NOT_FOUND", "503", "UNAVAILABLE", "HIGH DEMAND")):
                continue
            raise
    if last_exc is not None:
        raise last_exc
    raise RuntimeError("EMPTY_GEMINI_RESPONSE")


class SlidingWindowQuotaGuard:
    """Thread-safe per-minute rate limiter for free-tier LLM calls."""

    def __init__(self, max_rpm: int = 12, window_seconds: int = 60):
        self.max_rpm = max_rpm
        self.window_seconds = window_seconds
        self._timestamps: deque[float] = deque()
        self._lock = threading.Lock()

    def try_acquire(self) -> bool:
        now = time.monotonic()
        with self._lock:
            while self._timestamps and (now - self._timestamps[0]) > self.window_seconds:
                self._timestamps.popleft()
            if len(self._timestamps) >= self.max_rpm:
                return False
            self._timestamps.append(now)
            return True

    def reset(self) -> None:
        with self._lock:
            self._timestamps.clear()


class PublicConsultationCache:
    """LRU + TTL cache strictly for public, non-personalized (user_context=None) queries."""

    def __init__(self, max_entries: int = 128, ttl_seconds: int = 600):
        self.max_entries = max_entries
        self.ttl_seconds = ttl_seconds
        self._store: OrderedDict[str, tuple[float, Dict[str, Any]]] = OrderedDict()
        self._lock = threading.Lock()

    @staticmethod
    def _make_key(message: str) -> str:
        normalized = " ".join(message.lower().split())
        return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

    def get(self, message: str, has_user_context: bool) -> Optional[Dict[str, Any]]:
        if has_user_context:
            return None
        key = self._make_key(message)
        now = time.monotonic()
        with self._lock:
            entry = self._store.get(key)
            if not entry:
                return None
            ts, payload = entry
            if (now - ts) > self.ttl_seconds:
                self._store.pop(key, None)
                return None
            self._store.move_to_end(key)
            return dict(payload)

    def set(self, message: str, payload: Dict[str, Any], has_user_context: bool) -> None:
        if has_user_context:
            return
        key = self._make_key(message)
        now = time.monotonic()
        with self._lock:
            self._store[key] = (now, dict(payload))
            self._store.move_to_end(key)
            while len(self._store) > self.max_entries:
                self._store.popitem(last=False)

    def clear(self) -> None:
        with self._lock:
            self._store.clear()


GEMINI_RPM_GUARD = SlidingWindowQuotaGuard(max_rpm=int(os.getenv("GEMINI_FREE_MAX_RPM", "12")))
PUBLIC_CONSULTATION_CACHE = PublicConsultationCache(max_entries=128, ttl_seconds=600)
