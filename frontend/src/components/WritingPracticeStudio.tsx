"use client";

import React, { useState, useEffect } from "react";
import {
  FileText,
  Sparkles,
  Loader2,
  AlertTriangle,
  CheckCircle2,
  Shuffle,
  Clock,
  RotateCcw,
  Play,
  Pause,
  Copy,
  Check,
  History,
  BookOpen,
} from "lucide-react";
import { apiClient } from "@/lib/api-client";
import { StatusBadge } from "@/components/ui/StatusBadge";

export type WritingTaskType = "TASK_2_ESSAY" | "TASK_1_ACADEMIC" | "TASK_1_GENERAL";

interface WritingVisualData {
  kind: "table" | "process";
  caption: string;
  headers?: string[];
  rows?: string[][];
  steps?: string[];
}

interface WritingTopic {
  id: string;
  title: string;
  prompt: string;
  visualData?: WritingVisualData;
}

const WRITING_TOPICS: Record<WritingTaskType, WritingTopic[]> = {
  TASK_2_ESSAY: [
    {
      id: "t2-online-edu",
      title: "Online Education vs Classroom",
      prompt:
        "Discuss the advantages and disadvantages of online education compared to traditional classroom learning.",
    },
    {
      id: "t2-free-uni",
      title: "University Tuition & Public Funding",
      prompt:
        "Some people believe that university education should be free for all students, while others think students should pay for their own higher education. Discuss both views and give your opinion.",
    },
    {
      id: "t2-remote-work",
      title: "Remote Work & Urban Life",
      prompt:
        "More employees are now working remotely from home rather than commuting to offices. Do the advantages of this trend outweigh the disadvantages?",
    },
    {
      id: "t2-env-responsibility",
      title: "Environmental Responsibility",
      prompt:
        "Some people think governments should take primary responsibility for protecting the environment, while others believe individuals must act first. Discuss both views and state your own opinion.",
    },
  ],
  TASK_1_ACADEMIC: [
    {
      id: "t1a-energy",
      title: "Renewable Energy Share (2000–2025)",
      prompt:
        "The chart below compares the percentage of electricity generated from solar, wind, and hydropower across four countries between 2000 and 2025. Summarise the information by selecting and reporting the main features, and make comparisons where relevant.",
      visualData: {
        kind: "table",
        caption: "Tỷ trọng điện năng tái tạo (%) giai đoạn 2000 – 2025",
        headers: ["Quốc gia", "2000 (Solar / Wind / Hydro)", "2012 (Solar / Wind / Hydro)", "2025 (Solar / Wind / Hydro)"],
        rows: [
          ["Germany", "2% / 6% / 12%", "14% / 18% / 10%", "29% / 32% / 9%"],
          ["Vietnam", "1% / 1% / 34%", "3% / 4% / 38%", "19% / 14% / 31%"],
          ["UK", "1% / 4% / 8%", "6% / 19% / 7%", "16% / 36% / 6%"],
          ["Brazil", "1% / 1% / 68%", "3% / 7% / 65%", "12% / 18% / 58%"],
        ],
      },
    },
    {
      id: "t1a-transport",
      title: "Urban Commuter Modes",
      prompt:
        "The bar chart data illustrates the proportion of commuters using private cars, public buses, bicycles, and trains in a major city in 2010 and 2024. Summarise the main trends and make comparisons.",
      visualData: {
        kind: "table",
        caption: "Tỷ lệ phương tiện di chuyển của người đi làm (%)",
        headers: ["Phương tiện", "Năm 2010", "Năm 2024", "Biến động"],
        rows: [
          ["Private Car", "48%", "31%", "-17%"],
          ["Public Bus", "24%", "29%", "+5%"],
          ["Bicycle", "9%", "18%", "+9%"],
          ["Train / Metro", "19%", "22%", "+3%"],
        ],
      },
    },
    {
      id: "t1a-recycling",
      title: "Glass Bottle Recycling Process",
      prompt:
        "The diagram shows the stages involved in collecting, sorting, cleaning, and remanufacturing used glass bottles into new containers. Summarise the process clearly.",
      visualData: {
        kind: "process",
        caption: "Quy trình tái chế chai thủy tinh khép kín (5 bước)",
        steps: [
          "1. Collection: Người dân phân loại và bỏ chai cũ vào thùng thu gom theo màu.",
          "2. Cleaning & Crushing: Xe chở tới nhà máy để rửa áp lực cao, loại bỏ nhãn và nghiền nhỏ thành cullet.",
          "3. Melting: Thủy tinh vụn được nung chảy trong lò ở nhiệt độ 1.500°C cùng cát và đá vôi.",
          "4. Moulding: Thủy tinh lỏng được thổi và ép vào khuôn tạo hình chai mới.",
          "5. Distribution: Thành phẩm được tiệt trùng, đóng gói và đưa lại siêu thị tiêu thụ.",
        ],
      },
    },
  ],
  TASK_1_GENERAL: [
    {
      id: "t1g-course-feedback",
      title: "Letter to Training Center Manager",
      prompt:
        "You recently completed an intensive English course at a language center. Write a letter to the center manager explaining what you liked about the course, describing one area that could be improved, and suggesting how to enhance future classes.",
    },
    {
      id: "t1g-remote-request",
      title: "Letter Requesting Flexible Work",
      prompt:
        "Write a letter to your line manager requesting permission to work from home two days a week. Explain your reasons, describe how you will maintain productivity, and propose a trial period.",
    },
    {
      id: "t1g-community-library",
      title: "Letter to Local Council (Library)",
      prompt:
        "Your local council plans to reduce the opening hours of the neighborhood public library. Write a letter expressing your concern, explaining how residents rely on the facility, and proposing an alternative solution.",
    },
  ],
};

