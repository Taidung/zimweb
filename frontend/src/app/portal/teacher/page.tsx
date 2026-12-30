"use client";

import React, { useState, useEffect } from "react";
import AuthGuard from "@/components/AuthGuard";
import { useAuth } from "@/context/AuthContext";
import { formatTimetable } from "@/lib/timetable";
import {
  fetchTeacherClassesData,
  fetchTeacherClassIntelligence,
  fetchActionableRecommendations,
  transitionActionableRecommendation,
  recordTeacherAttendance,
  saveLessonPlan,
  generateAILessonPlanDraft,
  returnSubmissionForRevision,
  addTeacherNotes,
  fetchTeacherClassInterventions,
  submitTeacherOfficialGrade,
} from "@/lib/data-service";
import { AppShell } from "@/components/ui/AppShell";
import { NavGroup } from "@/components/ui/RoleSidebar";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatCard } from "@/components/ui/StatCard";
import { DataTable } from "@/components/ui/DataTable";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { ModalDialog } from "@/components/ui/ModalDialog";
import { PortalAgentLauncher } from "@/components/PortalAgentLauncher";
import { TeacherQuadrantSummary, TeacherQuadrantItem } from "@/features/teacher/TeacherQuadrantSummary";
import { DegradedPersistenceBanner } from "@/features/portals/DegradedPersistenceBanner";
import {
  LayoutDashboard,
  CheckCircle,
  Clock,
  Edit3,
  GraduationCap,
  Users,
  AlertCircle,
  Calendar,
  BarChart3,
  AlertTriangle,
  Video,
  Award,
  BookOpen,
  Sparkles,
  Loader2,
  RotateCcw,
  Save,
  Plus,
  Send,
  X,
} from "lucide-react";

interface TeacherStudent {
  id: string;
  name: string;
  code: string;
  current: number | null;
  target: number | null;
  weekStatus: string;
  submissionId?: string;
  submissionText?: string;
  submissionStatus?: string;
  aiBand?: number | null;
  criteriaScores?: Record<string, any>;
}

interface TeacherClass {
  id?: string;
  code: string;
  name: string;
  max_students?: number;
  timetable?: any;
  zoomRoom?: string;
  zoomJoinUrl?: string | null;
  teacher: string;
  students: TeacherStudent[];
}

export default function TeacherWorkspace() {
  return (
    <AuthGuard allowedRoles={["teacher"]}>
      <TeacherWorkspaceContent />
    </AuthGuard>
  );
}

