"use client";

import React, { useEffect, useState } from "react";
import { Sparkles } from "lucide-react";
import AIConsultationModal from "@/components/AIConsultationModal";

export interface PortalAgentOption {
  agentId:
    | "admission_agent"
    | "ielts_tutor_agent"
    | "learning_coach_agent"
    | "teacher_assistant_agent"
    | "assessment_agent"
    | "admin_assistant_agent";
  label: string;
}

export function PortalAgentLauncher({
  agents,
  contextPayload,
}: {
  agents: PortalAgentOption[];
  contextPayload?: Record<string, any>;
}) {
  const [activeAgentId, setActiveAgentId] = useState<string | null>(null);
  const [prefillMessage, setPrefillMessage] = useState<string | undefined>(undefined);
  const [eventContext, setEventContext] = useState<Record<string, any> | undefined>(undefined);

  useEffect(() => {
    const handler = (e: Event) => {
      const detail = (e as CustomEvent<{
        agentId?: string;
        prefillMessage?: string;
        contextPayload?: Record<string, any>;
      }>).detail;
      const requested = detail?.agentId;
      if (requested && agents.some((a) => a.agentId === requested)) {
        setActiveAgentId(requested);
      } else if (agents.length > 0) {
        setActiveAgentId(agents[0].agentId);
      }
      setPrefillMessage(detail?.prefillMessage);
      setEventContext(detail?.contextPayload);
    };
    window.addEventListener("zim:open-portal-agent", handler);
    return () => window.removeEventListener("zim:open-portal-agent", handler);
  }, [agents]);

  const mergedContext =
    contextPayload || eventContext ? { ...(contextPayload || {}), ...(eventContext || {}) } : undefined;

  return (
    <>
      <div className="fixed bottom-4 right-4 z-40 flex flex-wrap items-center justify-end gap-2 max-w-[calc(100vw-2rem)]">
        {agents.map((ag) => (
          <button
            key={ag.agentId}
            type="button"
            data-agent-id={ag.agentId}
            aria-label={`Mở ${ag.label}`}
            onClick={() => {
              setPrefillMessage(undefined);
              setEventContext(undefined);
              setActiveAgentId(ag.agentId);
            }}
            className="inline-flex items-center gap-2 px-4 py-2.5 rounded-full bg-gradient-to-r from-[#DA1E39] to-[#FF2E6D] hover:from-[#B91730] hover:to-[#E11D58] text-white text-xs font-semibold shadow-lg shadow-[#DA1E39]/30 transition-all cursor-pointer"
          >
            <Sparkles className="w-3.5 h-3.5" />
            <span>{ag.label}</span>
          </button>
        ))}
      </div>
      <AIConsultationModal
        isOpen={Boolean(activeAgentId)}
        onClose={() => {
          setActiveAgentId(null);
          setPrefillMessage(undefined);
          setEventContext(undefined);
        }}
        agentId={activeAgentId ?? undefined}
        contextPayload={mergedContext}
        prefillMessage={prefillMessage}
      />
    </>
  );
}
