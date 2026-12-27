"""ZIM WEB Persistence Safety Guard (TSK-120B).

Prevents silent in-memory fallback on database write failures in Preview/Production.
Returns HTTP 503 PERSISTENCE_UNAVAILABLE when durable persistence fails outside
explicitly isolated test environments.
"""

from __future__ import annotations

import os
from fastapi import HTTPException


def is_in_memory_fallback_allowed() -> bool:
    """Return True only in isolated test mode unless STRICT_PERSISTENCE_MODE is forced."""
    if os.getenv("STRICT_PERSISTENCE_MODE", "").strip().lower() in ("1", "true", "yes"):
        return False
    if "PYTEST_CURRENT_TEST" in os.environ:
        return True
    if os.getenv("ENVIRONMENT", "").strip().lower() == "test":
        return True
    if os.getenv("ALLOW_IN_MEMORY_FALLBACK", "").strip().lower() in ("1", "true", "yes"):
        return True
    return False


def handle_persistence_failure(operation: str, exc: Exception, *, entity: str = "") -> None:
    """Fail fast with HTTP 503 in Preview/Production; allow isolated fallback only in test mode."""
    if not is_in_memory_fallback_allowed():
        raise HTTPException(
            status_code=503,
            detail={
                "error_code": "PERSISTENCE_UNAVAILABLE",
                "message": (
                    f"Database persistence failed during '{operation}'. "
                    "Changes were not saved; please retry shortly."
                ),
                "operation": operation,
                "entity": entity,
            },
        ) from exc
    print(f"[PERSISTENCE_TEST_FALLBACK] {operation} ({entity}) fell back to MEM_* in test mode: {exc}")
