"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import AuthGuard from "@/components/AuthGuard";
import StudentActivationGate from "@/components/StudentActivationGate";
import { useAuth } from "@/context/AuthContext";
import {
  fetchLiveStudentProfile,
  fetchLiveStudentSubmissions,
  fetchLiveStudentMistakes,
  fetchAvailableCourseClasses,
  fetchStudentProgressProfile,
  fetchActionableRecommendations,
  transitionActionableRecommendation,
  reserveClassSeat,
  joinClassWaitlist,
  updateStudentMistakeResolved,
  updateStudentLearningGoals,
  SubmissionHistoryItem,
} from "@/lib/data-service";
import { formatStatusLabel } from "@/lib/status-labels";
import { apiClient, apiRequest } from "@/lib/api-client";
import { AppShell } from "@/components/ui/AppShell";
import { NavGroup } from "@/components/ui/RoleSidebar";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatCard } from "@/components/ui/StatCard";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { ModalDialog } from "@/components/ui/ModalDialog";
import { PortalAgentLauncher } from "@/components/PortalAgentLauncher";
import { SpeakingPracticeStudio } from "@/components/SpeakingPracticeStudio";
import { WritingPracticeStudio } from "@/components/WritingPracticeStudio";
import { ListeningPracticeStudio } from "@/components/ListeningPracticeStudio";
import { ReadingPracticeStudio } from "@/components/ReadingPracticeStudio";
import { StudentSkillProgressGrid } from "@/features/student/StudentSkillProgressGrid";
import { DegradedPersistenceBanner } from "@/features/portals/DegradedPersistenceBanner";
import {
  LayoutDashboard,
  Video,
  Sparkles,
  FileCheck,
  BookOpen,
  Clock,
  CheckCircle,
  FileText,
  Check,
  Loader2,
  Users,
  Award,
  ArrowRight,
  RotateCcw,
  HelpCircle,
  Send,
  X,
  AlertCircle,
  RefreshCw,
  UserCheck,
  TrendingUp,
} from "lucide-react";

export default function StudentWorkspace() {
  return (
    <AuthGuard allowedRoles={["student"]}>
      <StudentActivationGate>
        <StudentWorkspaceContent />
      </StudentActivationGate>
    </AuthGuard>
  );
}

