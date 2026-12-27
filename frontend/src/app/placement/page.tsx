"use client";

import React, { useState, useEffect, useRef } from "react";
import Link from "next/link";
import { useRouter } from "next/navigation";
import Header from "@/components/Header";
import { DialogueSpeechPlayer } from "@/lib/listening-speech";
import Footer from "@/components/Footer";
import { ThemeToggle } from "@/components/ThemeToggle";
import ActionButton from "@/components/ui/ActionButton";
import { useGuestConversion } from "@/context/GuestConversionContext";
import {
  Clock,
  Mic,
  MicOff,
  BookOpen,
  Headphones,
  Edit3,
  AlertTriangle,
  CheckCircle2,
  ChevronRight,
  ChevronLeft,
  Send,
  ShieldCheck,
  FileText,
  Volume2,
  Play,
  Square,
  RotateCcw,
} from "lucide-react";

interface QuestionOption {
  id: string;
  text: string;
}

interface Question {
  id: string;
  question_code: string;
  skill: string;
  topic: string;
  difficulty: string;
  question_type: string;
  prompt_text: string;
  stimulus_content?: any;
  options?: QuestionOption[] | null;
  estimated_time_seconds?: number;
  source_provenance?: { book?: string; page?: number };
}

interface SectionData {
  time_minutes: number;
  stimulus?: any;
  questions: Question[];
}

interface FormPayload {
  session_token: string;
  form_id: string;
  total_duration_minutes: number;
  timing_breakdown: { listening: number; reading: number; writing: number; speaking: number };
  sections: {
    listening: SectionData;
    reading: SectionData;
    writing: SectionData;
    speaking: SectionData;
  };
}

