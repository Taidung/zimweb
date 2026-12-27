"""Mission 13.1 verification tests: fail-closed cloud chat persistence & restart durability."""

import pytest

from services.ai_knowledge.product_agents_suite import (
    BoundedConversationManager,
    ConversationOwnershipError,
)


def test_01_fail_closed_when_supabase_table_missing_in_production(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "production")
    monkeypatch.delenv("CHAT_STORAGE_BACKEND", raising=False)

    class MissingTableSupabase:
        def table(self, _name):
            raise RuntimeError("relation public.agent_chat_sessions does not exist")

    with pytest.raises(RuntimeError, match="CLOUD_CHAT_PERSISTENCE_UNAVAILABLE"):
        BoundedConversationManager(supabase_client=MissingTableSupabase())


def test_02_fail_closed_when_supabase_connection_times_out_in_qa(monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "qa")
    monkeypatch.setenv("CHAT_STORAGE_BACKEND", "supabase")

    class TimeoutSupabase:
        def table(self, _name):
            raise TimeoutError("Supabase PostgREST connection timed out")

    with pytest.raises(RuntimeError, match="CLOUD_CHAT_PERSISTENCE_UNAVAILABLE"):
        BoundedConversationManager(supabase_client=TimeoutSupabase())


def test_03_development_sqlite_persists_across_restart_and_isolates_users(tmp_path, monkeypatch):
    monkeypatch.setenv("ENVIRONMENT", "development")
    db_file = str(tmp_path / "chat_restart.sqlite3")

    mgr1 = BoundedConversationManager(max_turns=10, db_path=db_file)
    assert mgr1.storage_mode == "sqlite"
    mgr1.append_turn("conv-r1", "student-a", "ielts_tutor_agent", "Hello", "Hi A", idempotency_key="k1")

    # Simulate backend restart with fresh manager instance
    mgr2 = BoundedConversationManager(max_turns=10, db_path=db_file)
    hist = mgr2.get_history("conv-r1", "student-a", "ielts_tutor_agent")
    assert len(hist) == 2
    assert hist[1]["content"] == "Hi A"

    with pytest.raises(ConversationOwnershipError):
        mgr2.get_history("conv-r1", "student-b", "ielts_tutor_agent")
