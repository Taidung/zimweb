"use client";

import React, { useEffect, useState } from "react";
import {
  BookOpen,
  Sparkles,
  CheckCircle2,
  XCircle,
  Loader2,
  RotateCcw,
  AlertTriangle,
} from "lucide-react";
import { apiClient } from "@/lib/api-client";
import { StatusBadge } from "@/components/ui/StatusBadge";

interface ReadingQuestion {
  id: string;
  question_type: "MCQ" | "SHORT_ANSWER";
  prompt_text: string;
  options?: Array<{ id: string; text: string }>;
}

interface ReadingSet {
  id: string;
  level: string;
  title: string;
  topic: string;
  duration_minutes: number;
  passage_paragraphs: Array<{ label: string; text: string }>;
  questions: ReadingQuestion[];
}

interface ReadingResultItem {
  question_id: string;
  user_answer: string;
  correct_answer: string;
  is_correct: boolean;
  paragraph_ref?: string;
  evidence_quote?: string;
  explanation: string;
}

interface ReadingSubmitResult {
  set_id: string;
  title: string;
  score: number;
  total: number;
  accuracy_percent: number;
  estimated_band: number;
  provenance: string;
  results: ReadingResultItem[];
}

export function ReadingPracticeStudio({
  onNotify,
  onPracticeCompleted,
}: {
  onNotify?: (notice: { type: "success" | "error" | "info"; text: string }) => void;
  onPracticeCompleted?: () => void;
}) {
  const [sets, setSets] = useState<ReadingSet[]>([]);
  const [selectedSetId, setSelectedSetId] = useState<string>("");
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [loadingSets, setLoadingSets] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [result, setResult] = useState<ReadingSubmitResult | null>(null);
  const [startedAt, setStartedAt] = useState<number>(Date.now());

  useEffect(() => {
    let active = true;
    apiClient
      .get("/api/v1/practice/reading/sets")
      .then((res: any) => {
        if (!active) return;
        const list = Array.isArray(res?.sets) ? res.sets : [];
        setSets(list);
        if (list.length > 0) setSelectedSetId(list[0].id);
      })
      .catch((err: any) => {
        if (active) setErrorMsg(err?.message || "Không thể tải bài luyện Reading.");
      })
      .finally(() => {
        if (active) setLoadingSets(false);
      });
    return () => {
      active = false;
    };
  }, []);

  const currentSet = sets.find((s) => s.id === selectedSetId) || sets[0] || null;

  const handleSelectSet = (id: string) => {
    setSelectedSetId(id);
    setAnswers({});
    setResult(null);
    setErrorMsg(null);
    setStartedAt(Date.now());
  };

  const handleSubmit = async () => {
    if (!currentSet) return;
    setSubmitting(true);
    setErrorMsg(null);
    try {
      const durationSec = Math.max(20, Math.round((Date.now() - startedAt) / 1000));
      const res: ReadingSubmitResult = await apiClient.post("/api/v1/practice/reading/submit", {
        set_id: currentSet.id,
        answers,
        duration_seconds: durationSec,
      });
      setResult(res);
      onNotify?.({
        type: "success",
        text: `Đã chấm Reading (${res.score}/${res.total} câu đúng) • Ước tính Band ${res.estimated_band}.`,
      });
      onPracticeCompleted?.();
    } catch (err: any) {
      const msg = err?.message || "Không thể nộp bài luyện Reading.";
      setErrorMsg(msg);
      onNotify?.({ type: "error", text: msg });
    } finally {
      setSubmitting(false);
    }
  };

  const handleAskAiTutor = (questionPrompt: string, quote: string, explanation: string) => {
    if (typeof window === "undefined") return;
    window.dispatchEvent(
      new CustomEvent("zim:open-portal-agent", {
        detail: {
          agentId: "ielts_tutor_agent",
          prefillMessage: `Giải thích chi tiết giúp mình câu Reading "${questionPrompt}" (trích dẫn: "${quote}"). Lý do cần nắm: ${explanation}`,
          contextPayload: { active_skill: "reading", set_id: currentSet?.id },
        },
      })
    );
  };

  if (loadingSets) {
    return (
      <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-6 text-xs text-slate-500 flex items-center gap-2">
        <Loader2 className="w-4 h-4 animate-spin text-emerald-600" />
        Đang tải bài đọc IELTS Academic Reading...
      </div>
    );
  }

  return (
    <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 sm:p-6 shadow-2xs space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 dark:border-slate-800 pb-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-emerald-50 dark:bg-emerald-950/60 border border-emerald-200/70 dark:border-emerald-800/60 text-emerald-600 dark:text-emerald-400 flex items-center justify-center shrink-0">
            <BookOpen className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-sm sm:text-base font-bold text-slate-900 dark:text-slate-50">
              Phòng Luyện Đọc Academic Reading Studio (TFNG &amp; Evidence)
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Đọc song song đoạn văn học thuật, phân biệt FALSE vs NOT GIVEN và đối chiếu trích dẫn chứng minh từng đáp án.
            </p>
          </div>
        </div>
        <StatusBadge status={currentSet?.level || "Band 5.5–6.5"} variant="success" size="sm" />
      </div>

      {sets.length > 0 && (
        <div className="flex flex-wrap items-center gap-2">
          {sets.map((s) => (
            <button
              key={s.id}
              type="button"
              onClick={() => handleSelectSet(s.id)}
              className={`px-3 py-1.5 rounded-xl text-xs font-bold border transition-all cursor-pointer ${
                currentSet?.id === s.id
                  ? "bg-emerald-600 text-white border-emerald-600"
                  : "bg-slate-50 dark:bg-slate-900/60 text-slate-700 dark:text-slate-200 border-slate-200 dark:border-slate-800"
              }`}
            >
              {s.title}
            </button>
          ))}
        </div>
      )}

      {errorMsg && (
        <div className="p-3 rounded-xl bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 text-xs text-rose-700 dark:text-rose-300 flex items-center gap-2">
          <AlertTriangle className="w-4 h-4 shrink-0" />
          <span>{errorMsg}</span>
        </div>
      )}

      {currentSet && (
        <div className="grid grid-cols-1 lg:grid-cols-12 gap-5">
          {/* Left: Academic Reading Passage */}
          <div className="lg:col-span-6 p-4 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 space-y-3 max-h-[540px] overflow-y-auto">
            <div>
              <span className="text-[11px] font-bold uppercase tracking-wider text-emerald-700 dark:text-emerald-400">
                {currentSet.topic} • {currentSet.duration_minutes} phút
              </span>
              <h4 className="text-sm font-bold text-slate-900 dark:text-slate-50 mt-0.5">
                {currentSet.title}
              </h4>
            </div>
            <div className="space-y-3 text-xs sm:text-[13px] text-slate-800 dark:text-slate-200 leading-relaxed">
              {currentSet.passage_paragraphs.map((p) => (
                <p key={p.label}>
                  <strong className="inline-block px-1.5 py-0.5 mr-1.5 rounded bg-emerald-100 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300 font-mono text-[11px]">
                    [{p.label}]
                  </strong>
                  {p.text}
                </p>
              ))}
            </div>
          </div>

          {/* Right: Interactive Questions + Evidence */}
          <div className="lg:col-span-6 space-y-3">
            {currentSet.questions.map((q, idx) => {
              const resItem = result?.results.find((r) => r.question_id === q.id);
              return (
                <div
                  key={q.id}
                  className={`p-4 rounded-xl border text-xs space-y-2.5 ${
                    resItem
                      ? resItem.is_correct
                        ? "bg-emerald-50/70 dark:bg-emerald-950/20 border-emerald-200 dark:border-emerald-800"
                        : "bg-rose-50/70 dark:bg-rose-950/20 border-rose-200 dark:border-rose-800"
                      : "bg-slate-50/70 dark:bg-slate-900/40 border-slate-200 dark:border-slate-800"
                  }`}
                >
                  <p className="font-bold text-slate-900 dark:text-slate-50">
                    Câu {idx + 1}: {q.prompt_text}
                  </p>

                  {q.question_type === "MCQ" && q.options ? (
                    <div className="space-y-1.5">
                      {q.options.map((opt) => (
                        <label
                          key={opt.id}
                          className={`flex items-center gap-2 p-2.5 rounded-lg border cursor-pointer transition-colors ${
                            answers[q.id] === opt.id
                              ? "bg-emerald-50 dark:bg-emerald-950/40 border-emerald-400 text-emerald-900 dark:text-emerald-200 font-semibold"
                              : "bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-700 dark:text-slate-200"
                          }`}
                        >
                          <input
                            type="radio"
                            name={`rdg-${q.id}`}
                            value={opt.id}
                            checked={answers[q.id] === opt.id}
                            onChange={(e) => setAnswers((prev) => ({ ...prev, [q.id]: e.target.value }))}
                          />
                          <span>{opt.text}</span>
                        </label>
                      ))}
                    </div>
                  ) : (
                    <input
                      type="text"
                      value={answers[q.id] || ""}
                      onChange={(e) => setAnswers((prev) => ({ ...prev, [q.id]: e.target.value }))}
                      placeholder="Điền từ / số cần tìm..."
                      className="w-full sm:max-w-xs px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs text-slate-900 dark:text-slate-100"
                    />
                  )}

                  {resItem && (
                    <div className="pt-2 border-t border-slate-200/70 dark:border-slate-800 space-y-1.5">
                      <div className="flex items-start gap-2">
                        {resItem.is_correct ? (
                          <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                        ) : (
                          <XCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                        )}
                        <div className="space-y-1">
                          <div className="font-bold">
                            Đáp án: {resItem.correct_answer}{" "}
                            {resItem.paragraph_ref ? `(Đoạn [${resItem.paragraph_ref}])` : ""}
                          </div>
                          {resItem.evidence_quote && (
                            <p className="italic text-[11px] text-slate-600 dark:text-slate-300 bg-white/80 dark:bg-slate-950/60 p-2 rounded border border-slate-200 dark:border-slate-800">
                              &ldquo;{resItem.evidence_quote}&rdquo;
                            </p>
                          )}
                          <p className="text-slate-700 dark:text-slate-200">{resItem.explanation}</p>
                        </div>
                      </div>
                      {!resItem.is_correct && (
                        <button
                          type="button"
                          onClick={() =>
                            handleAskAiTutor(
                              q.prompt_text,
                              resItem.evidence_quote || "",
                              resItem.explanation
                            )
                          }
                          className="px-3 py-1 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-[11px] inline-flex items-center gap-1 cursor-pointer"
                        >
                          <Sparkles className="w-3 h-3" /> Hỏi Gia sư AI phân tích câu sai
                        </button>
                      )}
                    </div>
                  )}
                </div>
              );
            })}

            <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
              {result ? (
                <div className="flex items-center gap-2 text-xs font-bold">
                  <span className="px-3 py-1.5 rounded-lg bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800">
                    {result.score}/{result.total} ({result.accuracy_percent}%) • Band {result.estimated_band}
                  </span>
                  <button
                    type="button"
                    onClick={() => handleSelectSet(currentSet.id)}
                    className="px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 text-xs font-semibold inline-flex items-center gap-1 cursor-pointer"
                  >
                    <RotateCcw className="w-3.5 h-3.5" /> Làm lại
                  </button>
                </div>
              ) : (
                <span className="text-[11px] text-slate-500 dark:text-slate-400">
                  Trích dẫn chứng minh &amp; lỗi sai sẽ tự động lưu sau khi nộp bài.
                </span>
              )}
              <button
                type="button"
                onClick={handleSubmit}
                disabled={submitting}
                className="px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold inline-flex items-center gap-1.5 disabled:opacity-50 cursor-pointer"
              >
                {submitting ? <Loader2 className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
                {submitting ? "Đang chấm..." : "Nộp & Đối Chiếu Reading"}
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