function StudentWorkspaceContent() {
  const { user } = useAuth();
  const [activeTab, setActiveTab] = useState<string>("dashboard");
  const [globalSearch, setGlobalSearch] = useState("");
  const [bannerNotice, setBannerNotice] = useState<{ type: "success" | "error" | "info"; text: string } | null>(null);

  const handleSelectTab = (id: string) => {
    setActiveTab(id);
    if (typeof window !== "undefined") {
      window.history.replaceState(null, "", `${window.location.pathname}?tab=${encodeURIComponent(id)}`);
    }
  };

  useEffect(() => {
    if (typeof window === "undefined") return;
    const t = new URLSearchParams(window.location.search).get("tab");
    if (t && ["dashboard", "teacher_classroom", "lesson", "weekly_assessment", "ai_classroom", "progress", "profile"].includes(t)) {
      setActiveTab(t);
    }
  }, []);

  // Student Orders State (TSK-089)
  const [studentOrders, setStudentOrders] = useState<any[]>([]);
  const [ordersLoading, setOrdersLoading] = useState(false);
  const [ordersError, setOrdersError] = useState<string | null>(null);

  const loadStudentOrders = async () => {
    setOrdersLoading(true);
    setOrdersError(null);
    try {
      const data = await apiRequest("/api/v1/student/orders");
      setStudentOrders(Array.isArray(data) ? data : []);
    } catch (err: any) {
      setOrdersError(err?.message || "Không thể tải danh sách đơn hàng.");
    } finally {
      setOrdersLoading(false);
    }
  };

  useEffect(() => {
    if (activeTab === "profile") {
      loadStudentOrders();
    }
  }, [activeTab]);

  // Progress Profile, Actionable Recommendations & Live Canonical Classes (Mission 114)
  const [progressProfile, setProgressProfile] = useState<any | null>(null);
  const [actionableRecs, setActionableRecs] = useState<any[]>([]);
  const [availableClasses, setAvailableClasses] = useState<any[]>([]);
  const [updatingRecId, setUpdatingRecId] = useState<string | null>(null);
  const [degradedError, setDegradedError] = useState<string | null>(null);
  const [activeAiSkill, setActiveAiSkill] = useState<"writing" | "speaking" | "listening" | "reading">("writing");
  const [submissionsList, setSubmissionsList] = useState<SubmissionHistoryItem[]>([]);
  const [showGoalEditor, setShowGoalEditor] = useState(false);
  const [goalTargetBand, setGoalTargetBand] = useState<string>("6.5");
  const [goalExamDate, setGoalExamDate] = useState<string>("");
  const [goalPace, setGoalPace] = useState<"INTENSIVE" | "STANDARD" | "RELAXED">("STANDARD");
  const [savingGoals, setSavingGoals] = useState(false);

  const loadStudentProgressAndRecs = async () => {
    try {
      const [prof, recs, classes] = await Promise.all([
        fetchStudentProgressProfile(),
        fetchActionableRecommendations().catch(() => []),
        fetchAvailableCourseClasses("caaaaaaa-5565-4444-8888-556555655565").catch(() => []),
      ]);
      setDegradedError(null);
      if (prof) {
        setProgressProfile(prof);
        if (prof.target_band != null) {
          setGoalTargetBand(String(prof.target_band));
        }
        setStudent((prev: any) => ({
          ...prev,
          class: prof.enrolled_class?.code ?? prev.class ?? null,
          teacher: prof.enrolled_class?.teacher_name ?? prev.teacher ?? null,
          currentBand: prof.current_estimated_band ?? prev.currentBand ?? null,
          targetBand: prof.target_band ?? prev.targetBand ?? null,
        }));
      }
      if (Array.isArray(recs)) setActionableRecs(recs);
      if (Array.isArray(classes) && classes.length > 0) setAvailableClasses(classes);
    } catch (err: any) {
      console.warn("[STUDENT] Progress & recs load error:", err);
      setDegradedError(
        err?.message || "Không thể đồng bộ hồ sơ năng lực từ máy chủ API. Vui lòng thử lại sau."
      );
    }
  };

  useEffect(() => {
    if (user?.id) {
      loadStudentProgressAndRecs();
      loadStudentOrders();
    }
  }, [user?.id]);

  const handleStudentRecommendationProgress = async (
    recId: string,
    nextStatus: "IN_PROGRESS" | "COMPLETED"
  ) => {
    setUpdatingRecId(recId);
    try {
      await transitionActionableRecommendation(recId, {
        status: nextStatus,
        decisionReason:
          nextStatus === "COMPLETED"
            ? "Học viên xác nhận đã hoàn thành nhiệm vụ khắc phục điểm yếu."
            : "Học viên bắt đầu thực hiện nhiệm vụ luyện tập theo đề xuất.",
      });
      setActionableRecs((prev) =>
        prev.map((r) => (r.id === recId ? { ...r, status: nextStatus } : r))
      );
      setBannerNotice({
        type: "success",
        text:
          nextStatus === "COMPLETED"
            ? "Đã đánh dấu hoàn thành đề xuất học tập!"
            : "Đã chuyển đề xuất sang trạng thái Đang thực hiện (IN_PROGRESS).",
      });
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Không thể cập nhật trạng thái đề xuất." });
    } finally {
      setUpdatingRecId(null);
    }
  };

  const [student, setStudent] = useState<any>({
    name: "",
    code: "",
    class: null,
    currentBand: null,
    targetBand: null,
    targetExamDate: null,
    teacher: null,
    attendanceRate: "—",
  });

  // Native Lesson Quiz State (Mission 9)
  const [quizAnswers, setQuizAnswers] = useState<Record<string, string>>({});
  const [quizSubmitted, setQuizSubmitted] = useState(false);
  const [quizScore, setQuizScore] = useState<number | null>(null);
  const [quizResultData, setQuizResultData] = useState<{
    score: number;
    total: number;
    percentage: number;
    passed: boolean;
    remediation_guidance?: string;
    results?: Record<string, { is_correct: boolean; correct_answer: string; user_answer: string }>;
  } | null>(null);
  const [isSubmittingQuiz, setIsSubmittingQuiz] = useState(false);

  // Class Transfer Request State (Mission 9)
  const [isTransferModalOpen, setIsTransferModalOpen] = useState(false);
  const [transferTargetClass, setTransferTargetClass] = useState("IELTS-5565-B");
  const [transferReasonInput, setTransferReasonInput] = useState("");
  const [transferSubmitted, setTransferSubmitted] = useState(false);

  // Mistakes List State
  const [mistakesList, setMistakesList] = useState<
    Array<{ id: string; skill?: string; mistakeType?: string; error: string; correction: string; context: string; citation: string; resolved: boolean }>
  >([]);

  // Seat Reservation State
  const [reservedClassId, setReservedClassId] = useState<string | null>(null);
  const [waitlistStatus, setWaitlistStatus] = useState<Record<string, boolean>>({});

  // Live Authenticated Student Data Loading (Strictly scoped to logged-in user.id)
  useEffect(() => {
    if (user?.id) {
      setStudent((prev: any) => ({
        ...prev,
        name: user.fullName || prev.name,
      }));
    }
  }, [user?.id, user?.fullName]);

  useEffect(() => {
    async function loadStudentData() {
      const targetId = user?.id;
      if (!targetId) return;
      try {
        const [prof, liveMistakes, liveSubs] = await Promise.all([
          fetchLiveStudentProfile(targetId),
          fetchLiveStudentMistakes(targetId),
          fetchLiveStudentSubmissions(targetId).catch(() => []),
        ]);
        if (prof) {
          const totalAtt =
            (prof.attendanceSummary?.present || 0) +
            (prof.attendanceSummary?.late || 0) +
            (prof.attendanceSummary?.absent || 0) +
            (prof.attendanceSummary?.excused || 0);
          const attendedCount =
            (prof.attendanceSummary?.present || 0) +
            (prof.attendanceSummary?.late || 0) +
            (prof.attendanceSummary?.excused || 0);
          const attRate = totalAtt > 0 ? `${Math.round((attendedCount / totalAtt) * 100)}%` : "—";
          setStudent((prev: any) => ({
            ...prev,
            name: prof.name || user?.fullName || prev.name,
            code: prof.code ?? prev.code,
            class: prof.classCode ?? prev.class ?? null,
            teacher: prof.teacherName ?? prev.teacher ?? null,
            currentBand: prof.currentBand ?? prev.currentBand ?? null,
            targetBand: prof.targetBand ?? prev.targetBand ?? null,
            targetExamDate: prof.targetExamDate ?? null,
            attendanceRate: attRate,
          }));
          if (prof.targetBand != null) setGoalTargetBand(String(prof.targetBand));
          if (prof.targetExamDate) setGoalExamDate(String(prof.targetExamDate));
        }
        if (Array.isArray(liveSubs)) {
          setSubmissionsList(liveSubs);
        }
        if (liveMistakes && liveMistakes.length > 0) {
          setMistakesList(
            liveMistakes.map((m) => ({
              id: m.id,
              skill: m.skill,
              mistakeType: m.type,
              error: m.wrong,
              correction: m.correct,
              context: `Ghi nhận từ kỹ năng ${m.skill} (${m.type}).`,
              citation: m.source,
              resolved: m.resolved,
            }))
          );
        }
      } catch (err) {
        console.warn("[STUDENT] Profile load error:", err);
      }
    }
    loadStudentData();
  }, [user?.id, user?.fullName]);

  // Closed-loop refresh after any 4-skill AI studio practice completes
  const refreshStudentLiveData = async () => {
    const targetId = user?.id;
    if (!targetId) return;
    try {
      const [liveMistakes] = await Promise.all([
        fetchLiveStudentMistakes(targetId).catch(() => []),
        loadStudentProgressAndRecs(),
      ]);
      if (Array.isArray(liveMistakes)) {
        setMistakesList(
          liveMistakes.map((m) => ({
            id: m.id,
            skill: m.skill,
            mistakeType: m.type,
            error: m.wrong,
            correction: m.correct,
            context: `Ghi nhận từ kỹ năng ${m.skill} (${m.type}).`,
            citation: m.source,
            resolved: m.resolved,
          }))
        );
      }
    } catch {}
  };

  // Handlers
  const handleLessonQuizSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsSubmittingQuiz(true);
    try {
      const res = await apiClient.post("/api/v1/lesson-quiz/submit", {
        lesson_id: "les-01",
        answers: {
          q1: quizAnswers["Q-LES-01"] || "",
          q2: quizAnswers["Q-LES-02"] || "",
          q3: quizAnswers["Q-LES-03"] || "",
        },
      });
      const realScore = Number(res?.score ?? 0);
      const realTotal = Number(res?.total ?? 3);
      const realPct = Number(res?.percentage ?? Math.round((realScore / Math.max(1, realTotal)) * 100));
      const realPassed = Boolean(res?.passed ?? realScore >= 2);
      setQuizScore(realScore);
      setQuizResultData({
        score: realScore,
        total: realTotal,
        percentage: realPct,
        passed: realPassed,
        remediation_guidance: res?.remediation_guidance,
        results: res?.results,
      });
      setQuizSubmitted(true);
      setBannerNotice({
        type: realPassed ? "success" : "info",
        text: `Đã chấm bài kiểm tra bài học: ${realScore}/${realTotal} câu đúng (${realPct}%).`,
      });
    } catch (err: any) {
      setBannerNotice({
        type: "error",
        text: err?.message || "Không thể nộp bài kiểm tra lúc này. Vui lòng thử lại sau.",
      });
    } finally {
      setIsSubmittingQuiz(false);
    }
  };

  const handleTransferRequestSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!transferReasonInput.trim()) return;
    setTransferSubmitted(true);
    try {
      const targetCls = availableClasses.find((c: any) => c.code === transferTargetClass);
      if (targetCls?.id) {
        const seatsLeft = Number(targetCls.available_seats ?? (targetCls.max_students ?? 8) - (targetCls.enrolled_count ?? 8));
        if (!targetCls.is_full && seatsLeft > 0) {
          await reserveClassSeat(targetCls.id);
          setReservedClassId(targetCls.code);
          setBannerNotice({
            type: "success",
            text: `Đã giữ chỗ 15 phút cho ca ${targetCls.code} trên hệ thống. Admin sẽ xem xét phê duyệt chuyển ca chính thức.`,
          });
        } else {
          await joinClassWaitlist(targetCls.id);
          setWaitlistStatus((prev) => ({ ...prev, [targetCls.code]: true }));
          setBannerNotice({
            type: "info",
            text: `Lớp ${targetCls.code} đã đủ sĩ số 8/8 — bạn đã được ghi vào danh sách chờ chuyển ca trên hệ thống.`,
          });
        }
      } else {
        setBannerNotice({
          type: "error",
          text: `Không tìm thấy thông tin lớp ${transferTargetClass} trên hệ thống để đăng ký giữ chỗ.`,
        });
      }
      setIsTransferModalOpen(false);
      setTransferReasonInput("");
    } catch (err: any) {
      setBannerNotice({
        type: "error",
        text: err?.message || "Không thể ghi nhận yêu cầu giữ chỗ/danh sách chờ chuyển ca.",
      });
    } finally {
      setTransferSubmitted(false);
    }
  };

  const handleToggleResolveMistake = async (id: string) => {
    const target = mistakesList.find((m) => m.id === id);
    if (!target) return;
    const nextResolved = !target.resolved;
    setMistakesList((prev) => prev.map((m) => (m.id === id ? { ...m, resolved: nextResolved } : m)));
    try {
      await updateStudentMistakeResolved(id, nextResolved);
      setBannerNotice({
        type: "success",
        text: nextResolved ? "Đã lưu trạng thái khắc phục lỗi sai vào hệ thống." : "Đã mở lại mục lỗi sai để ôn tập.",
      });
    } catch (err: any) {
      setMistakesList((prev) => prev.map((m) => (m.id === id ? { ...m, resolved: !nextResolved } : m)));
      setBannerNotice({
        type: "error",
        text: err?.message || "Không thể cập nhật trạng thái lỗi sai lúc này.",
      });
    }
  };

  const handleOpenAiSkill = (rawSkill?: string) => {
    const s = String(rawSkill || "writing").toLowerCase();
    const mapped: "writing" | "speaking" | "listening" | "reading" =
      s.includes("speak")
        ? "speaking"
        : s.includes("listen")
        ? "listening"
        : s.includes("read")
        ? "reading"
        : "writing";
    setActiveAiSkill(mapped);
    handleSelectTab("ai_classroom");
  };

  const handleAskAiAboutContext = (prefillMessage: string, contextPayload?: Record<string, any>) => {
    if (typeof window === "undefined") return;
    window.dispatchEvent(
      new CustomEvent("zim:open-portal-agent", {
        detail: {
          agentId: "ielts_tutor_agent",
          prefillMessage,
          contextPayload,
        },
      })
    );
  };

  const handleSaveLearningGoals = async (e: React.FormEvent) => {
    e.preventDefault();
    const parsedBand = Number(goalTargetBand);
    if (Number.isNaN(parsedBand) || parsedBand < 0 || parsedBand > 9) {
      setBannerNotice({ type: "error", text: "Band mục tiêu phải nằm trong khoảng 0.0 đến 9.0." });
      return;
    }
    setSavingGoals(true);
    try {
      await updateStudentLearningGoals({
        target_overall_band: parsedBand,
        target_examination_date: goalExamDate.trim() || null,
        preferred_learning_pace: goalPace,
      });
      setStudent((prev: any) => ({
        ...prev,
        targetBand: parsedBand,
        targetExamDate: goalExamDate.trim() || prev.targetExamDate,
      }));
      setShowGoalEditor(false);
      setBannerNotice({ type: "success", text: `Đã cập nhật mục tiêu IELTS Band ${parsedBand} thành công!` });
      loadStudentProgressAndRecs();
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Không thể lưu mục tiêu học tập lúc này." });
    } finally {
      setSavingGoals(false);
    }
  };

  const handleReserveSeat = async (classCode: string, classId: string) => {
    try {
      await reserveClassSeat(classId);
      setReservedClassId(classCode);
      setBannerNotice({ type: "success", text: `Đã giữ chỗ lớp ${classCode} trong 15 phút!` });
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || `Không thể giữ chỗ lớp ${classCode} lúc này.` });
    }
  };

  const handleJoinWaitlist = async (classCode: string, classId: string) => {
    try {
      await joinClassWaitlist(classId);
      setWaitlistStatus(prev => ({ ...prev, [classCode]: true }));
      setBannerNotice({ type: "info", text: `Đã đăng ký danh sách chờ cho lớp ${classCode}.` });
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || `Không thể đăng ký danh sách chờ cho lớp ${classCode}.` });
    }
  };

  // Sidebar Groups — Clean Academic Navigation (Rule 4: Zero "Đơn Hàng & Thanh Toán" in sidebar; Orders live inside Hồ sơ cá nhân)
  const pendingProgressCount = mistakesList.filter((m) => !m.resolved).length + actionableRecs.length;
  const sidebarNavGroups: NavGroup[] = [
    {
      groupTitle: "HỌC TẬP CHÍNH",
      items: [
        { id: "dashboard", label: "Tổng quan", icon: LayoutDashboard },
        { id: "teacher_classroom", label: "Lớp học", icon: Video },
        { id: "lesson", label: "Giáo trình và bài học", icon: BookOpen },
        { id: "weekly_assessment", label: "Bài tập và đánh giá", icon: FileCheck },
      ],
    },
    {
      groupTitle: "TRỢ LÝ AI & CÁ NHÂN HÓA",
      items: [
        { id: "ai_classroom", label: "AI Learning Center", icon: Sparkles },
        {
          id: "progress",
          label: "Tiến độ cá nhân",
          icon: TrendingUp,
          ...(pendingProgressCount > 0 ? { badge: String(pendingProgressCount), badgeVariant: "amber" as const } : {}),
        },
        { id: "profile", label: "Hồ sơ cá nhân", icon: UserCheck },
      ],
    },
  ];

  return (
      <AppShell
        roleTitle="Student Learning Workspace"
        roleBadge={`HỌC VIÊN ${student.code}`}
        groups={sidebarNavGroups}
        activeId={activeTab}
        onSelect={handleSelectTab}
        userName={student.name}
        userEmail={user?.email || "student@zimweb.vn"}
        avatarLetter={student.code}
        isConnected={true}
        searchValue={globalSearch}
        onSearchChange={setGlobalSearch}
        searchPlaceholder="Tìm kiếm bài tập, từ vựng, tài liệu..."
      >
        {/* Real-time feedback banner */}
        {bannerNotice && (
          <div className={`p-4 rounded-2xl flex items-center justify-between text-xs font-semibold mb-6 animate-in slide-in-from-top-2 duration-200 border ${
            bannerNotice.type === "success" ? "bg-emerald-50 text-emerald-800 border-emerald-200" :
            bannerNotice.type === "error" ? "bg-rose-50 text-rose-800 border-rose-200" :
            "bg-blue-50 text-blue-800 border-blue-200"
          }`}>
            <div className="flex items-center gap-2">
              {bannerNotice.type === "success" && <CheckCircle className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />}
              {bannerNotice.type === "error" && <AlertCircle className="w-4 h-4 text-rose-600 dark:text-rose-400" />}
              {bannerNotice.type === "info" && <Sparkles className="w-4 h-4 text-blue-600 dark:text-blue-400" />}
              <span>{bannerNotice.text}</span>
            </div>
            <button
              onClick={() => setBannerNotice(null)}
              className="text-slate-400 dark:text-slate-400 hover:text-slate-600 dark:hover:text-slate-200 p-1"
            >
              <X className="w-4 h-4" />
            </button>
          </div>
        )}

        {/* Degraded API Persistence Banner */}
        <DegradedPersistenceBanner
          visible={Boolean(degradedError)}
          message={degradedError || undefined}
          onRetry={loadStudentProgressAndRecs}
        />

        {/* Authenticated Student Identity & Cohort Bar (RLS Isolated — Own Profile Only) */}
        <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-3 sm:p-4 shadow-2xs flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6">
          <div className="flex items-center gap-2.5 flex-wrap">
            <span className="text-xs font-semibold text-slate-500 dark:text-slate-400">Hồ sơ học viên:</span>
            <span className="py-1 px-3 text-xs bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 rounded-xl font-bold text-blue-700 dark:text-blue-300">
              {student.name || user?.fullName || "Học viên"} ({user?.email})
            </span>
            <span className="text-xs font-mono font-semibold text-slate-600 dark:text-slate-300">
              {student.currentBand != null ? `Band ${student.currentBand}` : "Chưa kiểm tra"}
              {student.targetBand != null ? ` → ${student.targetBand}` : ""}
            </span>
          </div>

          <div className="flex items-center gap-3 text-xs text-slate-500 dark:text-slate-400">
            <span>Lớp: <strong className="text-slate-800 dark:text-slate-100">{student.class || "Chưa xếp lớp"}</strong></span>
            <span>•</span>
            <span>Giảng viên: <strong className="text-slate-800 dark:text-slate-100">{student.teacher || "Chưa phân công"}</strong></span>
            <span>•</span>
            <span className="font-mono text-emerald-700 dark:text-emerald-400 font-bold bg-emerald-50 dark:bg-emerald-950/40 px-2 py-0.5 rounded">
              Chuyên cần: {student.attendanceRate}
            </span>
          </div>
        </div>

        {/* ========================================================================= */}
        {/* 1. DASHBOARD & 4 SKILLS PROGRESS */}
        {/* ========================================================================= */}
        {activeTab === "dashboard" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title={`Chào mừng, ${student.name || user?.fullName || "Học viên"}!`}
              subtitle={
                student.targetBand != null
                  ? `Lộ trình mục tiêu Band ${student.targetBand}${student.targetExamDate ? ` • Ngày thi dự kiến: ${student.targetExamDate}` : ""}`
                  : "Chưa có dữ liệu điểm đầu vào — hãy hoàn thành Placement Test 30 phút để xác định band thực tế."
              }
              breadcrumbs={[{ label: "Student Center" }, { label: "Dashboard" }]}
              actions={
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => setActiveTab("teacher_classroom")}
                    className="px-3.5 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold transition-all shadow-xs flex items-center gap-1.5"
                  >
                    <Video className="w-4 h-4" />
                    Lớp Trực Tuyến
                  </button>
                  <button
                    onClick={() => setActiveTab("ai_classroom")}
                    className="px-3.5 py-2 bg-slate-900 dark:bg-slate-800 hover:bg-slate-800 text-white rounded-xl text-xs font-bold transition-all shadow-xs flex items-center gap-1.5"
                  >
                    <Sparkles className="w-4 h-4 text-amber-400" />
                    Phòng Học AI (24/7)
                  </button>
                </div>
              }
            />

            {/* 4 Skills Cards */}
            <div>
              <h3 className="text-xs font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-3">
                Tiến Độ 4 Kỹ Năng IELTS Hiện Tại:
              </h3>
              <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 sm:gap-4">
                {[
                  { key: "listening", title: "Listening", icon: Award, accent: "blue" as const },
                  { key: "reading", title: "Reading", icon: BookOpen, accent: "emerald" as const },
                  { key: "writing", title: "Writing", icon: FileText, accent: "purple" as const },
                  { key: "speaking", title: "Speaking", icon: Sparkles, accent: "amber" as const },
                ].map((item) => {
                  const skData = progressProfile?.per_skill_assessment?.[item.key];
                  const skBand = skData?.estimated_band;
                  const hasBand = skBand !== undefined && skBand !== null && skBand !== "NOT_ASSESSED";
                  const provLabel = skData?.provenance ? formatStatusLabel(String(skData.provenance)) : "Chưa đánh giá";
                  return (
                    <StatCard
                      key={item.key}
                      title={item.title}
                      value={hasBand ? `Band ${skBand}` : "Chưa kiểm tra"}
                      subtitle={hasBand ? `Nguồn: ${provLabel}` : "Cần thêm dữ liệu luyện tập"}
                      icon={item.icon}
                      accentColor={item.accent}
                    />
                  );
                })}
              </div>
            </div>

            {/* AI Personalized Next Study Focus Card */}
            {(() => {
              const nextRec = progressProfile?.next_learning_recommendation || actionableRecs[0] || null;
              const focusSkill = String(nextRec?.skill || "writing");
              return (
                <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 sm:p-6 shadow-2xs space-y-4">
                  <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 dark:border-slate-800 pb-3">
                    <div>
                      <h4 className="font-bold text-slate-900 dark:text-slate-50 text-sm flex items-center gap-2">
                        <Sparkles className="w-4 h-4 text-[#DA1E39]" />
                        {nextRec
                          ? `Trọng Tâm Cá Nhân Hóa Tiếp Theo (${focusSkill.toUpperCase()})`
                          : "Trợ Lý AI Cá Nhân Hóa Lộ Trình 4 Kỹ Năng"}
                      </h4>
                      <p className="text-xs text-slate-500 dark:text-slate-400">
                        {nextRec?.identified_weakness ||
                          "AI đồng bộ kết quả Placement Test, lỗi sai cá nhân và 4 phòng luyện để đề xuất bước học tiếp theo phù hợp nhất."}
                      </p>
                    </div>
                    <StatusBadge
                      status={nextRec?.status || (progressProfile ? "IN_PROGRESS" : "PROPOSED")}
                      variant="info"
                      size="sm"
                    />
                  </div>

                  <div className="p-4 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200 dark:border-slate-800 text-xs text-slate-700 dark:text-slate-200 space-y-2.5">
                    <p className="font-semibold text-slate-900 dark:text-slate-50">
                      {nextRec?.recommended_action ||
                        "Chọn một kỹ năng trong Phòng Học AI (Writing, Speaking, Listening, Reading) để làm bài ngắn 10 phút và cập nhật ước lượng Band cá nhân hóa."}
                    </p>
                    {nextRec?.evidence && (
                      <p className="text-[11px] text-slate-500 dark:text-slate-400">
                        <strong>Căn cứ phân tích:</strong> {nextRec.evidence}
                        {nextRec.due_date ? ` • Hạn hoàn thành: ${nextRec.due_date}` : ""}
                      </p>
                    )}
                    <div className="flex flex-wrap items-center justify-between gap-2 pt-2">
                      <span className="text-[11px] text-slate-500 dark:text-slate-400">
                        {nextRec?.success_criteria || "Hoàn thành bài luyện tập để AI cập nhật khuyến nghị mới"}
                      </span>
                      <div className="flex flex-wrap items-center gap-2">
                        <button
                          type="button"
                          onClick={() =>
                            handleAskAiAboutContext(
                              nextRec
                                ? `Hãy hướng dẫn chi tiết cách hoàn thành nhiệm vụ: "${nextRec.recommended_action}" để khắc phục lỗi "${nextRec.identified_weakness}".`
                                : "Hãy gợi ý cho em bài luyện tập IELTS 4 kỹ năng phù hợp với trình độ hiện tại.",
                              { recommendation_id: nextRec?.id, skill: focusSkill }
                            )
                          }
                          className="px-3 py-1.5 rounded-lg bg-[#DA1E39]/10 hover:bg-[#DA1E39]/20 text-[#DA1E39] dark:text-rose-300 text-xs font-bold transition-colors"
                        >
                          Hỏi Gia sư AI ngay
                        </button>
                        <button
                          type="button"
                          onClick={() => handleOpenAiSkill(focusSkill)}
                          className="px-3.5 py-1.5 bg-blue-600 hover:bg-blue-500 text-white rounded-lg text-xs font-bold transition-colors flex items-center gap-1"
                        >
                          Luyện Ngay Trong Phòng AI <ArrowRight className="w-3.5 h-3.5" />
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              );
            })()}
          </div>
        )}

        {/* ========================================================================= */}
        {/* 2. TIẾN ĐỘ CÁ NHÂN (9-FIELD PROGRESS PROFILE + ACTIONABLE RECS + ROADMAP + MISTAKES) */}
        {/* ========================================================================= */}
        {(activeTab === "progress" || activeTab === "roadmap" || activeTab === "mistakes") && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Tiến Độ Cá Nhân, Đề Xuất Học Tập AI & Sổ Tay Lỗi Sai"
              subtitle="Phân biệt minh bạch nguồn điểm (Giảng viên chấm • Đáp án chuẩn • AI ước tính • Chưa đánh giá), kèm đề xuất hành động cụ thể có thời hạn và tiêu chí hoàn thành."
              breadcrumbs={[{ label: "Student Center" }, { label: "Tiến độ cá nhân" }]}
              actions={
                <button
                  type="button"
                  onClick={loadStudentProgressAndRecs}
                  className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-bold bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  Đồng bộ tiến độ
                </button>
              }
            />

            {/* 9-Field Student Progress Profile Summary */}
            <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 sm:p-6 shadow-2xs space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 dark:border-slate-800 pb-3">
                <div>
                  <h3 className="text-sm font-bold text-slate-900 dark:text-slate-50">
                    Hồ Sơ Năng Lực Cá Nhân Hóa (Provenance-Verified)
                  </h3>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    Đầu vào:{" "}
                    <strong>
                      {progressProfile?.entry_band != null ? `Band ${progressProfile.entry_band}` : "Chưa kiểm tra"}{" "}
                      ({formatStatusLabel(String(progressProfile?.entry_band_provenance || "NOT_ASSESSED"))})
                    </strong>{" "}
                    • Hiện tại:{" "}
                    <strong>
                      {progressProfile?.current_estimated_band != null
                        ? `Band ${progressProfile.current_estimated_band}`
                        : student.currentBand != null
                        ? `Band ${student.currentBand}`
                        : "Chưa kiểm tra"}{" "}
                      ({progressProfile?.score_provenance_breakdown?.teacher_graded_count > 0
                        ? `GV chấm (${progressProfile.score_provenance_breakdown.teacher_graded_count} bài)`
                        : progressProfile?.score_provenance_breakdown?.ai_estimated_count > 0
                        ? `AI ước tính (${progressProfile.score_provenance_breakdown.ai_estimated_count} bài)`
                        : "Chưa có bài chấm chính thức"})
                    </strong>{" "}
                    • Hoàn thành bài tập:{" "}
                    <strong>
                      {progressProfile?.assignment_completion_rate != null
                        ? `${progressProfile.assignment_completion_rate}%`
                        : "Chưa có dữ liệu"}
                    </strong>
                  </p>
                </div>
                <StatusBadge
                  status={progressProfile?.confidence_and_missing_data?.confidence_level || "NOT_ASSESSED"}
                  variant="info"
                  size="sm"
                />
              </div>

              <StudentSkillProgressGrid
                skills={(
                  [
                    { key: "listening", label: "Listening" },
                    { key: "reading", label: "Reading" },
                    { key: "writing", label: "Writing" },
                    { key: "speaking", label: "Speaking" },
                  ] as const
                ).map((sk) => {
                  const skInfo = progressProfile?.per_skill_assessment?.[sk.key];
                  return {
                    skill: sk.label,
                    currentBand:
                      skInfo?.estimated_band != null && !Number.isNaN(Number(skInfo.estimated_band))
                        ? Number(skInfo.estimated_band)
                        : null,
                    entryBand:
                      progressProfile?.entry_band != null && !Number.isNaN(Number(progressProfile.entry_band))
                        ? Number(progressProfile.entry_band)
                        : null,
                    provenanceNote: skInfo?.provenance
                      ? formatStatusLabel(String(skInfo.provenance))
                      : "Chưa có dữ liệu đánh giá",
                  };
                })}
              />

              {Array.isArray(progressProfile?.confidence_and_missing_data?.missing_data) &&
                progressProfile.confidence_and_missing_data.missing_data.length > 0 && (
                  <p className="text-[11px] text-slate-500 dark:text-slate-400 italic">
                    Dữ liệu cần bổ sung: {progressProfile.confidence_and_missing_data.missing_data.join(" • ")}
                  </p>
                )}
            </div>

            {/* Actionable AI Recommendations Section */}
            <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 sm:p-6 shadow-2xs space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
                <div>
                  <h3 className="text-sm font-bold text-slate-900 dark:text-slate-50 flex items-center gap-2">
                    <Sparkles className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                    Đề Xuất Hành Động Học Tập Cá Nhân Hóa (Actionable AI Recommendations)
                  </h3>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    Mỗi đề xuất gắn với bằng chứng bài làm thực tế, tài liệu ZIM, hạn hoàn thành và tiêu chí đánh giá đạt.
                  </p>
                </div>
                <StatusBadge status={`${actionableRecs.length} ĐỀ XUẤT`} variant="info" size="sm" />
              </div>

              <div className="space-y-3">
                {actionableRecs.length === 0 ? (
                  <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 text-xs text-slate-600 dark:text-slate-300">
                    Chưa có đề xuất học tập nào — hãy hoàn thành bài kiểm tra trình độ hoặc bài luyện tập trong Phòng học AI để hệ thống phân tích điểm yếu thực tế.
                  </div>
                ) : (
                  actionableRecs.map((rec: any) => (
                  <div
                    key={rec.id}
                    className="p-4 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 text-xs space-y-2.5"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center gap-2">
                        <span className="px-2 py-0.5 rounded bg-blue-100 dark:bg-blue-950/60 text-blue-800 dark:text-blue-300 font-bold font-mono text-[11px]">
                          {rec.skill}
                        </span>
                        <strong className="text-slate-900 dark:text-slate-50">{rec.identified_weakness}</strong>
                      </div>
                      <div className="flex items-center gap-2">
                        <span className="text-[11px] font-mono text-slate-500">Hạn: {rec.due_date || "7 ngày"}</span>
                        <StatusBadge
                          status={rec.status || "PROPOSED"}
                          variant={
                            rec.status === "COMPLETED"
                              ? "success"
                              : rec.status === "IN_PROGRESS" || rec.status === "APPROVED"
                              ? "info"
                              : "warning"
                          }
                          size="sm"
                        />
                      </div>
                    </div>
                    <p className="text-slate-700 dark:text-slate-200">
                      <strong>Hành động cụ thể:</strong> {rec.recommended_action}
                    </p>
                    <p className="text-[11px] text-slate-500 dark:text-slate-400">
                      <strong>Bằng chứng:</strong> {rec.evidence} • <strong>Tiêu chí đạt:</strong> {rec.success_criteria}
                    </p>
                    <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
                      <span className="text-[11px] font-mono text-purple-700 dark:text-purple-300">
                        Tài liệu:{" "}
                        {Array.isArray(rec.resource_refs) && rec.resource_refs.length > 0
                          ? rec.resource_refs
                              .map((ref: any) => (typeof ref === "string" ? ref : ref?.title || ref?.id || "Tài liệu ZIM"))
                              .join(" • ")
                          : "Giáo trình ZIM WEB"}
                      </span>
                      <div className="flex flex-wrap items-center gap-2">
                        <button
                          type="button"
                          onClick={() => handleOpenAiSkill(rec.skill)}
                          className="px-2.5 py-1 rounded-lg bg-slate-200 dark:bg-slate-800 hover:bg-slate-300 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-100 font-bold text-[11px]"
                        >
                          Luyện ngay
                        </button>
                        <button
                          type="button"
                          onClick={() =>
                            handleAskAiAboutContext(
                              `Hãy giải thích chi tiết điểm yếu "${rec.identified_weakness}" và đồng hành cùng em thực hiện bước "${rec.recommended_action}".`,
                              { recommendation_id: rec.id, skill: rec.skill }
                            )
                          }
                          className="px-2.5 py-1 rounded-lg bg-[#DA1E39]/10 hover:bg-[#DA1E39]/20 text-[#DA1E39] dark:text-rose-300 font-bold text-[11px]"
                        >
                          Hỏi Gia sư AI
                        </button>
                        {rec.status !== "IN_PROGRESS" && rec.status !== "COMPLETED" && (
                          <button
                            type="button"
                            disabled={updatingRecId === rec.id}
                            onClick={() => handleStudentRecommendationProgress(rec.id, "IN_PROGRESS")}
                            className="px-3 py-1 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-bold text-[11px]"
                          >
                            Bắt đầu thực hiện
                          </button>
                        )}
                        {rec.status !== "COMPLETED" && (
                          <button
                            type="button"
                            disabled={updatingRecId === rec.id}
                            onClick={() => handleStudentRecommendationProgress(rec.id, "COMPLETED")}
                            className="px-3 py-1 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-bold text-[11px]"
                          >
                            Đánh dấu hoàn thành
                          </button>
                        )}
                      </div>
                    </div>
                  </div>
                )))}
              </div>
            </div>

            {/* Dynamic 5-Level Adaptive Roadmap */}
            <div className="space-y-3">
              <h3 className="text-sm font-bold text-slate-900 dark:text-slate-50">
                Lộ Trình Học Tập Thích Ứng 5 Cấp Độ (Adaptive Roadmap)
              </h3>
              {(() => {
                const curBand = Number(progressProfile?.current_estimated_band ?? student.currentBand ?? 0);
                const subsDone = Number(progressProfile?.weekly_target_progress?.submissions_completed ?? submissionsList.length ?? 0);
                const completionPct = Number(progressProfile?.assignment_completion_rate ?? 0);
                const activeStage =
                  curBand >= 6.5 || completionPct >= 80
                    ? 5
                    : curBand >= 6.0 || subsDone >= 3
                    ? 4
                    : curBand >= 5.5 || subsDone >= 2
                    ? 3
                    : progressProfile?.entry_band != null || subsDone >= 1
                    ? 2
                    : 1;
                const levels = [
                  { level: 1, title: "Level 1: Nền Tảng Ngữ Pháp & Mệnh Đề Phức", weeks: "Tuần 1–2", desc: "Xử lý triệt để Câu chưa hoàn chỉnh (Sentence Fragment), mệnh đề quan hệ và liên từ học thuật." },
                  { level: 2, title: "Level 2: Xử Lý Bẫy Listening & Chiến Thuật Reading", weeks: "Tuần 3–5", desc: "Kỹ thuật Skimming/Scanning, bẫy đính chính thời gian và Paraphrasing nâng cao." },
                  { level: 3, title: "Level 3: Cấu Trúc Luận Điểm Writing Task 2", weeks: "Tuần 6–8", desc: "Cấu trúc 4 đoạn chuẩn, mở bài 2 câu và liên kết Coherence & Cohesion." },
                  { level: 4, title: "Level 4: Phản Xạ Speaking & Khung PPF", weeks: "Tuần 9–10", desc: "Rèn luyện Past-Present-Future framework và luyện nói Part 1–3 cùng AI Tutor." },
                  { level: 5, title: `Level 5: Tổng Ôn Luyện Đề & Bứt Phá Band ${student.targetBand || 6.5}`, weeks: "Tuần 11–12", desc: "Luyện đề thi chuẩn hóa toàn diện 4 kỹ năng dưới áp lực thời gian thực." },
                ];
                return levels.map((lvl) => {
                  const lvlStatus =
                    lvl.level < activeStage ? "COMPLETED" : lvl.level === activeStage ? "IN_PROGRESS" : "PENDING";
                  return (
                    <div
                      key={lvl.level}
                      className={`p-4 sm:p-5 rounded-2xl border text-xs transition-all ${
                        lvlStatus === "COMPLETED"
                          ? "bg-white dark:bg-[#131c2e] border-slate-200 dark:border-slate-800"
                          : lvlStatus === "IN_PROGRESS"
                          ? "bg-blue-50/40 dark:bg-blue-950/40 border-blue-300 dark:border-blue-700 shadow-xs"
                          : "bg-slate-50/60 dark:bg-slate-900/40 border-slate-200/70 dark:border-slate-800/70 opacity-85"
                      }`}
                    >
                      <div className="flex items-center justify-between mb-2">
                        <div className="flex items-center gap-2.5">
                          <span
                            className={`w-7 h-7 rounded-lg font-bold flex items-center justify-center text-xs ${
                              lvlStatus === "COMPLETED"
                                ? "bg-emerald-100 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300"
                                : lvlStatus === "IN_PROGRESS"
                                ? "bg-blue-600 text-white"
                                : "bg-slate-200 dark:bg-slate-800 text-slate-600 dark:text-slate-300"
                            }`}
                          >
                            {lvl.level}
                          </span>
                          <strong className="text-slate-900 dark:text-slate-50 text-sm">{lvl.title}</strong>
                        </div>
                        <StatusBadge status={lvlStatus} size="sm" />
                      </div>
                      <p className="text-slate-600 dark:text-slate-300 pl-9 leading-relaxed">{lvl.desc}</p>
                      <div className="pl-9 pt-2 text-[11px] text-slate-400 dark:text-slate-400 font-mono">Thời lượng: {lvl.weeks}</div>
                    </div>
                  );
                });
              })()}
            </div>

            {/* Mistakes Vault embedded directly inside Tiến độ cá nhân */}
            <div className="space-y-3">
              <h3 className="text-sm font-bold text-slate-900 dark:text-slate-50">
                Sổ Tay Lỗi Sai Cá Nhân ({mistakesList.length})
              </h3>
              {mistakesList.length === 0 ? (
                <div className="p-5 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#131c2e] text-xs text-slate-500 dark:text-slate-400">
                  Chưa ghi nhận lỗi sai nào. Các lỗi sai từ bài làm Writing/Speaking sẽ tự động cập nhật tại đây sau khi bạn nộp bài.
                </div>
              ) : null}
              {mistakesList
                .filter((m) => {
                  const q = globalSearch.trim().toLowerCase();
                  if (!q) return true;
                  return `${m.context} ${m.error} ${m.correction}`.toLowerCase().includes(q);
                })
                .map((m) => (
                <div
                  key={m.id}
                  className={`p-5 rounded-2xl border text-xs space-y-3 transition-all ${
                    m.resolved
                      ? "bg-slate-50/60 dark:bg-slate-900/50 border-slate-200 dark:border-slate-800 opacity-75"
                      : "bg-white dark:bg-[#131c2e] border-amber-200 dark:border-amber-800/80 shadow-2xs"
                  }`}
                >
                  <div className="flex flex-wrap items-center justify-between gap-2">
                    <span className="font-bold text-slate-900 dark:text-slate-50">{m.context}</span>
                    <div className="flex items-center gap-2 shrink-0">
                      <button
                        type="button"
                        onClick={() =>
                          handleAskAiAboutContext(
                            `Hãy giải thích chi tiết lỗi sai "${m.error}" -> cách sửa chuẩn "${m.correction}" và cho em 2 ví dụ luyện tập tương tự.`,
                            { mistake_id: m.id, skill: m.skill, mistake_type: m.mistakeType }
                          )
                        }
                        className="px-2.5 py-1 rounded-lg bg-[#DA1E39]/10 hover:bg-[#DA1E39]/20 text-[#DA1E39] dark:text-rose-300 font-bold text-[11px] transition-colors"
                      >
                        Hỏi AI sửa lỗi này
                      </button>
                      <button
                        onClick={() => handleToggleResolveMistake(m.id)}
                        className={`px-3 py-1 rounded-lg font-bold text-[11px] transition-colors shrink-0 ${
                          m.resolved
                            ? "bg-emerald-100 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300"
                            : "bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200"
                        }`}
                      >
                        {m.resolved ? "✓ Đã Khắc Phục" : "Đánh Dấu Đã Hiểu"}
                      </button>
                    </div>
                  </div>
                  <div className="p-3 bg-rose-50/70 dark:bg-rose-950/40 rounded-xl border border-rose-200 dark:border-rose-800/80 text-rose-900 dark:text-rose-200">
                    <strong>Câu mắc lỗi:</strong> <span className="italic">{m.error}</span>
                  </div>
                  <div className="p-3 bg-emerald-50/70 dark:bg-emerald-950/40 rounded-xl border border-emerald-200 dark:border-emerald-800/80 text-emerald-900 dark:text-emerald-200">
                    <strong>Cách sửa chuẩn:</strong> <span className="font-semibold">{m.correction}</span>
                  </div>
                  <p className="text-[11px] text-slate-500 dark:text-slate-400 font-mono">Căn cứ đối soát: {m.citation}</p>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* ========================================================================= */}
        {/* 3. AI CLASSROOM: WRITING + SPEAKING RECORDING (MISSION 9) */}
        {/* ========================================================================= */}
        {activeTab === "ai_classroom" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Phòng Học AI Cá Nhân Hóa (24/7) — Đủ 4 Kỹ Năng IELTS"
              subtitle="Tự luyện Writing, Speaking (ghi âm thật), Listening (Web Speech Audio + Transcript) và Reading (Passage đối chứng) cùng AI Tutor cá nhân hóa."
              breadcrumbs={[{ label: "Student Center" }, { label: "Phòng học AI" }]}
            />

            {/* AI Learning Center Independent Authority Banner */}
            <div className="p-4 rounded-xl bg-blue-50 dark:bg-blue-950/40 border border-blue-200 dark:border-blue-800/80 text-xs text-blue-950 dark:text-blue-200 flex items-start gap-3">
              <Sparkles className="w-5 h-5 text-blue-600 dark:text-blue-400 shrink-0 mt-0.5" />
              <div className="space-y-1">
                <p className="font-bold text-blue-900 dark:text-blue-200">
                  Phòng học AI (AI Learning Center — Độc lập khỏi Giáo án Lớp học):
                </p>
                <p className="text-slate-700 dark:text-slate-200 leading-relaxed">
                  Học viên tự luyện IELTS cả 4 kỹ năng dựa trên kho đề ZIM WEB và hồ sơ năng lực cá nhân hóa; kết quả tự luyện giúp AI cập nhật Sổ tay lỗi sai và Gợi ý học tập.
                </p>
                <p className="text-slate-500 dark:text-slate-400 text-[11px]">
                  (Lưu ý: Môi trường tự học AI hoạt động hoàn toàn độc lập từ ngân hàng đề và tri thức chuẩn Cambridge, không tự động đồng bộ giáo án hay bài tập do Giảng viên giao trên lớp).
                </p>
              </div>
            </div>

            {/* 4-Skill Switcher Tabs (Default: Writing so editor is immediately active) */}
            <div className="flex flex-wrap gap-2">
              {(
                [
                  { id: "writing", label: "Writing (Task 1 & 2)" },
                  { id: "speaking", label: "Speaking (Part 1–3)" },
                  { id: "listening", label: "Listening (Audio & Bẫy)" },
                  { id: "reading", label: "Reading (Academic)" },
                ] as const
              ).map((sk) => (
                <button
                  key={sk.id}
                  type="button"
                  onClick={() => setActiveAiSkill(sk.id)}
                  className={`px-4 py-2 rounded-xl text-xs font-bold transition-all border cursor-pointer ${
                    activeAiSkill === sk.id
                      ? "bg-[#DA1E39] border-[#DA1E39] text-white shadow-sm"
                      : "bg-white dark:bg-[#131c2e] border-slate-200 dark:border-slate-800 text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800"
                  }`}
                >
                  {sk.label}
                </button>
              ))}
            </div>

            {activeAiSkill === "writing" && <WritingPracticeStudio onNotify={setBannerNotice} onPracticeCompleted={refreshStudentLiveData} />}
            {activeAiSkill === "speaking" && <SpeakingPracticeStudio onNotify={setBannerNotice} onPracticeCompleted={refreshStudentLiveData} />}
            {activeAiSkill === "listening" && <ListeningPracticeStudio onNotify={setBannerNotice} onPracticeCompleted={refreshStudentLiveData} />}
            {activeAiSkill === "reading" && <ReadingPracticeStudio onNotify={setBannerNotice} onPracticeCompleted={refreshStudentLiveData} />}
          </div>
        )}

        {/* ========================================================================= */}
        {/* 4. LESSON & INTERACTIVE QUIZ TAB (MISSION 9) */}
        {/* ========================================================================= */}
        {activeTab === "lesson" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Bài Học Tuần 1: Mệnh Đề Phức & Nối Câu Học Thuật (Complex Sentences)"
              subtitle="Tổng hợp kiến thức trọng tâm về mệnh đề phức và liên kết câu học thuật IELTS. Hoàn thành bài tập trắc nghiệm để củng cố kiến thức."
              breadcrumbs={[{ label: "Student Center" }, { label: "Bài học & Quiz" }]}
            />

            {/* Theory Summary */}
            <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 sm:p-6 shadow-2xs space-y-3 text-xs text-slate-700 dark:text-slate-200">
              <h3 className="font-bold text-slate-900 dark:text-slate-50 text-sm flex items-center gap-2">
                <BookOpen className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                Quy Tắc 1: Tránh Lỗi Câu Chưa Hoàn Chỉnh (Sentence Fragment)
              </h3>
              <p className="leading-relaxed">
                <strong>Câu chưa hoàn chỉnh (Sentence Fragment)</strong> xảy ra khi câu thiếu chủ ngữ, thiếu động từ chính đã chia thì, hoặc chỉ là một mệnh đề phụ thuộc (bắt đầu bằng <em>Because, Although, While, Since...</em>) đứng riêng lẻ mà không gắn với mệnh đề độc lập hoàn chỉnh.
              </p>
              <div className="p-3 bg-rose-50 dark:bg-rose-950/40 rounded-xl border border-rose-200 dark:border-rose-800/80 text-rose-900 dark:text-rose-200">
                <strong>Ví dụ sai:</strong> "Because higher education improves workforce quality. Many countries invest heavily."
              </div>
              <div className="p-3 bg-emerald-50 dark:bg-emerald-950/40 rounded-xl border border-emerald-200 dark:border-emerald-800/80 text-emerald-900 dark:text-emerald-200">
                <strong>Ví dụ đúng:</strong> "Because higher education improves workforce quality, many countries invest heavily."
              </div>
            </div>

            {/* Interactive 3-Question Quiz */}
            <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 sm:p-6 shadow-2xs space-y-5 text-xs">
              <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
                <h4 className="font-bold text-slate-900 dark:text-slate-50 text-sm flex items-center gap-2">
                  <HelpCircle className="w-4 h-4 text-purple-600 dark:text-purple-400" />
                  Bài Kiểm Tra Đánh Giá Nhanh (3 Câu Hỏi Chuẩn Hóa)
                </h4>
                {quizSubmitted && quizResultData && (
                  <StatusBadge
                    status={`${quizResultData.score}/${quizResultData.total} ĐIỂM (${quizResultData.percentage}%)`}
                    variant={quizResultData.passed ? "success" : "warning"}
                    size="sm"
                  />
                )}
              </div>

              <form onSubmit={handleLessonQuizSubmit} className="space-y-4">
                {/* Q1 */}
                <div className="p-4 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200 dark:border-slate-800 space-y-2">
                  <span className="font-bold text-slate-900 dark:text-slate-50 block">
                    Câu 1: Câu nào sau đây là câu hoàn chỉnh KHÔNG mắc lỗi Sentence Fragment?
                  </span>
                  <div className="space-y-1.5">
                    {[
                      { val: "A", text: "Although governments allocate substantial funds to public universities." },
                      { val: "B", text: "Although governments allocate substantial funds to public universities, student debt remains high." },
                      { val: "C", text: "Since the introduction of digital learning platforms." }
                    ].map(opt => (
                      <label key={opt.val} className="flex items-center gap-2 p-2 bg-white dark:bg-[#131c2e] rounded-lg border border-slate-200 dark:border-slate-800 cursor-pointer hover:bg-blue-50/50 dark:hover:bg-blue-950/50">
                        <input
                          type="radio"
                          name="q1"
                          checked={quizAnswers["Q-LES-01"] === opt.val}
                          onChange={() => setQuizAnswers({ ...quizAnswers, "Q-LES-01": opt.val })}
                          className="text-blue-600 dark:text-blue-400"
                          required
                        />
                        <span>{opt.text}</span>
                      </label>
                    ))}
                  </div>
                </div>

                {/* Q2 */}
                <div className="p-4 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200 dark:border-slate-800 space-y-2">
                  <span className="font-bold text-slate-900 dark:text-slate-50 block">
                    Câu 2: Chọn từ nối phù hợp nhất điền vào chỗ trống: "The cost of living has skyrocketed; ____, many young adults live with their parents."
                  </span>
                  <div className="space-y-1.5">
                    {[
                      { val: "A", text: "consequently" },
                      { val: "B", text: "whereas" },
                      { val: "C", text: "although" }
                    ].map(opt => (
                      <label key={opt.val} className="flex items-center gap-2 p-2 bg-white dark:bg-[#131c2e] rounded-lg border border-slate-200 dark:border-slate-800 cursor-pointer hover:bg-blue-50/50 dark:hover:bg-blue-950/50">
                        <input
                          type="radio"
                          name="q2"
                          checked={quizAnswers["Q-LES-02"] === opt.val}
                          onChange={() => setQuizAnswers({ ...quizAnswers, "Q-LES-02": opt.val })}
                          className="text-blue-600 dark:text-blue-400"
                          required
                        />
                        <span>{opt.text}</span>
                      </label>
                    ))}
                  </div>
                </div>

                {/* Q3 */}
                <div className="p-4 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200 dark:border-slate-800 space-y-2">
                  <span className="font-bold text-slate-900 dark:text-slate-50 block">
                    Câu 3: Đâu là cấu trúc mệnh đề quan hệ không hạn định đúng ngữ pháp?
                  </span>
                  <div className="space-y-1.5">
                    {[
                      { val: "A", text: "Cambridge that is an ancient city has many colleges." },
                      { val: "B", text: "Cambridge that is an ancient city, has many colleges." },
                      { val: "C", text: "Cambridge, which is an ancient city, has many colleges." }
                    ].map(opt => (
                      <label key={opt.val} className="flex items-center gap-2 p-2 bg-white dark:bg-[#131c2e] rounded-lg border border-slate-200 dark:border-slate-800 cursor-pointer hover:bg-blue-50/50 dark:hover:bg-blue-950/50">
                        <input
                          type="radio"
                          name="q3"
                          checked={quizAnswers["Q-LES-03"] === opt.val}
                          onChange={() => setQuizAnswers({ ...quizAnswers, "Q-LES-03": opt.val })}
                          className="text-blue-600 dark:text-blue-400"
                          required
                        />
                        <span>{opt.text}</span>
                      </label>
                    ))}
                  </div>
                </div>

                <div className="flex justify-end pt-2">
                  <button
                    type="submit"
                    disabled={isSubmittingQuiz}
                    className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 text-white rounded-xl font-bold text-xs shadow-xs flex items-center gap-1.5 disabled:opacity-50"
                  >
                    {isSubmittingQuiz ? <Loader2 className="w-4 h-4 animate-spin" /> : <CheckCircle className="w-4 h-4" />}
                    Nộp Bài Quiz
                  </button>
                </div>
              </form>

              {quizSubmitted && quizResultData && (
                <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 space-y-2 text-xs">
                  <div className="font-bold text-slate-900 dark:text-slate-50">
                    Kết quả chi tiết: {quizResultData.score}/{quizResultData.total} câu đúng ({quizResultData.percentage}%)
                  </div>
                  {quizResultData.results && (
                    <div className="flex flex-wrap gap-2">
                      {Object.entries(quizResultData.results).map(([qKey, qVal]) => (
                        <span
                          key={qKey}
                          className={`px-2.5 py-1 rounded-lg font-mono text-[11px] font-bold ${
                            qVal.is_correct
                              ? "bg-emerald-100 dark:bg-emerald-950/60 text-emerald-800 dark:text-emerald-300"
                              : "bg-rose-100 dark:bg-rose-950/60 text-rose-800 dark:text-rose-300"
                          }`}
                        >
                          {qKey.toUpperCase()}: {qVal.user_answer || "—"} {qVal.is_correct ? "✓" : `✗ (Đáp án: ${qVal.correct_answer})`}
                        </span>
                      ))}
                    </div>
                  )}
                  {quizResultData.remediation_guidance && (
                    <p className="text-slate-600 dark:text-slate-300">{quizResultData.remediation_guidance}</p>
                  )}
                </div>
              )}
            </div>
          </div>
        )}

        {/* ========================================================================= */}
        {/* 5. LỚP HỌC (TEACHER CLASSROOM + CANONICAL 4-SKILL CLASS SECTIONS) */}
        {/* ========================================================================= */}
        {(activeTab === "teacher_classroom" || activeTab === "class_selection") && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title={
                student.teacher
                  ? `Lớp Học Trực Tuyến 4 Kỹ Năng Cùng ${student.teacher}`
                  : "Lớp Học Trực Tuyến 4 Kỹ Năng (IELTS Hybrid)"
              }
              subtitle={`Lớp đang theo học: ${student.class || "Chưa xếp lớp"} • Toàn bộ các lớp thuộc khóa IELTS đều giảng dạy đầy đủ 4 kỹ năng (Listening • Reading • Writing • Speaking), tối đa 8 học viên/lớp và chỉ khác nhau theo ca học cố định.`}
              breadcrumbs={[{ label: "Student Center" }, { label: "Lớp học" }]}
              actions={
                student.class ? (
                  <button
                    onClick={() => setIsTransferModalOpen(true)}
                    className="px-4 py-2 bg-slate-900 dark:bg-slate-800 hover:bg-slate-800 text-white rounded-xl text-xs font-bold transition-all shadow-xs flex items-center gap-1.5"
                  >
                    <RotateCcw className="w-3.5 h-3.5" />
                    Yêu Cầu Chuyển Ca Học
                  </button>
                ) : undefined
              }
            />

            <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-6 space-y-4 shadow-2xs text-xs">
              {student.class ? (
                <div className="p-4 bg-purple-50 dark:bg-purple-950/40 rounded-xl border border-purple-200 dark:border-purple-800/80 flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <h4 className="font-bold text-purple-900 dark:text-purple-200 text-sm">
                      Phòng Học Trực Tuyến Bảo Mật — {student.class}
                    </h4>
                    <p className="text-purple-700 dark:text-purple-300 font-mono mt-0.5">
                      Mã phòng: {`zoom-${String(student.class).toLowerCase()}-live`} • Giảng viên: {student.teacher || "Chưa phân công"}
                    </p>
                    {progressProfile?.enrolled_class?.timetable && (
                      <p className="text-[11px] text-purple-800/80 dark:text-purple-300/80 mt-0.5">
                        Lịch học:{" "}
                        {typeof progressProfile.enrolled_class.timetable === "string"
                          ? progressProfile.enrolled_class.timetable
                          : Array.isArray(progressProfile.enrolled_class.timetable?.days)
                          ? `${progressProfile.enrolled_class.timetable.days.join(" • ")} (${progressProfile.enrolled_class.timetable.time || "19:00–21:00"})`
                          : "Theo lịch công bố của lớp"}
                      </p>
                    )}
                  </div>
                  <a
                    href="https://zoom.us"
                    target="_blank"
                    rel="noreferrer"
                    className="px-4 py-2 bg-purple-600 hover:bg-purple-700 text-white rounded-xl font-bold transition-all shadow-xs"
                  >
                    Vào Lớp Học
                  </a>
                </div>
              ) : (
                <div className="p-4 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200 dark:border-slate-800 flex flex-wrap items-center justify-between gap-3">
                  <div>
                    <h4 className="font-bold text-slate-900 dark:text-slate-100 text-sm">
                      Bạn chưa được xếp lớp trực tuyến
                    </h4>
                    <p className="text-slate-600 dark:text-slate-300 mt-0.5">
                      Hãy chọn ca học phù hợp bên dưới hoặc liên hệ Tư vấn viên để được xếp lớp chính thức.
                    </p>
                  </div>
                </div>
              )}

              <div className="space-y-2 text-slate-700 dark:text-slate-200">
                <p>• <strong>Cấu trúc học thuật chuẩn:</strong> Mỗi lớp thuộc khóa học giảng dạy trọn vẹn cả <strong>4 kỹ năng IELTS (Listening, Reading, Writing, Speaking)</strong> bởi 1 Giảng viên chính phụ trách xuyên suốt.</p>
                <p>• <strong>Quy định sĩ số cứng:</strong> Tối đa đúng <strong>8 học viên / lớp</strong>; học viên không được ghi danh trùng lặp vào 2 lớp cùng khóa hoặc trùng lịch học.</p>
                <p>• <strong>Bài tập trên lớp & Phòng học AI:</strong> Giảng viên chấm chữa trực tiếp trên lớp; Phòng học AI hoạt động độc lập phục vụ tự luyện tập cá nhân hóa.</p>
              </div>
            </div>

            {/* Live Canonical Sections Grid */}
            <div className="space-y-3">
              <h3 className="text-sm font-bold text-slate-900 dark:text-slate-50">
                Danh Sách Các Lớp Thuộc Khóa IELTS 5.5–6.5 (Dữ Liệu Sĩ Số Thực Từ Supabase)
              </h3>
              {availableClasses.length === 0 ? (
                <div className="p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#131c2e] text-xs text-slate-500 dark:text-slate-400 flex items-center justify-between gap-3">
                  <span>Đang chờ dữ liệu danh sách lớp thực tế từ máy chủ API hoặc chưa có lớp mở đăng ký mới.</span>
                  <button
                    type="button"
                    onClick={loadStudentProgressAndRecs}
                    className="px-3 py-1.5 rounded-lg bg-slate-100 dark:bg-slate-800 font-bold text-slate-700 dark:text-slate-200"
                  >
                    Tải lại
                  </button>
                </div>
              ) : (
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                {availableClasses
                  .filter((c: any) => !globalSearch.trim() || `${c.name} ${c.code} ${c.teacher_name || ""}`.toLowerCase().includes(globalSearch.trim().toLowerCase()))
                  .map((cls: any) => {
                  const isCurrent = cls.code === student.class;
                  const enrolled = Number(cls.enrolled_count ?? 8);
                  const maxCap = Number(cls.max_students ?? 8);
                  const remaining = Math.max(0, Number(cls.available_seats ?? maxCap - enrolled));
                  const isFull = remaining <= 0 || Boolean(cls.is_full);
                  const scheduleText =
                    cls.schedule_summary ||
                    (cls.code === "IELTS-5565-A"
                      ? "Thứ Hai • Thứ Tư • Thứ Sáu (19:00–21:00)"
                      : "Thứ Ba • Thứ Năm • Chủ Nhật (19:00–21:00)");
                  return (
                    <div
                      key={cls.id || cls.code}
                      className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-6 space-y-4 shadow-2xs"
                    >
                      <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3 gap-2">
                        <div>
                          <h4 className="font-bold text-slate-900 dark:text-slate-50 text-sm">
                            {cls.name} ({cls.code})
                          </h4>
                          <p className="text-xs text-slate-500 dark:text-slate-400">
                            Giảng viên: <strong>{cls.teacher_name || (cls.code.includes("B") ? "Cô Nguyễn Thu Trang" : "Thầy Trần Gia Huy")}</strong>
                          </p>
                        </div>
                        <StatusBadge
                          status={isCurrent ? "ĐANG THEO HỌC" : isFull ? `ĐẦY LỚP (${enrolled}/${maxCap})` : `CÒN ${remaining} CHỖ`}
                          variant={isCurrent ? "info" : isFull ? "warning" : "success"}
                          size="sm"
                        />
                      </div>

                      <div className="space-y-2 text-xs text-slate-600 dark:text-slate-300">
                        <p>
                          • Kỹ năng đào tạo:{" "}
                          <strong className="text-blue-700 dark:text-blue-300">
                            {(cls.skills_taught || ["Listening", "Reading", "Writing", "Speaking"]).join(" • ")} (Đủ 4 kỹ năng)
                          </strong>
                        </p>
                        <p>
                          • Thời khóa biểu cố định: <strong>{scheduleText}</strong>
                        </p>
                        <p>
                          • Sĩ số thực tế: <strong>{enrolled} / {maxCap} học viên</strong> (Trần tối đa 8 học viên)
                        </p>
                      </div>

                      <div className="pt-2">
                        {isCurrent ? (
                          <div className="w-full py-2.5 px-4 rounded-xl text-xs font-bold bg-emerald-50 dark:bg-emerald-950/40 text-emerald-800 dark:text-emerald-300 border border-emerald-200 dark:border-emerald-800 text-center">
                            ✓ Bạn đang thuộc danh sách chính thức của lớp này
                          </div>
                        ) : !isFull ? (
                          <button
                            onClick={() => handleReserveSeat(cls.code, cls.id)}
                            className={`w-full py-2.5 px-4 rounded-xl text-xs font-bold transition-all flex items-center justify-center gap-1.5 ${
                              reservedClassId === cls.code
                                ? "bg-emerald-600 text-white shadow-xs"
                                : "bg-blue-600 hover:bg-blue-500 text-white shadow-xs"
                            }`}
                          >
                            {reservedClassId === cls.code ? (
                              <>
                                <CheckCircle className="w-4 h-4" /> Đã Giữ Chỗ (15 Phút)
                              </>
                            ) : (
                              <>
                                <Clock className="w-4 h-4" /> Giữ Chỗ 15 Phút ({remaining} chỗ trống)
                              </>
                            )}
                          </button>
                        ) : (
                          <button
                            onClick={() => handleJoinWaitlist(cls.code, cls.id)}
                            className={`w-full py-2.5 px-4 rounded-xl text-xs font-bold transition-all flex items-center justify-center gap-1.5 ${
                              waitlistStatus[cls.code]
                                ? "bg-slate-200 dark:bg-slate-700 text-slate-700 dark:text-slate-300 cursor-not-allowed"
                                : "bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-800 dark:text-slate-100 border border-slate-300 dark:border-slate-700"
                            }`}
                          >
                            {waitlistStatus[cls.code] ? (
                              <>
                                <CheckCircle className="w-4 h-4 text-emerald-600 dark:text-emerald-400" /> Đã Vào Danh Sách Chờ (Waitlist)
                              </>
                            ) : (
                              <>
                                <Users className="w-4 h-4" /> Đăng Ký Danh Sách Chờ (Lớp 8/8 đã đầy)
                              </>
                            )}
                          </button>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
              )}
            </div>
          </div>
        )}

        {/* ========================================================================= */}
        {/* ========================================================================= */}
        {/* 8. WEEKLY ASSESSMENTS & MOCK EXAMS (Replaces Onboarding Placement Test) */}
        {/* ========================================================================= */}
        {activeTab === "weekly_assessment" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Đánh Giá Định Kỳ & Bài Tập Tuần (Weekly Assessments)"
              subtitle={`Lộ trình đào tạo chuẩn Cambridge • Lớp ${student.class || "Chưa xếp lớp"} • Giảng viên phụ trách: ${student.teacher || "Chưa phân công"}`}
              breadcrumbs={[{ label: "Student Center" }, { label: "Đánh giá tuần" }]}
              actions={
                <Link
                  href="/placement"
                  className="px-4 py-2 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 rounded-xl text-xs font-semibold transition flex items-center gap-1.5 border border-slate-200 dark:border-slate-800"
                >
                  <Sparkles className="w-3.5 h-3.5 text-blue-600 dark:text-blue-400" />
                  <span>Bài Test Chẩn Đoán 30M Ban Đầu</span>
                </Link>
              }
            />

            {/* Teacher Classroom Authority Banner */}
            <div className="p-4 rounded-xl bg-purple-50 dark:bg-purple-950/40 border border-purple-200 dark:border-purple-800/80 text-xs text-purple-950 dark:text-purple-200 flex items-start gap-3">
              <FileCheck className="w-5 h-5 text-purple-600 dark:text-purple-400 shrink-0 mt-0.5" />
              <div className="space-y-1">
                <p className="font-bold text-purple-900 dark:text-purple-200">
                  Bài tập trên lớp (Teacher-Led Classroom):
                </p>
                <p className="text-slate-700 dark:text-slate-200 leading-relaxed">
                  Giảng viên giao bài, theo dõi tiến độ và trực tiếp đánh giá kết quả trong môi trường lớp học.
                </p>
                <p className="text-slate-500 dark:text-slate-400 text-[11px]">
                  (Nhiệm vụ và điểm số do Giảng viên trực tiếp phê duyệt, không tự động chuyển thành bài tập trong Phòng học AI).
                </p>
              </div>
            </div>

            {/* Academic Milestones Overview */}
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <div className="bg-white dark:bg-[#131c2e] p-5 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-2xs space-y-1">
                <span className="text-[10px] font-bold text-slate-400 dark:text-slate-400 uppercase tracking-wider">Khóa Học Đã Ghi Danh</span>
                <p className="text-base font-extrabold text-slate-900 dark:text-slate-50">
                  {student.class ? "Lớp Hybrid IELTS (4 Kỹ Năng)" : "Chưa ghi danh khóa học"}
                </p>
                <p className="text-xs text-blue-600 dark:text-blue-400 font-semibold">
                  {student.class ? `Lớp ${student.class} • Sĩ số trần 8/8` : "Chưa xếp lớp"}
                </p>
              </div>

              <div className="bg-white dark:bg-[#131c2e] p-5 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-2xs space-y-1">
                <span className="text-[10px] font-bold text-slate-400 dark:text-slate-400 uppercase tracking-wider">Tiến Độ Chuyên Cần</span>
                <p className="text-base font-extrabold text-slate-900 dark:text-slate-50">
                  {student.class ? "Đang theo học" : "Chưa có buổi học"}
                </p>
                <p className="text-xs text-emerald-600 dark:text-emerald-400 font-semibold">Chuyên cần: {student.attendanceRate}</p>
              </div>

              <div className="bg-white dark:bg-[#131c2e] p-5 rounded-2xl border border-slate-200 dark:border-slate-800 shadow-2xs space-y-1">
                <span className="text-[10px] font-bold text-slate-400 dark:text-slate-400 uppercase tracking-wider">Mục Tiêu & Dự Kiến</span>
                <p className="text-base font-extrabold text-slate-900 dark:text-slate-50">
                  {student.targetBand != null ? `Band ${student.targetBand}` : "Chưa thiết lập"}
                </p>
                <p className="text-xs text-slate-500 dark:text-slate-400">
                  Thi chính thức: {student.targetExamDate || "Chưa đặt lịch"}
                </p>
              </div>
            </div>

            {/* Weekly Assessment Progression Table */}
            <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-6 shadow-2xs space-y-4">
              <div className="flex items-center justify-between pb-3 border-b border-slate-100 dark:border-slate-800">
                <h3 className="text-sm font-extrabold text-slate-900 dark:text-slate-50">
                  Bảng Theo Dõi Bài Tập Tuần & Kỳ Thi Thử Định Kỳ (12 Tuần)
                </h3>
                <span className="text-xs text-slate-500 dark:text-slate-400">Giảng viên chấm chữa trực tiếp</span>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-xs text-left">
                  <thead className="bg-slate-50 dark:bg-slate-900/60 text-slate-500 dark:text-slate-400 uppercase tracking-wider border-b border-slate-200 dark:border-slate-800">
                    <tr>
                      <th className="py-2.5 px-3 font-bold">Tuần</th>
                      <th className="py-2.5 px-3 font-bold">Nội Dung Đánh Giá</th>
                      <th className="py-2.5 px-3 font-bold">Kỹ Năng</th>
                      <th className="py-2.5 px-3 font-bold">Trạng Thái</th>
                      <th className="py-2.5 px-3 font-bold">Điểm Số</th>
                      <th className="py-2.5 px-3 font-bold">Nhận Xét Của Giảng Viên</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-slate-100 dark:divide-slate-800">
                    {submissionsList.length === 0 ? (
                      <tr>
                        <td colSpan={6} className="py-6 px-3 text-center text-slate-500 dark:text-slate-400">
                          Chưa có bài nộp đánh giá định kỳ nào được ghi nhận trên hệ thống. Hãy hoàn thành bài tập tuần hoặc luyện tập trong Phòng học AI để bắt đầu tích lũy hồ sơ năng lực.
                        </td>
                      </tr>
                    ) : (
                      submissionsList
                        .filter((sub) => {
                          const q = globalSearch.trim().toLowerCase();
                          if (!q) return true;
                          return `${sub.title} ${sub.feedback} ${sub.status}`.toLowerCase().includes(q);
                        })
                        .map((sub) => (
                          <tr key={sub.id} className="hover:bg-slate-50/60 dark:hover:bg-slate-800/50">
                            <td className="py-3 px-3 font-bold text-slate-900 dark:text-slate-50">Tuần {sub.week}</td>
                            <td className="py-3 px-3 font-medium text-slate-800 dark:text-slate-100">{sub.title}</td>
                            <td className="py-3 px-3">
                              <span className="px-2 py-0.5 rounded bg-blue-50 dark:bg-blue-950/40 text-blue-700 dark:text-blue-300 font-bold">
                                IELTS 4 Kỹ Năng
                              </span>
                            </td>
                            <td className="py-3 px-3">
                              <StatusBadge status={sub.status || "SUBMITTED"} size="sm" />
                            </td>
                            <td className="py-3 px-3 font-bold text-slate-900 dark:text-slate-50">
                              {sub.overallBand != null ? `Band ${sub.overallBand}` : "Chưa chấm"}
                            </td>
                            <td className="py-3 px-3 text-slate-600 dark:text-slate-300">{sub.feedback}</td>
                          </tr>
                        ))
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          </div>
        )}

        {/* ========================================================================= */}
        {/* MODAL: CLASS TRANSFER REQUEST */}
        {/* ========================================================================= */}
        {/* ========================================================================= */}
        {/* 9. HỒ SƠ CÁ NHÂN & TRẠNG THÁI GHI DANH KHÓA HỌC (Rule 4 — Replaces Sidebar Orders Tab) */}
        {/* ========================================================================= */}
        {activeTab === "profile" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Hồ Sơ Cá Nhân & Trạng Thái Ghi Danh Khóa Học"
              subtitle="Quản lý thông tin học viên, mục tiêu IELTS, lớp học đang theo học và tra cứu trạng thái kích hoạt khóa học khi cần."
              breadcrumbs={[{ label: "Student Center" }, { label: "Hồ sơ cá nhân" }]}
              actions={
                <button
                  type="button"
                  onClick={loadStudentOrders}
                  className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-bold bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  Làm mới trạng thái
                </button>
              }
            />

            {/* Personal Academic Profile Card + Goal Editor */}
            <div className="bg-white dark:bg-[#131c2e] border border-slate-200 dark:border-slate-800 rounded-2xl p-6 shadow-2xs space-y-4 text-xs">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Thông Tin Học Viên</span>
                  <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 space-y-1.5">
                    <div>Họ và tên: <strong className="text-slate-900 dark:text-white">{student.name || user?.fullName || "Học viên"}</strong></div>
                    <div>Email đăng nhập: <strong className="font-mono text-blue-700 dark:text-blue-300">{user?.email || "student@zimweb.vn"}</strong></div>
                    <div>Mã định danh lớp: <strong className="font-mono">{student.code || "—"}</strong></div>
                    <div>Ngày thi IELTS mục tiêu: <strong>{student.targetExamDate || "Chưa đặt lịch"}</strong></div>
                  </div>
                </div>
                <div className="space-y-2">
                  <span className="text-[11px] font-bold uppercase tracking-wider text-slate-400">Khóa Học & Lớp Đang Ghi Danh</span>
                  <div className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 space-y-1.5">
                    <div>Khóa học chính thức: <strong className="text-slate-900 dark:text-white">{student.class ? "Khóa IELTS Hybrid (4 Kỹ Năng)" : "Chưa ghi danh"}</strong></div>
                    <div>Lớp 4 kỹ năng: <strong className="text-emerald-700 dark:text-emerald-400">{student.class || "Chưa xếp lớp"}</strong> ({student.teacher || "Chưa phân công"})</div>
                    <div>Trình độ & Mục tiêu: <strong>{student.currentBand != null ? `Band ${student.currentBand}` : "Chưa kiểm tra"}{student.targetBand != null ? ` → Band ${student.targetBand}` : ""}</strong></div>
                    <div>Tỷ lệ chuyên cần: <strong>{student.attendanceRate}</strong></div>
                  </div>
                </div>
              </div>

              <div className="pt-2 border-t border-slate-100 dark:border-slate-800">
                <button
                  type="button"
                  onClick={() => setShowGoalEditor((v) => !v)}
                  className="px-3.5 py-2 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 font-bold text-slate-800 dark:text-slate-100"
                >
                  {showGoalEditor ? "Đóng chỉnh sửa mục tiêu" : "Cập nhật mục tiêu IELTS cá nhân"}
                </button>
                {showGoalEditor && (
                  <form onSubmit={handleSaveLearningGoals} className="mt-3 p-4 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 grid grid-cols-1 sm:grid-cols-4 gap-3 items-end">
                    <div>
                      <label className="block font-bold mb-1 text-slate-700 dark:text-slate-200">Band mục tiêu</label>
                      <select
                        value={goalTargetBand}
                        onChange={(e) => setGoalTargetBand(e.target.value)}
                        className="w-full px-3 py-2 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900"
                      >
                        {["5.5", "6.0", "6.5", "7.0", "7.5", "8.0", "8.5"].map((b) => (
                          <option key={b} value={b}>Band {b}</option>
                        ))}
                      </select>
                    </div>
                    <div>
                      <label className="block font-bold mb-1 text-slate-700 dark:text-slate-200">Ngày thi dự kiến</label>
                      <input
                        type="date"
                        value={goalExamDate}
                        onChange={(e) => setGoalExamDate(e.target.value)}
                        className="w-full px-3 py-2 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900"
                      />
                    </div>
                    <div>
                      <label className="block font-bold mb-1 text-slate-700 dark:text-slate-200">Nhịp độ học</label>
                      <select
                        value={goalPace}
                        onChange={(e) => setGoalPace(e.target.value as any)}
                        className="w-full px-3 py-2 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900"
                      >
                        <option value="RELAXED">Thoải mái (Relaxed)</option>
                        <option value="STANDARD">Tiêu chuẩn (Standard)</option>
                        <option value="INTENSIVE">Cấp tốc (Intensive)</option>
                      </select>
                    </div>
                    <button
                      type="submit"
                      disabled={savingGoals}
                      className="px-4 py-2 rounded-lg bg-blue-600 hover:bg-blue-500 text-white font-bold disabled:opacity-50"
                    >
                      {savingGoals ? "Đang lưu..." : "Lưu mục tiêu"}
                    </button>
                  </form>
                )}
              </div>
            </div>

            {/* Course Registration & Payment Status Section inside Personal Profile */}
            <div className="bg-white dark:bg-[#131c2e] border border-slate-200 dark:border-slate-800 rounded-2xl p-6 shadow-2xs space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
                <div>
                  <h3 className="text-sm font-bold text-slate-900 dark:text-slate-50">
                    Trạng Thái Ghi Danh & Xác Nhận Khóa Học
                  </h3>
                  <p className="text-xs text-slate-500 dark:text-slate-400">
                    Hiển thị các khóa học bạn đã đăng ký và trạng thái kích hoạt tài khoản học tập.
                  </p>
                </div>
                <Link
                  href="/courses"
                  className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold bg-blue-600 hover:bg-blue-500 text-white"
                >
                  Xem danh mục khóa học
                </Link>
              </div>

              {ordersError && (
                <div className="p-4 rounded-xl bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 text-xs text-rose-700 dark:text-rose-300 flex items-center justify-between">
                  <span>{ordersError}</span>
                  <button type="button" onClick={loadStudentOrders} className="font-bold underline">
                    Thử lại
                  </button>
                </div>
              )}

              {ordersLoading ? (
                <div className="p-6 text-center text-xs text-slate-500">Đang tải lịch sử ghi danh khóa học...</div>
              ) : studentOrders.length === 0 ? (
                <div className="p-5 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 text-xs text-slate-600 dark:text-slate-300 flex flex-wrap items-center justify-between gap-3">
                  <span>
                    {student.class
                      ? `Lộ trình hiện tại của bạn (${student.class}) đã được kích hoạt. Bạn chưa có đơn đăng ký khóa học bổ sung nào đang chờ xử lý.`
                      : "Bạn chưa có đơn đăng ký khóa học nào đang chờ xử lý."}
                  </span>
                  <StatusBadge status={student.class ? "COURSE_ACTIVE" : "NO_ORDERS"} variant={student.class ? "success" : "neutral"} size="sm" />
                </div>
              ) : (
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {studentOrders.map((ord) => (
                    <div
                      key={ord.id}
                      className="bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 rounded-xl p-4 space-y-2.5"
                    >
                      <div className="flex items-center justify-between">
                        <span className="font-mono text-xs font-bold text-slate-900 dark:text-white">{ord.order_code}</span>
                        <StatusBadge
                          status={ord.payment_status}
                          variant={
                            ord.payment_status === "PAID"
                              ? "success"
                              : ord.payment_status === "FAILED" ||
                                ord.payment_status === "PAYMENT_FAILED" ||
                                ord.payment_status === "CANCELLED" ||
                                ord.payment_status === "EXPIRED"
                              ? "danger"
                              : "warning"
                          }
                          size="sm"
                        />
                      </div>
                      <div className="text-xs text-slate-600 dark:text-slate-300 space-y-1">
                        <div>Hình thức học: <strong>{ord.learning_mode}</strong></div>
                        <div>
                          Học phí ghi nhận:{" "}
                          <strong className="font-mono text-blue-700 dark:text-blue-300">
                            {Number(ord.net_amount || 0).toLocaleString("vi-VN")} đ
                          </strong>
                        </div>
                        <div className="text-[11px] text-slate-400">
                          Ngày tạo: {ord.created_at ? new Date(ord.created_at).toLocaleString("vi-VN") : "—"}
                        </div>
                      </div>
                      {(ord.payment_status === "PENDING" ||
                        ord.payment_status === "PENDING_MANUAL" ||
                        ord.payment_status === "AWAITING_PAYMENT") && (
                        <div className="p-2.5 rounded-lg bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 text-[11px] text-amber-800 dark:text-amber-300">
                          Chờ xác nhận thanh toán Techcombank `19036888666888` — Nội dung: <strong className="font-mono">{ord.order_code}</strong>. Khóa học trả phí chỉ được kích hoạt sau khi giao dịch được xác minh hợp lệ.
                        </div>
                      )}
                    </div>
                  ))}
                </div>
              )}
            </div>
          </div>
        )}

        <ModalDialog
          isOpen={isTransferModalOpen}
          onClose={() => setIsTransferModalOpen(false)}
          title="Gửi Yêu Cầu Chuyển Lớp Đến Quản Trị Viên"
          subtitle="Admin sẽ xem xét độ khả dụng và sĩ số trần (8/8) trước khi phê duyệt."
          maxWidth="md"
        >
          <form onSubmit={handleTransferRequestSubmit} className="space-y-3.5 text-xs">
            <div className="p-3 bg-blue-50 dark:bg-blue-950/40 rounded-xl border border-blue-200 dark:border-blue-800/80 text-blue-900 dark:text-blue-200">
              Lớp hiện tại của bạn: <strong>{student.class || "Chưa xếp lớp"}</strong> ({student.teacher || "Chưa phân công"})
            </div>

            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Chọn Lớp Muốn Chuyển Đến:</label>
              <select
                value={transferTargetClass}
                onChange={(e) => setTransferTargetClass(e.target.value)}
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
              >
                {availableClasses.filter((c: any) => c.code !== student.class).length > 0 ? (
                  availableClasses
                    .filter((c: any) => c.code !== student.class)
                    .map((c: any) => (
                      <option key={c.id || c.code} value={c.code}>
                        {c.code} — {c.schedule_summary || c.name} ({c.teacher_name || "Giảng viên ZIM"})
                      </option>
                    ))
                ) : (
                  <option value={transferTargetClass}>
                    Chưa có lớp khả dụng khác để chuyển ca trực tuyến
                  </option>
                )}
              </select>
            </div>

            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Lý Do Đề Xuất Chuyển Lớp:</label>
              <textarea
                rows={3}
                value={transferReasonInput}
                onChange={(e) => setTransferReasonInput(e.target.value)}
                placeholder="Nêu lý do thay đổi lịch trình hoặc nhu cầu học tập..."
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                required
              />
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setIsTransferModalOpen(false)}
                className="px-4 py-2 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 rounded-xl font-bold text-xs"
              >
                Hủy
              </button>
              <button
                type="submit"
                disabled={transferSubmitted}
                className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl font-bold text-xs shadow-xs flex items-center gap-1.5 disabled:opacity-50"
              >
                <Send className="w-3.5 h-3.5" />
                {transferSubmitted ? "Đang gửi..." : "Gửi Đơn Chuyển Lớp"}
              </button>
            </div>
          </form>
        </ModalDialog>
        <PortalAgentLauncher
          agents={[
            { agentId: "ielts_tutor_agent", label: "Gia sư IELTS AI" },
            { agentId: "learning_coach_agent", label: "Cố vấn Lộ trình AI" },
          ]}
          contextPayload={{
            active_tab: activeTab,
            active_ai_skill: activeAiSkill,
            class_code: student.class,
            current_band: student.currentBand,
            target_band: student.targetBand,
          }}
        />
      </AppShell>
  );
}