export default function GuestPlacementPage() {
  const router = useRouter();
  const { markPlacementStarted, markPlacementSubmitted } = useGuestConversion();

  const [stage, setStage] = useState<"WELCOME" | "TESTING" | "SUBMITTING">("WELCOME");

  const [guestName, setGuestName] = useState("");
  const [guestEmail, setGuestEmail] = useState("");
  const [targetBandOption, setTargetBandOption] = useState<string>("6.5");
  const [customTargetBand, setCustomTargetBand] = useState<string>("");
  const [speakingConsent, setSpeakingConsent] = useState(false);
  const [isStarting, setIsStarting] = useState(false);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);

  const [formData, setFormData] = useState<FormPayload | null>(null);
  const [sessionToken, setSessionToken] = useState<string>("");
  const [activeSkill, setActiveSkill] = useState<"listening" | "reading" | "writing" | "speaking">("listening");
  const [responses, setResponses] = useState<Record<string, string>>({});
  const [secondsRemaining, setSecondsRemaining] = useState<number>(30 * 60);
  const [speakingAudioRecorded, setSpeakingAudioRecorded] = useState(false);

  // Real Listening Audio (Web Speech Synthesis en-GB/en-US)
  const [isPlayingAudio, setIsPlayingAudio] = useState(false);
  const [audioRate, setAudioRate] = useState<number>(1.0);
  const [showListeningTranscript, setShowListeningTranscript] = useState(false);

  // Real Speaking Mic Recorder (MediaRecorder + live SpeechRecognition)
  const [isRecordingSpeaking, setIsRecordingSpeaking] = useState(false);
  const [recordedAudioUrl, setRecordedAudioUrl] = useState<string | null>(null);
  const [micError, setMicError] = useState<string | null>(null);
  const mediaRecorderRef = useRef<MediaRecorder | null>(null);
  const audioChunksRef = useRef<Blob[]>([]);
  const speechRecRef = useRef<any>(null);
  const listeningPlayerRef = useRef<DialogueSpeechPlayer | null>(null);
  const submitStateRef = useRef({
    sessionToken: "",
    responses: {} as Record<string, string>,
    speakingConsent: false,
    speakingAudioRecorded: false,
    targetBandOption: "6.5",
    customTargetBand: "",
  });

  submitStateRef.current = {
    sessionToken,
    responses,
    speakingConsent,
    speakingAudioRecorded,
    targetBandOption,
    customTargetBand,
  };

  const handleStopListeningAudio = () => {
    listeningPlayerRef.current?.stop();
    if (typeof window !== "undefined" && "speechSynthesis" in window) {
      window.speechSynthesis.cancel();
    }
    setIsPlayingAudio(false);
  };

  const handlePlayListeningAudio = (text: string) => {
    if (!DialogueSpeechPlayer.isSupported()) {
      setShowListeningTranscript(true);
      return;
    }
    if (!listeningPlayerRef.current) {
      listeningPlayerRef.current = new DialogueSpeechPlayer({
        onStateChange: (st) => setIsPlayingAudio(st === "playing"),
        onComplete: () => setIsPlayingAudio(false),
      });
    }
    setIsPlayingAudio(true);
    listeningPlayerRef.current.play(text, audioRate);
  };

  const handleStartSpeakingRecording = async (targetQuestionCode?: string) => {
    setMicError(null);
    try {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
      const recorder = new MediaRecorder(stream);
      audioChunksRef.current = [];
      recorder.ondataavailable = (ev) => {
        if (ev.data.size > 0) audioChunksRef.current.push(ev.data);
      };
      recorder.onstop = () => {
        const blob = new Blob(audioChunksRef.current, { type: "audio/webm" });
        const url = URL.createObjectURL(blob);
        setRecordedAudioUrl(url);
        setSpeakingAudioRecorded(true);
        stream.getTracks().forEach((t) => t.stop());
      };
      mediaRecorderRef.current = recorder;
      recorder.start();
      setIsRecordingSpeaking(true);

      // Optional live speech-to-text transcription into Speaking response box
      const SpeechRec =
        (window as any).SpeechRecognition || (window as any).webkitSpeechRecognition;
      if (SpeechRec && targetQuestionCode) {
        const rec = new SpeechRec();
        rec.lang = "en-US";
        rec.continuous = true;
        rec.interimResults = false;
        rec.onresult = (event: any) => {
          let transcript = "";
          for (let i = event.resultIndex; i < event.results.length; i++) {
            transcript += event.results[i][0].transcript + " ";
          }
          if (transcript.trim()) {
            setResponses((prev) => ({
              ...prev,
              [targetQuestionCode]: `${prev[targetQuestionCode] || ""} ${transcript.trim()}`.trim(),
            }));
          }
        };
        rec.onerror = () => {};
        speechRecRef.current = rec;
        rec.start();
      }
    } catch {
      setMicError(
        "Không thể truy cập Microphone. Vui lòng cấp quyền Micro trên trình duyệt hoặc nhập nội dung trình bày bằng tiếng Anh bên dưới."
      );
    }
  };

  const handleStopSpeakingRecording = () => {
    if (mediaRecorderRef.current && mediaRecorderRef.current.state !== "inactive") {
      mediaRecorderRef.current.stop();
    }
    if (speechRecRef.current) {
      try {
        speechRecRef.current.stop();
      } catch {}
    }
    setIsRecordingSpeaking(false);
  };

  useEffect(() => {
    return () => {
      handleStopListeningAudio();
      handleStopSpeakingRecording();
    };
  }, []);

  const [resumableSession, setResumableSession] = useState<FormPayload | null>(null);

  useEffect(() => {
    try {
      const savedToken = sessionStorage.getItem("zim_guest_token");
      const savedResponses = sessionStorage.getItem("zim_guest_responses");
      if (savedToken) {
        setSessionToken(savedToken);
        fetch(`/api/v1/assessment/placement/guest/${encodeURIComponent(savedToken)}`)
          .then((r) => (r.ok ? r.json() : null))
          .then((data) => {
            if (data && data.session_status === "IN_PROGRESS" && data.sections) {
              setResumableSession(data);
            }
          })
          .catch(() => {});
      }
      if (savedResponses) {
        setResponses(JSON.parse(savedResponses));
      }
    } catch {}
  }, []);

  useEffect(() => {
    if (stage !== "TESTING") return;
    const interval = setInterval(() => {
      setSecondsRemaining((prev) => {
        if (prev <= 1) {
          clearInterval(interval);
          handleAutoSubmit();
          return 0;
        }
        return prev - 1;
      });
    }, 1000);
    return () => clearInterval(interval);
  }, [stage]);

  const getEffectiveTargetBand = (): number | null => {
    if (targetBandOption !== "OTHER") {
      return Number(targetBandOption);
    }
    const parsed = Number(customTargetBand.trim().replace(",", "."));
    if (
      !Number.isFinite(parsed) ||
      parsed < 1.0 ||
      parsed > 9.0 ||
      Math.round(parsed * 2) !== parsed * 2
    ) {
      return null;
    }
    return parsed;
  };

  const handleStartTest = async () => {
    const trimmedEmail = guestEmail.trim();
    if (trimmedEmail && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(trimmedEmail)) {
      setErrorMsg("Email nhận lộ trình không đúng định dạng. Vui lòng nhập email hợp lệ hoặc để trống.");
      return;
    }
    const effectiveTargetBand = getEffectiveTargetBand();
    if (effectiveTargetBand === null) {
      setErrorMsg("Vui lòng nhập mục tiêu IELTS hợp lệ từ 1.0 đến 9.0 (bước 0.5, VD: 6.0 hoặc 8.0).");
      return;
    }
    setIsStarting(true);
    setErrorMsg(null);
    try {
      const res = await fetch("/api/v1/assessment/placement/guest/start", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          guest_name: guestName.trim() || "Khách thăm",
          guest_email: guestEmail.trim() || undefined,
          target_band: effectiveTargetBand,
          blueprint_code: "BP-QUICK-30M-V1",
        }),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.detail || err.message || "Không thể khởi tạo bài kiểm tra chẩn đoán.");
      }

      const data = await res.json();
      setFormData(data);
      setSessionToken(data.session_token);
      setResponses({});
      setSpeakingAudioRecorded(false);
      setRecordedAudioUrl(null);
      setActiveSkill("listening");
      setSecondsRemaining(data.total_duration_minutes * 60 || 30 * 60);

      try {
        sessionStorage.removeItem("zim_guest_responses");
        sessionStorage.removeItem("zim_placement_result");
      } catch {}
      sessionStorage.setItem("zim_guest_token", data.session_token);
      sessionStorage.setItem("zim_guest_name", guestName.trim() || "Khách thăm");
      sessionStorage.setItem("zim_guest_target", String(effectiveTargetBand));

      markPlacementStarted(data.session_token);
      setStage("TESTING");
    } catch (err: any) {
      setErrorMsg(err.message || "Lỗi kết nối máy chủ.");
    } finally {
      setIsStarting(false);
    }
  };

  const handleAnswerChange = (questionKey: string, value: string) => {
    setResponses((prev) => {
      const updated = { ...prev, [questionKey]: value };
      sessionStorage.setItem("zim_guest_responses", JSON.stringify(updated));
      return updated;
    });
  };

  const handleSubmitTest = async () => {
    const latest = submitStateRef.current;
    if (!latest.sessionToken) return;
    setStage("SUBMITTING");
    markPlacementSubmitted();
    setErrorMsg(null);

    const resolveLatestTargetBand = (): number => {
      if (latest.targetBandOption !== "OTHER") return Number(latest.targetBandOption) || 6.5;
      const parsed = Number(latest.customTargetBand.trim().replace(",", "."));
      return Number.isFinite(parsed) && parsed >= 1.0 && parsed <= 9.0 && Math.round(parsed * 2) === parsed * 2
        ? parsed
        : 6.5;
    };

    try {
      const res = await fetch("/api/v1/assessment/placement/guest/submit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          session_token: latest.sessionToken,
          responses: latest.responses,
          speaking_consent: latest.speakingConsent,
          speaking_audio_present: Boolean(latest.speakingConsent && latest.speakingAudioRecorded),
          target_band: resolveLatestTargetBand(),
          weekly_hours: 10,
          preferred_mode: "HYBRID",
        }),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.message || "Không thể nộp bài đánh giá.");
      }

      const resultData = await res.json();
      sessionStorage.setItem("zim_placement_result", JSON.stringify(resultData));
      router.push(`/placement/results?session_token=${encodeURIComponent(latest.sessionToken)}`);
    } catch (err: any) {
      setErrorMsg(err.message || "Lỗi gửi kết quả nộp bài.");
      setStage("TESTING");
    }
  };

  const handleAutoSubmit = () => {
    handleSubmitTest();
  };

  const formatTimer = (totalSeconds: number) => {
    const mins = Math.floor(totalSeconds / 60);
    const secs = totalSeconds % 60;
    return `${mins.toString().padStart(2, "0")}:${secs.toString().padStart(2, "0")}`;
  };

  const sectionsList: Array<{ key: "listening" | "reading" | "writing" | "speaking"; label: string; icon: any; time: number }> = [
    { key: "listening", label: "Listening", icon: Headphones, time: 6 },
    { key: "reading", label: "Reading", icon: BookOpen, time: 7 },
    { key: "writing", label: "Writing", icon: Edit3, time: 9 },
    { key: "speaking", label: "Speaking", icon: Mic, time: 8 },
  ];

  const currentSectionData = formData?.sections?.[activeSkill];
  const questionsInCurrent = currentSectionData?.questions || [];

  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col transition-colors motion-reduce:transition-none">
      {/* Unified Header on WELCOME; Distraction-free Exam Bar during TESTING/SUBMITTING */}
      {stage === "WELCOME" ? (
        <Header />
      ) : (
        <header className="bg-surface/95 backdrop-blur-md border-b border-edge sticky top-0 z-40">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-3">
            <Link
              href="/"
              className="zim-action flex items-center space-x-2.5 shrink-0 rounded-lg focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985]"
            >
              <div className="w-8 h-8 rounded-lg bg-brand-solid flex items-center justify-center font-bold text-brand-fg text-base">
                Z
              </div>
              <div className="flex items-center gap-2">
                <span className="font-bold text-sm sm:text-base text-ink">
                  ZIM ACADEMIC
                </span>
                <span className="hidden sm:inline-block text-xs zim-num font-semibold px-2.5 py-0.5 rounded bg-surface-subtle text-ink-secondary border border-edge">
                  Phiên đánh giá 30 phút
                </span>
              </div>
            </Link>

            <div className="flex items-center gap-2 sm:gap-3">
              <ThemeToggle />
              <div
                className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-lg zim-num font-bold text-xs sm:text-sm ${
                  secondsRemaining < 300
                    ? "bg-danger-soft text-danger border border-edge-strong"
                    : "bg-surface-subtle text-ink border border-edge-strong"
                }`}
              >
                <Clock className="w-4 h-4" />
                <span>{formatTimer(secondsRemaining)}</span>
              </div>
              <ActionButton
                variant="primary"
                size="sm"
                loading={stage === "SUBMITTING"}
                loadingLabel="Đang chấm..."
                onClick={handleSubmitTest}
              >
                <span>Nộp bài</span>
                <Send className="w-3.5 h-3.5" />
              </ActionButton>
            </div>
          </div>
        </header>
      )}

      {/* Main Body */}
      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 lg:py-12">
        {/* STAGE 1: WELCOME & MICROPHONE PRIVACY CONSENT */}
        {stage === "WELCOME" && (
          <div className="max-w-4xl mx-auto space-y-6">
            <div className="bg-surface-elevated rounded-xl p-6 sm:p-10 border border-edge-strong space-y-8">
              <div className="space-y-3">
                <div className="inline-flex items-center gap-2 px-3 py-1 rounded-md bg-surface border border-edge">
                  <span className="w-2 h-2 rounded-full bg-teal shrink-0" aria-hidden="true" />
                  <span className="text-xs font-semibold text-ink-secondary">
                    Đánh giá Chẩn đoán Học thuật • Miễn phí & Không cần Đăng nhập
                  </span>
                </div>
                <h1 className="text-2xl sm:text-3xl lg:text-4xl font-bold text-ink tracking-[-0.02em] leading-[1.18] tabular-nums">
                  Bài Kiểm tra Trình độ IELTS Đầu vào (30 Phút)
                </h1>
                <p className="text-ink-secondary leading-relaxed text-sm sm:text-base max-w-3xl">
                  Bài kiểm tra rà soát năng lực hiện tại trên 4 phần thi để xác định kỹ năng nghẽn và đối chiếu trực tiếp với điều kiện đầu vào của 6 cấp độ khóa học tại ZIM WEB.
                </p>
              </div>

              {/* Structured Timing Ledger */}
              <div className="grid grid-cols-2 sm:grid-cols-4 border border-edge-strong rounded-xl overflow-hidden divide-y sm:divide-y-0 sm:divide-x divide-edge bg-surface">
                {[
                  { code: "01", label: "Listening", time: "6 phút", desc: "Nghe hội thoại tiếng Anh (TTS) & trả lời", icon: Headphones },
                  { code: "02", label: "Reading", time: "7 phút", desc: "Đọc hiểu văn bản học thuật", icon: BookOpen },
                  { code: "03", label: "Writing", time: "9 phút", desc: "Viết luận ngắn Task 2", icon: Edit3 },
                  { code: "04", label: "Speaking", time: "8 phút", desc: "Phản xạ câu hỏi Part 1–3", icon: Mic },
                ].map((s) => {
                  const Icon = s.icon;
                  return (
                    <div key={s.label} className="p-4 space-y-1">
                      <div className="flex items-center gap-1.5 text-xs font-bold text-brand">
                        <Icon className="w-3.5 h-3.5 shrink-0" />
                        <span><span className="zim-num">{s.code}.</span> {s.label}</span>
                      </div>
                      <p className="text-lg zim-num font-bold text-ink">{s.time}</p>
                      <p className="text-xs text-ink-muted leading-snug">{s.desc}</p>
                    </div>
                  );
                })}
              </div>

              {/* Candidate Information Form */}
              <div className="pt-2 space-y-5">
                <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
                  <div>
                    <label
                      htmlFor="guest-name-input"
                      className="block text-xs font-semibold text-ink mb-1.5"
                    >
                      Họ và tên (Tùy chọn)
                    </label>
                    <input
                      id="guest-name-input"
                      type="text"
                      value={guestName}
                      onChange={(e) => setGuestName(e.target.value)}
                      placeholder="VD: Nguyễn Văn A"
                      className="w-full px-3.5 py-2.5 rounded-lg border border-edge-strong bg-surface text-ink text-sm focus:outline-none focus:border-brand"
                    />
                  </div>
                  <div>
                    <label
                      htmlFor="guest-email-input"
                      className="block text-xs font-semibold text-ink mb-1.5"
                    >
                      Email nhận lộ trình (Tùy chọn)
                    </label>
                    <input
                      id="guest-email-input"
                      type="email"
                      value={guestEmail}
                      onChange={(e) => setGuestEmail(e.target.value)}
                      placeholder="VD: ban@email.com"
                      className="w-full px-3.5 py-2.5 rounded-lg border border-edge-strong bg-surface text-ink text-sm focus:outline-none focus:border-brand"
                    />
                  </div>
                  <div>
                    <label
                      htmlFor="target-band-select"
                      className="block text-xs font-semibold text-ink mb-1.5"
                    >
                      Mục tiêu IELTS mong muốn
                    </label>
                    <select
                      id="target-band-select"
                      value={targetBandOption}
                      onChange={(e) => setTargetBandOption(e.target.value)}
                      className="w-full px-3.5 py-2.5 rounded-lg border border-edge-strong text-sm focus:outline-none focus:border-brand bg-surface text-ink"
                    >
                      <option value="5.0">IELTS 5.0 (Cơ bản)</option>
                      <option value="5.5">IELTS 5.5 (Tốt nghiệp ĐH)</option>
                      <option value="6.5">IELTS 6.5 (Du học & Việc làm)</option>
                      <option value="7.0">IELTS 7.0 (Học bổng cao học)</option>
                      <option value="7.5">IELTS 7.5+ (Học thuật chuyên sâu)</option>
                      <option value="OTHER">Khác (Tự nhập band mục tiêu)</option>
                    </select>
                    {targetBandOption === "OTHER" && (
                      <div className="mt-2">
                        <input
                          id="custom-target-band-input"
                          type="number"
                          min={1}
                          max={9}
                          step={0.5}
                          value={customTargetBand}
                          onChange={(e) => setCustomTargetBand(e.target.value)}
                          placeholder="VD: 6.0 hoặc 8.0"
                          className="w-full px-3.5 py-2 rounded-lg border border-edge-strong bg-surface text-ink text-sm focus:outline-none focus:border-brand"
                        />
                        <p className="text-[11px] text-ink-muted mt-1">
                          Nhập band mục tiêu từ 1.0 đến 9.0 (bước 0.5, ví dụ: 6.0, 8.0).
                        </p>
                      </div>
                    )}
                  </div>
                </div>

                {/* Microphone Privacy Consent Box */}
                <div className="p-4 sm:p-5 rounded-xl border border-edge-strong bg-warm-soft space-y-3">
                  <div className="flex items-start gap-3">
                    <ShieldCheck className="w-5 h-5 text-warm shrink-0 mt-0.5" />
                    <div>
                      <h2 className="text-sm font-bold text-ink">
                        Quy tắc Minh bạch cho phần thi Speaking
                      </h2>
                      <p className="text-xs text-ink-secondary mt-1 leading-relaxed">
                        Phần Speaking yêu cầu ghi nhận câu trả lời thực tế. Nếu bạn không cấp quyền hoặc bỏ qua ghi âm, hệ thống sẽ ghi nhận trạng thái{" "}
                        <strong className="text-warm font-semibold">NOT ASSESSED (Chưa đánh giá)</strong> — tuyệt đối không tự suy diễn điểm phát âm hay phản xạ nói.
                      </p>
                    </div>
                  </div>

                  <label className="flex items-center gap-2.5 pt-2.5 border-t border-edge cursor-pointer select-none">
                    <input
                      type="checkbox"
                      checked={speakingConsent}
                      onChange={(e) => setSpeakingConsent(e.target.checked)}
                      className="w-4 h-4 rounded text-brand focus:ring-brand border-edge-strong"
                    />
                    <span className="text-xs font-semibold text-ink">
                      Tôi đồng ý bật phần thực hành Speaking trong bài kiểm tra này
                    </span>
                  </label>
                </div>

                {/* Academic Honesty Disclaimer */}
                <div className="flex items-start gap-2.5 text-xs text-ink-muted">
                  <AlertTriangle className="w-4 h-4 text-ink-muted shrink-0 mt-0.5" />
                  <span>
                    Lưu ý học vụ: Điểm hiển thị sau bài kiểm tra là ước lượng chẩn đoán nhằm gợi ý cấp độ khóa học phù hợp, không phải điểm thi IELTS quốc tế được hiệu chuẩn chính thức bởi IDP / British Council. Phần Listening sử dụng giọng đọc tiếng Anh trực tiếp trên trình duyệt (Web Speech) kèm tùy chọn xem văn bản tham chiếu nếu thiết bị không có loa.
                  </span>
                </div>

                {errorMsg && (
                  <div
                    role="alert"
                    className="p-3 rounded-lg bg-danger-soft border border-edge-strong text-danger text-xs font-semibold"
                  >
                    {errorMsg}
                  </div>
                )}

                {resumableSession && (
                  <div className="p-3.5 rounded-xl bg-brand-soft border border-edge-strong flex flex-wrap items-center justify-between gap-3">
                    <div className="text-xs text-ink">
                      <strong>Phát hiện phiên làm bài đang dở:</strong> Bạn có thể tiếp tục bài kiểm tra trước đó mà không mất câu trả lời đã nhập.
                    </div>
                    <ActionButton
                      variant="secondary"
                      size="sm"
                      onClick={() => {
                        setFormData(resumableSession);
                        setSessionToken(resumableSession.session_token || sessionToken);
                        setStage("TESTING");
                      }}
                    >
                      <span>Tiếp tục bài đang làm</span>
                      <ChevronRight className="w-3.5 h-3.5" />
                    </ActionButton>
                  </div>
                )}

                <div className="pt-2 flex flex-col sm:flex-row sm:items-center gap-3">
                  <ActionButton
                    variant="primary"
                    size="lg"
                    loading={isStarting}
                    loadingLabel="Đang khởi tạo đề chẩn đoán..."
                    onClick={handleStartTest}
                  >
                    <span>Bắt đầu làm bài thi ngay (30 phút)</span>
                    <ChevronRight className="w-4 h-4 zim-icon-shift" />
                  </ActionButton>
                  <ActionButton href="/courses" variant="ghost" size="md">
                    Xem trước danh mục khóa học
                  </ActionButton>
                </div>
              </div>
            </div>
          </div>
        )}

        {/* STAGE 2: TESTING IN PROGRESS */}
        {stage === "TESTING" && formData && (
          <div className="space-y-6">
            {/* Skill Selector Tabs */}
            <div className="bg-surface-elevated rounded-xl p-2 border border-edge-strong flex flex-wrap gap-2">
              {sectionsList.map((sec) => {
                const IconComponent = sec.icon;
                const isActive = activeSkill === sec.key;
                const questions = formData.sections[sec.key]?.questions || [];
                const answeredCount = questions.filter((q) => Boolean(responses[q.question_code] || responses[q.id])).length;

                return (
                  <button
                    key={sec.key}
                    type="button"
                    onClick={() => setActiveSkill(sec.key)}
                    className={`zim-action flex-1 min-w-[140px] flex items-center justify-between px-3.5 py-2.5 rounded-lg text-xs font-bold cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985] ${
                      isActive
                        ? "bg-brand-solid text-brand-fg"
                        : "bg-surface hover:bg-surface-subtle text-ink-secondary"
                    }`}
                  >
                    <div className="flex items-center gap-2">
                      <IconComponent className="w-4 h-4" />
                      <span>{sec.label}</span>
                    </div>
                    <span
                      className={`zim-num text-xs px-1.5 py-0.5 rounded ${
                        isActive ? "bg-white/20 text-brand-fg" : "bg-surface-subtle text-ink-secondary"
                      }`}
                    >
                      {answeredCount}/{questions.length}
                    </span>
                  </button>
                );
              })}
            </div>

            {/* Section Main View */}
            <div className="bg-surface-elevated rounded-xl p-6 sm:p-8 border border-edge-strong">
              <div className="flex items-center justify-between pb-4 border-b border-edge mb-6">
                <div>
                  <h2 className="text-xl sm:text-2xl font-bold text-ink capitalize">
                    Phần thi {activeSkill}
                  </h2>
                  <p className="text-xs text-ink-secondary mt-0.5">
                    Thời lượng khuyến nghị: <span className="zim-num">{currentSectionData?.time_minutes || 6}</span> phút • Hoàn thành câu hỏi bên dưới
                  </p>
                </div>
              </div>

              {/* LISTENING STIMULUS — REAL AUDIO PLAYBACK (Web Speech en-GB/en-US) */}
              {activeSkill === "listening" && currentSectionData?.stimulus && (
                <div className="mb-6 p-4 sm:p-5 rounded-xl bg-surface border border-edge space-y-3.5">
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <div className="flex items-center gap-2 text-xs font-bold text-brand">
                      <Volume2 className="w-4 h-4" />
                      <span>{currentSectionData.stimulus.title || "IELTS Listening Audio Track"}</span>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded bg-brand-soft border border-brand/20 text-brand">
                        Âm thanh chuẩn IELTS (EN)
                      </span>
                      <select
                        value={audioRate}
                        onChange={(e) => setAudioRate(Number(e.target.value))}
                        aria-label="Tốc độ đọc"
                        className="text-xs px-2 py-1 rounded-md border border-edge bg-surface-elevated text-ink"
                      >
                        <option value={0.9}>0.9x (Chậm)</option>
                        <option value={1.0}>1.0x (Chuẩn)</option>
                        <option value={1.1}>1.1x (Nhanh)</option>
                      </select>
                    </div>
                  </div>

                  <div className="flex flex-wrap items-center gap-2.5 p-3.5 rounded-xl bg-surface-elevated border border-edge">
                    {!isPlayingAudio ? (
                      <ActionButton
                        variant="primary"
                        size="sm"
                        onClick={() =>
                          handlePlayListeningAudio(currentSectionData.stimulus.transcript || "")
                        }
                      >
                        <Play className="w-3.5 h-3.5" />
                        <span>Phát bài nghe Listening</span>
                      </ActionButton>
                    ) : (
                      <ActionButton
                        variant="secondary"
                        size="sm"
                        onClick={handleStopListeningAudio}
                      >
                        <Square className="w-3.5 h-3.5" />
                        <span>Dừng phát</span>
                      </ActionButton>
                    )}
                    <button
                      type="button"
                      onClick={() =>
                        handlePlayListeningAudio(currentSectionData.stimulus.transcript || "")
                      }
                      className="inline-flex items-center gap-1.5 text-xs font-semibold px-3 py-1.5 rounded-lg border border-edge bg-surface hover:bg-surface-subtle text-ink-secondary transition-colors"
                    >
                      <RotateCcw className="w-3.5 h-3.5" />
                      <span>Nghe lại từ đầu</span>
                    </button>
                    <button
                      type="button"
                      onClick={() => setShowListeningTranscript((v) => !v)}
                      className="ml-auto text-xs font-semibold text-ink-muted hover:text-brand underline underline-offset-2"
                    >
                      {showListeningTranscript ? "Ẩn transcript" : "Xem transcript (khi không có loa)"}
                    </button>
                  </div>

                  {showListeningTranscript && (
                    <div className="text-xs sm:text-sm text-ink bg-surface-elevated p-4 rounded-lg border border-edge leading-[1.7]">
                      {currentSectionData.stimulus.transcript}
                    </div>
                  )}
                </div>
              )}

              {activeSkill === "reading" && currentSectionData?.stimulus && (
                <div className="mb-6 p-4 sm:p-5 rounded-xl bg-surface border border-edge space-y-2.5">
                  <div className="flex items-center gap-2 text-xs font-bold text-teal">
                    <BookOpen className="w-4 h-4" />
                    <span>{currentSectionData.stimulus.title || "Reading Passage 1"}</span>
                  </div>
                  <div className="text-xs sm:text-sm text-ink bg-surface-elevated p-4 rounded-lg border border-edge leading-[1.72] max-h-64 overflow-y-auto">
                    {currentSectionData.stimulus.passage}
                  </div>
                </div>
              )}

              {/* WRITING VIEW */}
              {activeSkill === "writing" && (
                <div className="space-y-6">
                  {questionsInCurrent.map((q) => {
                    const studentText = responses[q.question_code] || responses[q.id] || "";
                    const wordCount = studentText.trim() ? studentText.trim().split(/\s+/).length : 0;

                    return (
                      <div key={q.id} className="space-y-4">
                        <div className="p-4 rounded-xl bg-surface border border-edge">
                          <span className="text-xs font-semibold text-brand block mb-1">
                            Đề bài Writing Task 2
                          </span>
                          <p className="text-sm sm:text-base font-semibold text-ink whitespace-pre-line leading-relaxed">
                            {q.prompt_text}
                          </p>
                        </div>

                        <div>
                          <div className="flex items-center justify-between text-xs text-ink-secondary mb-1.5">
                            <span>Nhập bài viết luận của bạn bên dưới:</span>
                            <span
                              className={`zim-num font-bold ${
                                wordCount >= 150 ? "text-teal" : "text-warm"
                              }`}
                            >
                              {wordCount} từ {wordCount < 150 && "(Khuyến nghị tối thiểu 150 từ)"}
                            </span>
                          </div>
                          <textarea
                            rows={11}
                            value={studentText}
                            onChange={(e) => handleAnswerChange(q.question_code, e.target.value)}
                            placeholder="Write your essay response here (minimum 150 words recommended)..."
                            className="w-full p-4 rounded-lg border border-edge-strong bg-surface text-ink text-sm focus:outline-none focus:border-brand leading-[1.7]"
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>
              )}

              {/* SPEAKING VIEW */}
              {activeSkill === "speaking" && (
                <div className="space-y-6">
                  {!speakingConsent ? (
                    <div className="p-4 rounded-xl bg-warm-soft border border-edge-strong text-ink space-y-2.5">
                      <div className="flex items-center gap-2 font-bold text-sm text-warm">
                        <MicOff className="w-4 h-4" />
                        <span>Phần Speaking đang ở chế độ NOT ASSESSED (Chưa đánh giá)</span>
                      </div>
                      <p className="text-xs text-ink-secondary leading-relaxed">
                        Bạn chưa bật phần thực hành Speaking. Nếu giữ nguyên, kết quả Speaking sẽ được ghi nhận minh bạch là <strong>NOT ASSESSED</strong>.
                      </p>
                      <ActionButton variant="secondary" size="sm" onClick={() => setSpeakingConsent(true)}>
                        Bật phần thực hành Speaking ngay
                      </ActionButton>
                    </div>
                  ) : (
                    <div className="p-4 rounded-xl bg-teal-soft border border-edge-strong text-ink space-y-3">
                      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                        <div className="flex items-center gap-2 text-xs font-semibold text-teal">
                          <CheckCircle2 className="w-4 h-4 shrink-0" />
                          <span>
                            {isRecordingSpeaking
                              ? "Đang ghi âm trực tiếp từ Microphone... Hãy trả lời bằng tiếng Anh."
                              : speakingAudioRecorded
                              ? "Đã ghi nhận bản ghi âm Speaking thực tế."
                              : "Bấm nút bên phải để ghi âm trực tiếp câu trả lời Speaking (có tự động chuyển giọng nói sang văn bản)."}
                          </span>
                        </div>
                        {!isRecordingSpeaking ? (
                          <ActionButton
                            variant="primary"
                            size="sm"
                            onClick={() =>
                              handleStartSpeakingRecording(questionsInCurrent[0]?.question_code)
                            }
                          >
                            <Mic className="w-3.5 h-3.5" />
                            <span>{speakingAudioRecorded ? "Ghi âm lại (Micro)" : "Bắt đầu ghi âm (Micro)"}</span>
                          </ActionButton>
                        ) : (
                          <ActionButton
                            variant="secondary"
                            size="sm"
                            onClick={handleStopSpeakingRecording}
                          >
                            <Square className="w-3.5 h-3.5 text-brand" />
                            <span>Dừng ghi âm</span>
                          </ActionButton>
                        )}
                      </div>

                      {micError && (
                        <p className="text-xs text-brand font-medium">{micError}</p>
                      )}

                      {recordedAudioUrl && (
                        <div className="pt-2 border-t border-edge flex flex-col sm:flex-row sm:items-center gap-2">
                          <span className="text-xs font-semibold text-ink-secondary">
                            Nghe lại bài nói của bạn:
                          </span>
                          <audio controls src={recordedAudioUrl} className="h-8 max-w-full" />
                        </div>
                      )}
                    </div>
                  )}

                  {questionsInCurrent.map((q) => {
                    const studentAnswer = responses[q.question_code] || responses[q.id] || "";
                    return (
                      <div key={q.id} className="space-y-3">
                        <div className="p-4 rounded-xl bg-surface border border-edge">
                          <span className="text-xs font-semibold text-ink-muted block mb-1">
                            Câu hỏi Speaking Part 1–3
                          </span>
                          <p className="text-sm font-semibold text-ink whitespace-pre-line">
                            {q.prompt_text}
                          </p>
                        </div>

                        {speakingConsent && (
                          <div>
                            <label className="block text-xs text-ink-secondary mb-1">
                              Nội dung trả lời / ghi chú ý chính của bạn:
                            </label>
                            <textarea
                              rows={5}
                              value={studentAnswer}
                              onChange={(e) => handleAnswerChange(q.question_code, e.target.value)}
                              placeholder="Nhập nội dung trình bày của bạn bằng tiếng Anh..."
                              className="w-full p-3.5 rounded-lg border border-edge-strong bg-surface text-ink text-sm focus:outline-none focus:border-brand"
                            />
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}

              {/* LISTENING & READING QUESTIONS */}
              {(activeSkill === "listening" || activeSkill === "reading") && (
                <div className="space-y-6">
                  {questionsInCurrent.map((q, idx) => {
                    const currentVal = responses[q.question_code] || responses[q.id] || "";

                    return (
                      <div key={q.id} className="p-4 sm:p-5 rounded-xl border border-edge bg-surface space-y-3">
                        <div className="flex items-start justify-between">
                          <span className="text-xs zim-num font-bold text-brand">
                            Câu {idx + 1}
                          </span>
                          <span className="text-xs text-ink-muted zim-num">{q.question_code}</span>
                        </div>
                        <p className="text-sm font-semibold text-ink">{q.prompt_text}</p>

                        {q.options && Array.isArray(q.options) && q.options.length > 0 ? (
                          <div className="space-y-2 pt-1">
                            {q.options.map((opt) => (
                              <label
                                key={opt.id}
                                className={`zim-action flex items-center space-x-3 p-3 rounded-lg border cursor-pointer text-xs sm:text-sm ${
                                  currentVal === opt.id
                                    ? "bg-brand-soft border-brand text-ink font-semibold"
                                    : "bg-surface-elevated border-edge text-ink-secondary hover:bg-surface-subtle"
                                }`}
                              >
                                <input
                                  type="radio"
                                  name={q.question_code}
                                  value={opt.id}
                                  checked={currentVal === opt.id}
                                  onChange={() => handleAnswerChange(q.question_code, opt.id)}
                                  className="text-brand focus:ring-brand"
                                />
                                <span>
                                  <strong className="mr-1.5 zim-num">{opt.id}.</strong>
                                  {opt.text}
                                </span>
                              </label>
                            ))}
                          </div>
                        ) : q.question_type === "TRUE_FALSE_NG" ? (
                          <div className="flex flex-wrap gap-2 pt-1">
                            {["TRUE", "FALSE", "NOT GIVEN"].map((choice) => (
                              <button
                                key={choice}
                                type="button"
                                onClick={() => handleAnswerChange(q.question_code, choice)}
                                className={`zim-action px-4 py-2 rounded-lg text-xs font-bold border cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985] ${
                                  currentVal === choice
                                    ? "bg-brand-solid text-brand-fg border-brand-solid"
                                    : "bg-surface-elevated text-ink-secondary border-edge-strong hover:bg-surface-subtle"
                                }`}
                              >
                                {choice}
                              </button>
                            ))}
                          </div>
                        ) : (
                          <div className="pt-1">
                            <input
                              type="text"
                              value={currentVal}
                              onChange={(e) => handleAnswerChange(q.question_code, e.target.value)}
                              placeholder="Nhập câu trả lời ngắn gọn (1 - 3 từ)..."
                              className="w-full sm:w-80 px-3.5 py-2 rounded-lg border border-edge-strong bg-surface-elevated text-ink text-sm focus:outline-none focus:border-brand"
                            />
                          </div>
                        )}
                      </div>
                    );
                  })}
                </div>
              )}

              {/* Navigation Footer Inside Test */}
              <div className="mt-8 pt-6 border-t border-edge flex items-center justify-between gap-3">
                <ActionButton
                  variant="secondary"
                  size="sm"
                  disabled={activeSkill === "listening"}
                  onClick={() => {
                    const idx = sectionsList.findIndex((s) => s.key === activeSkill);
                    if (idx > 0) setActiveSkill(sectionsList[idx - 1].key);
                  }}
                >
                  <ChevronLeft className="w-4 h-4" />
                  <span>Phần trước</span>
                </ActionButton>

                {activeSkill !== "speaking" ? (
                  <ActionButton
                    variant="primary"
                    size="sm"
                    onClick={() => {
                      const idx = sectionsList.findIndex((s) => s.key === activeSkill);
                      if (idx < sectionsList.length - 1) setActiveSkill(sectionsList[idx + 1].key);
                    }}
                  >
                    <span>Phần tiếp theo</span>
                    <ChevronRight className="w-4 h-4 zim-icon-shift" />
                  </ActionButton>
                ) : (
                  <ActionButton variant="primary" size="md" onClick={handleSubmitTest}>
                    <span>Hoàn thành & Xem kết quả</span>
                    <Send className="w-4 h-4" />
                  </ActionButton>
                )}
              </div>
            </div>
          </div>
        )}

        {/* STAGE 3: SUBMITTING & ANALYZING */}
        {stage === "SUBMITTING" && (
          <div className="max-w-md mx-auto my-16 bg-surface-elevated rounded-xl p-8 border border-edge-strong text-center space-y-4">
            <div className="w-10 h-10 rounded-full border-3 border-brand border-t-transparent animate-spin mx-auto" />
            <h2 className="text-xl font-bold text-ink">
              Đang tổng hợp kết quả chẩn đoán...
            </h2>
            <p className="text-xs text-ink-secondary leading-relaxed">
              Hệ thống đang đối chiếu bài làm 4 kỹ năng với điều kiện đầu vào của danh mục khóa học chính thức.
            </p>
          </div>
        )}
      </main>

      {stage === "WELCOME" && <Footer />}
    </div>
  );
}
