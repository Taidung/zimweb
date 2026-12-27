"use client";

import React, { useState, useRef, useEffect } from "react";
import Link from "next/link";
import {
  X,
  Send,
  BookOpen,
  AlertCircle,
  RefreshCw,
  MessageSquareText,
  User,
  CheckCircle2,
  Lightbulb,
  ArrowUpRight,
  Lock,
  Copy,
  Check,
  RotateCcw,
} from "lucide-react";
import { apiClient, ApiError } from "../lib/api-client";
import { getSupabase } from "../lib/supabase";
import ActionButton from "@/components/ui/ActionButton";

interface NextActionItem {
  label: string;
  href: string;
}

interface Message {
  id: string;
  sender: "user" | "bot";
  text: string;
  agentLabel?: string;
  retrievedFacts?: string[];
  aiSuggestions?: string[];
  sources?: Array<{ document: string; page: number | string; snippet: string }>;
  nextActions?: NextActionItem[];
  status?: string;
}

const DEFAULT_SUGGESTED_QUESTIONS = [
  "Tham khảo giá các khóa học IELTS",
  "Tôi đang ở IELTS band 4.5, nên học khóa nào?",
  "Bài kiểm tra Placement Test đánh giá những gì?",
];

interface AgentUiProfile {
  title: string;
  subtitle: string;
  badge: string;
  greeting: string;
  placeholder: string;
  suggestions: string[];
}