const TASK_CONFIG: Record<
  WritingTaskType,
  { label: string; shortLabel: string; minWords: number; defaultMinutes: number }
> = {
  TASK_2_ESSAY: {
    label: "Task 2 — Essay",
    shortLabel: "Tối thiểu 250 từ • 40 phút",
    minWords: 250,
    defaultMinutes: 40,
  },
  TASK_1_ACADEMIC: {
    label: "Task 1 — Academic",
    shortLabel: "Tối thiểu 150 từ • 20 phút",
    minWords: 150,
    defaultMinutes: 20,
  },
  TASK_1_GENERAL: {
    label: "Task 1 — General",
    shortLabel: "Tối thiểu 150 từ • 20 phút",
    minWords: 150,
    defaultMinutes: 20,
  },
};

export interface WritingEvaluationResult {
  task_type: string;
  overall_estimated_band: number;
  word_count?: number;
  paragraph_count?: number;
  criteria_scores: {
    task_response: number;
    coherence_cohesion: number;
    lexical_resource: number;
    grammatical_range_accuracy: number;
  };
  criteria_feedback: Record<string, string>;
  strengths: string[];
  weaknesses: string[];
  sample_corrections: Array<{ original: string; correction: string; explanation: string }>;
  vocabulary_upgrades?: Array<{ original: string; upgraded: string; explanation: string }>;
  improved_paragraph?: string;
  next_step_prompt?: string;
  recommended_focus_areas: string[];
  used_llm?: boolean;
  is_certified_score?: boolean;
  disclaimer?: string;
}

interface WritingPracticeStudioProps {
  onNotify?: (notice: { type: "success" | "error" | "info"; text: string }) => void;
  onPracticeCompleted?: () => void;
}

