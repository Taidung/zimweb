"use client";

import React, { useEffect, useRef, useState } from "react";
import {
  Headphones,
  Play,
  Pause,
  Square,
  RotateCcw,
  Sparkles,
  CheckCircle2,
  XCircle,
  Loader2,
  Eye,
  EyeOff,
  AlertTriangle,
  History,
  ShieldCheck,
} from "lucide-react";
import { apiClient } from "@/lib/api-client";
import { DialogueSpeechPlayer, SpeechPlayerState } from "@/lib/listening-speech";
import { StatusBadge } from "@/components/ui/StatusBadge";

interface ListeningQuestion {
  id: string;
  question_type: "MCQ" | "SHORT_ANSWER";
  prompt_text: string;
  options?: Array<{ id: string; text: string }>;
}

interface ListeningSet {
  id: string;
  section: string;
  level: string;
  title: string;
  topic: string;
  duration_minutes: number;
  transcript: string;
  questions: ListeningQuestion[];
}

interface ListeningResultItem {
  question_id: string;
  user_answer: string;
  correct_answer: string;
  is_correct: boolean;
  mistake_type?: string;
  evidence_quote?: string;
  explanation: string;
}

interface ListeningSubmitResult {
  set_id: string;
  title: string;
  score: number;
  total: number;
  accuracy_percent: number;
  estimated_band: number;
  provenance: string;
  trap_summary?: string[];
  transcript: string;
  results: ListeningResultItem[];
}

interface ListeningHistoryEntry {
  id: string;
  setId: string;
  section: string;
  score: number;
  total: number;
  band: number;
  timestamp: string;
}