const AGENT_UI_PROFILES: Record<string, AgentUiProfile> = {
  admission_agent: {
    title: "Trợ lý Tư vấn Tuyển sinh ZIM WEB",
    subtitle: "Tư vấn khóa học chính thức, học phí, ưu đãi WELCOME10 & Placement Test 30 phút",
    badge: "Tư vấn Tuyển sinh",
    greeting:
      "Xin chào! Mình là Tư vấn Tuyển sinh của ZIM WEB. Mình có thể hỗ trợ bạn tìm hiểu lộ trình các khóa học IELTS từ Foundation (0–3.5) đến Master (7.5+), báo bảng học phí niêm yết & ưu đãi thành viên mới WELCOME10, hoặc hướng dẫn làm bài Placement Test 30 phút miễn phí. Bạn đang quan tâm nội dung nào ạ?",
    placeholder: "Hỏi về khóa học IELTS, học phí, ưu đãi, bài test đầu vào...",
    suggestions: DEFAULT_SUGGESTED_QUESTIONS,
  },
  admin_assistant_agent: {
    title: "Trợ lý Quản trị Vận hành AI",
    subtitle: "Chế độ Chỉ đọc (Read-Only) • KPI, Sĩ số 8/8, Quy tắc 3.7 & Đối soát",
    badge: "Trợ lý Quản trị",
    greeting:
      "Xin chào Quản trị viên! Tôi là Trợ lý Quản trị AI (chế độ chỉ đọc). Tôi hỗ trợ tổng hợp KPI vận hành, giám sát sĩ số lớp (trần 8/8 HV), kiểm tra lịch trống giảng viên, xem trước quy trình mở lớp / xếp lớp và rà soát đơn thanh toán. Bạn cần kiểm tra nội dung nào?",
    placeholder: "Hỏi về KPI vận hành, sĩ số lớp, lịch giảng viên, đơn thanh toán...",
    suggestions: [
      "Tóm tắt tình hình vận hành hệ thống hôm nay",
      "Kiểm tra lịch trống giảng viên để mở lớp mới",
      "Hướng dẫn quy trình xếp học viên vào lớp 8/8",
    ],
  },
  teacher_assistant_agent: {
    title: "Trợ lý Giảng viên AI",
    subtitle: "Phạm vi lớp được phân công • Giáo án, Bài tập, Chấm chữa & Chuyên cần",
    badge: "Trợ lý Giảng viên",
    greeting:
      "Xin chào Giảng viên! Tôi là Trợ lý Giảng viên AI. Tôi hỗ trợ soạn giáo án 4 kỹ năng, tạo bài tập về nhà, phân tích điểm yếu học viên trong lớp bạn phụ trách, soạn nhận xét mẫu theo rubric IELTS và gợi ý theo dõi chuyên cần (mọi bản nháp đều cần bạn phê duyệt).",
    placeholder: "Yêu cầu soạn giáo án, bài tập, nhận xét mẫu hoặc phân tích lớp...",
    suggestions: [
      "Gợi ý giáo án 120 phút tuần 5 cho lớp của tôi",
      "Phân tích điểm yếu học viên trong lớp",
      "Soạn mẫu nhận xét Writing Task 2 theo 4 tiêu chí",
    ],
  },
  ielts_tutor_agent: {
    title: "Trợ lý Học viên AI (Học liệu theo Khóa)",
    subtitle: "Truy cập học liệu đúng khóa đang học • Gia sư 4 Kỹ năng & Lộ trình cá nhân",
    badge: "Trợ lý Học viên",
    greeting:
      "Xin chào! Tôi là Trợ lý Học viên AI của ZIM WEB. Tôi được cấp quyền tra cứu đúng bộ học liệu theo khóa học bạn đang theo học để giải đáp 4 kỹ năng Listening, Reading, Writing, Speaking và gợi ý kế hoạch ôn tập cá nhân hóa. Bạn muốn bắt đầu từ kỹ năng nào?",
    placeholder: "Hỏi bài học trong khóa, Writing Task 1/2, Reading, Speaking, lộ trình...",
    suggestions: [
      "Hướng dẫn viết mở bài Writing Task 2 theo giáo trình khóa học",
      "Cách làm dạng True/False/Not Given trong Reading",
      "Lập kế hoạch ôn tập tuần này dựa trên điểm yếu của tôi",
    ],
  },
  learning_coach_agent: {
    title: "Cố vấn Lộ trình Cá nhân",
    subtitle: "Phân tích tiến độ thực tế & lập kế hoạch ôn tập cá nhân hóa",
    badge: "Learning Coach",
    greeting:
      "Xin chào! Tôi là Cố vấn Lộ trình (Learning Coach). Dựa trên dữ liệu tiến độ 4 kỹ năng được xác thực của riêng bạn, tôi sẽ giúp xác định kỹ năng yếu nhất và đề xuất kế hoạch luyện tập hàng tuần.",
    placeholder: "Hỏi về tiến độ học, kỹ năng yếu hoặc kế hoạch ôn tập tuần này...",
    suggestions: [
      "Phân tích điểm yếu hiện tại của tôi",
      "Lập kế hoạch ôn tập tuần này để lên band 6.5",
      "Kỹ năng nào tôi cần ưu tiên cải thiện nhất?",
    ],
  },
  assessment_agent: {
    title: "Trợ lý Chẩn đoán & Đánh giá AI",
    subtitle: "Placement Test 30 phút (4 kỹ năng) • Minh bạch Speaking NOT_ASSESSED",
    badge: "Assessment Agent",
    greeting:
      "Chào bạn! Mình là Trợ lý Chẩn đoán & Đánh giá AI của ZIM WEB. Mình có thể giải thích cấu trúc bài Placement Test 30 phút (Listening 6p, Reading 7p, Writing 9p, Speaking 8p) hoặc quy tắc minh bạch Speaking NOT_ASSESSED (không ghi đè điểm giảng viên).",
    placeholder: "Hỏi về Placement Test 30 phút, tiêu chí chấm hoặc trạng thái Speaking...",
    suggestions: [
      "Bài Placement Test 30 phút đánh giá những gì?",
      "Tại sao Speaking không ghi âm lại là NOT_ASSESSED?",
      "Điểm ước lượng AI có ghi đè điểm giảng viên không?",
    ],
  },
};