export function WritingPracticeStudio({ onNotify, onPracticeCompleted }: WritingPracticeStudioProps) {
  const [taskType, setTaskType] = useState<WritingTaskType>("TASK_2_ESSAY");
  const [topicIdx, setTopicIdx] = useState<number>(0);
  const [customPrompt, setCustomPrompt] = useState<string>("");
  const [useCustomPrompt, setUseCustomPrompt] = useState<boolean>(false);
  const [essayText, setEssayText] = useState<string>("");

  const [timerSeconds, setTimerSeconds] = useState<number>(TASK_CONFIG.TASK_2_ESSAY.defaultMinutes * 60);
  const [timerRunning, setTimerRunning] = useState<boolean>(false);

  const [submitting, setSubmitting] = useState<boolean>(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [result, setResult] = useState<WritingEvaluationResult | null>(null);
  const [history, setHistory] = useState<Array<{ id: string; timestamp: string; result: WritingEvaluationResult }>>([]);
  const [copiedImproved, setCopiedImproved] = useState<boolean>(false);

  const taskCfg = TASK_CONFIG[taskType];
  const topics = WRITING_TOPICS[taskType];
  const activeTopic = topics[topicIdx % topics.length] || topics[0];
  const effectivePrompt = useCustomPrompt && customPrompt.trim() ? customPrompt.trim() : activeTopic.prompt;

  const wordCount = essayText.trim() ? essayText.trim().split(/\s+/).filter(Boolean).length : 0;
  const paragraphCount = essayText.trim()
    ? essayText
        .split(/\n+/)
        .map((p) => p.trim())
        .filter(Boolean).length
    : 0;
  const wordProgressPct = Math.min(100, Math.round((wordCount / taskCfg.minWords) * 100));

  useEffect(() => {
    if (!timerRunning) return;
    const id = window.setInterval(() => {
      setTimerSeconds((prev) => {
        if (prev <= 1) {
          setTimerRunning(false);
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => window.clearInterval(id);
  }, [timerRunning]);

  const handleTaskChange = (nextTask: WritingTaskType) => {
    setTaskType(nextTask);
    setTopicIdx(0);
    setUseCustomPrompt(false);
    setTimerRunning(false);
    setTimerSeconds(TASK_CONFIG[nextTask].defaultMinutes * 60);
    setErrorMsg(null);
  };

  const handleRandomTopic = () => {
    setUseCustomPrompt(false);
    setTopicIdx((prev) => (prev + 1) % topics.length);
  };

  const handleResetTimer = () => {
    setTimerRunning(false);
    setTimerSeconds(taskCfg.defaultMinutes * 60);
  };

  const formatTimer = (sec: number) => {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  };

  const handleSubmit = async () => {
    const trimmed = essayText.trim();
    if (trimmed.length < 20) {
      const msg = "Bài viết cần tối thiểu 20 ký tự để AI Tutor phân tích chính xác.";
      setErrorMsg(msg);
      onNotify?.({ type: "error", text: msg });
      return;
    }

    setSubmitting(true);
    setErrorMsg(null);
    setTimerRunning(false);
    try {
      const res: WritingEvaluationResult = await apiClient.post("/api/v1/tutor/evaluate-writing", {
        task_type: taskType,
        prompt_text: effectivePrompt,
        student_essay: trimmed,
      }, { timeoutMs: 60000 });
      setResult(res);
      setHistory((prev) => [
        {
          id: `wrt-${Date.now()}`,
          timestamp: new Date().toLocaleTimeString("vi-VN", { hour: "2-digit", minute: "2-digit" }),
          result: res,
        },
        ...prev.slice(0, 4),
      ]);
      onNotify?.({
        type: "success",
        text: `AI Tutor đã chấm xong bài ${taskCfg.label}: Ước tính Band ${res.overall_estimated_band}.`,
      });
      onPracticeCompleted?.();
    } catch (err: any) {
      const msg =
        err?.message ||
        "Không thể gửi bài viết đến AI Tutor lúc này. Vui lòng kiểm tra kết nối hoặc trạng thái kích hoạt khóa học.";
      setErrorMsg(msg);
      onNotify?.({ type: "error", text: msg });
    } finally {
      setSubmitting(false);
    }
  };

  const handleCopyImproved = async () => {
    if (!result?.improved_paragraph) return;
    try {
      await navigator.clipboard.writeText(result.improved_paragraph);
      setCopiedImproved(true);
      setTimeout(() => setCopiedImproved(false), 1800);
    } catch {
      // Ignore clipboard permission errors in non-HTTPS test environments
    }
  };

  return (
    <div
      data-testid="writing-practice-studio"
      className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 sm:p-6 shadow-2xs space-y-5"
    >
      {/* Header & Task Selector */}
      <div className="flex flex-col lg:flex-row lg:items-center justify-between gap-3 border-b border-slate-100 dark:border-slate-800 pb-4">
        <div>
          <h3 className="text-sm sm:text-base font-bold text-slate-900 dark:text-slate-50 flex items-center gap-2">
            <FileText className="w-4 h-4 text-blue-600 dark:text-blue-400" />
            IELTS Writing Practice Studio (Task 1 &amp; Task 2)
          </h3>
          <p className="text-xs text-slate-500 dark:text-slate-400 mt-0.5">
            Chấm 4 tiêu chí IELTS chuẩn hóa, sửa lỗi ngữ pháp trên chính câu bạn viết và gợi ý nâng cấp từ vựng Band 7.5+.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-1.5">
          {(["TASK_2_ESSAY", "TASK_1_ACADEMIC", "TASK_1_GENERAL"] as WritingTaskType[]).map((t) => {
            const active = taskType === t;
            return (
              <button
                key={t}
                type="button"
                onClick={() => handleTaskChange(t)}
                className={`px-3 py-1.5 rounded-xl text-xs font-bold transition-all ${
                  active
                    ? "bg-blue-600 text-white shadow-xs"
                    : "bg-slate-100 dark:bg-slate-800/80 text-slate-700 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-700"
                }`}
              >
                {TASK_CONFIG[t].label}
              </button>
            );
          })}
        </div>
      </div>

      {/* Prompt Card & Timer Controls */}
      <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex items-center gap-2">
            <StatusBadge status={taskCfg.label.toUpperCase()} variant="info" size="sm" />
            <span className="text-[11px] font-medium text-slate-500 dark:text-slate-400">
              {taskCfg.shortLabel}
            </span>
          </div>

          <div className="flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={handleRandomTopic}
              className="px-2.5 py-1 rounded-lg bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 text-[11px] font-semibold text-slate-700 dark:text-slate-200 hover:bg-slate-100 dark:hover:bg-slate-700 flex items-center gap-1"
            >
              <Shuffle className="w-3 h-3" /> Đổi đề ngẫu nhiên
            </button>
            <button
              type="button"
              onClick={() => setUseCustomPrompt((v) => !v)}
              className={`px-2.5 py-1 rounded-lg border text-[11px] font-semibold transition-colors ${
                useCustomPrompt
                  ? "bg-blue-50 dark:bg-blue-950/50 border-blue-300 dark:border-blue-700 text-blue-700 dark:text-blue-300"
                  : "bg-white dark:bg-slate-800 border-slate-200 dark:border-slate-700 text-slate-700 dark:text-slate-200"
              }`}
            >
              {useCustomPrompt ? "Dùng đề gợi ý" : "Tự nhập đề bài riêng"}
            </button>
          </div>
        </div>

        {useCustomPrompt ? (
          <textarea
            rows={2}
            value={customPrompt}
            onChange={(e) => setCustomPrompt(e.target.value)}
            placeholder="Nhập đề bài IELTS Writing bạn muốn luyện tập..."
            className="w-full p-3 text-xs bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 rounded-lg text-slate-900 dark:text-slate-50 focus:outline-hidden focus:ring-2 focus:ring-blue-500/20"
          />
        ) : (
          <div className="space-y-2.5">
            <div className="text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
              {activeTopic.title}
            </div>
            <p className="text-xs sm:text-sm font-medium text-slate-900 dark:text-slate-50 leading-relaxed">
              &ldquo;{activeTopic.prompt}&rdquo;
            </p>
            {activeTopic.visualData && (
              <div className="mt-2 p-3 rounded-xl bg-white dark:bg-slate-900 border border-slate-200 dark:border-slate-700 space-y-2 text-xs">
                <div className="font-bold text-blue-700 dark:text-blue-300 text-[11px] uppercase tracking-wider">
                  Dữ liệu minh họa Task 1: {activeTopic.visualData.caption}
                </div>
                {activeTopic.visualData.kind === "table" && activeTopic.visualData.headers && activeTopic.visualData.rows ? (
                  <div className="overflow-x-auto">
                    <table className="w-full text-left border-collapse text-[11px]">
                      <thead>
                        <tr className="border-b border-slate-200 dark:border-slate-700 text-slate-500 dark:text-slate-400">
                          {activeTopic.visualData.headers.map((h) => (
                            <th key={h} className="py-1.5 pr-3 font-bold">{h}</th>
                          ))}
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                        {activeTopic.visualData.rows.map((row, rIdx) => (
                          <tr key={rIdx}>
                            {row.map((cell, cIdx) => (
                              <td key={cIdx} className={`py-1.5 pr-3 ${cIdx === 0 ? "font-bold text-slate-800 dark:text-slate-100" : "font-mono text-slate-600 dark:text-slate-300"}`}>
                                {cell}
                              </td>
                            ))}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : null}
                {activeTopic.visualData.kind === "process" && activeTopic.visualData.steps ? (
                  <ol className="space-y-1 text-[11px] text-slate-700 dark:text-slate-200">
                    {activeTopic.visualData.steps.map((st, idx) => (
                      <li key={idx} className="p-1.5 rounded bg-slate-50 dark:bg-slate-800/60 border border-slate-100 dark:border-slate-800">
                        {st}
                      </li>
                    ))}
                  </ol>
                ) : null}
              </div>
            )}
          </div>
        )}

        {/* Exam Timer */}
        <div className="flex flex-wrap items-center justify-between gap-2 pt-2 border-t border-slate-200/70 dark:border-slate-800 text-[11px]">
          <div className="flex items-center gap-2 font-mono text-slate-700 dark:text-slate-200">
            <Clock className="w-3.5 h-3.5 text-blue-600 dark:text-blue-400" />
            <span>Đồng hồ luyện thi:</span>
            <strong className={timerSeconds < 120 ? "text-rose-600 dark:text-rose-400" : ""}>
              {formatTimer(timerSeconds)}
            </strong>
          </div>
          <div className="flex items-center gap-1.5">
            <button
              type="button"
              onClick={() => setTimerRunning((r) => !r)}
              className="px-2.5 py-1 rounded-lg bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 font-semibold text-slate-700 dark:text-slate-200 flex items-center gap-1"
            >
              {timerRunning ? <Pause className="w-3 h-3" /> : <Play className="w-3 h-3" />}
              {timerRunning ? "Tạm dừng" : "Bắt đầu tính giờ"}
            </button>
            <button
              type="button"
              onClick={handleResetTimer}
              className="px-2.5 py-1 rounded-lg bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 font-semibold text-slate-700 dark:text-slate-200 flex items-center gap-1"
            >
              <RotateCcw className="w-3 h-3" /> Đặt lại giờ
            </button>
          </div>
        </div>
      </div>

      {/* Essay Editor */}
      <div className="space-y-2.5">
        <textarea
          rows={9}
          value={essayText}
          onChange={(e) => {
            setEssayText(e.target.value);
            if (errorMsg) setErrorMsg(null);
          }}
          placeholder={`Nhập bài viết ${taskCfg.label} bằng tiếng Anh tại đây (khuyến nghị tối thiểu ${taskCfg.minWords} từ)...`}
          className="w-full p-4 text-xs sm:text-sm bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 rounded-xl text-slate-900 dark:text-slate-50 leading-relaxed focus:bg-white dark:focus:bg-slate-900 focus:outline-hidden focus:ring-2 focus:ring-blue-500/20"
        />

        {/* Word & Paragraph Counter + Progress */}
        <div className="space-y-1.5">
          <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
            <div className="flex items-center gap-3 text-slate-600 dark:text-slate-300">
              <span>
                Số từ:{" "}
                <strong
                  data-testid="writing-word-count"
                  className={
                    wordCount >= taskCfg.minWords
                      ? "text-emerald-700 dark:text-emerald-400"
                      : "text-slate-900 dark:text-slate-50"
                  }
                >
                  {wordCount} / {taskCfg.minWords} từ
                </strong>
              </span>
              <span>•</span>
              <span>
                Số đoạn: <strong>{paragraphCount}</strong>
              </span>
            </div>

            <div className="flex items-center gap-2">
              {essayText && (
                <button
                  type="button"
                  onClick={() => {
                    setEssayText("");
                    setErrorMsg(null);
                  }}
                  className="px-3 py-2 rounded-xl text-xs font-semibold text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800"
                >
                  Xóa nháp
                </button>
              )}
              <button
                type="button"
                onClick={handleSubmit}
                disabled={submitting || !essayText.trim()}
                className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold transition-all shadow-xs disabled:opacity-50 flex items-center gap-1.5"
              >
                {submitting ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" /> AI Đang Chấm Bài...
                  </>
                ) : (
                  <>
                    <Sparkles className="w-4 h-4" /> Gửi Bài Cho AI Thẩm Định
                  </>
                )}
              </button>
            </div>
          </div>

          <div className="w-full h-1.5 bg-slate-100 dark:bg-slate-800 rounded-full overflow-hidden">
            <div
              className={`h-full transition-all duration-300 ${
                wordCount >= taskCfg.minWords ? "bg-emerald-500" : "bg-blue-500"
              }`}
              style={{ width: `${wordProgressPct}%` }}
            />
          </div>
        </div>
      </div>

      {/* Explicit Error Alert (Never fake success) */}
      {errorMsg && (
        <div
          data-testid="writing-error-alert"
          className="p-4 rounded-xl bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 text-xs text-rose-800 dark:text-rose-200 flex items-start gap-2.5"
        >
          <AlertTriangle className="w-4 h-4 text-rose-600 dark:text-rose-400 shrink-0 mt-0.5" />
          <div>
            <p className="font-bold">Không thể hoàn tất chấm bài Writing</p>
            <p className="mt-0.5">{errorMsg}</p>
          </div>
        </div>
      )}

      {/* Rich Evaluation Result */}
      {result && (
        <div
          data-testid="writing-evaluation-result"
          className="p-4 sm:p-5 rounded-2xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 space-y-4 text-xs"
        >
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-200 dark:border-slate-800 pb-3">
            <div className="flex items-center gap-2">
              <CheckCircle2 className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
              <span className="font-bold text-slate-900 dark:text-slate-50 text-sm">
                Kết Quả Thẩm Định IELTS Writing ({result.task_type})
              </span>
            </div>
            <div className="flex items-center gap-2">
              <StatusBadge
                status={result.used_llm ? "AI Coaching (Gemini)" : "Rubric Engine"}
                variant={result.used_llm ? "info" : "neutral"}
                size="sm"
              />
              <span className="px-3 py-1 rounded-full bg-blue-600 text-white font-extrabold font-mono">
                Ước tính tham khảo: Band {result.overall_estimated_band}
              </span>
            </div>
          </div>

          {/* 4-Criteria Score Grid */}
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
            {[
              {
                key: "task_response",
                label: "Task Response / Achievement",
                score: result.criteria_scores.task_response,
              },
              {
                key: "coherence_cohesion",
                label: "Coherence & Cohesion",
                score: result.criteria_scores.coherence_cohesion,
              },
              {
                key: "lexical_resource",
                label: "Lexical Resource",
                score: result.criteria_scores.lexical_resource,
              },
              {
                key: "grammatical_range_accuracy",
                label: "Grammatical Range & Accuracy",
                score: result.criteria_scores.grammatical_range_accuracy,
              },
            ].map((c) => (
              <div
                key={c.key}
                className="p-3 rounded-xl bg-white dark:bg-[#131c2e] border border-slate-200 dark:border-slate-800 space-y-1"
              >
                <div className="flex items-center justify-between gap-1">
                  <span className="font-bold text-slate-700 dark:text-slate-200 text-[11px]">{c.label}</span>
                  <span className="font-mono font-extrabold text-blue-700 dark:text-blue-300">
                    {c.score}
                  </span>
                </div>
                {result.criteria_feedback?.[c.key] && (
                  <p className="text-[11px] text-slate-500 dark:text-slate-400 leading-relaxed">
                    {result.criteria_feedback[c.key]}
                  </p>
                )}
              </div>
            ))}
          </div>

          {/* Strengths & Weaknesses */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
            <div className="p-3.5 rounded-xl bg-emerald-50/70 dark:bg-emerald-950/30 border border-emerald-200 dark:border-emerald-800/70 space-y-1.5">
              <div className="font-bold text-emerald-900 dark:text-emerald-200">Điểm Mạnh</div>
              <ul className="list-disc pl-4 space-y-1 text-emerald-900 dark:text-emerald-200">
                {result.strengths.map((s, idx) => (
                  <li key={idx}>{s}</li>
                ))}
              </ul>
            </div>
            <div className="p-3.5 rounded-xl bg-amber-50/70 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800/70 space-y-1.5">
              <div className="font-bold text-amber-900 dark:text-amber-200">Điểm Cần Cải Thiện</div>
              <ul className="list-disc pl-4 space-y-1 text-amber-900 dark:text-amber-200">
                {result.weaknesses.map((w, idx) => (
                  <li key={idx}>{w}</li>
                ))}
              </ul>
            </div>
          </div>

          {/* Sample Corrections */}
          {result.sample_corrections && result.sample_corrections.length > 0 && (
            <div className="space-y-2">
              <div className="font-bold text-slate-900 dark:text-slate-50">
                Sửa Lỗi Ngữ Pháp &amp; Diễn Đạt Trực Tiếp Trên Bài Viết
              </div>
              <div className="space-y-2">
                {result.sample_corrections.map((sc, idx) => (
                  <div
                    key={idx}
                    className="p-3 rounded-xl bg-white dark:bg-[#131c2e] border border-slate-200 dark:border-slate-800 space-y-1"
                  >
                    <div className="text-rose-700 dark:text-rose-300">
                      <strong>Câu gốc:</strong> <span className="italic">{sc.original}</span>
                    </div>
                    <div className="text-emerald-700 dark:text-emerald-300">
                      <strong>Gợi ý sửa:</strong> <span className="font-semibold">{sc.correction}</span>
                    </div>
                    <div className="text-[11px] text-slate-500 dark:text-slate-400">{sc.explanation}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Vocabulary Upgrades */}
          {result.vocabulary_upgrades && result.vocabulary_upgrades.length > 0 && (
            <div className="space-y-2">
              <div className="font-bold text-slate-900 dark:text-slate-50">
                Nâng Cấp Từ Vựng &amp; Collocations (Band 7.5+)
              </div>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-2.5">
                {result.vocabulary_upgrades.map((vu, idx) => (
                  <div
                    key={idx}
                    className="p-3 rounded-xl bg-white dark:bg-[#131c2e] border border-slate-200 dark:border-slate-800 space-y-1"
                  >
                    <div>
                      <span className="line-through text-slate-400">{vu.original}</span>{" "}
                      <span className="mx-1 text-slate-400">→</span>{" "}
                      <strong className="text-blue-700 dark:text-blue-300">{vu.upgraded}</strong>
                    </div>
                    <div className="text-[11px] text-slate-500 dark:text-slate-400">{vu.explanation}</div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Improved Paragraph */}
          {result.improved_paragraph && (
            <div className="p-4 rounded-xl bg-blue-50/70 dark:bg-blue-950/30 border border-blue-200 dark:border-blue-800/70 space-y-2">
              <div className="flex items-center justify-between gap-2">
                <span className="font-bold text-blue-900 dark:text-blue-200 flex items-center gap-1.5">
                  <BookOpen className="w-3.5 h-3.5" />
                  Đoạn Văn Nâng Cấp Tham Khảo (Band 7.5+ Theo Ý Của Bạn)
                </span>
                <button
                  type="button"
                  onClick={handleCopyImproved}
                  className="px-2.5 py-1 rounded-lg bg-white dark:bg-slate-800 border border-blue-200 dark:border-blue-700 text-[11px] font-semibold text-blue-700 dark:text-blue-300 flex items-center gap-1"
                >
                  {copiedImproved ? <Check className="w-3 h-3" /> : <Copy className="w-3 h-3" />}
                  {copiedImproved ? "Đã chép" : "Sao chép"}
                </button>
              </div>
              <p className="text-slate-800 dark:text-slate-100 leading-relaxed">{result.improved_paragraph}</p>
            </div>
          )}

          {/* Next Step & AI Tutor Action */}
          <div className="pt-2 border-t border-slate-200 dark:border-slate-800 space-y-2 text-[11px] text-slate-500 dark:text-slate-400">
            <div className="flex flex-wrap items-center justify-between gap-2">
              {result.next_step_prompt ? (
                <p className="text-slate-700 dark:text-slate-200">
                  <strong>Bước luyện tiếp theo:</strong> {result.next_step_prompt}
                </p>
              ) : (
                <span />
              )}
              <button
                type="button"
                onClick={() => {
                  if (typeof window !== "undefined") {
                    window.dispatchEvent(
                      new CustomEvent("zim:open-portal-agent", {
                        detail: {
                          agentId: "ielts_tutor_agent",
                          prefillMessage: `Mình vừa viết bài ${taskCfg.label} chủ đề "${activeTopic.title}" được ước tính Band ${result.overall_estimated_band}. Điểm yếu AI ghi nhận: ${(result.weaknesses || []).slice(0, 2).join("; ")}. Hãy hướng dẫn mình cách nâng cấp đoạn thân bài lên Band 7.0+.`,
                          contextPayload: { active_skill: "writing", task_type: taskType },
                        },
                      })
                    );
                  }
                }}
                className="px-3 py-1.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-bold text-[11px] inline-flex items-center gap-1.5 cursor-pointer shrink-0"
              >
                <Sparkles className="w-3.5 h-3.5" /> Thảo luận bài viết với Gia sư AI
              </button>
            </div>
            <p>
              Lưu ý: Đây là đánh giá luyện tập AI cá nhân hóa (không phải điểm thi IELTS chính thức) và hoạt động độc lập với bài tập do Giảng viên giao trên lớp.
            </p>
          </div>
        </div>
      )}

      {/* Session History */}
      {history.length > 1 && (
        <div className="pt-2 border-t border-slate-100 dark:border-slate-800 space-y-2">
          <div className="flex items-center gap-1.5 text-[11px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider">
            <History className="w-3.5 h-3.5" />
            Lịch Sử Chấm Writing Trong Phiên ({history.length})
          </div>
          <div className="flex flex-wrap gap-2">
            {history.map((item) => (
              <button
                key={item.id}
                type="button"
                onClick={() => setResult(item.result)}
                className="px-3 py-1.5 rounded-lg bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-[11px] font-medium text-slate-700 dark:text-slate-200"
              >
                {item.timestamp} • {item.result.task_type} • Band {item.result.overall_estimated_band}
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
