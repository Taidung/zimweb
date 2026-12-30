"use client";

import React, { useState, useRef, useEffect } from "react";
import {
  Mic,
  MicOff,
  Loader2,
  AlertTriangle,
  Volume2,
  VolumeX,
  Shuffle,
  Clock,
  RotateCcw,
  Sparkles,
  CheckCircle2,
  MessageSquarePlus,
  Keyboard,
  History,
  Send,
} from "lucide-react";
import { apiClient } from "@/lib/api-client";
import { StatusBadge } from "@/components/ui/StatusBadge";

export type SpeakingPart = "PART_1" | "PART_2" | "PART_3";

interface TopicItem {
  id: string;
  title: string;
  prompt: string;
}

const SPEAKING_TOPICS: Record<SpeakingPart, TopicItem[]> = {
  PART_1: [
    {
      id: "p1-hometown",
      title: "Hometown & Living Area",
      prompt: "Where is your hometown, and what do you like most about living there?",
    },
    {
      id: "p1-routine",
      title: "Work / Study Routine",
      prompt: "Do you prefer studying or working in the morning or in the evening? Why?",
    },
    {
      id: "p1-tech",
      title: "Technology & Daily Life",
      prompt: "How much time do you spend using your smartphone each day, and what do you use it for?",
    },
    {
      id: "p1-reading",
      title: "Reading & Free Time",
      prompt: "Do you enjoy reading books or online articles in your free time? Why or why not?",
    },
  ],
  PART_2: [
    {
      id: "p2-env",
      title: "Environmental Problem in Your Area",
      prompt:
        "Describe an environmental problem in your local area. You should say: what it is, how it happened, and what should be done to solve it.",
    },
    {
      id: "p2-journey",
      title: "A Memorable Journey",
      prompt:
        "Describe a memorable journey you have taken. You should say: where you went, who you went with, what happened during the trip, and why it was memorable.",
    },
    {
      id: "p2-skill",
      title: "A Useful Skill You Learned",
      prompt:
        "Describe a practical skill you learned recently. You should say: what the skill is, how you learned it, what challenges you faced, and how it helps you.",
    },
    {
      id: "p2-person",
      title: "A Person Who Inspired You",
      prompt:
        "Describe a person who has inspired you in your studies or work. You should say: who this person is, how you know them, what they achieved, and why you admire them.",
    },
  ],
  PART_3: [
    {
      id: "p3-env-policy",
      title: "Environmental Policies & Public Action",
      prompt:
        "Should governments focus more on strict environmental regulations or educating citizens to change their habits? Why?",
    },
    {
      id: "p3-ai-edu",
      title: "AI & Future of Education",
      prompt:
        "How do you think artificial intelligence tools will change the way students learn languages over the next ten years?",
    },
    {
      id: "p3-urban",
      title: "Urbanization & Quality of Life",
      prompt:
        "What are the main advantages and drawbacks of rapid urbanization for young people in developing countries?",
    },
    {
      id: "p3-balance",
      title: "Work-Life Balance",
      prompt:
        "Why do many people in modern cities struggle to maintain a healthy work-life balance, and how can companies help?",
    },
  ],
};

const PART_CONFIG: Record<
  SpeakingPart,
  { label: string; maxSeconds: number; minTargetSeconds: number; hint: string }
> = {
  PART_1: {
    label: "Part 1 • Phỏng vấn ngắn",
    maxSeconds: 45,
    minTargetSeconds: 25,
    hint: "Trả lời tự nhiên 3–4 câu theo khung Idea – Reason – Example (30–45 giây).",
  },
  PART_2: {
    label: "Part 2 • Nói độc thoại 2 phút",
    maxSeconds: 120,
    minTargetSeconds: 60,
    hint: "Có 60 giây chuẩn bị ghi chú ý chính, sau đó nói liên tục 1–2 phút theo khung PPF.",
  },
  PART_3: {
    label: "Part 3 • Thảo luận chuyên sâu",
    maxSeconds: 90,
    minTargetSeconds: 45,
    hint: "Phân tích đa chiều (cá nhân – xã hội), nêu lý do và ví dụ thực tế (60–90 giây).",
  },
};

interface SpeakingEvaluationUIResult {
  part: SpeakingPart;
  topic: string;
  overall_band: number;
  fluency_coherence: number;
  lexical_resource: number;
  grammatical_range: number;
  pronunciation: string;
  criteria_feedback: Record<string, string>;
  heard_transcript: string;
  transcription_source: string;
  word_count: number;
  speaking_duration_seconds: number | null;
  words_per_minute: number | null;
  pace_feedback: string;
  speech_detected: boolean;
  strengths: string[];
  weaknesses: string[];
  grammar_corrections: Array<{ original: string; corrected: string; explanation?: string }>;
  vocabulary_upgrades: Array<{ original: string; upgraded: string; explanation?: string }>;
  improved_sample: string;
  follow_up_question: string;
  used_llm: boolean;
  filler_words: string[];
  filler_count: number;
  discourse_markers: string[];
  topic_relevance: string;
  pronunciation_notice: string;
  disclaimer: string;
  feedback: string;
}

interface SessionAttempt {
  id: string;
  part: SpeakingPart;
  topic: string;
  band: number;
  wordCount: number;
  wpm: number | null;
  fillerCount: number;
  timestamp: string;
}

interface SpeakingPracticeStudioProps {
  onNotify?: (notice: { type: "success" | "error" | "info"; text: string }) => void;
  onPracticeCompleted?: () => void;
}