function renderInlineTokens(text: string): React.ReactNode {
  const parts = text.split(/(\*\*[^*]+\*\*|`[^`]+`)/g);
  return parts.map((part, idx) => {
    if (part.startsWith("**") && part.endsWith("**") && part.length > 4) {
      return (
        <strong key={idx} className="font-bold text-ink">
          {part.slice(2, -2)}
        </strong>
      );
    }
    if (part.startsWith("`") && part.endsWith("`") && part.length > 2) {
      return (
        <span
          key={idx}
          className="inline-block px-1.5 py-0.5 mx-0.5 rounded-md bg-rose-50 dark:bg-rose-950/60 text-[#DA1E39] dark:text-rose-300 border border-rose-200/70 dark:border-rose-800/70 font-semibold text-[11px] zim-num"
        >
          {part.slice(1, -1)}
        </span>
      );
    }
    return <React.Fragment key={idx}>{part}</React.Fragment>;
  });
}

function renderFormattedText(text: string): React.ReactNode {
  const lines = text.split(/\r?\n/);
  return (
    <div className="space-y-2">
      {lines.map((rawLine, i) => {
        const line = rawLine.trim();
        if (!line) return null;

        const numbered = line.match(/^(\d+)\.\s+(.*)$/);
        if (numbered) {
          return (
            <div
              key={i}
              className="flex items-start gap-2.5 p-2.5 rounded-xl bg-surface-subtle/80 dark:bg-slate-800/60 border border-edge/80"
            >
              <span className="w-5 h-5 rounded-full bg-gradient-to-br from-[#DA1E39] to-[#FF2E6D] text-white text-[11px] font-bold flex items-center justify-center shrink-0 mt-0.5 zim-num">
                {numbered[1]}
              </span>
              <div className="min-w-0 flex-1 leading-relaxed">
                {renderInlineTokens(numbered[2])}
              </div>
            </div>
          );
        }

        const bullet = line.match(/^[-•]\s+(.*)$/);
        if (bullet) {
          return (
            <div key={i} className="flex items-start gap-2 pl-1 leading-relaxed">
              <span className="w-1.5 h-1.5 rounded-full bg-[#2563EB] dark:bg-blue-400 shrink-0 mt-2" />
              <div className="min-w-0 flex-1">{renderInlineTokens(bullet[1])}</div>
            </div>
          );
        }

        return (
          <p key={i} className="leading-relaxed">
            {renderInlineTokens(line)}
          </p>
        );
      })}
    </div>
  );
}

function sanitizeSourceLabel(raw: string): string {
  return raw
    .replace(/\(public\.[a-z0-9_.\s/]+\)/gi, "")
    .replace(/public\.[a-z0-9_]+/gi, "")
    .replace(/\bentry_band_range\b/gi, "")
    .replace(/\s{2,}/g, " ")
    .trim();
}

export default function AIConsultationModal({
  isOpen,
  onClose,
  agentId,
  contextPayload,
  prefillMessage,
}: {
  isOpen: boolean;
  onClose: () => void;
  agentId?: string;
  contextPayload?: Record<string, any>;
  prefillMessage?: string;
}) {
  const profile = AGENT_UI_PROFILES[agentId || "admission_agent"] || AGENT_UI_PROFILES.admission_agent;
  const [authUserId, setAuthUserId] = useState<string | null>(null);

  const storageKey = authUserId
    ? `zim_agent_conv_${agentId || "admission_agent"}_${authUserId}`
    : `zim_agent_conv_${agentId || "admission_agent"}`;

  const [messages, setMessages] = useState<Message[]>([
    {
      id: "intro-1",
      sender: "bot",
      agentLabel: profile.badge,
      text: profile.greeting,
    },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [validationHint, setValidationHint] = useState<string | null>(null);
  const [lastFailedQuery, setLastFailedQuery] = useState<string | null>(null);
  const [assistantState, setAssistantState] = useState<"READY" | "SENDING" | "ANSWERED" | "ABSTAINED" | "ERROR">("READY");
  const [activeAgentLabel, setActiveAgentLabel] = useState<string>(profile.badge);
  const [suggestedPrompts, setSuggestedPrompts] = useState<string[]>(profile.suggestions);
  const [conversationId, setConversationId] = useState<string>(() => `conv_${Date.now().toString(36)}`);
  const [copiedId, setCopiedId] = useState<string | null>(null);

  useEffect(() => {
    const p = AGENT_UI_PROFILES[agentId || "admission_agent"] || AGENT_UI_PROFILES.admission_agent;
    setActiveAgentLabel(p.badge);
    setSuggestedPrompts(p.suggestions);
    try {
      const saved = sessionStorage.getItem(storageKey);
      if (saved) {
        const parsed = JSON.parse(saved);
        if (parsed?.conversationId && Array.isArray(parsed?.messages) && parsed.messages.length > 0) {
          setConversationId(String(parsed.conversationId));
          setMessages(parsed.messages.slice(-12));
          setAssistantState("READY");
          return;
        }
      }
    } catch {}
    setConversationId(`conv_${Date.now().toString(36)}`);
    setMessages([
      {
        id: `intro-${agentId || "admission"}-${Date.now()}`,
        sender: "bot",
        agentLabel: p.badge,
        text: p.greeting,
      },
    ]);
    setAssistantState("READY");
  }, [agentId, storageKey]);

  useEffect(() => {
    try {
      sessionStorage.setItem(
        storageKey,
        JSON.stringify({ conversationId, messages: messages.slice(-12) })
      );
    } catch {}
  }, [storageKey, conversationId, messages]);

  const handleNewConversation = () => {
    const p = AGENT_UI_PROFILES[agentId || "admission_agent"] || AGENT_UI_PROFILES.admission_agent;
    const nextConvId = `conv_${Date.now().toString(36)}`;
    try {
      sessionStorage.removeItem(storageKey);
    } catch {}
    setConversationId(nextConvId);
    setSuggestedPrompts(p.suggestions);
    setMessages([
      {
        id: `intro-${Date.now()}`,
        sender: "bot",
        agentLabel: p.badge,
        text: p.greeting,
      },
    ]);
    setLastFailedQuery(null);
    setValidationHint(null);
    setAssistantState("READY");
    setActiveAgentLabel(p.badge);
  };

  const handleCopyMessage = async (id: string, text: string) => {
    try {
      await navigator.clipboard.writeText(text);
      setCopiedId(id);
      window.setTimeout(() => setCopiedId((prev) => (prev === id ? null : prev)), 1800);
    } catch {
      // Clipboard unavailable in restricted context
    }
  };
  const inFlightRef = useRef(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  };

  // Isolate conversation ID & storage key whenever authenticated user session changes
  useEffect(() => {
    try {
      const sb = getSupabase();
      sb.auth?.getUser?.().then((res: any) => {
        const uid = res?.data?.user?.id;
        if (uid) setAuthUserId(String(uid));
      }).catch(() => {});
      const { data: sub } = sb.auth.onAuthStateChange((event: string, session: any) => {
        const nextUid = session?.user?.id ? String(session.user.id) : null;
        setAuthUserId(nextUid);
        setConversationId(`conv_${Date.now().toString(36)}`);
        if (event === "SIGNED_OUT") {
          const p = AGENT_UI_PROFILES[agentId || "admission_agent"] || AGENT_UI_PROFILES.admission_agent;
          setMessages([
            {
              id: `intro-reset-${Date.now()}`,
              sender: "bot",
              agentLabel: p.badge,
              text: p.greeting,
            },
          ]);
        }
      });
      return () => {
        sub?.subscription?.unsubscribe();
      };
    } catch {
      return undefined;
    }
  }, [agentId]);

  useEffect(() => {
    if (isOpen && prefillMessage && prefillMessage.trim()) {
      setInput(prefillMessage.trim());
    }
  }, [isOpen, prefillMessage]);

  useEffect(() => {
    if (isOpen) {
      scrollToBottom();
    }
  }, [messages, isOpen]);

  useEffect(() => {
    if (!isOpen) return;
    fetch("/api/v1/health").catch(() => {});
    const focusTimer = window.setTimeout(() => {
      inputRef.current?.focus();
    }, 60);

    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === "Escape") {
        e.preventDefault();
        onClose();
      }
    };
    window.addEventListener("keydown", handleKeyDown);
    return () => {
      window.clearTimeout(focusTimer);
      window.removeEventListener("keydown", handleKeyDown);
    };
  }, [isOpen, onClose]);

  const sendQuery = async (rawQuery: string) => {
    const query = rawQuery.trim();
    if (!query) {
      setValidationHint("Vui lòng nhập câu hỏi trước khi gửi.");
      inputRef.current?.focus();
      return;
    }
    if (inFlightRef.current || loading) return;

    setValidationHint(null);
    setLastFailedQuery(null);
    inFlightRef.current = true;
    setLoading(true);
    setAssistantState("SENDING");

    const userMsg: Message = {
      id: `u-${Date.now()}`,
      sender: "user",
      text: query,
    };
    setMessages((prev) => [...prev, userMsg]);
    setInput("");

    try {
      const usePortalAgentEndpoint = Boolean(agentId && agentId !== "admission_agent");
      const endpoint = usePortalAgentEndpoint ? "/api/v1/agents/execute" : "/api/v1/consultation/chat";
      const bodyPayload = usePortalAgentEndpoint
        ? {
            agent_id: agentId,
            message: query,
            conversation_id: conversationId,
            ...(contextPayload || {}),
            context: contextPayload || undefined,
          }
        : { message: query, conversation_id: conversationId };
      const data = await apiClient.post(endpoint, bodyPayload, { timeoutMs: 28000 });
      const replyText = typeof data?.reply === "string" ? data.reply.trim() : "";
      if (!replyText) {
        setAssistantState("ABSTAINED");
        setMessages((prev) => [
          ...prev,
          {
            id: `b-${Date.now()}`,
            sender: "bot",
            text: "Hệ thống chưa nhận được nội dung phản hồi phù hợp từ máy chủ. Bạn vui lòng diễn đạt lại câu hỏi cụ thể hơn về IELTS hoặc lộ trình học.",
            status: "ABSTAINED",
          },
        ]);
        return;
      }

      if (typeof data.conversation_id === "string" && data.conversation_id) {
        setConversationId(data.conversation_id);
      }
      if (typeof data.agent_label === "string" && data.agent_label.trim()) {
        setActiveAgentLabel(data.agent_label.trim());
      }
      if (Array.isArray(data.suggested_prompts) && data.suggested_prompts.length > 0) {
        setSuggestedPrompts(data.suggested_prompts.slice(0, 3));
      }

      const nextStatus =
        data.status === "ABSTAINED" ||
        data.status === "INJECTION_BLOCKED" ||
        data.status === "PERMISSION_DENIED" ||
        data.status === "BLOCKED" ||
        data.status === "INSUFFICIENT_EVIDENCE"
          ? "ABSTAINED"
          : "ANSWERED";
      setAssistantState(nextStatus);
      const rawEvidence = Array.isArray(data.evidence)
        ? data.evidence.map((e: any) => (typeof e === "string" ? e : e?.title || JSON.stringify(e))).filter(Boolean)
        : [];
      const rawRecSuggestions = Array.isArray(data.recommendations)
        ? data.recommendations
            .map((r: any) => (typeof r === "string" ? r : r?.action || r?.title || r?.recommended_action || ""))
            .filter(Boolean)
        : [];
      const combinedSuggestions = Array.isArray(data.ai_suggestions)
        ? data.ai_suggestions
        : rawRecSuggestions;

      setMessages((prev) => [
        ...prev,
        {
          id: `b-${Date.now()}`,
          sender: "bot",
          text: replyText,
          agentLabel: typeof data.agent_label === "string" && data.agent_label.trim() ? data.agent_label : profile.badge,
          retrievedFacts: rawEvidence,
          aiSuggestions: combinedSuggestions,
          sources: [],
          nextActions: Array.isArray(data.next_actions) ? data.next_actions : [],
          status: data.status,
        },
      ]);
    } catch (err: any) {
      const apiDetail = err instanceof ApiError ? err.data?.detail : err?.detail;
      if (err instanceof ApiError && err.status === 403 && apiDetail?.error_code === "COURSE_ACTIVATION_REQUIRED") {
        setAssistantState("ABSTAINED");
        setLastFailedQuery(null);
        setMessages((prev) => [
          ...prev,
          {
            id: `b-${Date.now()}`,
            sender: "bot",
            text:
              typeof apiDetail?.message === "string"
                ? apiDetail.message
                : "Tính năng Gia sư AI 1-1 và Cố vấn Lộ trình chỉ mở sau khi bạn đăng ký khóa học, hoàn tất thanh toán và kích hoạt lớp học.",
            status: "PERMISSION_DENIED",
            nextActions: [
              { label: "Làm Placement Test 30 phút", href: "/placement" },
              { label: "Xem & đăng ký khóa học", href: "/courses" },
              { label: "Nhập mã kích hoạt", href: "/portal/student" },
            ],
          },
        ]);
        return;
      }

      setAssistantState("ERROR");
      setLastFailedQuery(query);
      setInput((prev) => (prev.trim() ? prev : query));
      const rawMsg =
        typeof err?.detail?.message === "string"
          ? err.detail.message
          : typeof err?.message === "string" && err.message !== "[object Object]"
          ? err.message
          : "Không thể xử lý yêu cầu lúc này";
      const errorMessage =
        err instanceof ApiError && err.status === 408
          ? "Yêu cầu quá thời gian phản hồi (Timeout). Vui lòng thử gửi lại câu hỏi."
          : err instanceof ApiError && err.status === 0
          ? "Không thể kết nối đến máy chủ AI (Dịch vụ Backend hiện không khả dụng). Vui lòng thử lại sau giây lát."
          : `Lỗi kết nối học vụ (${rawMsg}). Vui lòng thử lại sau.`;

      setMessages((prev) => [
        ...prev,
        {
          id: `b-${Date.now()}`,
          sender: "bot",
          text: errorMessage,
          status: "SERVICE_UNAVAILABLE",
        },
      ]);
    } finally {
      inFlightRef.current = false;
      setLoading(false);
    }
  };

  const handleSend = async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    await sendQuery(input);
  };

  if (!isOpen) return null;

  const statusBadge = {
    READY: { label: "Sẵn sàng", cls: "bg-teal-soft text-teal border-edge-strong" },
    SENDING: { label: "Đang trả lời...", cls: "bg-warm-soft text-warm border-edge-strong" },
    ANSWERED: { label: "Đã phản hồi", cls: "bg-brand-soft text-brand border-edge-strong" },
    ABSTAINED: { label: "Giới hạn tri thức", cls: "bg-warm-soft text-warm border-edge-strong" },
    ERROR: { label: "Lỗi kết nối", cls: "bg-danger-soft text-danger border-edge-strong" },
  }[assistantState];

  return (
    <div
      role="dialog"
      aria-modal="true"
      aria-label="Trợ lý Tư vấn Học tập ZIM WEB"
      onClick={(e) => {
        if (e.target === e.currentTarget) onClose();
      }}
      className="zim-modal-backdrop fixed inset-0 z-50 flex items-end sm:items-center justify-center p-0 sm:p-4 bg-footer/65 backdrop-blur-[2px]"
    >
      <div className="zim-modal-panel w-full max-w-2xl bg-surface rounded-t-2xl sm:rounded-2xl shadow-2xl border border-blue-200/70 dark:border-slate-700/80 flex flex-col h-[90dvh] sm:h-[700px] overflow-hidden">
        {/* Header — ZIM Crimson & Rose-Pink Gradient */}
        <div className="relative overflow-hidden bg-gradient-to-r from-[#9E1428] via-[#DA1E39] to-[#FF2E6D] text-white px-4 py-3.5 sm:px-5 sm:py-4 flex items-center justify-between gap-2 shrink-0">
          <div className="flex items-center gap-3 min-w-0">
            <div className="w-9 h-9 rounded-xl bg-white/15 backdrop-blur-sm border border-white/25 flex items-center justify-center text-white shrink-0">
              <MessageSquareText className="w-4 h-4" />
            </div>
            <div className="min-w-0">
              <div className="flex items-center gap-2 flex-wrap">
                <h3 className="font-bold text-sm sm:text-base text-white truncate">
                  {profile.title}
                </h3>
                <span
                  data-testid="ai-assistant-status"
                  className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-white/20 text-white border border-white/25"
                >
                  {statusBadge.label}
                </span>
                <span
                  data-testid="ai-assistant-role"
                  className="text-[11px] font-medium px-2 py-0.5 rounded-full bg-slate-900/25 text-blue-100 border border-white/15"
                >
                  {activeAgentLabel}
                </span>
              </div>
              <p className="text-xs text-blue-100/90 truncate mt-0.5">
                {profile.subtitle}
              </p>
            </div>
          </div>
          <div className="flex items-center gap-1.5 shrink-0">
            <button
              type="button"
              onClick={handleNewConversation}
              title="Cuộc trò chuyện mới"
              aria-label="Cuộc trò chuyện mới"
              className="h-9 w-9 rounded-xl bg-white/15 hover:bg-white/25 text-white flex items-center justify-center transition-colors cursor-pointer"
            >
              <RotateCcw className="w-4 h-4" />
            </button>
            <button
              type="button"
              onClick={onClose}
              aria-label="Đóng"
              className="h-9 w-9 rounded-xl bg-white/15 hover:bg-white/25 text-white flex items-center justify-center transition-colors cursor-pointer"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        </div>

        {/* Suggested Prompts Strip */}
        <div className="px-3.5 sm:px-4 py-2.5 bg-surface-subtle border-b border-edge flex items-center flex-wrap gap-1.5 shrink-0 min-w-0">
          <span className="text-xs font-semibold text-ink-secondary shrink-0">Gợi ý nhanh:</span>
          {suggestedPrompts.map((q) => (
            <button
              key={q}
              type="button"
              disabled={loading}
              onClick={() => sendQuery(q)}
              className="zim-action max-w-full text-xs font-medium px-2.5 py-1 rounded-md bg-surface-elevated hover:bg-brand-soft text-ink border border-edge-strong text-left break-words disabled:opacity-50 cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985]"
            >
              {q}
            </button>
          ))}
        </div>

        {/* Message Stream */}
        <div className="flex-1 min-w-0 overflow-y-auto overflow-x-hidden p-3.5 sm:p-5 space-y-4 bg-canvas">
          {messages.map((m) => {
            const isBot = m.sender === "bot";
            return (
              <div
                key={m.id}
                className={`flex gap-2.5 sm:gap-3 min-w-0 ${isBot ? "justify-start" : "justify-end"}`}
              >
                {isBot && (
                  <div className="w-7 h-7 rounded-md bg-brand-solid text-brand-fg font-bold text-xs flex items-center justify-center shrink-0 mt-0.5">
                    Z
                  </div>
                )}
                <div
                  className={`max-w-[88%] min-w-0 rounded-xl p-3.5 sm:p-4 text-xs sm:text-sm leading-relaxed break-words [overflow-wrap:anywhere] ${
                    isBot
                      ? "bg-surface-elevated text-ink border border-edge shadow-2xs"
                      : "bg-brand-solid text-brand-fg rounded-tr-sm shadow-xs"
                  }`}
                >
                  {isBot && (
                    <div className="mb-2 flex items-center justify-between gap-2">
                      {m.agentLabel ? (
                        <span className="text-xs font-semibold text-teal bg-teal-soft px-2 py-0.5 rounded border border-edge">
                          {m.agentLabel}
                        </span>
                      ) : (
                        <span />
                      )}
                      <button
                        type="button"
                        onClick={() => handleCopyMessage(m.id, m.text)}
                        aria-label="Sao chép câu trả lời"
                        title="Sao chép"
                        className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded text-[11px] text-ink-muted hover:text-ink hover:bg-surface-subtle transition-colors cursor-pointer"
                      >
                        {copiedId === m.id ? (
                          <>
                            <Check className="w-3 h-3 text-emerald-500" />
                            <span>Đã chép</span>
                          </>
                        ) : (
                          <>
                            <Copy className="w-3 h-3" />
                            <span>Chép</span>
                          </>
                        )}
                      </button>
                    </div>
                  )}

                  <div className="break-words [overflow-wrap:anywhere]">
                    {renderFormattedText(m.text)}
                  </div>

                  {/* AI Pedagogical Suggestions block */}
                  {m.aiSuggestions && m.aiSuggestions.length > 0 && (
                    <div className="mt-2.5 pt-2 border-t border-edge space-y-1 text-xs min-w-0">
                      <span className="font-semibold text-ink flex items-center gap-1.5">
                        <Lightbulb className="w-3.5 h-3.5 text-warm shrink-0" />
                        Khuyến nghị học tập tham khảo:
                      </span>
                      <ul className="list-disc pl-4 space-y-1 text-ink-secondary">
                        {m.aiSuggestions.map((sug, idx) => (
                          <li key={idx}>{sug}</li>
                        ))}
                      </ul>
                    </div>
                  )}

                  {/* Permission denied / Auth prompt notice */}
                  {m.status === "PERMISSION_DENIED" && (
                    <div className="mt-2.5 pt-2 border-t border-edge text-xs text-warm flex items-center gap-1.5 font-medium">
                      <Lock className="w-3.5 h-3.5 text-warm shrink-0" />
                      <span>Yêu cầu xác thực tài khoản đúng thẩm quyền để bảo vệ dữ liệu cá nhân.</span>
                    </div>
                  )}

                  {/* Abstention notice */}
                  {m.status === "ABSTAINED" && (
                    <div className="mt-2.5 pt-2 border-t border-edge text-xs text-warm flex items-center gap-1.5 font-medium">
                      <AlertCircle className="w-3.5 h-3.5 text-warm shrink-0" />
                      <span>Thông tin tuân thủ nguyên tắc minh bạch học thuật của ZIM WEB.</span>
                    </div>
                  )}

                  {/* Contextual Next Action Links */}
                  {m.nextActions && m.nextActions.length > 0 && (
                    <div className="mt-3 pt-2.5 border-t border-edge flex flex-wrap gap-2">
                      {m.nextActions.map((act, idx) => (
                        <Link
                          key={`${act.href}-${idx}`}
                          href={act.href}
                          onClick={onClose}
                          className="inline-flex items-center gap-1 text-xs font-semibold px-2.5 py-1.5 rounded-md bg-brand-soft text-brand hover:opacity-90 border border-edge-strong"
                        >
                          <span>{act.label}</span>
                          <ArrowUpRight className="w-3.5 h-3.5 shrink-0" />
                        </Link>
                      ))}
                    </div>
                  )}
                </div>
                {!isBot && (
                  <div className="w-7 h-7 rounded-md bg-surface-subtle text-ink-secondary border border-edge flex items-center justify-center shrink-0 mt-0.5">
                    <User className="w-3.5 h-3.5" />
                  </div>
                )}
              </div>
            );
          })}
          {loading && (
            <div className="flex gap-2.5 justify-start items-center text-xs text-ink-secondary">
              <div className="w-7 h-7 rounded-md bg-surface-elevated border border-edge text-brand flex items-center justify-center shrink-0">
                <RefreshCw className="w-3.5 h-3.5 animate-spin" />
              </div>
              <span>Đang chuẩn bị câu trả lời...</span>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>

        {/* Input box */}
        <div className="p-3 sm:p-4 bg-surface border-t border-edge space-y-2 shrink-0 min-w-0">
          {validationHint && (
            <p role="alert" className="text-xs font-semibold text-warm px-1">
              {validationHint}
            </p>
          )}
          {lastFailedQuery && !loading && (
            <div className="flex items-center justify-between gap-2 px-3 py-2 rounded-lg bg-danger-soft border border-edge-strong text-xs text-danger">
              <span>Gửi câu hỏi chưa thành công. Nội dung của bạn đã được giữ lại.</span>
              <ActionButton
                variant="outline"
                size="sm"
                onClick={() => sendQuery(lastFailedQuery)}
                className="!min-h-[32px] !px-2.5 !py-1 !text-xs !border-danger !text-danger shrink-0"
              >
                Thử lại
              </ActionButton>
            </div>
          )}
          <form onSubmit={handleSend} className="flex items-center gap-2 min-w-0">
            <input
              ref={inputRef}
              type="text"
              maxLength={1000}
              value={input}
              onChange={(e) => {
                setInput(e.target.value);
                if (validationHint) setValidationHint(null);
              }}
              placeholder={profile.placeholder}
              className="flex-1 min-w-0 bg-surface-elevated text-ink placeholder:text-ink-muted text-xs sm:text-sm px-3.5 py-2.5 min-h-[42px] rounded-lg border border-edge-strong focus:border-brand focus:outline-none transition-colors motion-reduce:transition-none"
              disabled={loading}
            />
            <ActionButton
              type="submit"
              variant="primary"
              size="icon"
              disabled={loading}
              aria-label="Gửi câu hỏi"
              className="!h-[42px] !w-[42px] shrink-0"
            >
              {loading ? <RefreshCw className="w-4 h-4 animate-spin" /> : <Send className="w-4 h-4" />}
            </ActionButton>
          </form>
        </div>
      </div>
    </div>
  );
}