function TeacherWorkspaceContent() {
  const { user } = useAuth();
  const [selectedClass, setSelectedClass] = useState<string>("A");
  const [activeTab, setActiveTab] = useState<string>("grading_queue");
  const [activeSubmissionIdx, setActiveSubmissionIdx] = useState<number>(0);
  const [teacherComment, setTeacherComment] = useState("");
  const [overrideScore, setOverrideScore] = useState<number>(6.0);
  const [overrideReason, setOverrideReason] = useState("Giảng viên thẩm định trực tiếp và phê duyệt điểm bài làm.");
  const [savingReview, setSavingReview] = useState(false);
  const [liveClasses, setLiveClasses] = useState<Record<string, TeacherClass>>({});
  const [loadingClasses, setLoadingClasses] = useState(true);
  const [degradedError, setDegradedError] = useState<string | null>(null);
  const [supabaseConnected, setSupabaseConnected] = useState(false);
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
    if (t && ["overview", "academic_intel", "grading_queue", "roster", "attendance", "interventions", "lesson_plan"].includes(t)) {
      setActiveTab(t);
    }
  }, []);

  // Return for Revision Modal State
  const [isRevisionModalOpen, setIsRevisionModalOpen] = useState(false);
  const [revisionReason, setRevisionReason] = useState(
    "Cần phát triển rõ ràng hơn luận điểm phản biện trong thân bài 2 và khắc phục lỗi Câu chưa hoàn chỉnh (Sentence Fragment)."
  );

  // Live Class Intelligence & Actionable AI Recommendations State (Mission 114)
  const [classIntelligence, setClassIntelligence] = useState<any | null>(null);
  const [classRecs, setClassRecs] = useState<any[]>([]);
  const [reviewingRecId, setReviewingRecId] = useState<string | null>(null);

  // Lesson Plan State
  const [lessonPlanLessonId, setLessonPlanLessonId] = useState("les-01");
  const [lessonPlanTitle, setLessonPlanTitle] = useState("Kế hoạch Buổi 1: Nền tảng Ngữ Pháp & Mệnh Đề Phức Trong IELTS Writing");
  const [lessonPlanOutline, setLessonPlanOutline] = useState({
    warmup: "20 phút đầu giờ: Ôn tập sửa lỗi Câu chưa hoàn chỉnh (Sentence Fragment) từ bài nộp thực tế của lớp.",
    mainInstruction: "45 phút: Phân tích cấu trúc mệnh đề quan hệ hạn định và không hạn định; cách biến đổi câu đơn thành câu phức linh hoạt.",
    practice: "35 phút: Học viên thực hành viết 3 câu luận điểm theo chủ đề Giáo dục và nộp trực tiếp để giảng viên thị phạm sửa lỗi.",
    homework: "20 phút: Giảng viên giao bài tập về nhà cho lớp học (Homework); yêu cầu hoàn thành bài viết Task 2 (250 từ) trước 20:00 ngày học kế tiếp để giảng viên chấm chữa."
  });
  const [isGeneratingLessonDraft, setIsGeneratingLessonDraft] = useState(false);
  const [savingLessonPlan, setSavingLessonPlan] = useState(false);

  // Pedagogical Interventions State (loaded dynamically per class)
  const [interventionsList, setInterventionsList] = useState<Array<{ id: string; time: string; studentName: string; type: string; content: string; plan: string }>>([]);
  const [newNoteStudentId, setNewNoteStudentId] = useState("");
  const [newNoteType, setNewNoteType] = useState("ACADEMIC");
  const [newNoteContent, setNewNoteContent] = useState("");
  const [newNotePlan, setNewNotePlan] = useState("");
  const [isAddingNote, setIsAddingNote] = useState(false);
  const [intelLoaded, setIntelLoaded] = useState(false);

  // Attendance state (per-session + Excused absence support)
  const [selectedSession, setSelectedSession] = useState<number>(1);
  const [sessionAttendance, setSessionAttendance] = useState<
    Record<number, Record<string, "PRESENT" | "ABSENT" | "LATE" | "EXCUSED">>
  >({});
  const [savingAttendance, setSavingAttendance] = useState(false);

  const loadClasses = async () => {
    setLoadingClasses(true);
    try {
      const classes = await fetchTeacherClassesData(user?.id);
      if (classes && Object.keys(classes).length > 0) {
        setLiveClasses(classes);
        const keys = Object.keys(classes);
        if (!classes[selectedClass]) {
          setSelectedClass(keys[0]);
        }
        setSupabaseConnected(true);
        setDegradedError(null);
      } else {
        setLiveClasses({});
      }
    } catch (err: any) {
      console.warn("[TEACHER] Could not fetch live classes:", err);
      setDegradedError(err?.message || "Không thể tải danh sách lớp từ máy chủ API.");
    } finally {
      setLoadingClasses(false);
    }
  };

  useEffect(() => {
    if (user?.id) {
      loadClasses();
    }
  }, [user?.id]);

  const currentClass: TeacherClass =
    liveClasses[selectedClass] ||
    Object.values(liveClasses)[0] || {
      id: "",
      code: "—",
      name: loadingClasses ? "Đang tải danh sách lớp..." : "Chưa có lớp học được phân công",
      teacher: user?.fullName || "Giảng viên ZIM WEB",
      students: [],
      timetable: {},
      zoomRoom: "—",
    };

  const loadLiveTeacherIntel = async (classCode: string, classId?: string) => {
    try {
      const [intel, recs, ivRows] = await Promise.all([
        fetchTeacherClassIntelligence(classCode).catch(() => null),
        fetchActionableRecommendations().catch(() => []),
        classId ? fetchTeacherClassInterventions(classId).catch(() => []) : Promise.resolve([]),
      ]);
      if (intel) setClassIntelligence(intel);
      if (Array.isArray(recs)) setClassRecs(recs);
      if (Array.isArray(ivRows)) {
        setInterventionsList(
          ivRows.map((row: any) => ({
            id: String(row.id),
            time: row.created_at ? new Date(row.created_at).toLocaleString("vi-VN") : "Vừa ghi nhận",
            studentName: row.student_name || "Học viên",
            type: row.type || "ACADEMIC",
            content: row.content || "",
            plan: row.plan || "Tiếp tục theo dõi trên lớp.",
          }))
        );
      }
    } catch (err) {
      console.warn("[TEACHER] Intel load warning:", err);
    } finally {
      setIntelLoaded(true);
    }
  };

  useEffect(() => {
    if (currentClass?.code && currentClass.code !== "—") {
      loadLiveTeacherIntel(currentClass.code, currentClass.id);
    }
  }, [currentClass?.code, currentClass?.id]);

  useEffect(() => {
    if (currentClass.students.length > 0 && !currentClass.students.some((s) => s.id === newNoteStudentId)) {
      setNewNoteStudentId(currentClass.students[0].id);
    }
  }, [currentClass.students, newNoteStudentId]);

  const handleTeacherReviewRecommendation = async (
    recId: string,
    decision: "APPROVED" | "REJECTED",
    reason?: string
  ) => {
    setReviewingRecId(recId);
    try {
      await transitionActionableRecommendation(recId, {
        status: decision,
        decisionReason:
          reason ||
          (decision === "APPROVED"
            ? "Giảng viên phụ trách lớp xác nhận đề xuất phù hợp với lộ trình học viên."
            : "Giảng viên từ chối đề xuất để ưu tiên nội dung trọng tâm trên lớp."),
      });
      setClassRecs((prev) =>
        prev.map((r) => (r.id === recId ? { ...r, status: decision } : r))
      );
      setBannerNotice({
        type: "success",
        text:
          decision === "APPROVED"
            ? "Giảng viên đã phê duyệt đề xuất học tập AI cho học viên!"
            : "Đã từ chối đề xuất học tập AI.",
      });
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Không thể cập nhật đề xuất AI." });
    } finally {
      setReviewingRecId(null);
    }
  };

  // Dynamic submissions queue derived exclusively from live cohort students & submissions
  const rawSubmissionsQueue = currentClass.students
    .filter((st) => Boolean(st.submissionId))
    .map((st) => {
      const cs = st.criteriaScores || {};
      const aiOverall: number | null =
        st.aiBand != null ? Number(st.aiBand) : st.current != null ? Number(st.current) : null;
      const toScore = (val: any): number | null => (val != null ? Number(val) : aiOverall);
      return {
        submissionId: st.submissionId as string,
        studentId: st.id,
        studentName: st.name,
        studentCode: st.code,
        task: `Bài nộp lớp ${currentClass.code}`,
        text: st.submissionText || "Học viên đã nộp bài trực tuyến trên hệ thống.",
        aiScores: {
          taskResponse: toScore(cs.task_response ?? cs.taskResponse),
          coherenceCohesion: toScore(cs.coherence_cohesion ?? cs.coherenceCohesion),
          lexicalResource: toScore(cs.lexical_resource ?? cs.lexicalResource),
          grammarAccuracy: toScore(cs.grammar_accuracy ?? cs.grammarAccuracy),
          overall: aiOverall,
        },
        aiFeedback:
          st.weekStatus === "REVIEWED"
            ? "Bài làm đã được Giảng viên phê duyệt trên hệ thống."
            : "Bản chấm sơ bộ AI (PROVISIONAL_AI): Giảng viên giữ quyền quyết định điểm chính thức.",
        provisionalStatus: st.submissionStatus || "PROVISIONAL_AI",
        weekStatus: st.weekStatus,
      };
    });

  const pendingReviewCount = rawSubmissionsQueue.filter((s) => s.weekStatus !== "REVIEWED").length;
  const currentSubmissionsQueue = rawSubmissionsQueue.filter((item) => {
    const q = globalSearch.trim().toLowerCase();
    if (!q) return true;
    return `${item.studentName} ${item.studentCode} ${item.task}`.toLowerCase().includes(q);
  });
  const currentSub =
    currentSubmissionsQueue[Math.min(activeSubmissionIdx, Math.max(0, currentSubmissionsQueue.length - 1))] || null;

  useEffect(() => {
    setActiveSubmissionIdx(0);
  }, [selectedClass]);

  useEffect(() => {
    if (currentSub) {
      setOverrideScore(Number(currentSub.aiScores?.overall ?? 6.0));
      setTeacherComment("");
      setOverrideReason("Giảng viên thẩm định trực tiếp và phê duyệt điểm bài làm.");
    }
  }, [currentSub?.submissionId]);

  // Handlers (strict real persistence — zero silent fake-success catches)
  const handleSaveAttendance = async () => {
    if (!currentClass.id || currentClass.students.length === 0) {
      setBannerNotice({ type: "error", text: "Chưa có dữ liệu lớp học thực tế để lưu điểm danh." });
      return;
    }
    setSavingAttendance(true);
    try {
      const activeMap = sessionAttendance[selectedSession] || {};
      const records = currentClass.students.map((st) => {
        const stVal = (activeMap[st.id] || "PRESENT") as "PRESENT" | "LATE" | "ABSENT" | "EXCUSED";
        return {
          classId: currentClass.id as string,
          studentId: st.id,
          lessonId: `SESSION-${selectedSession}`,
          status: stVal,
          durationMinutes: stVal === "PRESENT" ? 120 : stVal === "LATE" ? 90 : 0,
        };
      });
      await recordTeacherAttendance(records);
      setBannerNotice({
        type: "success",
        text: `Đã lưu biên bản điểm danh Buổi ${selectedSession} (${records.length} học viên) vào Supabase Cloud!`,
      });
    } catch (err: any) {
      setBannerNotice({
        type: "error",
        text: err?.message || "Không thể lưu điểm danh lúc này. Vui lòng kiểm tra kết nối API và thử lại.",
      });
    } finally {
      setSavingAttendance(false);
    }
  };

  const handleApproveScore = async () => {
    if (!currentSub || !currentClass.id) return;
    setSavingReview(true);
    try {
      await submitTeacherOfficialGrade(currentSub.submissionId, {
        studentId: currentSub.studentId,
        classId: currentClass.id,
        approvedBand: overrideScore,
        auditedReason: overrideReason,
        teacherComment,
        originalAiRecommendation: { band: currentSub.aiScores.overall },
      });
      setLiveClasses((prev) => {
        const cls = prev[selectedClass];
        if (!cls) return prev;
        return {
          ...prev,
          [selectedClass]: {
            ...cls,
            students: cls.students.map((st) =>
              st.id === currentSub.studentId
                ? { ...st, weekStatus: "REVIEWED", submissionStatus: "GRADED", aiBand: overrideScore }
                : st
            ),
          },
        };
      });
      setBannerNotice({
        type: "success",
        text: `Đã phê duyệt điểm chính thức Band ${overrideScore} cho học viên ${currentSub.studentName}!`,
      });
    } catch (err: any) {
      setBannerNotice({
        type: "error",
        text: err?.message || "Không thể lưu điểm phê duyệt chính thức. Vui lòng thử lại sau.",
      });
    } finally {
      setSavingReview(false);
    }
  };

  const handleReturnForRevision = async () => {
    if (!currentSub) return;
    try {
      await returnSubmissionForRevision(currentSub.submissionId, revisionReason, {
        taskResponse: currentSub.aiScores.taskResponse,
        grammarAccuracy: currentSub.aiScores.grammarAccuracy,
      });
      setLiveClasses((prev) => {
        const cls = prev[selectedClass];
        if (!cls) return prev;
        return {
          ...prev,
          [selectedClass]: {
            ...cls,
            students: cls.students.map((st) =>
              st.id === currentSub.studentId
                ? { ...st, weekStatus: "REVISION_REQUESTED", submissionStatus: "REVISION_REQUESTED" }
                : st
            ),
          },
        };
      });
      setBannerNotice({
        type: "info",
        text: `Đã gửi yêu cầu học viên ${currentSub.studentName} sửa lại bài: "${revisionReason}"`,
      });
      setIsRevisionModalOpen(false);
    } catch (err: any) {
      setBannerNotice({
        type: "error",
        text: err?.message || "Không thể gửi yêu cầu sửa lại bài lên hệ thống.",
      });
    }
  };

  const handleGenerateAiLessonDraft = async () => {
    setIsGeneratingLessonDraft(true);
    try {
      const res = await generateAILessonPlanDraft(lessonPlanLessonId, "Writing", 6.5, "Complex sentence mastery & Task Response");
      const outline = res?.outline || res?.draft?.outline;
      if (outline) {
        setLessonPlanOutline({
          warmup: outline.warmup || lessonPlanOutline.warmup,
          mainInstruction: outline.mainInstruction || lessonPlanOutline.mainInstruction,
          practice: outline.practice || lessonPlanOutline.practice,
          homework: outline.homework || lessonPlanOutline.homework,
        });
      }
      setBannerNotice({ type: "success", text: "AI đã soạn thảo khung giáo án thành công! Thầy/Cô có thể tinh chỉnh trước khi lưu." });
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Không thể tạo bản nháp giáo án bằng AI lúc này." });
    } finally {
      setIsGeneratingLessonDraft(false);
    }
  };

  const handleSaveLessonPlan = async () => {
    setSavingLessonPlan(true);
    try {
      await saveLessonPlan(lessonPlanLessonId, {
        title: lessonPlanTitle,
        teacherId: user?.id,
        outline: lessonPlanOutline,
        materials: ["Giáo trình giảng dạy IELTS ZIM WEB", "Slide bài giảng Writing Task 2 - ZIM"],
      });
      setBannerNotice({ type: "success", text: "Kế hoạch bài học đã được lưu vào hệ thống đào tạo!" });
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Không thể lưu giáo án lúc này." });
    } finally {
      setSavingLessonPlan(false);
    }
  };

  const handleAddPedagogicalNote = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!newNoteContent.trim() || !newNoteStudentId) return;
    setIsAddingNote(true);
    try {
      const targetStudent = currentClass.students.find((s) => s.id === newNoteStudentId) || currentClass.students[0];
      await addTeacherNotes(newNoteStudentId, newNoteType, newNoteContent, newNotePlan, currentClass.id);
      if (currentClass.id) {
        const latest = await fetchTeacherClassInterventions(currentClass.id).catch(() => null);
        if (Array.isArray(latest)) {
          setInterventionsList(
            latest.map((row: any) => ({
              id: String(row.id),
              time: row.created_at ? new Date(row.created_at).toLocaleString("vi-VN") : "Vừa ghi nhận",
              studentName: row.student_name || targetStudent?.name || "Học viên",
              type: row.type || newNoteType,
              content: row.content || newNoteContent,
              plan: row.plan || newNotePlan || "Tiếp tục theo dõi trong buổi học tiếp theo.",
            }))
          );
        }
      }
      setBannerNotice({ type: "success", text: `Đã lưu can thiệp sư phạm cho học viên ${targetStudent?.name || ""}!` });
      setNewNoteContent("");
      setNewNotePlan("");
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Không thể lưu ghi chú can thiệp sư phạm." });
    } finally {
      setIsAddingNote(false);
    }
  };

  // Sidebar Groups for Teacher
  const sidebarNavGroups: NavGroup[] = [
    {
      groupTitle: "TỔNG QUAN",
      items: [
        { id: "overview", label: "Dashboard Lớp Học", icon: LayoutDashboard },
        { id: "academic_intel", label: "Hồ Sơ Trí Tuệ Học Thuật", icon: BarChart3 },
      ]
    },
    {
      groupTitle: "GIẢNG DẠY & CHẤM ĐIỂM",
      items: [
        { id: "grading_queue", label: "Hàng Đợi Chấm Bài Lớp Học", icon: Edit3, badge: pendingReviewCount, badgeVariant: "amber" },
        { id: "roster", label: "Danh Sách Học Viên", icon: Users, badge: String(currentClass.students.length) },
        { id: "attendance", label: "Điểm Danh Chuyên Cần", icon: Clock },
        { id: "interventions", label: "Can Thiệp Sư Phạm", icon: Award, badge: String(interventionsList.length) },
        { id: "lesson_plan", label: "Kế Hoạch Giảng Dạy & Giáo Án", icon: BookOpen, badge: "Giáo Án", badgeVariant: "blue" },
      ]
    }
  ];

  const rawTeacherName = currentClass.teacher || user?.fullName || "Giảng viên ZIM WEB";
  const teacherDisplayName =
    /^thầy\b|^cô\b|^giảng viên\b/i.test(rawTeacherName.trim())
      ? rawTeacherName
      : rawTeacherName.includes("Thu Trang")
      ? `Cô ${rawTeacherName}`
      : `Thầy ${rawTeacherName}`;

  return (
      <AppShell
        roleTitle="Academic Teaching Center"
        roleBadge={teacherDisplayName.toUpperCase()}
        groups={sidebarNavGroups}
        activeId={activeTab}
        onSelect={handleSelectTab}
        userName={teacherDisplayName}
        userEmail={user?.email || "teacher@zimweb.vn"}
        avatarLetter={(rawTeacherName.trim().split(" ").pop()?.[0] || "G").toUpperCase()}
        isConnected={supabaseConnected}
        searchValue={globalSearch}
        onSearchChange={setGlobalSearch}
        searchPlaceholder="Tìm kiếm học viên, bài nộp, buổi học..."
      >
        <DegradedPersistenceBanner
          visible={Boolean(degradedError)}
          message={degradedError || undefined}
          onRetry={loadClasses}
        />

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

        {/* Top Class Switcher Bar (strictly renders teacher's own owned cohorts) */}
        <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-3 sm:p-4 shadow-2xs flex flex-col sm:flex-row sm:items-center justify-between gap-3 mb-6">
          <div className="flex items-center gap-2 flex-wrap">
            <span className="text-xs font-semibold text-slate-500 dark:text-slate-400">Đang điều hành lớp:</span>
            <div className="flex items-center gap-1.5 p-1 bg-slate-100 dark:bg-slate-800 rounded-xl flex-wrap">
              {Object.keys(liveClasses).length === 0 ? (
                <span className="px-3 py-1.5 text-xs font-semibold text-slate-500">
                  {loadingClasses ? "Đang tải lớp học..." : "Chưa có lớp được phân công"}
                </span>
              ) : (
                Object.entries(liveClasses).map(([key, cls]) => (
                  <button
                    key={key}
                    type="button"
                    onClick={() => {
                      setSelectedClass(key);
                      setActiveSubmissionIdx(0);
                    }}
                    className={`px-3 py-1.5 rounded-lg text-xs font-bold transition-all ${
                      selectedClass === key
                        ? "bg-blue-600 text-white shadow-xs"
                        : "text-slate-600 dark:text-slate-300 hover:text-slate-900 dark:hover:text-white"
                    }`}
                  >
                    {cls.code} ({cls.teacher} • {cls.students.length} HV)
                  </button>
                ))
              )}
            </div>
          </div>

          <div className="flex items-center gap-3 text-xs text-slate-500 dark:text-slate-400">
            <span className="flex items-center gap-1.5">
              <Calendar className="w-3.5 h-3.5 text-blue-600 dark:text-blue-400" />
              {(() => {
                const tt = currentClass.timetable;
                return formatTimetable(tt, "Theo lịch khai giảng lớp");
              })()}
            </span>
            <span className="hidden sm:inline">•</span>
            <span className="font-mono text-purple-700 dark:text-purple-300 font-semibold flex items-center gap-1">
              <Video className="w-3.5 h-3.5" />
              {currentClass.zoomRoom || `zoom-${String(currentClass.code || "live").toLowerCase()}`}
            </span>
          </div>
        </div>

        {/* ========================================================================= */}
        {/* 1. GRADING QUEUE & AI REVIEW WORKSPACE */}
        {/* ========================================================================= */}
        {activeTab === "grading_queue" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title={`Hàng Đợi Chấm Bài & Phê Duyệt AI — ${currentClass.name}`}
              subtitle="Quy trình thẩm định song song: AI phân tích sơ bộ 4 tiêu chí IELTS. Giảng viên giữ quyền tối cao phê duyệt hoặc yêu cầu học viên sửa lại."
              breadcrumbs={[{ label: "Teacher Center" }, { label: "Hàng đợi chấm bài" }]}
              badge={<span className="text-xs font-mono font-bold px-2.5 py-0.5 rounded-full bg-amber-50 dark:bg-amber-950/40 text-amber-800 dark:text-amber-300 border border-amber-200 dark:border-amber-800/80">{pendingReviewCount} Bài Chờ Thẩm Định</span>}
            />

            <div className="grid grid-cols-1 lg:grid-cols-12 gap-6 items-start">
              {/* Left Column: Submissions Queue List (5 cols) */}
              <div className="lg:col-span-5 bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-4 sm:p-5 shadow-2xs space-y-3">
                <div className="flex items-center justify-between pb-3 border-b border-slate-100 dark:border-slate-800">
                  <h3 className="text-sm font-bold text-slate-900 dark:text-slate-50 flex items-center gap-2">
                    <Edit3 className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                    Bài Nộp Của Lớp ({currentSubmissionsQueue.length})
                  </h3>
                  <span className="text-[11px] font-mono text-slate-400 dark:text-slate-400">{currentClass.code}</span>
                </div>

                <div className="space-y-2">
                  {currentSubmissionsQueue.length === 0 ? (
                    <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 text-xs text-slate-500 dark:text-slate-400">
                      Chưa có bài nộp nào trong lớp {currentClass.code} phù hợp điều kiện tìm kiếm.
                    </div>
                  ) : (
                    currentSubmissionsQueue.map((item, idx) => {
                      const isSelected = idx === activeSubmissionIdx;
                      return (
                        <div
                          key={item.submissionId || idx}
                          onClick={() => setActiveSubmissionIdx(idx)}
                          className={`p-3.5 rounded-xl border text-xs cursor-pointer transition-all ${
                            isSelected
                              ? "bg-blue-50/70 dark:bg-blue-950/50 border-blue-400 dark:border-blue-500 shadow-xs"
                              : "bg-white dark:bg-[#131c2e] border-slate-200 dark:border-slate-800 hover:border-slate-300 dark:hover:border-slate-700 hover:bg-slate-50/60 dark:hover:bg-slate-800/50"
                          }`}
                        >
                          <div className="flex items-center justify-between mb-1.5">
                            <div className="flex items-center gap-2">
                              <span className="w-6 h-6 rounded-md bg-blue-100 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 font-bold flex items-center justify-center text-[10px]">
                                {item.studentCode}
                              </span>
                              <strong className="text-slate-900 dark:text-slate-50 text-xs">{item.studentName}</strong>
                            </div>
                            <StatusBadge status={item.weekStatus === "REVIEWED" ? "TEACHER_GRADED" : item.provisionalStatus} size="sm" />
                          </div>

                          <p className="text-[11px] text-slate-600 dark:text-slate-300 font-medium truncate mb-2">
                            {item.task}
                          </p>

                          <div className="flex items-center justify-between text-[11px] pt-1.5 border-t border-slate-100 dark:border-slate-800">
                            <span className="text-slate-400 dark:text-slate-400">AI sơ bộ:</span>
                            <span className="font-mono font-bold text-blue-700 dark:text-blue-300">Band {item.aiScores.overall}</span>
                          </div>
                        </div>
                      );
                    })
                  )}
                </div>
              </div>

              {/* Right Column: Detailed Evaluation & Override Panel (7 cols) */}
              <div className="lg:col-span-7 bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 sm:p-6 shadow-2xs space-y-6">
                {!currentSub ? (
                  <div className="p-8 text-center text-xs text-slate-500 dark:text-slate-400">
                    Chưa có bài nộp lớp học nào cần Giảng viên thẩm định lúc này.
                  </div>
                ) : (
                  <>
                {/* Submission Header */}
                <div className="border-b border-slate-100 dark:border-slate-800 pb-4 space-y-2">
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2">
                    <div>
                      <h3 className="text-base font-bold text-slate-900 dark:text-slate-50 flex items-center gap-2">
                        {currentSub.studentName} ({currentSub.studentCode})
                        <span className="text-xs font-normal text-slate-500 dark:text-slate-400">• {currentSub.task}</span>
                      </h3>
                      <p className="text-xs text-slate-500 dark:text-slate-400 font-mono">Mã bài nộp: {currentSub.submissionId}</p>
                    </div>
                    <div className="text-right">
                      <span className="text-[10px] uppercase text-slate-400 dark:text-slate-400 font-semibold block">Điểm AI Đề Xuất</span>
                      <span className="text-2xl font-black text-blue-600 dark:text-blue-400 font-mono">
                        {currentSub.aiScores.overall != null ? `Band ${currentSub.aiScores.overall}` : "Chưa chấm AI"}
                      </span>
                    </div>
                  </div>
                </div>

                {/* Student Essay / Transcript View */}
                <div className="space-y-2">
                  <span className="text-xs font-bold text-slate-700 dark:text-slate-200 uppercase tracking-wider block">
                    Nội Dung Bài Làm Học Viên:
                  </span>
                  <div className="p-4 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200 dark:border-slate-800 text-xs sm:text-sm text-slate-800 dark:text-slate-100 leading-relaxed font-serif max-h-48 overflow-y-auto">
                    {currentSub.text}
                  </div>
                </div>

                {/* 4 Rubrics Breakdown */}
                <div className="space-y-3">
                  <span className="text-xs font-bold text-slate-700 dark:text-slate-200 uppercase tracking-wider block">
                    Phân Rã 4 Tiêu Chí IELTS Chuẩn Hóa:
                  </span>
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-2.5">
                    <div className="p-3 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200/80 dark:border-slate-800 text-center">
                      <span className="text-[10px] text-slate-500 dark:text-slate-400 uppercase block font-semibold">Task Response</span>
                      <strong className="text-base font-black text-slate-900 dark:text-slate-50">{currentSub.aiScores.taskResponse ?? "—"}</strong>
                    </div>
                    <div className="p-3 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200/80 dark:border-slate-800 text-center">
                      <span className="text-[10px] text-slate-500 dark:text-slate-400 uppercase block font-semibold">Coherence</span>
                      <strong className="text-base font-black text-slate-900 dark:text-slate-50">{currentSub.aiScores.coherenceCohesion ?? "—"}</strong>
                    </div>
                    <div className="p-3 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200/80 dark:border-slate-800 text-center">
                      <span className="text-[10px] text-slate-500 dark:text-slate-400 uppercase block font-semibold">Lexical</span>
                      <strong className="text-base font-black text-slate-900 dark:text-slate-50">{currentSub.aiScores.lexicalResource ?? "—"}</strong>
                    </div>
                    <div className="p-3 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200/80 dark:border-slate-800 text-center">
                      <span className="text-[10px] text-slate-500 dark:text-slate-400 uppercase block font-semibold">Grammar</span>
                      <strong className="text-base font-black text-slate-900 dark:text-slate-50">{currentSub.aiScores.grammarAccuracy ?? "—"}</strong>
                    </div>
                  </div>

                  <div className="p-3 bg-blue-50/60 dark:bg-blue-950/40 rounded-xl border border-blue-200/80 dark:border-blue-800/80 text-xs text-blue-900 dark:text-blue-200">
                    <strong className="block mb-0.5">Nhận xét từ AI Tutor:</strong>
                    {currentSub.aiFeedback}
                  </div>
                </div>

                {/* Teacher Decision & Override Interface */}
                <div className="pt-4 border-t border-slate-200 dark:border-slate-800 space-y-4">
                  <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                    <div className="space-y-1">
                      <label className="text-xs font-bold text-slate-700 dark:text-slate-200 block">
                        Phê Duyệt / Ghi Đè Điểm Overall:
                      </label>
                      <select
                        value={overrideScore}
                        onChange={(e) => setOverrideScore(parseFloat(e.target.value))}
                        className="w-full py-2 px-3 text-xs bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 rounded-xl font-bold text-blue-700 dark:text-blue-300 focus:outline-hidden focus:ring-2 focus:ring-blue-500/20"
                      >
                        {[4.0, 4.5, 5.0, 5.5, 6.0, 6.5, 7.0, 7.5, 8.0, 8.5, 9.0].map((bandVal) => (
                          <option key={bandVal} value={bandVal}>
                            Band {bandVal.toFixed(1)}
                          </option>
                        ))}
                      </select>
                    </div>

                    <div className="space-y-1">
                      <label className="text-xs font-bold text-slate-700 dark:text-slate-200 block">
                        Lý Do Can Thiệp Sư Phạm:
                      </label>
                      <input
                        type="text"
                        value={overrideReason}
                        onChange={(e) => setOverrideReason(e.target.value)}
                        placeholder="Ghi rõ lý do sư phạm..."
                        className="w-full py-2 px-3 text-xs bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 rounded-xl text-slate-800 dark:text-slate-100 focus:outline-hidden focus:ring-2 focus:ring-blue-500/20"
                      />
                    </div>
                  </div>

                  <div className="space-y-1">
                    <label className="text-xs font-bold text-slate-700 dark:text-slate-200 block">
                      Lời Khuyên & Nhận Xét Của Giảng Viên:
                    </label>
                    <textarea
                      rows={3}
                      value={teacherComment}
                      onChange={(e) => setTeacherComment(e.target.value)}
                      placeholder="Viết hướng dẫn chỉnh sửa ngữ pháp hoặc phản biện luận điểm gửi trực tiếp vào Sổ tay lỗi sai của học viên..."
                      className="w-full p-3 text-xs bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 rounded-xl text-slate-800 dark:text-slate-100 focus:outline-hidden focus:ring-2 focus:ring-blue-500/20 leading-relaxed"
                    />
                  </div>

                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pt-2">
                    <button
                      onClick={() => setIsRevisionModalOpen(true)}
                      className="px-4 py-2.5 bg-rose-50 dark:bg-rose-950/40 hover:bg-rose-100 dark:hover:bg-rose-900/60 text-rose-700 dark:text-rose-400 border border-rose-200 dark:border-rose-800/80 rounded-xl text-xs font-bold transition-all flex items-center gap-1.5"
                    >
                      <RotateCcw className="w-4 h-4" />
                      Yêu Cầu Sửa Lại
                    </button>

                    <button
                      onClick={handleApproveScore}
                      disabled={savingReview}
                      className="px-5 py-2.5 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold transition-all shadow-xs disabled:opacity-50 flex items-center gap-1.5"
                    >
                      {savingReview ? (
                        <>
                          <Loader2 className="w-4 h-4 animate-spin" /> Đang lưu...
                        </>
                      ) : (
                        <>
                          <CheckCircle className="w-4 h-4" /> Xác Nhận Phê Duyệt &amp; Lưu
                        </>
                      )}
                    </button>
                  </div>
                </div>
                  </>
                )}
              </div>
            </div>
          </div>
        )}

        {/* ========================================================================= */}
        {/* 2. ATTENDANCE TRACKER */}
        {/* ========================================================================= */}
        {activeTab === "attendance" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title={`Biên Bản Điểm Danh & Chuyên Cần — ${currentClass.name}`}
              subtitle={`Ghi nhận chuyên cần và lưu vết thời lượng tham gia lớp học trực tuyến của ${currentClass.students.length} học viên theo thời gian thực.`}
              breadcrumbs={[{ label: "Teacher Center" }, { label: "Điểm danh chuyên cần" }]}
              actions={
                <button
                  onClick={handleSaveAttendance}
                  disabled={savingAttendance}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-500 disabled:opacity-60 text-white font-bold text-xs rounded-xl shadow-xs transition-all flex items-center gap-1.5"
                >
                  {savingAttendance ? (
                    <>
                      <Loader2 className="w-4 h-4 animate-spin" /> Đang đồng bộ...
                    </>
                  ) : (
                    <>
                      <CheckCircle className="w-4 h-4" /> Lưu Điểm Danh
                    </>
                  )}
                </button>
              }
            />

            <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 sm:p-6 shadow-2xs space-y-4">
              {/* Session selector tabs (Buổi 1..12) */}
              <div className="flex flex-wrap items-center gap-1.5 pb-3 border-b border-slate-100 dark:border-slate-800">
                <span className="text-xs font-bold text-slate-600 dark:text-slate-300 mr-1">Chọn buổi học:</span>
                {Array.from({ length: 12 }, (_, idx) => idx + 1).map((sessionNo) => (
                  <button
                    key={sessionNo}
                    type="button"
                    onClick={() => setSelectedSession(sessionNo)}
                    className={`px-2.5 py-1 rounded-lg text-xs font-bold transition-all ${
                      selectedSession === sessionNo
                        ? "bg-blue-600 text-white shadow-xs"
                        : "bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300 hover:bg-slate-200 dark:hover:bg-slate-700"
                    }`}
                  >
                    Buổi {sessionNo}
                  </button>
                ))}
              </div>

              {(() => {
                const activeMap = sessionAttendance[selectedSession] || {};
                const presentCnt = currentClass.students.filter((s) => (activeMap[s.id] || "PRESENT") === "PRESENT").length;
                const lateCnt = currentClass.students.filter((s) => activeMap[s.id] === "LATE").length;
                const excusedCnt = currentClass.students.filter((s) => activeMap[s.id] === "EXCUSED").length;
                const absentCnt = currentClass.students.filter((s) => activeMap[s.id] === "ABSENT").length;
                const setStatus = (studentId: string, stVal: "PRESENT" | "LATE" | "EXCUSED" | "ABSENT") => {
                  const next = { ...activeMap, [studentId]: stVal };
                  setSessionAttendance((prev) => ({ ...prev, [selectedSession]: next }));
                };
                return (
                  <>
                    <div className="text-xs text-slate-500 dark:text-slate-400 flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-slate-100 dark:border-slate-800">
                      <span>
                        Buổi học trực tuyến: <strong>Buổi {selectedSession} / 36 (Tuần {Math.ceil(selectedSession / 3)}) • Thời lượng: 120 phút</strong>
                      </span>
                      <div className="flex flex-wrap items-center gap-2 font-semibold">
                        <span className="text-emerald-600 dark:text-emerald-400">Đủ: {presentCnt}</span>
                        <span className="text-amber-600 dark:text-amber-400">Đi trễ: {lateCnt}</span>
                        <span className="text-sky-600 dark:text-sky-400">Có phép: {excusedCnt}</span>
                        <span className="text-rose-600 dark:text-rose-400">Vắng: {absentCnt}</span>
                        <span className="font-mono text-purple-700 dark:text-purple-300 font-bold ml-1">{currentClass.code}</span>
                      </div>
                    </div>

                    <div className="space-y-2">
                      {currentClass.students.map((st) => {
                        const stStatus = activeMap[st.id] || "PRESENT";
                        return (
                          <div
                            key={st.id}
                            className="p-3.5 rounded-xl border border-slate-200 dark:border-slate-800 bg-slate-50/60 dark:bg-slate-900/60 flex flex-col sm:flex-row sm:items-center justify-between gap-3 text-xs"
                          >
                            <div className="flex items-center gap-3">
                              <div className="w-7 h-7 rounded-full bg-blue-100 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 font-bold flex items-center justify-center text-xs">
                                {st.code}
                              </div>
                              <div>
                                <span className="font-bold text-slate-900 dark:text-slate-50 block">{st.name}</span>
                                <span className="text-slate-400 dark:text-slate-400 text-[10px]">ID: {st.id}</span>
                              </div>
                            </div>

                            <div className="flex flex-wrap items-center gap-1.5">
                              <button
                                onClick={() => setStatus(st.id, "PRESENT")}
                                className={`px-3 py-1 rounded-lg font-bold transition-all text-xs ${
                                  stStatus === "PRESENT"
                                    ? "bg-emerald-600 text-white shadow-xs"
                                    : "bg-white dark:bg-[#131c2e] border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:border-slate-300 dark:hover:border-slate-600"
                                }`}
                              >
                                Có Mặt (120p)
                              </button>
                              <button
                                onClick={() => setStatus(st.id, "LATE")}
                                className={`px-3 py-1 rounded-lg font-bold transition-all text-xs ${
                                  stStatus === "LATE"
                                    ? "bg-amber-600 text-white shadow-xs"
                                    : "bg-white dark:bg-[#131c2e] border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:border-slate-300 dark:hover:border-slate-600"
                                }`}
                              >
                                Đi Trễ (90p)
                              </button>
                              <button
                                onClick={() => setStatus(st.id, "EXCUSED")}
                                className={`px-3 py-1 rounded-lg font-bold transition-all text-xs ${
                                  stStatus === "EXCUSED"
                                    ? "bg-sky-600 text-white shadow-xs"
                                    : "bg-white dark:bg-[#131c2e] border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:border-slate-300 dark:hover:border-slate-600"
                                }`}
                              >
                                Nghỉ Có Phép
                              </button>
                              <button
                                onClick={() => setStatus(st.id, "ABSENT")}
                                className={`px-3 py-1 rounded-lg font-bold transition-all text-xs ${
                                  stStatus === "ABSENT"
                                    ? "bg-rose-600 text-white shadow-xs"
                                    : "bg-white dark:bg-[#131c2e] border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300 hover:border-slate-300 dark:hover:border-slate-600"
                                }`}
                              >
                                Vắng Mặt (0p)
                              </button>
                            </div>
                          </div>
                        );
                      })}
                    </div>
                  </>
                );
              })()}
            </div>
          </div>
        )}

        {/* ========================================================================= */}
        {/* 3. LESSON PLAN WORKSPACE (AI DRAFT & EDIT) */}
        {/* ========================================================================= */}
        {activeTab === "lesson_plan" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title={`Kế Hoạch Giảng Dạy & Soạn Giáo Án Lớp Học — ${currentClass.name}`}
              subtitle="Giảng viên toàn quyền quyết định nội dung bài giảng, tài liệu và bài tập về nhà. Trợ lý AI chỉ đề xuất khung giáo án tham khảo khi được yêu cầu."
              breadcrumbs={[{ label: "Teacher Center" }, { label: "Kế hoạch bài học" }]}
              actions={
                <div className="flex items-center gap-2">
                  <button
                    onClick={handleGenerateAiLessonDraft}
                    disabled={isGeneratingLessonDraft}
                    className="px-4 py-2 bg-purple-600 hover:bg-purple-700 text-white rounded-xl text-xs font-bold transition-all shadow-xs flex items-center gap-1.5 disabled:opacity-50"
                  >
                    <Sparkles className="w-3.5 h-3.5" />
                    {isGeneratingLessonDraft ? "AI đang soạn thảo..." : "Soạn Giáo Án Bằng AI"}
                  </button>
                  <button
                    onClick={handleSaveLessonPlan}
                    disabled={savingLessonPlan}
                    className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold transition-all shadow-xs flex items-center gap-1.5 disabled:opacity-50"
                  >
                    <Save className="w-3.5 h-3.5" />
                    {savingLessonPlan ? "Đang lưu..." : "Lưu Giáo Án"}
                  </button>
                </div>
              }
            />

            <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-6 space-y-5 shadow-2xs text-xs">
              <div>
                <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Tiêu Đề Giáo Án:</label>
                <input
                  type="text"
                  value={lessonPlanTitle}
                  onChange={(e) => setLessonPlanTitle(e.target.value)}
                  className="w-full px-3.5 py-2.5 border border-slate-300 dark:border-slate-700 rounded-xl text-xs font-semibold focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                />
              </div>

              <div className="space-y-4">
                <div className="p-4 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200 dark:border-slate-800 space-y-2">
                  <span className="font-bold text-slate-900 dark:text-slate-50 block flex items-center gap-2">
                    <Clock className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                    1. Khởi Động & Khắc Phục Lỗi Sai Phổ Biến (20 phút):
                  </span>
                  <textarea
                    rows={2}
                    value={lessonPlanOutline.warmup}
                    onChange={(e) => setLessonPlanOutline({ ...lessonPlanOutline, warmup: e.target.value })}
                    className="w-full p-2.5 bg-white dark:bg-[#131c2e] border border-slate-200 dark:border-slate-800 rounded-lg text-xs leading-relaxed focus:outline-hidden focus:ring-1 focus:ring-blue-500"
                  />
                </div>

                <div className="p-4 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200 dark:border-slate-800 space-y-2">
                  <span className="font-bold text-slate-900 dark:text-slate-50 block flex items-center gap-2">
                    <BookOpen className="w-4 h-4 text-purple-600 dark:text-purple-400" />
                    2. Giảng Dạy Trọng Tâm & Chiến Thuật (45 phút):
                  </span>
                  <textarea
                    rows={2}
                    value={lessonPlanOutline.mainInstruction}
                    onChange={(e) => setLessonPlanOutline({ ...lessonPlanOutline, mainInstruction: e.target.value })}
                    className="w-full p-2.5 bg-white dark:bg-[#131c2e] border border-slate-200 dark:border-slate-800 rounded-lg text-xs leading-relaxed focus:outline-hidden focus:ring-1 focus:ring-purple-500"
                  />
                </div>

                <div className="p-4 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200 dark:border-slate-800 space-y-2">
                  <span className="font-bold text-slate-900 dark:text-slate-50 block flex items-center gap-2">
                    <Edit3 className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
                    3. Thực Hành Tương Tác & Sửa Bài Thị Phạm (35 phút):
                  </span>
                  <textarea
                    rows={2}
                    value={lessonPlanOutline.practice}
                    onChange={(e) => setLessonPlanOutline({ ...lessonPlanOutline, practice: e.target.value })}
                    className="w-full p-2.5 bg-white dark:bg-[#131c2e] border border-slate-200 dark:border-slate-800 rounded-lg text-xs leading-relaxed focus:outline-hidden focus:ring-1 focus:ring-emerald-500"
                  />
                </div>

                <div className="p-4 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200 dark:border-slate-800 space-y-2">
                  <span className="font-bold text-slate-900 dark:text-slate-50 block flex items-center gap-2">
                    <GraduationCap className="w-4 h-4 text-amber-600 dark:text-amber-400" />
                    4. Giao Nhiệm Vụ Tự Học Cùng AI Tutor (20 phút):
                  </span>
                  <textarea
                    rows={2}
                    value={lessonPlanOutline.homework}
                    onChange={(e) => setLessonPlanOutline({ ...lessonPlanOutline, homework: e.target.value })}
                    className="w-full p-2.5 bg-white dark:bg-[#131c2e] border border-slate-200 dark:border-slate-800 rounded-lg text-xs leading-relaxed focus:outline-hidden focus:ring-1 focus:ring-amber-500"
                  />
                </div>
              </div>
            </div>
          </div>
        )}

        {/* ========================================================================= */}
        {/* 4. PEDAGOGICAL INTERVENTIONS & NOTES */}
        {/* ========================================================================= */}
        {activeTab === "interventions" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title={`Nhật Ký Can Thiệp Sư Phạm — ${currentClass.name}`}
              subtitle="Ghi nhận đánh giá chuyên môn, kế hoạch hỗ trợ cá nhân hóa và các chỉ định điều chỉnh lộ trình học tập."
              breadcrumbs={[{ label: "Teacher Center" }, { label: "Can thiệp sư phạm" }]}
            />

            {/* Form: Add New Note */}
            <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 sm:p-6 shadow-2xs space-y-4">
              <h3 className="font-bold text-slate-900 dark:text-slate-50 text-sm flex items-center gap-2">
                <Plus className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                Thêm Ghi Chú Sư Phạm Mới
              </h3>

              <form onSubmit={handleAddPedagogicalNote} className="space-y-3.5 text-xs">
                <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
                  <div>
                    <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Chọn Học Viên:</label>
                    <select
                      value={newNoteStudentId}
                      onChange={(e) => setNewNoteStudentId(e.target.value)}
                      className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                    >
                      {currentClass.students.map((st) => (
                        <option key={st.id} value={st.id}>
                          {st.code} — {st.name} ({st.current != null ? `Band ${st.current}` : "Chưa kiểm tra"})
                        </option>
                      ))}
                    </select>
                  </div>
                  <div>
                    <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Phân Loại Can Thiệp:</label>
                    <select
                      value={newNoteType}
                      onChange={(e) => setNewNoteType(e.target.value)}
                      className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                    >
                      <option value="ACADEMIC">Học Thuật (Ngữ Pháp / Kỹ Năng Yếu)</option>
                      <option value="ATTENDANCE">Chuyên Cần (Vắng / Thiếu Giờ AI)</option>
                      <option value="MOTIVATION">Tâm Lý & Động Lực Học Tập</option>
                      <option value="TARGET_EXAM">Chiến Lược Ngày Thi Thật</option>
                    </select>
                  </div>
                </div>

                <div>
                  <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Nhận Xét Sư Phạm Chi Tiết:</label>
                  <textarea
                    rows={2}
                    value={newNoteContent}
                    onChange={(e) => setNewNoteContent(e.target.value)}
                    placeholder="Ghi nhận biểu hiện, lỗ hổng kiến thức hoặc tiến bộ cụ thể..."
                    className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                    required
                  />
                </div>

                <div>
                  <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Kế Hoạch Hành Động (Action Plan):</label>
                  <input
                    type="text"
                    value={newNotePlan}
                    onChange={(e) => setNewNotePlan(e.target.value)}
                    placeholder="Ví dụ: Giao 2 bài tập luyện nối câu trên AI Tutor; kèm cặp 15p cuối giờ..."
                    className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                  />
                </div>

                <div className="flex justify-end pt-1">
                  <button
                    type="submit"
                    disabled={isAddingNote}
                    className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl font-bold text-xs shadow-xs flex items-center gap-1.5 disabled:opacity-50"
                  >
                    <Send className="w-3.5 h-3.5" />
                    {isAddingNote ? "Đang lưu..." : "Ghi Nhận Can Thiệp"}
                  </button>
                </div>
              </form>
            </div>

            {/* Past Interventions List */}
            <div className="space-y-3">
              <h3 className="font-bold text-slate-900 dark:text-slate-50 text-sm">Lịch Sử Can Thiệp Đã Ghi Nhận ({interventionsList.length})</h3>
              {interventionsList.length === 0 ? (
                <div className="p-5 bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 text-xs text-slate-500 dark:text-slate-400">
                  Chưa có ghi chú can thiệp sư phạm nào cho lớp {currentClass.code}.
                </div>
              ) : (
                interventionsList.map((item) => (
                  <div key={item.id} className="p-4 bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 shadow-2xs space-y-2 text-xs">
                    <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-2">
                      <div className="flex items-center gap-2">
                        <strong className="text-slate-900 dark:text-slate-50">{item.studentName}</strong>
                        <span className="font-mono text-[10px] px-2 py-0.5 rounded bg-purple-50 dark:bg-purple-950/40 text-purple-700 dark:text-purple-300 font-bold">
                          {item.type}
                        </span>
                      </div>
                      <span className="text-[11px] text-slate-400 dark:text-slate-400 font-mono">{item.time}</span>
                    </div>
                    <p className="text-slate-700 dark:text-slate-200 leading-relaxed">{item.content}</p>
                    <div className="p-2.5 bg-blue-50/60 dark:bg-blue-950/40 rounded-xl border border-blue-100 dark:border-blue-900/70 text-blue-900 dark:text-blue-200 text-[11px]">
                      <strong>Kế hoạch hành động:</strong> {item.plan}
                    </div>
                  </div>
                ))
              )}
            </div>
          </div>
        )}

        {/* ========================================================================= */}
        {/* 5. ACADEMIC INTELLIGENCE (4 QUADRANTS) */}
        {/* ========================================================================= */}
        {activeTab === "academic_intel" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title={`Hồ Sơ Trí Tuệ Học Thuật (Academic Intelligence) — ${currentClass.name}`}
              subtitle="Phân loại 4 góc phần tư sư phạm: Tổng hợp từ dữ liệu học tập thực tế của lớp, cảnh báo học viên cần hỗ trợ và đề xuất giáo án buổi tới."
              breadcrumbs={[{ label: "Teacher Center" }, { label: "Trí tuệ học thuật" }]}
            />

            {/* Dynamic 4 Quadrants Grid */}
            {(() => {
              const roster = Array.isArray(classIntelligence?.roster_analytics) ? classIntelligence.roster_analytics : [];
              const onTrack = roster.filter((r: any) => Number(r.band_gap ?? 0) <= 0.5 && Number(r.attendance_rate_percent ?? 100) >= 85);
              const lowAtt = roster.filter((r: any) => Number(r.attendance_rate_percent ?? 100) < 88);
              const missingSubs = Array.isArray(classIntelligence?.missing_submissions) ? classIntelligence.missing_submissions : [];
              const lagging = Array.isArray(classIntelligence?.lagging_students) ? classIntelligence.lagging_students : [];

              const quadrantItems: TeacherQuadrantItem[] = [
                {
                  label: "Tiến Độ Đúng Mục Tiêu",
                  count: onTrack.length,
                  highlightStudent: onTrack[0]?.student_name || (intelLoaded ? "Đang tích lũy dữ liệu" : "Đang tải…"),
                  note: onTrack[0] ? `Band ${onTrack[0].current_estimated_band} • Chuyên cần ${onTrack[0].attendance_rate_percent}%` : "Chưa có học viên đạt mốc ổn định",
                  tone: "emerald",
                },
                {
                  label: "Cần Đốc Thúc Chuyên Cần",
                  count: lowAtt.length,
                  highlightStudent: lowAtt[0]?.student_name || (intelLoaded ? "Không có cảnh báo" : "Đang tải…"),
                  note: lowAtt[0] ? `Chuyên cần ${lowAtt[0].attendance_rate_percent}% (< 88%)` : "Chuyên cần cả lớp đang đạt mức tốt",
                  tone: "amber",
                },
                {
                  label: "Chưa Hoàn Tất Bài Nộp",
                  count: missingSubs.length,
                  highlightStudent: missingSubs[0]?.student_name || (intelLoaded ? "Đủ 100% bài nộp" : "Đang tải…"),
                  note: missingSubs[0] ? "Chưa có bài nộp mới trên hệ thống" : "Toàn bộ học viên đã nộp bài theo dõi",
                  tone: "rose",
                },
                {
                  label: "Cần Hỗ Trợ 1-1 Khoảng Cách Band",
                  count: lagging.length,
                  highlightStudent: lagging[0]?.student_name || (intelLoaded ? "Không có trường hợp tụt nhịp" : "Đang tải…"),
                  note: lagging[0] ? `Còn cách mục tiêu ${lagging[0].band_gap} band` : "Khoảng cách Band cả lớp trong tầm kiểm soát",
                  tone: "blue",
                },
              ];
              return <TeacherQuadrantSummary items={quadrantItems} />;
            })()}

            {/* Recurring Weaknesses & Proposed Lesson Plan */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 space-y-3 shadow-2xs text-xs">
                <h4 className="font-bold text-slate-900 dark:text-slate-50 flex items-center gap-1.5 text-sm">
                  <AlertTriangle className="w-4 h-4 text-amber-600 dark:text-amber-400" />
                  Tổng Hợp Điểm Yếu Lặp Lại &amp; Đối Sánh Tuần Cả Lớp
                </h4>
                {classIntelligence?.week_over_week_comparison && (
                  <div className="p-2.5 rounded-xl bg-blue-50/70 dark:bg-blue-950/40 border border-blue-200 dark:border-blue-800 text-[11px] text-blue-900 dark:text-blue-200">
                    <strong>So sánh theo tuần:</strong> Trung bình hiện tại{" "}
                    <strong>Band {classIntelligence.week_over_week_comparison.current_week_avg_band ?? "—"}</strong>{" "}
                    (Tuần trước: Band {classIntelligence.week_over_week_comparison.previous_week_avg_band ?? "—"}) •{" "}
                    {classIntelligence.week_over_week_comparison.submission_rate_trend || "Đang theo dõi tiến độ"}
                  </div>
                )}
                <ul className="space-y-2 text-slate-700 dark:text-slate-200">
                  {Array.isArray(classIntelligence?.common_weak_skills) && classIntelligence.common_weak_skills.length > 0 ? (
                    classIntelligence.common_weak_skills.map((cw: any, idx: number) => (
                      <li key={idx} className="p-3 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200/80 dark:border-slate-800">
                        <strong>{cw.skill} ({cw.affected_ratio}):</strong> {cw.issue}
                      </li>
                    ))
                  ) : (
                    <li className="p-3 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200/80 dark:border-slate-800">
                      Đang tổng hợp lỗi sai phổ biến từ dữ liệu bài nộp và luyện tập của lớp.
                    </li>
                  )}
                </ul>
              </div>

              <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-purple-200 dark:border-purple-800/80 bg-purple-50/30 dark:bg-purple-950/35 p-5 space-y-3 shadow-2xs text-xs">
                <h4 className="font-bold text-purple-900 dark:text-purple-200 flex items-center gap-1.5 text-sm">
                  <GraduationCap className="w-4 h-4 text-purple-700 dark:text-purple-300" />
                  Đề Xuất Kế Hoạch Sư Phạm Buổi Học Tới &amp; Danh Sách Kèm 1-1
                </h4>
                <div className="space-y-2 text-slate-800 dark:text-slate-100">
                  <div className="p-3 bg-white dark:bg-[#131c2e] rounded-xl border border-purple-200 dark:border-purple-800/80 space-y-1">
                    <strong>1. Tiến trình buổi học đề xuất:</strong>
                    {Array.isArray(classIntelligence?.next_session_teaching_plan) &&
                    classIntelligence.next_session_teaching_plan.length > 0 ? (
                      <ul className="list-disc pl-4 space-y-1 text-slate-700 dark:text-slate-200">
                        {classIntelligence.next_session_teaching_plan.map((stepText: string, sIdx: number) => (
                          <li key={sIdx}>{stepText}</li>
                        ))}
                      </ul>
                    ) : (
                      <p className="text-slate-600 dark:text-slate-300">Chưa có đề xuất buổi học tiếp theo.</p>
                    )}
                  </div>
                  <div className="p-3 bg-white dark:bg-[#131c2e] rounded-xl border border-purple-200 dark:border-purple-800/80">
                    <strong>2. Danh sách ưu tiên hỗ trợ 1-1 cuối giờ:</strong>{" "}
                    {Array.isArray(classIntelligence?.one_on_one_support_candidates) &&
                    classIntelligence.one_on_one_support_candidates.length > 0
                      ? classIntelligence.one_on_one_support_candidates
                          .map((c: any) => `${c.student_name} (${c.reason})`)
                          .join(" • ")
                      : "Chưa phát hiện học viên cần phụ đạo khẩn cấp cuối giờ."}
                  </div>
                </div>
                <p className="text-[11px] text-slate-500 dark:text-slate-400 italic">
                  Chuẩn phân tách ZIM-12: Giáo án của Giảng viên không tự động đồng bộ sang Phòng học AI; AI không tự động ghi đè điểm chấm của Giảng viên.
                </p>
              </div>
            </div>

            {/* Teacher Collaboration on Actionable AI Recommendations */}
            <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 space-y-4 shadow-2xs text-xs">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 dark:border-slate-800 pb-3">
                <div>
                  <h4 className="font-bold text-slate-900 dark:text-slate-50 text-sm flex items-center gap-2">
                    <Sparkles className="w-4 h-4 text-blue-600 dark:text-blue-400" />
                    Phối Hợp Giảng Viên &amp; AI: Duyệt Đề Xuất Hành Động Học Tập Cho Học Viên
                  </h4>
                  <p className="text-slate-500 dark:text-slate-400">
                    AI phân tích điểm yếu và đề xuất bài luyện bổ trợ; Giảng viên xem xét phê duyệt hoặc từ chối trước khi giao mục tiêu ưu tiên.
                  </p>
                </div>
                <StatusBadge status={`${classRecs.length} ĐỀ XUẤT`} variant="info" size="sm" />
              </div>

              <div className="space-y-3">
                {classRecs.length === 0 ? (
                  <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 text-slate-500 dark:text-slate-400">
                    Chưa có đề xuất AI mới cần Giảng viên phê duyệt trong lớp này.
                  </div>
                ) : (
                  classRecs.slice(0, 6).map((rec: any) => (
                  <div
                    key={rec.id}
                    className="p-3.5 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 flex flex-col sm:flex-row sm:items-center justify-between gap-3"
                  >
                    <div className="space-y-1">
                      <div className="flex items-center gap-2">
                        <span className="font-mono font-bold px-2 py-0.5 rounded bg-blue-100 dark:bg-blue-950/60 text-blue-800 dark:text-blue-300 text-[10px]">
                          {rec.skill}
                        </span>
                        <strong className="text-slate-900 dark:text-white">{rec.identified_weakness}</strong>
                        <StatusBadge status={rec.status || "PROPOSED"} size="sm" />
                      </div>
                      <p className="text-slate-600 dark:text-slate-300">{rec.recommended_action}</p>
                      <p className="text-[11px] text-slate-400">Bằng chứng: {rec.evidence}</p>
                    </div>
                    {rec.status === "PROPOSED" && (
                      <div className="flex items-center gap-2 shrink-0">
                        <button
                          type="button"
                          disabled={reviewingRecId === rec.id}
                          onClick={() => handleTeacherReviewRecommendation(rec.id, "REJECTED")}
                          className="px-3 py-1.5 rounded-lg bg-rose-50 dark:bg-rose-950/40 text-rose-700 dark:text-rose-300 border border-rose-200 dark:border-rose-800 font-bold"
                        >
                          Từ chối
                        </button>
                        <button
                          type="button"
                          disabled={reviewingRecId === rec.id}
                          onClick={() => handleTeacherReviewRecommendation(rec.id, "APPROVED")}
                          className="px-3 py-1.5 rounded-lg bg-emerald-600 hover:bg-emerald-500 text-white font-bold"
                        >
                          Phê duyệt đề xuất
                        </button>
                      </div>
                    )}
                  </div>
                )))}
              </div>
            </div>
          </div>
        )}

        {/* ========================================================================= */}
        {/* 6. CLASS ROSTER */}
        {/* ========================================================================= */}
        {activeTab === "roster" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title={`Danh Sách ${currentClass.students.length} Học Viên — ${currentClass.name}`}
              subtitle={`Theo dõi chi tiết ${currentClass.students.length} học viên đang theo học trực tiếp lớp học này.`}
              breadcrumbs={[{ label: "Teacher Center" }, { label: "Danh sách học viên" }]}
            />

            <DataTable
              data={currentClass.students.filter((st) => {
                const q = globalSearch.trim().toLowerCase();
                if (!q) return true;
                return st.name.toLowerCase().includes(q) || st.code.toLowerCase().includes(q);
              })}
              columns={[
                {
                  key: "code",
                  header: "Mã HV",
                  width: "90px",
                  render: (row) => <span className="font-mono font-bold text-xs bg-slate-100 dark:bg-slate-800 px-2 py-0.5 rounded">{row.code}</span>
                },
                {
                  key: "name",
                  header: "Họ và Tên",
                  render: (row) => (
                    <div>
                      <span className="font-bold text-slate-900 dark:text-slate-50 block">{row.name}</span>
                      <span className="text-[10px] text-slate-400 dark:text-slate-400 font-mono">ID: {row.id}</span>
                    </div>
                  )
                },
                {
                  key: "current",
                  header: "Điểm Hiện Tại",
                  align: "center",
                  render: (row) => (
                    <span className="font-mono font-bold text-blue-700 dark:text-blue-300">
                      {row.current != null ? `Band ${row.current}` : "Chưa kiểm tra"}
                    </span>
                  ),
                },
                {
                  key: "target",
                  header: "Mục Tiêu",
                  align: "center",
                  render: (row) => (
                    <span className="font-mono font-bold text-emerald-700 dark:text-emerald-400">
                      {row.target != null ? `Band ${row.target}` : "—"}
                    </span>
                  ),
                },
                {
                  key: "weekStatus",
                  header: "Trạng Thái Tuần",
                  align: "center",
                  render: (row) => (
                    <StatusBadge
                      status={row.weekStatus}
                      size="sm"
                    />
                  )
                }
              ]}
            />
          </div>
        )}

        {/* ========================================================================= */}
        {/* 7. DASHBOARD OVERVIEW */}
        {/* ========================================================================= */}
        {activeTab === "overview" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title={`Tổng Quan Lớp Học — ${currentClass.name}`}
              subtitle={`Giảng viên: ${currentClass.teacher} • Sĩ số ${currentClass.students.length} / ${currentClass.max_students ?? 8} học viên`}
              breadcrumbs={[{ label: "Teacher Center" }, { label: "Tổng quan" }]}
            />

            <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
              <StatCard
                title="Sĩ Số Hiện Tại"
                value={`${currentClass.students.length} / ${currentClass.max_students ?? 8} Học Viên`}
                subtitle="Trần sĩ số lớp Hybrid"
                icon={Users}
                accentColor="blue"
              />
              <StatCard
                title="Bài Chờ Chấm"
                value={`${pendingReviewCount} / ${rawSubmissionsQueue.length} Bài`}
                subtitle="AI đã sơ thẩm định"
                icon={Edit3}
                accentColor="amber"
              />
              <StatCard
                title="Trung Bình Band Lớp"
                value={
                  classIntelligence?.week_over_week_comparison?.current_week_avg_band != null
                    ? `Band ${classIntelligence.week_over_week_comparison.current_week_avg_band}`
                    : intelLoaded ? "Chưa có dữ liệu" : "…"
                }
                subtitle="Từ dữ liệu bài nộp & hồ sơ"
                icon={Clock}
                accentColor="emerald"
              />
              <StatCard
                title="Can Thiệp Sư Phạm"
                value={intelLoaded ? `${interventionsList.length} Lần` : "…"}
                subtitle="Đã ghi nhận theo lớp"
                icon={Award}
                accentColor="purple"
              />
            </div>
          </div>
        )}

        {/* ========================================================================= */}
        {/* MODAL: RETURN SUBMISSION FOR REVISION */}
        {/* ========================================================================= */}
        <ModalDialog
          isOpen={isRevisionModalOpen}
          onClose={() => setIsRevisionModalOpen(false)}
          title={`Yêu Cầu Học Viên Sửa Lại Bài: ${currentSub?.studentName}`}
          subtitle={`Bài làm: ${currentSub?.task} • Yêu cầu chỉnh sửa và nộp lại bản nâng cấp.`}
          maxWidth="md"
        >
          <div className="space-y-4 text-xs">
            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">
                Lý Do Sư Phạm & Hướng Dẫn Sửa Lại (Bắt Buộc):
              </label>
              <textarea
                rows={4}
                value={revisionReason}
                onChange={(e) => setRevisionReason(e.target.value)}
                placeholder="Nêu rõ các lỗi cần khắc phục (ví dụ: bổ sung dẫn chứng đoạn 2, khắc phục lỗi Câu chưa hoàn chỉnh — Sentence Fragment, hoàn thiện kết bài)..."
                className="w-full p-3 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-rose-500 focus:outline-hidden leading-relaxed"
                required
              />
            </div>

            <div className="p-3 bg-amber-50 dark:bg-amber-950/40 rounded-xl border border-amber-200 dark:border-amber-800/80 text-amber-900 dark:text-amber-200 text-[11px]">
              ⚠️ Trạng thái bài nộp sẽ chuyển thành <strong>REVISION_REQUESTED</strong>. Học viên sẽ nhận được thông báo để viết lại bài.
            </div>

            <div className="flex justify-end gap-2 pt-2">
              <button
                type="button"
                onClick={() => setIsRevisionModalOpen(false)}
                className="px-4 py-2 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 rounded-xl font-bold text-xs"
              >
                Hủy Bỏ
              </button>
              <button
                type="button"
                onClick={handleReturnForRevision}
                className="px-4 py-2 bg-rose-600 hover:bg-rose-500 text-white rounded-xl font-bold text-xs shadow-xs flex items-center gap-1.5"
              >
                <RotateCcw className="w-3.5 h-3.5" />
                Xác Nhận Yêu Cầu Sửa Lại
              </button>
            </div>
          </div>
        </ModalDialog>
        <PortalAgentLauncher
          agents={[{ agentId: "teacher_assistant_agent", label: "Trợ lý Giảng viên AI" }]}
          contextPayload={{
            class_id: currentClass.code !== "—" ? currentClass.code : undefined,
            active_tab: activeTab,
          }}
        />
      </AppShell>
  );
}