export function SpeakingPracticeStudio({ onNotify, onPracticeCompleted }: SpeakingPracticeStudioProps) {
  const [selectedPart, setSelectedPart] = useState<SpeakingPart>("PART_2");
  const [selectedTopicId, setSelectedTopicId] = useState<string>(SPEAKING_TOPICS.PART_2[0].id);
  const [useCustomTopic, setUseCustomTopic] = useState(false);
  const [customTopicText, setCustomTopicText] = useState("");
  const [prepSecondsLeft, setPrepSecondsLeft] = useState<number | null>(null);
  const [cueCardNotes, setCueCardNotes] = useState("");

  const [speakingConsentGiven, setSpeakingConsentGiven] = useState(false);
  const [inputMode, setInputMode] = useState<"mic" | "text">("mic");
  const [manualTextInput, setManualTextInput] = useState("");

  const [isRecording, setIsRecording] = useState(false);
  const [recordingSeconds, setRecordingSeconds] = useState(0);
  const [micLevel, setMicLevel] = useState(0);
  const [speakingSubmitting, setSpeakingSubmitting] = useState(false);
  const [speakingResult, setSpeakingResult] = useState<SpeakingEvaluationUIResult | null>(null);
  const [liveTranscript, setLiveTranscript] = useState("");
  const [recordedAudioUrl, setRecordedAudioUrl] = useState<string | null>(null);
  const [speakingMicError, setSpeakingMicError] = useState<string | null>(null);
  const [speakingTTSActive, setSpeakingTTSActive] = useState<"prompt" | "sample" | null>(null);
  const [sampleTtsRate, setSampleTtsRate] = useState<number>(1.0);
  const [sessionHistory, setSessionHistory] = useState<SessionAttempt[]>([]);

  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);
  const speechRecRef = useRef<any>(null);
  const liveTranscriptRef = useRef<string>("");
  const recordedMimeRef = useRef<string>("audio/webm");
  const recordingSecondsRef = useRef<number>(0);
  const hasAutoStoppedRef = useRef<boolean>(false);
  const recordedAudioUrlRef = useRef<string | null>(null);
  const audioCtxRef = useRef<AudioContext | null>(null);
  const rafRef = useRef<number | null>(null);
  const activeStreamRef = useRef<MediaStream | null>(null);

  const partConfig = PART_CONFIG[selectedPart];
  const currentTopics = SPEAKING_TOPICS[selectedPart];
  const activeTopicObj = currentTopics.find((t) => t.id === selectedTopicId) || currentTopics[0];
  const activePrompt = useCustomTopic && customTopicText.trim() ? customTopicText.trim() : activeTopicObj.prompt;

  const stopAudioMonitoring = () => {
    if (rafRef.current !== null && typeof cancelAnimationFrame !== "undefined") {
      cancelAnimationFrame(rafRef.current);
      rafRef.current = null;
    }
    if (audioCtxRef.current) {
      audioCtxRef.current.close().catch(() => {});
      audioCtxRef.current = null;
    }
    setMicLevel(0);
  };

  const stopMediaResources = () => {
    try {
      speechRecRef.current?.stop();
    } catch {}
    speechRecRef.current = null;
    stopAudioMonitoring();
    if (activeStreamRef.current) {
      activeStreamRef.current.getTracks().forEach((t) => t.stop());
      activeStreamRef.current = null;
    }
  };

  useEffect(() => {
    return () => {
      stopMediaResources();
      if (recordedAudioUrlRef.current) {
        URL.revokeObjectURL(recordedAudioUrlRef.current);
        recordedAudioUrlRef.current = null;
      }
      if (typeof window !== "undefined" && "speechSynthesis" in window) {
        window.speechSynthesis.cancel();
      }
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  // Part 2 60s Preparation Countdown
  useEffect(() => {
    if (prepSecondsLeft === null) return;
    if (prepSecondsLeft <= 0) {
      setPrepSecondsLeft(null);
      onNotify?.({ type: "info", text: "Hết 60 giây chuẩn bị! Bạn có thể bấm Bắt Đầu Ghi Âm ngay." });
      return;
    }
    const timer = window.setTimeout(() => {
      setPrepSecondsLeft((prev) => (prev !== null ? prev - 1 : null));
    }, 1000);
    return () => window.clearTimeout(timer);
  }, [prepSecondsLeft, onNotify]);

  // Recording timer (auto-stops cleanly via separate effect without StrictMode side-effect)
  useEffect(() => {
    if (!isRecording) {
      hasAutoStoppedRef.current = false;
      return;
    }
    setRecordingSeconds(0);
    recordingSecondsRef.current = 0;
    hasAutoStoppedRef.current = false;
    const timer = window.setInterval(() => {
      setRecordingSeconds((prev) => {
        const next = Math.min(partConfig.maxSeconds, prev + 1);
        recordingSecondsRef.current = next;
        return next;
      });
    }, 1000);
    return () => window.clearInterval(timer);
  }, [isRecording, partConfig.maxSeconds]);

  useEffect(() => {
    if (isRecording && recordingSeconds >= partConfig.maxSeconds && !hasAutoStoppedRef.current) {
      hasAutoStoppedRef.current = true;
      handleStopAndEvaluateSpeaking();
    }
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [isRecording, recordingSeconds, partConfig.maxSeconds]);

  const handleSelectPart = (part: SpeakingPart) => {
    if (isRecording || speakingSubmitting) return;
    setSelectedPart(part);
    setSelectedTopicId(SPEAKING_TOPICS[part][0].id);
    setUseCustomTopic(false);
    setPrepSecondsLeft(null);
    setSpeakingResult(null);
    setSpeakingMicError(null);
  };

  const handleRandomTopic = () => {
    const pool = SPEAKING_TOPICS[selectedPart];
    const others = pool.filter((t) => t.id !== selectedTopicId);
    const pick = (others.length > 0 ? others : pool)[Math.floor(Math.random() * (others.length || pool.length))];
    setUseCustomTopic(false);
    setSelectedTopicId(pick.id);
    setSpeakingResult(null);
    setPrepSecondsLeft(null);
  };

  const handleSpeakText = (text: string, target: "prompt" | "sample", rateOverride?: number) => {
    if (typeof window === "undefined" || !("speechSynthesis" in window)) {
      onNotify?.({ type: "info", text: "Trình duyệt hiện tại không hỗ trợ đọc giọng nói (TTS)." });
      return;
    }
    if (speakingTTSActive === target) {
      window.speechSynthesis.cancel();
      setSpeakingTTSActive(null);
      return;
    }
    window.speechSynthesis.cancel();
    const utter = new SpeechSynthesisUtterance(text);
    utter.lang = "en-GB";
    utter.rate = rateOverride ?? (target === "sample" ? sampleTtsRate : 0.96);
    utter.onend = () => setSpeakingTTSActive(null);
    utter.onerror = () => setSpeakingTTSActive(null);
    setSpeakingTTSActive(target);
    window.speechSynthesis.speak(utter);
  };

  const submitEvaluation = async (payload: {
    transcript: string;
    audioBase64: string | null;
    audioMime: string;
    durationSeconds: number | null;
  }) => {
    setSpeakingSubmitting(true);
    setSpeakingMicError(null);
    try {
      const res = await apiClient.post(
        "/api/v1/tutor/evaluate-speaking",
        {
          part: selectedPart,
          topic: activePrompt,
          student_transcript: payload.transcript,
          audio_base64: payload.audioBase64,
          audio_mime_type: payload.audioMime,
          duration_seconds: payload.durationSeconds,
        },
        { timeoutMs: 60000 }
      );
      const criteria = res?.criteria_scores || {};
      const speechDetected = res?.speech_detected !== false;
      const mapped: SpeakingEvaluationUIResult = {
        part: selectedPart,
        topic: activePrompt,
        overall_band: res?.overall_estimated_band ?? res?.overall_band ?? 0.0,
        fluency_coherence: criteria.fluency_coherence ?? 0.0,
        lexical_resource: criteria.lexical_resource ?? 0.0,
        grammatical_range: criteria.grammatical_range_accuracy ?? criteria.grammatical_range ?? 0.0,
        pronunciation: criteria.pronunciation ?? "NOT_ASSESSED",
        criteria_feedback: res?.criteria_feedback || {},
        heard_transcript: res?.heard_transcript ?? payload.transcript,
        transcription_source: res?.transcription_source || (payload.audioBase64 ? "GEMINI_AUDIO_STT" : "TEXT_INPUT"),
        word_count: res?.word_count ?? 0,
        speaking_duration_seconds: res?.speaking_duration_seconds ?? payload.durationSeconds,
        words_per_minute: res?.words_per_minute ?? null,
        pace_feedback: res?.pace_feedback || "",
        speech_detected: speechDetected,
        strengths: Array.isArray(res?.strengths) ? res.strengths : [],
        weaknesses: Array.isArray(res?.weaknesses) ? res.weaknesses : [],
        grammar_corrections: Array.isArray(res?.grammar_corrections) ? res.grammar_corrections : [],
        vocabulary_upgrades: Array.isArray(res?.vocabulary_upgrades) ? res.vocabulary_upgrades : [],
        improved_sample: res?.improved_sample || "",
        follow_up_question: res?.follow_up_question || "",
        used_llm: Boolean(res?.used_llm),
        filler_words: Array.isArray(res?.filler_words) ? res.filler_words : [],
        filler_count: Number(res?.filler_count ?? 0),
        discourse_markers: Array.isArray(res?.discourse_markers) ? res.discourse_markers : [],
        topic_relevance: String(res?.topic_relevance || "ON_TOPIC"),
        pronunciation_notice:
          res?.pronunciation_notice ||
          res?.criteria_feedback?.pronunciation ||
          "NOT_ASSESSED — Hệ thống chỉ đánh giá phát âm khi có pipeline âm học hiệu chuẩn.",
        disclaimer:
          res?.disclaimer ||
          "Kết quả ước tính AI (AI_ESTIMATED) chỉ dùng tham khảo luyện tập, không thay thế điểm chấm của Giảng viên.",
        feedback:
          res?.fluency_notes ||
          res?.feedback ||
          "Đánh giá dựa trên nội dung bạn đã nói. Tiêu chí Pronunciation giữ nguyên NOT_ASSESSED.",
      };
      setSpeakingResult(mapped);
      if (speechDetected) {
        setSessionHistory((prev) => [
          {
            id: `spk-${Date.now()}`,
            part: selectedPart,
            topic: activePrompt,
            band: mapped.overall_band,
            wordCount: mapped.word_count,
            wpm: mapped.words_per_minute,
            fillerCount: mapped.filler_count,
            timestamp: new Date().toLocaleTimeString("vi-VN", { hour: "2-digit", minute: "2-digit" }),
          },
          ...prev.slice(0, 4),
        ]);
      }
      onNotify?.({
        type: speechDetected ? "success" : "info",
        text: speechDetected
          ? `Đã chấm Speaking ${selectedPart} (Band ${mapped.overall_band} • ${mapped.word_count} từ).`
          : "Agent chưa nghe thấy giọng nói rõ ràng trong bản ghi âm. Vui lòng kiểm tra micro và thử lại.",
      });
      if (speechDetected) {
        onPracticeCompleted?.();
      }
    } catch (err: any) {
      setSpeakingMicError("Không thể gửi bài nói tới máy chủ AI. Vui lòng thử lại sau giây lát.");
      onNotify?.({ type: "error", text: err?.message || "Lỗi kết nối máy chủ chấm Speaking." });
    } finally {
      setSpeakingSubmitting(false);
    }
  };

  const handleStartRecording = async () => {
    if (!speakingConsentGiven) {
      onNotify?.({ type: "error", text: "Vui lòng cấp quyền Microphone trước khi bắt đầu ghi âm Speaking." });
      return;
    }
    setPrepSecondsLeft(null);
    setSpeakingMicError(null);
    setSpeakingResult(null);
    setLiveTranscript("");
    liveTranscriptRef.current = "";
    if (recordedAudioUrl) {
      URL.revokeObjectURL(recordedAudioUrl);
      setRecordedAudioUrl(null);
    }
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      activeStreamRef.current = stream;

      // Live Web Audio API VU Meter
      const AudioCtx = (window as any).AudioContext || (window as any).webkitAudioContext;
      if (AudioCtx) {
        try {
          const ctx: AudioContext = new AudioCtx();
          audioCtxRef.current = ctx;
          const src = ctx.createMediaStreamSource(stream);
          const analyser = ctx.createAnalyser();
          analyser.fftSize = 256;
          src.connect(analyser);
          const dataArr = new Uint8Array(analyser.frequencyBinCount);
          const tick = () => {
            analyser.getByteFrequencyData(dataArr);
            let sum = 0;
            for (let i = 0; i < dataArr.length; i++) sum += dataArr[i];
            const avg = sum / dataArr.length;
            setMicLevel(Math.min(100, Math.round((avg / 90) * 100)));
            rafRef.current = requestAnimationFrame(tick);
          };
          rafRef.current = requestAnimationFrame(tick);
        } catch {}
      }

      const preferredMime =
        typeof MediaRecorder !== "undefined" && MediaRecorder.isTypeSupported("audio/webm;codecs=opus")
          ? "audio/webm;codecs=opus"
          : typeof MediaRecorder !== "undefined" && MediaRecorder.isTypeSupported("audio/mp4")
          ? "audio/mp4"
          : "audio/webm";
      const recorder = new MediaRecorder(stream, preferredMime ? { mimeType: preferredMime } : undefined);
      recordedMimeRef.current = recorder.mimeType || preferredMime || "audio/webm";
      audioChunksRef.current = [];
      recorder.ondataavailable = (ev) => {
        if (ev.data && ev.data.size > 0) audioChunksRef.current.push(ev.data);
      };
      mediaRecorderRef.current = recorder;
      recorder.start(250);
      setIsRecording(true);

      const SpeechRec = (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
      if (SpeechRec) {
        const sr = new SpeechRec();
        sr.lang = "en-US";
        sr.continuous = true;
        sr.interimResults = true;
        let finalText = "";
        sr.onresult = (event: any) => {
          let interim = "";
          for (let i = event.resultIndex; i < event.results.length; i++) {
            const chunk = event.results[i][0]?.transcript || "";
            if (event.results[i].isFinal) {
              finalText = `${finalText} ${chunk}`.trim();
            } else {
              interim = `${interim} ${chunk}`.trim();
            }
          }
          const combined = `${finalText} ${interim}`.trim();
          liveTranscriptRef.current = combined;
          setLiveTranscript(combined);
        };
        sr.onerror = () => {};
        speechRecRef.current = sr;
        sr.start();
      }
    } catch {
      stopMediaResources();
      setSpeakingMicError(
        "Không thể truy cập Microphone. Bạn có thể cấp quyền Micro trên trình duyệt hoặc chuyển sang chế độ gõ văn bản bên dưới."
      );
      onNotify?.({ type: "error", text: "Không thể truy cập Microphone trên thiết bị của bạn." });
    }
  };

  const handleCancelRecording = () => {
    setIsRecording(false);
    const recorder = mediaRecorderRef.current;
    if (recorder && recorder.state !== "inactive") {
      try {
        recorder.stop();
      } catch {}
    }
    stopMediaResources();
    audioChunksRef.current = [];
    setLiveTranscript("");
    liveTranscriptRef.current = "";
    setRecordingSeconds(0);
    recordingSecondsRef.current = 0;
  };

  const handleStopAndEvaluateSpeaking = async () => {
    setIsRecording(false);
    const elapsedSec = Math.max(1, recordingSecondsRef.current);
    try {
      speechRecRef.current?.stop();
    } catch {}
    speechRecRef.current = null;
    stopAudioMonitoring();

    const recorder = mediaRecorderRef.current;
    const blob: Blob = await new Promise((resolve) => {
      if (!recorder || recorder.state === "inactive") {
        resolve(new Blob(audioChunksRef.current, { type: recordedMimeRef.current || "audio/webm" }));
        return;
      }
      recorder.onstop = () => {
        const out = new Blob(audioChunksRef.current, { type: recorder.mimeType || recordedMimeRef.current || "audio/webm" });
        recorder.stream?.getTracks().forEach((t) => t.stop());
        activeStreamRef.current = null;
        resolve(out);
      };
      try {
        recorder.stop();
      } catch {
        recorder.stream?.getTracks().forEach((t) => t.stop());
        activeStreamRef.current = null;
        resolve(new Blob(audioChunksRef.current, { type: recordedMimeRef.current || "audio/webm" }));
      }
    });

    if (blob.size > 0) {
      if (recordedAudioUrlRef.current) {
        URL.revokeObjectURL(recordedAudioUrlRef.current);
      }
      const nextUrl = URL.createObjectURL(blob);
      recordedAudioUrlRef.current = nextUrl;
      setRecordedAudioUrl(nextUrl);
    }

    const audioBase64: string | null = await new Promise((resolve) => {
      if (!blob || blob.size === 0) {
        resolve(null);
        return;
      }
      const reader = new FileReader();
      reader.onloadend = () => {
        const resStr = typeof reader.result === "string" ? reader.result : "";
        resolve(resStr || null);
      };
      reader.onerror = () => resolve(null);
      reader.readAsDataURL(blob);
    });

    await submitEvaluation({
      transcript: liveTranscriptRef.current.trim(),
      audioBase64,
      audioMime: (recordedMimeRef.current || "audio/webm").split(";")[0],
      durationSeconds: elapsedSec,
    });
  };

  const handleManualTextSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!manualTextInput.trim()) return;
    await submitEvaluation({
      transcript: manualTextInput.trim(),
      audioBase64: null,
      audioMime: "audio/webm",
      durationSeconds: null,
    });
  };

  const handleAnswerFollowUp = (question: string) => {
    if (!question.trim()) return;
    setSelectedPart(selectedPart === "PART_1" ? "PART_1" : "PART_3");
    setUseCustomTopic(true);
    setCustomTopicText(question.trim());
    setSpeakingResult(null);
    setLiveTranscript("");
    setManualTextInput("");
    onNotify?.({ type: "info", text: "Đã nạp câu hỏi nối tiếp từ Giám khảo — bạn có thể bấm ghi âm ngay!" });
  };

  const liveWordCount = liveTranscript.trim() ? liveTranscript.trim().split(/\s+/).length : 0;

  return (
    <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 sm:p-6 shadow-2xs space-y-4">
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 dark:border-slate-800 pb-3">
        <div className="flex items-center gap-2.5">
          <div className="w-8 h-8 rounded-xl bg-purple-100 dark:bg-purple-950/60 text-purple-700 dark:text-purple-300 flex items-center justify-center font-bold">
            <Mic className="w-4 h-4" />
          </div>
          <div>
            <h3 className="font-bold text-slate-900 dark:text-slate-50 text-sm">
              Luyện Nói &amp; Chấm Điểm Speaking Studio (Part 1 • 2 • 3)
            </h3>
            <p className="text-xs text-slate-500 dark:text-slate-400">
              Nghe đề bài chuẩn IELTS, ghi âm trực tiếp với thước đo Micro &amp; nhận sửa lỗi ngữ pháp/từ vựng Band 7.5+.
            </p>
          </div>
        </div>
        <StatusBadge status={`SPEAKING ${selectedPart.replace("_", " ")}`} variant="neutral" size="sm" />
      </div>

      {/* Part Selector */}
      <div className="flex flex-wrap items-center gap-2">
        {(["PART_1", "PART_2", "PART_3"] as SpeakingPart[]).map((p) => (
          <button
            key={p}
            type="button"
            disabled={isRecording || speakingSubmitting}
            onClick={() => handleSelectPart(p)}
            className={`px-3 py-1.5 rounded-xl text-xs font-bold transition border ${
              selectedPart === p
                ? "bg-purple-600 text-white border-purple-600 shadow-2xs"
                : "bg-slate-50 dark:bg-slate-900/60 text-slate-700 dark:text-slate-200 border-slate-200 dark:border-slate-700 hover:border-purple-400"
            } disabled:opacity-50`}
          >
            {PART_CONFIG[p].label}
          </button>
        ))}
      </div>

      {/* Topic Selector & Examiner TTS */}
      <div className="p-4 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200 dark:border-slate-800 text-xs space-y-3">
        <div className="flex flex-wrap items-center justify-between gap-2">
          <div className="flex flex-wrap items-center gap-2">
            <select
              aria-label="Chọn chủ đề Speaking"
              value={selectedTopicId}
              disabled={isRecording || speakingSubmitting}
              onChange={(e) => {
                setSelectedTopicId(e.target.value);
                setUseCustomTopic(false);
                setSpeakingResult(null);
              }}
              className="px-3 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs font-semibold text-slate-800 dark:text-slate-100"
            >
              {currentTopics.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.title}
                </option>
              ))}
            </select>
            <button
              type="button"
              disabled={isRecording || speakingSubmitting}
              onClick={handleRandomTopic}
              className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 hover:bg-slate-100 dark:hover:bg-slate-800 text-xs font-semibold text-slate-700 dark:text-slate-200"
            >
              <Shuffle className="w-3.5 h-3.5" />
              Đổi đề
            </button>
            <button
              type="button"
              disabled={isRecording || speakingSubmitting}
              onClick={() => setUseCustomTopic((v) => !v)}
              className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 hover:bg-slate-100 dark:hover:bg-slate-800 text-xs font-semibold text-slate-700 dark:text-slate-200"
            >
              <MessageSquarePlus className="w-3.5 h-3.5" />
              {useCustomTopic ? "Dùng đề có sẵn" : "Tự nhập đề"}
            </button>
          </div>

          <button
            type="button"
            onClick={() => handleSpeakText(activePrompt, "prompt")}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-purple-100 dark:bg-purple-950/60 text-purple-800 dark:text-purple-200 font-bold text-xs hover:opacity-90"
          >
            {speakingTTSActive === "prompt" ? <VolumeX className="w-3.5 h-3.5" /> : <Volume2 className="w-3.5 h-3.5" />}
            {speakingTTSActive === "prompt" ? "Dừng đọc đề" : "Nghe đề bài"}
          </button>
        </div>

        {useCustomTopic && (
          <input
            type="text"
            value={customTopicText}
            onChange={(e) => setCustomTopicText(e.target.value)}
            placeholder="Nhập câu hỏi hoặc Cue Card IELTS Speaking bạn muốn luyện..."
            className="w-full px-3 py-2 rounded-lg border border-purple-300 dark:border-purple-700 bg-white dark:bg-slate-950 text-xs text-slate-800 dark:text-slate-100"
          />
        )}

        <div className="p-3 rounded-lg bg-white dark:bg-slate-950/60 border border-slate-200 dark:border-slate-800 space-y-1">
          <span className="text-[11px] font-bold text-purple-700 dark:text-purple-300 block">
            Đề bài Giám khảo ({selectedPart.replace("_", " ")}):
          </span>
          <p className="text-slate-800 dark:text-slate-100 italic leading-relaxed">&ldquo;{activePrompt}&rdquo;</p>
          <p className="text-[11px] text-slate-500 dark:text-slate-400">{partConfig.hint}</p>
        </div>

        {/* Part 2 Optional 60s Preparation Timer + Cue Card Notes */}
        {selectedPart === "PART_2" && (
          <div className="p-3 rounded-lg bg-indigo-50/70 dark:bg-indigo-950/30 border border-indigo-200 dark:border-indigo-800/70 space-y-2">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="text-[11px] font-bold text-indigo-900 dark:text-indigo-200 flex items-center gap-1.5">
                <Clock className="w-3.5 h-3.5" />
                Chuẩn bị 1 phút trước khi nói (Cue Card Notes)
              </span>
              {prepSecondsLeft === null ? (
                <button
                  type="button"
                  disabled={isRecording}
                  onClick={() => setPrepSecondsLeft(60)}
                  className="px-2.5 py-1 rounded-lg bg-indigo-600 hover:bg-indigo-500 text-white text-[11px] font-bold disabled:opacity-50"
                >
                  Bắt đầu 60s chuẩn bị
                </button>
              ) : (
                <div className="flex items-center gap-2">
                  <span className="font-mono font-bold text-xs text-indigo-700 dark:text-indigo-300">
                    Còn {prepSecondsLeft}s
                  </span>
                  <button
                    type="button"
                    onClick={() => setPrepSecondsLeft(null)}
                    className="text-[11px] underline text-slate-500"
                  >
                    Dừng đếm
                  </button>
                </div>
              )}
            </div>
            <textarea
              rows={2}
              value={cueCardNotes}
              onChange={(e) => setCueCardNotes(e.target.value)}
              placeholder="Ghi chú nhanh từ khóa theo khung Past – Present – Future (không gửi làm bài chấm)..."
              className="w-full px-2.5 py-1.5 rounded-lg border border-indigo-200 dark:border-indigo-800 bg-white dark:bg-slate-950 text-[11px] text-slate-700 dark:text-slate-200"
            />
          </div>
        )}
      </div>

      {/* Mode Switcher: Microphone vs Text Practice */}
      <div className="flex flex-wrap items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <button
            type="button"
            disabled={isRecording || speakingSubmitting}
            onClick={() => setInputMode("mic")}
            className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold border ${
              inputMode === "mic"
                ? "bg-slate-900 dark:bg-slate-700 text-white border-slate-900"
                : "bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-300 border-slate-200 dark:border-slate-700"
            }`}
          >
            <Mic className="w-3.5 h-3.5" />
            Ghi âm Microphone
          </button>
          <button
            type="button"
            disabled={isRecording || speakingSubmitting}
            onClick={() => setInputMode("text")}
            className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-bold border ${
              inputMode === "text"
                ? "bg-slate-900 dark:bg-slate-700 text-white border-slate-900"
                : "bg-white dark:bg-slate-900 text-slate-600 dark:text-slate-300 border-slate-200 dark:border-slate-700"
            }`}
          >
            <Keyboard className="w-3.5 h-3.5" />
            Nhập văn bản (Không có Micro)
          </button>
        </div>
        <span className="text-[11px] text-slate-500 dark:text-slate-400">Giới hạn: {partConfig.maxSeconds} giây</span>
      </div>

      {inputMode === "mic" ? (
        !speakingConsentGiven ? (
          <div className="p-4 rounded-xl bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800/80 text-xs text-amber-900 dark:text-amber-200 space-y-2">
            <div className="flex items-center gap-2 font-bold">
              <AlertTriangle className="w-4 h-4 text-amber-600 dark:text-amber-400" />
              Chính Sách Quyền Riêng Tư Microphone (Explicit Consent Required)
            </div>
            <p className="leading-relaxed">
              Hệ thống cần quyền truy cập Microphone trên thiết bị của bạn để thu âm và trích xuất nguyên văn nội dung bạn nói.
              Dữ liệu âm thanh chỉ dùng cho luyện tập cá nhân, tuyệt đối không chia sẻ với bên thứ ba.
            </p>
            <button
              type="button"
              onClick={() => setSpeakingConsentGiven(true)}
              className="px-4 py-2 bg-purple-600 hover:bg-purple-700 text-white rounded-xl font-bold text-xs shadow-xs"
            >
              Tôi Đồng Ý Cấp Quyền Microphone
            </button>
          </div>
        ) : (
          <div className="p-4 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200 dark:border-slate-800 text-xs space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <div className="flex flex-wrap items-center gap-2.5">
                {!isRecording ? (
                  <button
                    type="button"
                    onClick={handleStartRecording}
                    disabled={speakingSubmitting}
                    className="px-4 py-2.5 bg-rose-600 hover:bg-rose-500 text-white rounded-xl font-bold text-xs shadow-xs flex items-center gap-2 disabled:opacity-50"
                  >
                    <Mic className="w-4 h-4" />
                    Bắt Đầu Ghi Âm
                  </button>
                ) : (
                  <>
                    <button
                      type="button"
                      onClick={handleStopAndEvaluateSpeaking}
                      className="px-4 py-2.5 bg-slate-900 dark:bg-slate-800 hover:bg-slate-800 text-white rounded-xl font-bold text-xs shadow-xs flex items-center gap-2 animate-pulse"
                    >
                      <MicOff className="w-4 h-4" />
                      Dừng &amp; Gửi AI Chấm ({recordingSeconds}s)
                    </button>
                    <button
                      type="button"
                      onClick={handleCancelRecording}
                      className="px-3 py-2.5 bg-white dark:bg-slate-900 border border-slate-300 dark:border-slate-700 hover:bg-slate-100 text-slate-700 dark:text-slate-200 rounded-xl font-semibold text-xs flex items-center gap-1.5"
                    >
                      <RotateCcw className="w-3.5 h-3.5" />
                      Hủy &amp; Ghi lại
                    </button>
                  </>
                )}

                {isRecording && (
                  <span className="text-xs text-rose-600 dark:text-rose-400 font-bold flex items-center gap-1.5">
                    <span className="w-2.5 h-2.5 rounded-full bg-rose-500 animate-ping" />
                    {recordingSeconds}s / {partConfig.maxSeconds}s
                  </span>
                )}
              </div>

              {isRecording && (
                <div className="flex items-center gap-2 min-w-[160px]">
                  <span className="text-[11px] text-slate-500 dark:text-slate-400">Âm lượng Mic:</span>
                  <div className="flex-1 h-2 bg-slate-200 dark:bg-slate-800 rounded-full overflow-hidden">
                    <div
                      className="h-full bg-emerald-500 transition-all duration-75"
                      style={{ width: `${Math.max(6, micLevel)}%` }}
                    />
                  </div>
                </div>
              )}
            </div>

            {isRecording && (
              <div className="p-3 rounded-xl bg-slate-100 dark:bg-slate-800/70 border border-slate-200 dark:border-slate-700 space-y-2">
                <div className="space-y-1">
                  <div className="flex items-center justify-between text-[11px]">
                    <span
                      className={`font-semibold ${
                        recordingSeconds >= partConfig.minTargetSeconds
                          ? "text-emerald-700 dark:text-emerald-300"
                          : "text-amber-700 dark:text-amber-300"
                      }`}
                    >
                      {recordingSeconds >= partConfig.minTargetSeconds
                        ? `Đạt vùng thời lượng chuẩn IELTS ${selectedPart.replace("_", " ")} (${partConfig.minTargetSeconds}–${partConfig.maxSeconds}s)`
                        : `Nên nói tối thiểu ${partConfig.minTargetSeconds} giây để đủ ý (hiện tại ${recordingSeconds}s)`}
                    </span>
                    <span className="font-mono text-slate-500">{Math.round((recordingSeconds / partConfig.maxSeconds) * 100)}%</span>
                  </div>
                  <div className="w-full h-1.5 rounded-full bg-slate-200 dark:bg-slate-700 overflow-hidden">
                    <div
                      className={`h-full transition-all duration-300 ${
                        recordingSeconds >= partConfig.minTargetSeconds ? "bg-emerald-500" : "bg-amber-500"
                      }`}
                      style={{ width: `${Math.min(100, Math.round((recordingSeconds / partConfig.maxSeconds) * 100))}%` }}
                    />
                  </div>
                </div>
                <div className="flex items-center justify-between text-[11px] font-bold text-slate-700 dark:text-slate-200">
                  <span>Đang thu âm trực tiếp từ Microphone:</span>
                  <span className="font-mono text-slate-500">{liveWordCount} từ nhận diện trực tiếp</span>
                </div>
                <p className="text-xs text-slate-600 dark:text-slate-300 italic">
                  {liveTranscript
                    ? `"${liveTranscript}"`
                    : "Hãy nói bằng tiếng Anh... Sau khi dừng, Agent sẽ nghe trực tiếp file âm thanh để trích xuất nguyên văn."}
                </p>
              </div>
            )}
          </div>
        )
      ) : (
        <form onSubmit={handleManualTextSubmit} className="p-4 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200 dark:border-slate-800 space-y-3">
          <label className="block text-xs font-bold text-slate-700 dark:text-slate-200">
            Nhập nội dung câu trả lời tiếng Anh của bạn (dùng khi không có Microphone):
          </label>
          <textarea
            rows={4}
            value={manualTextInput}
            onChange={(e) => setManualTextInput(e.target.value)}
            placeholder="Ví dụ: Well, looking back at my hometown, one pressing environmental issue is air pollution caused by heavy traffic..."
            className="w-full p-3 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-950 text-xs text-slate-800 dark:text-slate-100"
          />
          <div className="flex items-center justify-between">
            <span className="text-[11px] text-slate-500 dark:text-slate-400">
              Lưu ý: Chấm từ văn bản luôn giữ Pronunciation = NOT_ASSESSED.
            </span>
            <button
              type="submit"
              disabled={speakingSubmitting || !manualTextInput.trim()}
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl bg-purple-600 hover:bg-purple-500 text-white text-xs font-bold disabled:opacity-50"
            >
              <Send className="w-3.5 h-3.5" />
              Gửi AI Chấm Bài Nói
            </button>
          </div>
        </form>
      )}

      {speakingMicError && (
        <div className="p-3 rounded-xl bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 text-rose-700 dark:text-rose-300 text-xs">
          {speakingMicError}
        </div>
      )}

      {speakingSubmitting && (
        <div className="p-3 bg-purple-50 dark:bg-purple-950/40 rounded-xl border border-purple-200 dark:border-purple-800/80 text-purple-900 dark:text-purple-200 flex items-center gap-2 text-xs">
          <Loader2 className="w-4 h-4 animate-spin" />
          <span>Agent đang nghe bản ghi âm, trích xuất nguyên văn và phân tích ngữ pháp/từ vựng Band 7.5+...</span>
        </div>
      )}

      {/* Results Panel */}
      {speakingResult && (
        <div className="p-4 sm:p-5 bg-white dark:bg-[#0f172a] rounded-xl border border-purple-200 dark:border-purple-800/80 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2 border-b border-purple-100 dark:border-purple-900/70 pb-3">
            <div>
              <span className="font-bold text-purple-900 dark:text-purple-200 text-sm block">
                Kết Quả Đánh Giá Speaking ({speakingResult.part.replace("_", " ")})
              </span>
              <span className="text-[11px] text-slate-500 dark:text-slate-400">
                {speakingResult.used_llm ? "Phân tích sâu bởi Gemini AI Coach" : "Phân tích theo Rubric ZIM"} •{" "}
                {speakingResult.pace_feedback || "Chưa đo tốc độ nói (WPM)"}
              </span>
            </div>
            <span className="font-mono font-black text-base px-3 py-1 rounded-lg bg-purple-50 dark:bg-purple-950/60 text-purple-700 dark:text-purple-300 border border-purple-200 dark:border-purple-800">
              {speakingResult.speech_detected ? `Ước tính: Band ${speakingResult.overall_band} (AI_ESTIMATED)` : "Chưa có dữ liệu giọng nói"}
            </span>
          </div>

          {/* Verbatim Heard Transcript */}
          <div
            data-testid="speaking-heard-transcript"
            className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-900/80 border border-slate-200 dark:border-slate-700 space-y-2.5"
          >
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="text-xs font-bold text-slate-900 dark:text-slate-100">
                Nội Dung Agent Đã Nghe Được (Trích Xuất Nguyên Văn)
              </span>
              <div className="flex flex-wrap items-center gap-1.5">
                <span className="text-[10px] font-semibold px-2 py-0.5 rounded bg-purple-100 dark:bg-purple-950 text-purple-800 dark:text-purple-200">
                  {speakingResult.transcription_source === "GEMINI_AUDIO_STT"
                    ? "Agent nghe trực tiếp từ bản ghi âm"
                    : speakingResult.transcription_source === "BROWSER_SPEECH_API"
                    ? "Nhận diện trực tiếp trình duyệt"
                    : speakingResult.transcription_source === "STT_UNAVAILABLE"
                    ? "Dịch vụ nghe-chép tạm gián đoạn"
                    : speakingResult.transcription_source === "NO_SPEECH_DETECTED"
                    ? "Không phát hiện giọng nói"
                    : "Từ văn bản nhập"}
                </span>
                <span className="text-[10px] font-mono px-2 py-0.5 rounded bg-slate-200 dark:bg-slate-800 text-slate-700 dark:text-slate-300">
                  {speakingResult.word_count} từ
                  {speakingResult.speaking_duration_seconds ? ` • ${speakingResult.speaking_duration_seconds}s` : ""}
                  {speakingResult.words_per_minute ? ` • ${speakingResult.words_per_minute} WPM` : ""}
                </span>
              </div>
            </div>

            {speakingResult.speech_detected && (
              <div data-testid="speaking-fluency-pills" className="flex flex-wrap items-center gap-1.5 text-[11px]">
                <span
                  className={`px-2 py-0.5 rounded font-semibold ${
                    speakingResult.filler_count === 0
                      ? "bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-300"
                      : "bg-amber-50 dark:bg-amber-950/40 text-amber-800 dark:text-amber-300"
                  }`}
                >
                  Từ đệm: {speakingResult.filler_count}
                  {speakingResult.filler_words.length > 0 ? ` (${speakingResult.filler_words.join(", ")})` : ""}
                </span>
                <span className="px-2 py-0.5 rounded font-semibold bg-blue-50 dark:bg-blue-950/40 text-blue-700 dark:text-blue-300">
                  Từ nối: {speakingResult.discourse_markers.length}
                </span>
                <span
                  className={`px-2 py-0.5 rounded font-semibold ${
                    speakingResult.topic_relevance === "OFF_TOPIC"
                      ? "bg-rose-50 dark:bg-rose-950/40 text-rose-700 dark:text-rose-300"
                      : "bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-300"
                  }`}
                >
                  Bám đề: {speakingResult.topic_relevance === "OFF_TOPIC" ? "Cần bám sát đề hơn" : "Đúng trọng tâm"}
                </span>
              </div>
            )}

            {recordedAudioUrl && <audio controls src={recordedAudioUrl} className="w-full h-9" />}

            {speakingResult.speech_detected && speakingResult.heard_transcript ? (
              <blockquote className="p-2.5 rounded-lg bg-white dark:bg-slate-950/70 border border-slate-200 dark:border-slate-800 text-xs text-slate-800 dark:text-slate-100 leading-relaxed whitespace-pre-wrap">
                &ldquo;{speakingResult.heard_transcript}&rdquo;
              </blockquote>
            ) : speakingResult.transcription_source === "STT_UNAVAILABLE" ? (
              <div className="p-2.5 rounded-lg bg-amber-50 dark:bg-amber-950/30 border border-amber-200 dark:border-amber-800 text-xs text-amber-800 dark:text-amber-200 space-y-2">
                <p>
                  Bản ghi âm đã được lưu, nhưng dịch vụ chuyển giọng nói thành văn bản tạm gián đoạn. Bạn có thể nghe lại bản ghi âm ở trên hoặc chuyển sang nhập văn bản để chấm ngay.
                </p>
                <button
                  type="button"
                  onClick={() => setInputMode("text")}
                  className="px-3 py-1 rounded-lg bg-amber-600 hover:bg-amber-500 text-white text-[11px] font-bold"
                >
                  Chuyển sang nhập văn bản để chấm ngay
                </button>
              </div>
            ) : (
              <p className="text-xs text-amber-700 dark:text-amber-300 font-medium">
                Agent không nghe thấy giọng nói rõ ràng trong bản ghi âm. Hãy bật lại âm thanh ở trên để kiểm tra micro và thử ghi âm lại.
              </p>
            )}
          </div>

          {/* 4 Criteria Cards */}
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-2 text-center">
            <div className="p-2.5 bg-slate-50 dark:bg-slate-900/60 rounded-lg space-y-0.5">
              <span className="text-[10px] text-slate-500 dark:text-slate-400 block">Fluency &amp; Coherence</span>
              <strong className="text-sm font-mono">{speakingResult.fluency_coherence}</strong>
            </div>
            <div className="p-2.5 bg-slate-50 dark:bg-slate-900/60 rounded-lg space-y-0.5">
              <span className="text-[10px] text-slate-500 dark:text-slate-400 block">Lexical Resource</span>
              <strong className="text-sm font-mono">{speakingResult.lexical_resource}</strong>
            </div>
            <div className="p-2.5 bg-slate-50 dark:bg-slate-900/60 rounded-lg space-y-0.5">
              <span className="text-[10px] text-slate-500 dark:text-slate-400 block">Grammatical Range</span>
              <strong className="text-sm font-mono">{speakingResult.grammatical_range}</strong>
            </div>
            <div className="p-2.5 bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 rounded-lg space-y-0.5">
              <span className="text-[10px] text-amber-800 dark:text-amber-300 block">Pronunciation</span>
              <strong className="text-[11px] font-mono text-amber-800 dark:text-amber-300">
                {speakingResult.pronunciation || "NOT_ASSESSED"}
              </strong>
            </div>
          </div>

          {speakingResult.pronunciation_notice && (
            <div className="p-2.5 rounded-lg bg-amber-50/80 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 text-[11px] text-amber-900 dark:text-amber-200">
              <strong>Giới hạn chấm phát âm:</strong> {speakingResult.pronunciation_notice}
            </div>
          )}

          {/* Strengths & Weaknesses */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-3 text-xs">
            {speakingResult.strengths.length > 0 && (
              <div className="p-3 rounded-xl bg-emerald-50/60 dark:bg-emerald-950/25 border border-emerald-200 dark:border-emerald-800/70 space-y-1">
                <strong className="text-emerald-800 dark:text-emerald-300 flex items-center gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5" />
                  Điểm mạnh
                </strong>
                <ul className="list-disc pl-4 text-slate-700 dark:text-slate-200 space-y-0.5">
                  {speakingResult.strengths.map((s, i) => (
                    <li key={i}>{s}</li>
                  ))}
                </ul>
              </div>
            )}
            {speakingResult.weaknesses.length > 0 && (
              <div className="p-3 rounded-xl bg-rose-50/60 dark:bg-rose-950/25 border border-rose-200 dark:border-rose-800/70 space-y-1">
                <strong className="text-rose-800 dark:text-rose-300 block">Điểm cần cải thiện</strong>
                <ul className="list-disc pl-4 text-slate-700 dark:text-slate-200 space-y-0.5">
                  {speakingResult.weaknesses.map((w, i) => (
                    <li key={i}>{w}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>

          {/* Specific Grammar Corrections */}
          {speakingResult.grammar_corrections.length > 0 && (
            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 space-y-2 text-xs">
              <strong className="text-slate-900 dark:text-slate-100 block">Sửa Lỗi Ngữ Pháp Từ Bài Nói Của Bạn</strong>
              <div className="space-y-2">
                {speakingResult.grammar_corrections.map((g, i) => (
                  <div key={i} className="p-2.5 rounded-lg bg-white dark:bg-slate-950/60 border border-slate-200 dark:border-slate-800 space-y-1">
                    <div className="flex flex-wrap items-center gap-2">
                      <span className="line-through text-rose-600 dark:text-rose-400">{g.original}</span>
                      <span>→</span>
                      <span className="font-bold text-emerald-700 dark:text-emerald-300">{g.corrected}</span>
                    </div>
                    {g.explanation && <p className="text-[11px] text-slate-600 dark:text-slate-300">{g.explanation}</p>}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Vocabulary Upgrades */}
          {speakingResult.vocabulary_upgrades.length > 0 && (
            <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 space-y-2 text-xs">
              <strong className="text-slate-900 dark:text-slate-100 block">Nâng Cấp Từ Vựng &amp; Collocations (Band 7.5+)</strong>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                {speakingResult.vocabulary_upgrades.map((v, i) => (
                  <div key={i} className="p-2.5 rounded-lg bg-white dark:bg-slate-950/60 border border-slate-200 dark:border-slate-800 space-y-1">
                    <div className="text-[11px]">
                      <span className="text-slate-500 line-through">{v.original}</span>{" "}
                      <span className="font-bold text-purple-700 dark:text-purple-300">→ {v.upgraded}</span>
                    </div>
                    {v.explanation && <p className="text-[11px] text-slate-600 dark:text-slate-400">{v.explanation}</p>}
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Improved Sample + TTS */}
          {speakingResult.improved_sample && (
            <div className="p-3.5 rounded-xl bg-purple-50/70 dark:bg-purple-950/30 border border-purple-200 dark:border-purple-800/70 space-y-2 text-xs">
              <div className="flex flex-wrap items-center justify-between gap-2">
                <strong className="text-purple-900 dark:text-purple-200 flex items-center gap-1.5">
                  <Sparkles className="w-3.5 h-3.5" />
                  Gợi Ý Diễn Đạt Tự Nhiên Hơn (Band 7.5+ Từ Chính Ý Của Bạn)
                </strong>
                <div className="flex items-center gap-1.5">
                  <button
                    type="button"
                    onClick={() => setSampleTtsRate((r) => (r === 1.0 ? 0.85 : 1.0))}
                    aria-label="Tốc độ đọc bài mẫu"
                    className="px-2 py-1 rounded-lg border border-purple-300 dark:border-purple-700 bg-white dark:bg-slate-900 text-purple-700 dark:text-purple-200 text-[11px] font-mono font-bold"
                  >
                    {sampleTtsRate}x
                  </button>
                  <button
                    type="button"
                    onClick={() => handleSpeakText(speakingResult.improved_sample, "sample", sampleTtsRate)}
                    className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-purple-600 hover:bg-purple-500 text-white text-[11px] font-bold"
                  >
                    {speakingTTSActive === "sample" ? <VolumeX className="w-3 h-3" /> : <Volume2 className="w-3 h-3" />}
                    {speakingTTSActive === "sample" ? "Dừng nghe" : "Nghe bài mẫu"}
                  </button>
                </div>
              </div>
              <p className="text-slate-800 dark:text-slate-100 leading-relaxed italic">
                &ldquo;{speakingResult.improved_sample}&rdquo;
              </p>
            </div>
          )}

          {/* Examiner Follow-up Question */}
          {speakingResult.follow_up_question && speakingResult.speech_detected && (
            <div className="p-3.5 rounded-xl bg-blue-50/70 dark:bg-blue-950/30 border border-blue-200 dark:border-blue-800/70 flex flex-wrap items-center justify-between gap-3 text-xs">
              <div className="space-y-0.5">
                <span className="text-[11px] font-bold text-blue-800 dark:text-blue-300 block">
                  Câu hỏi nối tiếp từ Giám khảo IELTS:
                </span>
                <p className="text-slate-800 dark:text-slate-100 font-medium">&ldquo;{speakingResult.follow_up_question}&rdquo;</p>
              </div>
              <button
                type="button"
                onClick={() => handleAnswerFollowUp(speakingResult.follow_up_question)}
                className="px-3 py-1.5 rounded-lg bg-blue-600 hover:bg-blue-500 text-white text-[11px] font-bold shrink-0"
              >
                Trả lời câu hỏi này ngay
              </button>
            </div>
          )}

          <p className="text-slate-700 dark:text-slate-200 text-xs leading-relaxed">{speakingResult.feedback}</p>
          <div className="pt-1 flex flex-wrap items-center gap-2">
            <button
              type="button"
              onClick={() =>
                window.dispatchEvent(
                  new CustomEvent("zim:open-portal-agent", {
                    detail: {
                      agentId: "ielts_tutor_agent",
                      prefillMessage: `Hãy phân tích bài nói IELTS ${selectedPart} chủ đề "${speakingResult.topic || "IELTS Speaking"}" (Band ước lượng ${speakingResult.overall_band}) và gợi ý cách nâng cấp từ vựng, độ trôi chảy cho em.`,
                      contextPayload: {
                        skill: "SPEAKING",
                        part: selectedPart,
                        topic: speakingResult.topic,
                        estimated_band: speakingResult.overall_band,
                      },
                    },
                  }),
                )
              }
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-[#DA1E39]/10 hover:bg-[#DA1E39]/20 text-[#DA1E39] dark:text-rose-300 text-xs font-bold transition-colors cursor-pointer"
            >
              <span>Luyện mở rộng với Gia sư AI</span>
            </button>
          </div>
          {speakingResult.disclaimer && (
            <p className="text-[11px] text-slate-500 dark:text-slate-400 italic">{speakingResult.disclaimer}</p>
          )}
        </div>
      )}

      {/* Session Practice History + Attempt-over-Attempt Delta */}
      {sessionHistory.length > 0 && (
        <div className="pt-2 border-t border-slate-100 dark:border-slate-800 space-y-2">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <span className="text-[11px] font-bold text-slate-500 dark:text-slate-400 flex items-center gap-1.5">
              <History className="w-3.5 h-3.5" />
              Lịch sử luyện nói trong phiên ({sessionHistory.length})
            </span>
            {sessionHistory.length >= 2 && (
              <span
                data-testid="speaking-improvement-delta"
                className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-emerald-50 dark:bg-emerald-950/40 text-emerald-700 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800"
              >
                {(() => {
                  const latest = sessionHistory[0];
                  const prev = sessionHistory[1];
                  const bandDelta = Number((latest.band - prev.band).toFixed(1));
                  const wordDelta = latest.wordCount - prev.wordCount;
                  const fillerDelta = prev.fillerCount - latest.fillerCount;
                  return `So với lần trước: Band ${bandDelta >= 0 ? `+${bandDelta}` : bandDelta} • ${wordDelta >= 0 ? `+${wordDelta}` : wordDelta} từ • ${
                    fillerDelta >= 0 ? `Giảm ${fillerDelta} từ đệm` : `Tăng ${Math.abs(fillerDelta)} từ đệm`
                  }`;
                })()}
              </span>
            )}
          </div>
          <div className="flex flex-wrap gap-2">
            {sessionHistory.map((item) => (
              <div
                key={item.id}
                className="px-3 py-1.5 rounded-lg bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 text-[11px] text-slate-700 dark:text-slate-200"
              >
                <strong>{item.part.replace("_", " ")}</strong> • Band {item.band} • {item.wordCount} từ
                {item.wpm ? ` • ${item.wpm} WPM` : ""} • {item.fillerCount} từ đệm ({item.timestamp})
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  );
}