export function ListeningPracticeStudio({
  onNotify,
  onPracticeCompleted,
}: {
  onNotify?: (notice: { type: "success" | "error" | "info"; text: string }) => void;
  onPracticeCompleted?: () => void;
}) {
  const [sets, setSets] = useState<ListeningSet[]>([]);
  const [selectedSetId, setSelectedSetId] = useState<string>("");
  const [answers, setAnswers] = useState<Record<string, string>>({});
  const [loadingSets, setLoadingSets] = useState(true);
  const [submitting, setSubmitting] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [result, setResult] = useState<ListeningSubmitResult | null>(null);
  const [playerState, setPlayerState] = useState<SpeechPlayerState>("idle");
  const [turnProgress, setTurnProgress] = useState<{ index: number; total: number; speaker: string } | null>(null);
  const [playbackRate, setPlaybackRate] = useState(1.0);
  const [replayCount, setReplayCount] = useState(0);
  const [examMode, setExamMode] = useState(true);
  const [showTranscript, setShowTranscript] = useState(false);
  const [startedAt, setStartedAt] = useState<number>(Date.now());
  const [sessionHistory, setSessionHistory] = useState<ListeningHistoryEntry[]>([]);
  const playerRef = useRef<DialogueSpeechPlayer | null>(null);

  useEffect(() => {
    playerRef.current = new DialogueSpeechPlayer({
      onTurnChange: (index, total, speaker) => {
        setTurnProgress(speaker ? { index, total, speaker } : null);
      },
      onStateChange: (state) => {
        setPlayerState(state);
      },
      onComplete: () => {
        setTurnProgress(null);
      },
    });
    return () => {
      playerRef.current?.stop();
    };
  }, []);

  useEffect(() => {
    let active = true;
    apiClient
      .get("/api/v1/practice/listening/sets")
      .then((res: any) => {
        if (!active) return;
        const list = Array.isArray(res?.sets) ? res.sets : [];
        setSets(list);
        if (list.length > 0) setSelectedSetId(list[0].id);
      })
      .catch((err: any) => {
        if (active) setErrorMsg(err?.message || "Không thể tải bài luyện Listening.");
      })
      .finally(() => {
        if (active) setLoadingSets(false);
      });
    return () => {
      active = false;
      playerRef.current?.stop();
    };
  }, []);

  const currentSet = sets.find((s) => s.id === selectedSetId) || sets[0] || null;

  const handleSelectSet = (id: string) => {
    playerRef.current?.stop();
    setPlayerState("idle");
    setTurnProgress(null);
    setReplayCount(0);
    setSelectedSetId(id);
    setAnswers({});
    setResult(null);
    setErrorMsg(null);
    setShowTranscript(false);
    setStartedAt(Date.now());
  };

  const handlePlayAudio = () => {
    if (!currentSet) return;
    if (!DialogueSpeechPlayer.isSupported()) {
      setShowTranscript(true);
      onNotify?.({ type: "info", text: "Trình duyệt chưa hỗ trợ giọng đọc tự động; đã mở Transcript tham chiếu." });
      return;
    }
    if (playerState === "paused") {
      playerRef.current?.resume();
      return;
    }
    setReplayCount((c) => c + 1);
    playerRef.current?.play(currentSet.transcript, playbackRate);
  };

  const handlePauseAudio = () => {
    playerRef.current?.pause();
  };

  const handleStopAudio = () => {
    playerRef.current?.stop();
    setTurnProgress(null);
  };

  const handleSubmit = async () => {
    if (!currentSet) return;
    playerRef.current?.stop();
    setSubmitting(true);
    setErrorMsg(null);
    try {
      const durationSec = Math.max(15, Math.round((Date.now() - startedAt) / 1000));
      const res: ListeningSubmitResult = await apiClient.post("/api/v1/practice/listening/submit", {
        set_id: currentSet.id,
        answers,
        duration_seconds: durationSec,
      });
      setResult(res);
      setShowTranscript(true);
      setSessionHistory((prev) => [
        {
          id: `lis-hist-${Date.now()}`,
          setId: currentSet.id,
          section: currentSet.section,
          score: res.score,
          total: res.total,
          band: res.estimated_band,
          timestamp: new Date().toLocaleTimeString("vi-VN", { hour: "2-digit", minute: "2-digit" }),
        },
        ...prev.slice(0, 7),
      ]);
      onNotify?.({
        type: "success",
        text: `Đã chấm Listening (${res.score}/${res.total} câu đúng) • Ước tính Band ${res.estimated_band}.`,
      });
      onPracticeCompleted?.();
    } catch (err: any) {
      const msg = err?.message || "Không thể nộp bài luyện Listening.";
      setErrorMsg(msg);
      onNotify?.({ type: "error", text: msg });
    } finally {
      setSubmitting(false);
    }
  };

  const handleAskAiTutor = (questionPrompt: string, explanation: string) => {
    if (typeof window === "undefined") return;
    window.dispatchEvent(
      new CustomEvent("zim:open-portal-agent", {
        detail: {
          agentId: "ielts_tutor_agent",
          prefillMessage: `Giải thích giúp mình câu Listening "${questionPrompt}" trong bài "${currentSet?.title || ""}". Gợi ý ghi nhận: ${explanation}`,
          contextPayload: { active_skill: "listening", set_id: currentSet?.id },
        },
      })
    );
  };

  if (loadingSets) {
    return (
      <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-6 text-xs text-slate-500 flex items-center gap-2">
        <Loader2 className="w-4 h-4 animate-spin text-blue-600" />
        Đang tải bài luyện IELTS Listening...
      </div>
    );
  }

  return (
    <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 sm:p-6 shadow-2xs space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 dark:border-slate-800 pb-4">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-blue-50 dark:bg-blue-950/60 border border-blue-200/70 dark:border-blue-800/60 text-blue-600 dark:text-blue-400 flex items-center justify-center shrink-0">
            <Headphones className="w-5 h-5" />
          </div>
          <div>
            <h3 className="text-sm sm:text-base font-bold text-slate-900 dark:text-slate-50">
              Phòng Luyện Nghe Listening Studio (Distractor &amp; Academic Drills)
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Luyện nhận diện bẫy tự đính chính, số liệu &amp; thái độ người nói với chấm điểm đáp án chuẩn (OBJECTIVE_KEY).
            </p>
          </div>
        </div>
        <StatusBadge status={currentSet?.level || "Band 5.5–6.5"} variant="info" size="sm" />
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
                  ? "bg-blue-600 text-white border-blue-600"
                  : "bg-slate-50 dark:bg-slate-900/60 text-slate-700 dark:text-slate-200 border-slate-200 dark:border-slate-800"
              }`}
            >
              {s.section}: {s.title}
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
        <>
          <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <div className="text-xs font-bold text-slate-900 dark:text-white">{currentSet.title}</div>
                <div className="text-[11px] text-slate-500 dark:text-slate-400">
                  Chủ đề: {currentSet.topic} • Thời lượng gợi ý: {currentSet.duration_minutes} phút
                </div>
              </div>
              <div className="flex flex-wrap items-center gap-2">
                <button
                  type="button"
                  onClick={() => {
                    const nextExam = !examMode;
                    setExamMode(nextExam);
                    if (nextExam && !result) setShowTranscript(false);
                  }}
                  className={`px-2.5 py-1.5 rounded-lg border text-[11px] font-semibold inline-flex items-center gap-1 cursor-pointer ${
                    examMode
                      ? "bg-amber-50 dark:bg-amber-950/40 border-amber-300 dark:border-amber-700 text-amber-800 dark:text-amber-300"
                      : "bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-200"
                  }`}
                >
                  <ShieldCheck className="w-3.5 h-3.5" />
                  {examMode ? "Chế độ Thi Thật" : "Chế độ Luyện Tập"}
                </button>
                <span className="text-[11px] font-mono px-2 py-1 rounded bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300">
                  Số lần nghe: {replayCount}
                </span>
                <select
                  value={playbackRate}
                  onChange={(e) => setPlaybackRate(Number(e.target.value))}
                  aria-label="Tốc độ nghe"
                  className="text-xs px-2.5 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-slate-800 dark:text-slate-100"
                >
                  <option value={0.85}>0.85x (Chậm)</option>
                  <option value={1.0}>1.0x (Chuẩn)</option>
                  <option value={1.15}>1.15x (Nhanh)</option>
                </select>
                {playerState === "idle" ? (
                  <button
                    type="button"
                    onClick={handlePlayAudio}
                    className="px-3.5 py-1.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
                  >
                    <Play className="w-3.5 h-3.5" />
                    Phát audio bài nghe
                  </button>
                ) : (
                  <>
                    {playerState === "playing" ? (
                      <button
                        type="button"
                        onClick={handlePauseAudio}
                        className="px-3 py-1.5 rounded-lg bg-amber-600 hover:bg-amber-500 text-white text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
                      >
                        <Pause className="w-3.5 h-3.5" />
                        Tạm dừng
                      </button>
                    ) : (
                      <button
                        type="button"
                        onClick={handlePlayAudio}
                        className="px-3 py-1.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
                      >
                        <Play className="w-3.5 h-3.5" />
                        Tiếp tục
                      </button>
                    )}
                    <button
                      type="button"
                      onClick={handleStopAudio}
                      className="px-3 py-1.5 rounded-lg bg-rose-600 hover:bg-rose-500 text-white text-xs font-bold inline-flex items-center gap-1.5 cursor-pointer"
                    >
                      <Square className="w-3.5 h-3.5" />
                      Dừng phát
                    </button>
                  </>
                )}
                <button
                  type="button"
                  disabled={examMode && !result}
                  title={examMode && !result ? "Chế độ Thi Thật sẽ mở Transcript sau khi bạn nộp bài" : undefined}
                  onClick={() => setShowTranscript((v) => !v)}
                  className="px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-800 text-xs font-semibold text-slate-700 dark:text-slate-200 inline-flex items-center gap-1 disabled:opacity-50 cursor-pointer"
                >
                  {showTranscript ? <EyeOff className="w-3.5 h-3.5" /> : <Eye className="w-3.5 h-3.5" />}
                  {showTranscript ? "Ẩn Transcript" : examMode && !result ? "Transcript khóa (Thi thật)" : "Xem Transcript"}
                </button>
              </div>
            </div>

            {turnProgress && playerState !== "idle" && (
              <div
                data-testid="listening-turn-progress"
                className="flex items-center justify-between gap-2 px-3 py-2 rounded-lg bg-blue-50 dark:bg-blue-950/40 border border-blue-200 dark:border-blue-800 text-[11px] text-blue-800 dark:text-blue-200 font-semibold"
              >
                <span>
                  Đang phát lượt {turnProgress.index}/{turnProgress.total} • Người nói: {turnProgress.speaker}
                </span>
                <div className="w-24 h-1.5 rounded-full bg-blue-200 dark:bg-blue-900 overflow-hidden">
                  <div
                    className="h-full bg-blue-600 transition-all"
                    style={{ width: `${Math.round((turnProgress.index / Math.max(1, turnProgress.total)) * 100)}%` }}
                  />
                </div>
              </div>
            )}

            {showTranscript && (
              <div
                data-testid="listening-transcript-box"
                className="p-3.5 rounded-lg bg-white dark:bg-slate-950 border border-slate-200 dark:border-slate-800 text-xs text-slate-700 dark:text-slate-200 space-y-1.5 leading-relaxed"
              >
                {currentSet.transcript.split(/\r?\n/).map((line, lIdx) => {
                  const evidenceQuotes = (result?.results || [])
                    .map((r) => r.evidence_quote)
                    .filter((q): q is string => Boolean(q));
                  const hasEvidence = evidenceQuotes.some((eq) =>
                    line.toLowerCase().includes(eq.toLowerCase().slice(0, 28))
                  );
                  return (
                    <p
                      key={lIdx}
                      className={
                        hasEvidence
                          ? "px-2 py-1 rounded bg-amber-50 dark:bg-amber-950/40 border-l-2 border-amber-500 text-slate-900 dark:text-amber-100 font-medium"
                          : ""
                      }
                    >
                      {line}
                    </p>
                  );
                })}
              </div>
            )}
          </div>

          <div className="space-y-3">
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
                    <div className="grid grid-cols-1 sm:grid-cols-3 gap-2">
                      {q.options.map((opt) => (
                        <label
                          key={opt.id}
                          className={`flex items-center gap-2 p-2.5 rounded-lg border cursor-pointer transition-colors ${
                            answers[q.id] === opt.id
                              ? "bg-blue-50 dark:bg-blue-950/40 border-blue-400 text-blue-900 dark:text-blue-200 font-semibold"
                              : "bg-white dark:bg-slate-900 border-slate-200 dark:border-slate-800 text-slate-700 dark:text-slate-200"
                          }`}
                        >
                          <input
                            type="radio"
                            name={`lis-${q.id}`}
                            value={opt.id}
                            checked={answers[q.id] === opt.id}
                            onChange={(e) => setAnswers((prev) => ({ ...prev, [q.id]: e.target.value }))}
                          />
                          <span>
                            <strong>{opt.id}.</strong> {opt.text}
                          </span>
                        </label>
                      ))}
                    </div>
                  ) : (
                    <input
                      type="text"
                      value={answers[q.id] || ""}
                      onChange={(e) => setAnswers((prev) => ({ ...prev, [q.id]: e.target.value }))}
                      placeholder="Nhập đáp án ngắn..."
                      className="w-full sm:max-w-xs px-3 py-2 rounded-lg border border-slate-200 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs text-slate-900 dark:text-slate-100"
                    />
                  )}

                  {resItem && (
                    <div className="pt-2 border-t border-slate-200/70 dark:border-slate-800 flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-start gap-2">
                        {resItem.is_correct ? (
                          <CheckCircle2 className="w-4 h-4 text-emerald-600 shrink-0 mt-0.5" />
                        ) : (
                          <XCircle className="w-4 h-4 text-rose-600 shrink-0 mt-0.5" />
                        )}
                        <div className="space-y-1">
                          <div className="flex flex-wrap items-center gap-2">
                            <span className="font-bold">Đáp án chuẩn: {resItem.correct_answer}</span>
                            {resItem.mistake_type && (
                              <span className="px-2 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-[10px] font-semibold text-slate-700 dark:text-slate-300 border border-slate-200 dark:border-slate-700">
                                {resItem.mistake_type}
                              </span>
                            )}
                          </div>
                          <p className="text-slate-600 dark:text-slate-300">{resItem.explanation}</p>
                          {resItem.evidence_quote && (
                            <p className="text-[11px] italic text-blue-700 dark:text-blue-300">
                              Bằng chứng audio: &ldquo;{resItem.evidence_quote}&rdquo;
                            </p>
                          )}
                        </div>
                      </div>
                      {!resItem.is_correct && (
                        <button
                          type="button"
                          onClick={() => handleAskAiTutor(q.prompt_text, resItem.explanation)}
                          className="px-3 py-1 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-bold text-[11px] inline-flex items-center gap-1 cursor-pointer"
                        >
                          <Sparkles className="w-3 h-3" /> Hỏi Gia sư AI giải thích câu sai
                        </button>
                      )}
                    </div>
                  )}
                </div>
              );
            })}
          </div>

          <div className="flex flex-wrap items-center justify-between gap-3 pt-2">
            {result ? (
              <div className="flex items-center gap-3 text-xs font-bold text-slate-900 dark:text-slate-100">
                <span className="px-3 py-1.5 rounded-lg bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800">
                  Kết quả: {result.score}/{result.total} ({result.accuracy_percent}%) • Ước tính Band {result.estimated_band} ({result.provenance})
                </span>
                <button
                  type="button"
                  onClick={() => handleSelectSet(currentSet.id)}
                  className="px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 text-xs font-semibold inline-flex items-center gap-1 cursor-pointer"
                >
                  <RotateCcw className="w-3.5 h-3.5" /> Làm lại bài này
                </button>
              </div>
            ) : (
              <span className="text-[11px] text-slate-500 dark:text-slate-400">
                Lỗi sai sẽ được ghi tự động vào Sổ tay lỗi sai cá nhân hóa sau khi nộp.
              </span>
            )}
            <button
              type="button"
              onClick={handleSubmit}
              disabled={submitting}
              className="px-5 py-2.5 rounded-xl bg-blue-600 hover:bg-blue-500 text-white text-xs font-bold inline-flex items-center gap-1.5 disabled:opacity-50 cursor-pointer"
            >
              {submitting ? <Loader2 className="w-4 h-4 animate-spin" /> : <Sparkles className="w-4 h-4" />}
              {submitting ? "Đang chấm..." : "Nộp & Chấm Điểm Listening"}
            </button>
          </div>

          {sessionHistory.length > 0 && (
            <div className="pt-3 border-t border-slate-100 dark:border-slate-800 space-y-2">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <span className="text-[11px] font-bold text-slate-500 dark:text-slate-400 flex items-center gap-1.5">
                  <History className="w-3.5 h-3.5" />
                  Lịch sử luyện nghe trong phiên ({sessionHistory.length})
                </span>
                {(() => {
                  const sameSetAttempts = sessionHistory.filter((h) => h.setId === currentSet.id);
                  if (sameSetAttempts.length < 2) return null;
                  const latest = sameSetAttempts[0];
                  const prev = sameSetAttempts[1];
                  const scoreDelta = latest.score - prev.score;
                  const bandDelta = Number((latest.band - prev.band).toFixed(1));
                  return (
                    <span
                      data-testid="listening-progress-delta"
                      className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800"
                    >
                      So sánh tiến bộ ({currentSet.section}): {scoreDelta >= 0 ? `+${scoreDelta}` : scoreDelta} câu • Band{" "}
                      {bandDelta >= 0 ? `+${bandDelta}` : bandDelta}
                    </span>
                  );
                })()}
              </div>
              <div className="flex flex-wrap gap-2">
                {sessionHistory.map((h) => (
                  <div
                    key={h.id}
                    className="px-3 py-1.5 rounded-lg bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 text-[11px] text-slate-700 dark:text-slate-200"
                  >
                    <strong>{h.section}</strong> • {h.score}/{h.total} • Band {h.band} ({h.timestamp})
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  );
}
