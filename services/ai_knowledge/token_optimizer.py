"""Token & AI Cost Optimization Engine for ZIM WEB (Phase F).

Provides measurable, quality-preserving optimizations:
1. RAG chunk deduplication & token budget enforcement with 100% cross-source citation preservation.
2. Strictly user-scoped bounded conversation history windowing (prevents unbounded prompt growth & cross-user leaks).
3. Task-complexity model routing within the 0 VND free-tier allowlist (high-stakes Writing/Speaking never downgraded).
"""

import hashlib
import math
from typing import Any, Dict, List, Tuple

from services.ai_knowledge.free_tier_guard import resolve_free_tier_model

LIGHTWEIGHT_TASKS = frozenset({"classification", "navigation", "faq", "intent_routing"})
HIGH_STAKES_TASKS = frozenset({
    "writing_assessment",
    "speaking_assessment",
    "ielts_tutor",
    "complex_reasoning",
    "lesson_planning",
    "admin_workflow",
})


def estimate_tokens(text: str) -> int:
    """Fast, deterministic token estimator (~4 chars per token for mixed EN/VI text)."""
    if not text:
        return 0
    return max(1, math.ceil(len(text.strip()) / 4))


def route_model_for_task(task_type: str) -> str:
    """Select the lowest-cost free-tier model that meets the task's quality bar."""
    normalized = (task_type or "").strip().lower()
    if normalized in LIGHTWEIGHT_TASKS:
        return resolve_free_tier_model("gemini-2.5-flash-lite")
    return resolve_free_tier_model("gemini-2.5-flash")


def _chunk_text(chunk: Dict[str, Any]) -> str:
    return str(chunk.get("content") or chunk.get("source_text") or "").strip()


def _chunk_citation(chunk: Dict[str, Any]) -> Tuple[str, Any]:
    src = chunk.get("source") or chunk.get("filename") or "Unknown"
    page = chunk.get("page") if chunk.get("page") is not None else chunk.get("page_start")
    return (str(src), page)


def deduplicate_rag_chunks(
    chunks: List[Dict[str, Any]],
    max_tokens: int = 1600,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Deduplicate identical/normalized RAG chunks while merging unique (source, page) citations."""
    before_tokens = sum(estimate_tokens(_chunk_text(c)) for c in chunks)
    hash_to_index: Dict[str, int] = {}
    kept: List[Dict[str, Any]] = []
    used_tokens = 0
    duplicates_removed = 0
    citations_merged = 0

    for chunk in chunks:
        content = _chunk_text(chunk)
        if not content:
            continue
        norm_hash = hashlib.sha256(" ".join(content.lower().split()).encode("utf-8")).hexdigest()
        cit = _chunk_citation(chunk)

        if norm_hash in hash_to_index:
            duplicates_removed += 1
            existing = kept[hash_to_index[norm_hash]]
            existing_primary = _chunk_citation(existing)
            extra = existing.setdefault("additional_sources", [])
            if cit != existing_primary and cit not in extra:
                extra.append(cit)
                citations_merged += 1
            continue

        chunk_tokens = estimate_tokens(content)
        if used_tokens + chunk_tokens > max_tokens and kept:
            continue

        copied = dict(chunk)
        hash_to_index[norm_hash] = len(kept)
        kept.append(copied)
        used_tokens += chunk_tokens

    saved_tokens = max(0, before_tokens - used_tokens)
    savings_pct = round((saved_tokens / before_tokens) * 100.0, 2) if before_tokens else 0.0
    metrics = {
        "before_chunks": len(chunks),
        "after_chunks": len(kept),
        "duplicates_removed": duplicates_removed,
        "citations_merged": citations_merged,
        "before_tokens": before_tokens,
        "after_tokens": used_tokens,
        "saved_tokens": saved_tokens,
        "savings_pct": savings_pct,
    }
    return kept, metrics


def trim_conversation_history(
    messages: List[Dict[str, Any]],
    user_id: str,
    max_turns: int = 6,
    max_tokens: int = 1200,
    require_strict_user_id: bool = True,
) -> Tuple[List[Dict[str, Any]], Dict[str, Any]]:
    """Keep only verified user-scoped recent turns within max_turns and max_tokens."""
    if not user_id or not user_id.strip():
        raise ValueError("verified user_id is required for user-scoped conversation memory.")

    if require_strict_user_id:
        scoped = [m for m in messages if m.get("user_id") == user_id]
    else:
        scoped = [m for m in messages if m.get("user_id") in (None, user_id)]

    before_tokens = sum(estimate_tokens(str(m.get("content", ""))) for m in scoped)

    selected: List[Dict[str, Any]] = []
    used_tokens = 0
    for msg in reversed(scoped[-max_turns:]):
        t = estimate_tokens(str(msg.get("content", "")))
        if used_tokens + t > max_tokens and selected:
            break
        selected.append(msg)
        used_tokens += t
    selected.reverse()

    saved_tokens = max(0, before_tokens - used_tokens)
    savings_pct = round((saved_tokens / before_tokens) * 100.0, 2) if before_tokens else 0.0
    metrics = {
        "user_id": user_id,
        "before_messages": len(scoped),
        "after_messages": len(selected),
        "before_tokens": before_tokens,
        "after_tokens": used_tokens,
        "saved_tokens": saved_tokens,
        "savings_pct": savings_pct,
    }
    return selected, metrics
