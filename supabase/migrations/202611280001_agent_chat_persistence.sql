-- ZIM WEB — Mission 11 Additive Migration: Durable Cloud Agent Chat Persistence (GAP-02)
-- Safe, idempotent, additive-only (zero destructive DDL, zero mutation of existing tables).

CREATE TABLE IF NOT EXISTS public.agent_chat_sessions (
    conversation_id TEXT PRIMARY KEY,
    owner_user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    agent_id TEXT NOT NULL,
    caller_role TEXT NOT NULL DEFAULT 'student',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS public.agent_chat_messages (
    id BIGSERIAL PRIMARY KEY,
    conversation_id TEXT NOT NULL REFERENCES public.agent_chat_sessions(conversation_id) ON DELETE CASCADE,
    owner_user_id UUID NOT NULL REFERENCES auth.users(id) ON DELETE CASCADE,
    agent_id TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    idempotency_key TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_agent_chat_messages_conv_agent
    ON public.agent_chat_messages (conversation_id, agent_id, id);

CREATE UNIQUE INDEX IF NOT EXISTS idx_agent_chat_messages_idempotency
    ON public.agent_chat_messages (conversation_id, agent_id, role, idempotency_key)
    WHERE idempotency_key IS NOT NULL;

ALTER TABLE public.agent_chat_sessions ENABLE ROW LEVEL SECURITY;
ALTER TABLE public.agent_chat_messages ENABLE ROW LEVEL SECURITY;

DO $$
BEGIN
    IF NOT EXISTS (
        SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'agent_chat_sessions' AND policyname = 'Users manage own agent chat sessions'
    ) THEN
        CREATE POLICY "Users manage own agent chat sessions"
            ON public.agent_chat_sessions
            FOR ALL
            TO authenticated
            USING (auth.uid() = owner_user_id)
            WITH CHECK (auth.uid() = owner_user_id);
    END IF;

    IF NOT EXISTS (
        SELECT 1 FROM pg_policies WHERE schemaname = 'public' AND tablename = 'agent_chat_messages' AND policyname = 'Users manage own agent chat messages'
    ) THEN
        CREATE POLICY "Users manage own agent chat messages"
            ON public.agent_chat_messages
            FOR ALL
            TO authenticated
            USING (auth.uid() = owner_user_id)
            WITH CHECK (auth.uid() = owner_user_id);
    END IF;
END $$;
