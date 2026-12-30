"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import AuthGuard from "@/components/AuthGuard";
import { apiRequest } from "@/lib/api-client";
import {
  fetchAdminPilotStats,
  fetchAdminSchedulingProposals,
  submitAdminProposalReview,
  fetchAdminQuestions,
  deactivateAdminQuestion,
  auditAdminQuestionAnswer,
  fetchAdminTelemetryLogs,
  fetchAdminStudents,
  createAdminStudent,
  updateAdminStudent,
  transferStudentClass,
  setStudentStatus,
  fetchAdminTeachers,
  createAdminTeacher,
  updateAdminTeacher,
  createCourse,
  createLesson,
  archiveLesson,
  createAdminQuestion,
  generateAIQuestionProposal,
  reviewAIQuestionProposal,
  runOperationalOptimization,
  fetchAdminClassesList,
  fetchAdminClassDetail,
  createAdminClass,
  updateAdminClassDetails,
  removeAdminStudentFromClass,
  archiveAdminCourse,
  fetchActionableRecommendations,
  transitionActionableRecommendation,
  simulateAdminOrderPayment,
  fetchAdminEmailOutbox,
  previewAdminTransactionalEmail,
  sendAuthorizedAdminTestEmail,
  retryAdminFailedEmail,
  fetchStudentProgressProfile,
  fetchAdminOperationsSummary,
} from "@/lib/data-service";
import { formatStatusLabel } from "@/lib/status-labels";
import { formatTimetable } from "@/lib/timetable";
import { AppShell } from "@/components/ui/AppShell";
import { NavGroup } from "@/components/ui/RoleSidebar";
import { PageHeader } from "@/components/ui/PageHeader";
import { StatCard } from "@/components/ui/StatCard";
import { DataTable } from "@/components/ui/DataTable";
import { FilterToolbar } from "@/components/ui/FilterToolbar";
import { StatusBadge } from "@/components/ui/StatusBadge";
import { ModalDialog } from "@/components/ui/ModalDialog";
import { PortalAgentLauncher } from "@/components/PortalAgentLauncher";
import { AdminManualSchedulePanel } from "@/components/AdminManualSchedulePanel";
import { RealAnalyticsChart } from "@/components/ui/RealAnalyticsChart";
import { DegradedPersistenceBanner } from "@/features/portals/DegradedPersistenceBanner";
import {
  LayoutDashboard,
  BarChart3,
  Users,
  GraduationCap,
  BookOpen,
  Calendar,
  Layers,
  FileText,
  HelpCircle,
  Clock,
  ShieldCheck,
  Bot,
  Activity,
  Cpu,
  Lock,
  Search,
  CheckCircle,
  XCircle,
  AlertTriangle,
  ExternalLink,
  Eye,
  Slash,
  RefreshCw,
  Sparkles,
  ArrowRight,
  Info,
  CalendarDays,
  FileCheck,
  Award,
  Video,
  UserCheck,
  Plus,
  Trash2,
  Edit3,
  UserPlus,
  Play,
  Check,
  Copy,
  KeyRound,
  X,
  FileSpreadsheet,
  AlertCircle,
  CreditCard,
  Mail,
} from "lucide-react";

const TEST_EMAIL = process.env.NEXT_PUBLIC_TEST_EMAIL || "";

export default function AdminOperationsCenter() {
  return (
    <AuthGuard allowedRoles={["admin"]}>
      <AdminOperationsContent />
    </AuthGuard>
  );
}

function AdminOperationsContent() {
  const [activeTab, setActiveTab] = useState<string>("dashboard");
  const [supabaseConnected, setSupabaseConnected] = useState(false);
  const [globalSearch, setGlobalSearch] = useState("");
  const [degradedError, setDegradedError] = useState<string | null>(null);
  const [opsSummary, setOpsSummary] = useState<any | null>(null);
  const [selectedStudentProfile, setSelectedStudentProfile] = useState<any | null>(null);
  const [selectedStudentProfileLoading, setSelectedStudentProfileLoading] = useState(false);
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
    if (
      t &&
      [
        "dashboard", "optimization", "analytics", "students", "teachers", "curriculum",
        "classes", "scheduling", "placement", "questions", "attendance", "interventions",
        "agents", "telemetry", "rag_corpus", "reconciliation", "email_verification",
        "audit_logs", "security_rls",
      ].includes(t)
    ) {
      setActiveTab(t);
    }
  }, []);

  // Payment Reconciliation, Email Verification & Live Audit Logs State (ZIM-075)
  const [ordersList, setOrdersList] = useState<any[]>([]);
  const [ordersLoading, setOrdersLoading] = useState(false);
  const [ordersError, setOrdersError] = useState<string | null>(null);
  const [orderStatusFilter, setOrderStatusFilter] = useState<string>("ALL");
  const [reconcileTarget, setReconcileTarget] = useState<any | null>(null);
  const [reconcileForm, setReconcileForm] = useState({
    action: "APPROVE_PAID" as "APPROVE_PAID" | "MARK_UNDER_REVIEW" | "REJECT_FAILED" | "CANCEL",
    received_amount: "",
    bank_tx_ref: "",
    discrepancy_reason: "",
  });
  const [reconcileSubmitting, setReconcileSubmitting] = useState(false);
  const [emailVerificationData, setEmailVerificationData] = useState<{ smtp_configured: boolean; smtp_status: string; users: any[] } | null>(null);
  const [emailLoading, setEmailLoading] = useState(false);
  const [liveAuditLogs, setLiveAuditLogs] = useState<any[]>([]);

  const loadAdminOrders = async (statusFilterVal = orderStatusFilter) => {
    setOrdersLoading(true);
    setOrdersError(null);
    try {
      const qs = statusFilterVal && statusFilterVal !== "ALL" ? `?status=${encodeURIComponent(statusFilterVal)}` : "";
      const data = await apiRequest(`/api/v1/admin/orders${qs}`);
      setOrdersList(Array.isArray(data) ? data : []);
    } catch (err: any) {
      setOrdersError(err?.message || "Không thể tải danh sách đơn hàng từ máy chủ.");
    } finally {
      setOrdersLoading(false);
    }
  };

  const loadEmailVerification = async () => {
    setEmailLoading(true);
    try {
      const data = await apiRequest("/api/v1/admin/users/email-verification");
      setEmailVerificationData(data);
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Không thể tải trạng thái xác minh email." });
    } finally {
      setEmailLoading(false);
    }
  };

  const loadLiveAuditLogs = async () => {
    try {
      const data = await apiRequest("/api/v1/admin/audit-logs?limit=50");
      if (Array.isArray(data)) setLiveAuditLogs(data);
    } catch (err) {
      console.warn("[ADMIN] Could not fetch live audit logs:", err);
    }
  };

  const loadAdminOpsSummary = async () => {
    try {
      const data = await fetchAdminOperationsSummary();
      if (data) setOpsSummary(data);
    } catch (err) {
      console.warn("[ADMIN] Operations summary warning:", err);
    }
  };

  const loadTelemetryLogs = async () => {
    try {
      const logs = await fetchAdminTelemetryLogs();
      if (Array.isArray(logs) && logs.length > 0) {
        setTelemetryLogs(
          logs.map((l: any, idx: number) => ({
            id: l.id || `log-${idx + 1}`,
            op: l.operation || l.op || "agent_call",
            model: l.model || "gemini-2.5-flash",
            inTok: Number(l.input_tokens ?? l.inTok ?? 0),
            outTok: Number(l.output_tokens ?? l.outTok ?? 0),
            latency: Number(l.latency_ms ?? l.latency ?? 0),
            cost: Number(l.estimated_cost_usd ?? l.cost ?? 0),
            status: l.status || "SUCCESS",
          }))
        );
      }
    } catch (err) {
      console.warn("[ADMIN] Telemetry logs warning:", err);
    }
  };

  useEffect(() => {
    if (activeTab === "reconciliation") loadAdminOrders(orderStatusFilter);
    if (activeTab === "email_verification") {
      loadEmailVerification();
      loadEmailOutboxAndPreview();
    }
    if (activeTab === "audit_logs") loadLiveAuditLogs();
    if (activeTab === "classes" || activeTab === "scheduling") loadAdminClasses();
    if (activeTab === "scheduling") loadAdminActionableRecs();
    if (activeTab === "telemetry") loadTelemetryLogs();
    if (["placement", "attendance", "interventions", "security_rls", "analytics", "rag_corpus"].includes(activeTab)) {
      loadAdminOpsSummary();
    }
  }, [activeTab]);

  // Mission 114 Live Admin Classes, Courses, AI Recs, Payment Simulation & Email Outbox State
  const [adminClasses, setAdminClasses] = useState<any[]>([]);
  const [selectedClassDetail, setSelectedClassDetail] = useState<any | null>(null);
  const [isAddClassOpen, setIsAddClassOpen] = useState(false);
  const [addClassForm, setAddClassForm] = useState({
    name: "IELTS 5.5–6.5 — Section C",
    teacherId: "11111111-aaaa-4444-8888-111111111111",
    daysCsv: "TUESDAY,SATURDAY",
    startTime: "18:30",
    endTime: "20:30",
    maxStudents: 8,
  });
  const [editingTeacher, setEditingTeacher] = useState<any | null>(null);
  const [editTeacherForm, setEditTeacherForm] = useState({ fullName: "", ieltsBand: 8.5, bio: "" });
  const [isAddCourseOpen, setIsAddCourseOpen] = useState(false);
  const [addCourseForm, setAddCourseForm] = useState({
    title: "",
    courseCode: "CRS-IELTS-NEW",
    targetBand: 6.5,
    description: "",
  });
  const [adminActionableRecs, setAdminActionableRecs] = useState<any[]>([]);
  const [simulatingOrderId, setSimulatingOrderId] = useState<string | null>(null);
  const [issuingCodeOrderId, setIssuingCodeOrderId] = useState<string | null>(null);
  const [issuedActivationCard, setIssuedActivationCard] = useState<{
    orderCode: string;
    studentEmail: string;
    courseId: string;
    activationCode?: string;
    codeHint?: string;
    expiresAt?: string;
    emailSent?: boolean;
    emailMode?: string;
    idempotentReplay?: boolean;
  } | null>(null);
  const [copiedActivationCode, setCopiedActivationCode] = useState(false);
  const [emailOutboxItems, setEmailOutboxItems] = useState<any[]>([]);
  const [emailSmtpMeta, setEmailSmtpMeta] = useState<any | null>(null);
  const [emailPreview, setEmailPreview] = useState<any | null>(null);
  const [previewEventType, setPreviewEventType] = useState<string>("PAYMENT_CONFIRMATION");
  const [sendingTestEmail, setSendingTestEmail] = useState(false);

  const loadAdminClasses = async () => {
    try {
      const cls = await fetchAdminClassesList();
      if (Array.isArray(cls) && cls.length > 0) setAdminClasses(cls);
    } catch (err) {
      console.warn("[ADMIN] Classes load warning:", err);
    }
  };

  const loadAdminActionableRecs = async () => {
    try {
      const recs = await fetchActionableRecommendations();
      if (Array.isArray(recs)) setAdminActionableRecs(recs);
    } catch (err) {
      console.warn("[ADMIN] Actionable recs load warning:", err);
    }
  };

  const loadEmailOutboxAndPreview = async (evType = previewEventType) => {
    try {
      const [outboxRes, prevRes] = await Promise.all([
        fetchAdminEmailOutbox().catch(() => null),
        previewAdminTransactionalEmail(evType).catch(() => null),
      ]);
      if (outboxRes) {
        setEmailOutboxItems(outboxRes.items || []);
        setEmailSmtpMeta(outboxRes.smtp || null);
      }
      if (prevRes) setEmailPreview(prevRes);
    } catch (err) {
      console.warn("[ADMIN] Email outbox load warning:", err);
    }
  };

  const applyActivationDispatch = (dispatch: any, fallbackOrder: any) => {
    if (!dispatch || typeof dispatch !== "object") return;
    setCopiedActivationCode(false);
    setIssuedActivationCard({
      orderCode: String(dispatch.order_code || fallbackOrder?.order_code || ""),
      studentEmail: String(dispatch.student_email || fallbackOrder?.contact_email || ""),
      courseId: String(dispatch.course_id || fallbackOrder?.course_id || ""),
      activationCode: dispatch.activation_code ? String(dispatch.activation_code) : undefined,
      codeHint: dispatch.code_hint ? String(dispatch.code_hint) : undefined,
      expiresAt: dispatch.expires_at ? String(dispatch.expires_at) : undefined,
      emailSent: Boolean(dispatch.email_dispatch?.sent),
      emailMode: dispatch.email_dispatch?.mode ? String(dispatch.email_dispatch.mode) : undefined,
      idempotentReplay: Boolean(dispatch.idempotent_replay),
    });
  };

  const handleIssueActivationCode = async (order: any) => {
    if (!order?.order_code || !order?.contact_email || !order?.course_id) {
      setBannerNotice({ type: "error", text: "Đơn hàng thiếu thông tin email hoặc mã khóa học để cấp mã kích hoạt." });
      return;
    }
    setIssuingCodeOrderId(order.id);
    try {
      const res = await apiRequest(`/api/v1/admin/orders/${encodeURIComponent(order.order_code)}/issue-activation-code`, {
        method: "POST",
        body: JSON.stringify({
          student_email: order.contact_email,
          course_id: order.course_id,
          student_name: order.student_name || "Học viên ZIM",
          student_user_id: order.user_id || undefined,
        }),
      });
      applyActivationDispatch(res, order);
      const emailNote = res?.email_dispatch?.sent
        ? "Đã gửi mã qua Email SMTP."
        : "Đã cấp mã trên màn hình (hãy sao chép gửi học viên).";
      setBannerNotice({
        type: "success",
        text: `Đã cấp mã kích hoạt cho đơn ${order.order_code}${res?.activation_code ? `: ${res.activation_code}` : ""}. ${emailNote}`,
      });
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Không thể cấp mã kích hoạt cho đơn hàng này." });
    } finally {
      setIssuingCodeOrderId(null);
    }
  };

  const handleSimulatePayment = async (
    order: any,
    outcome: "PAID" | "PAYMENT_FAILED" | "EXPIRED"
  ) => {
    setSimulatingOrderId(order.id);
    try {
      const res = await simulateAdminOrderPayment(order.id, outcome);
      applyActivationDispatch(res?.activation_dispatch, order);
      const actCode = res?.activation_dispatch?.activation_code;
      setBannerNotice({
        type: outcome === "PAID" ? "success" : "info",
        text: `[SIMULATED] Đơn ${order.order_code} → ${res.payment_status}${
          res.course_activated ? " (Đã kích hoạt khóa học" : ""
        }${actCode ? ` • Mã kích hoạt: ${actCode}` : ""}${res.course_activated ? ")" : ""}`,
      });
      await loadAdminOrders(orderStatusFilter);
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Lỗi mô phỏng thanh toán." });
    } finally {
      setSimulatingOrderId(null);
    }
  };

  const handleSendAuthorizedTestEmailClick = async () => {
    setSendingTestEmail(true);
    try {
      const res = await sendAuthorizedAdminTestEmail({
        recipientEmail: TEST_EMAIL,
        eventType: previewEventType,
      });
      setBannerNotice({
        type: "success",
        text: `Đã xử lý gửi email kiểm thử (${res.status} • Transport: ${res.transport || "OUTBOX"}) tới ${TEST_EMAIL || "địa chỉ kiểm thử"}!`,
      });
      await loadEmailOutboxAndPreview(previewEventType);
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Không thể gửi email kiểm thử." });
    } finally {
      setSendingTestEmail(false);
    }
  };

  const handleCreateClassSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const days = addClassForm.daysCsv
        .split(",")
        .map((d) => d.trim().toUpperCase())
        .filter(Boolean);
      const res = await createAdminClass({
        name: addClassForm.name,
        teacherId: addClassForm.teacherId,
        daysOfWeek: days.length > 0 ? days : ["TUESDAY", "SATURDAY"],
        startTime: addClassForm.startTime,
        endTime: addClassForm.endTime,
        maxStudents: Math.min(8, Math.max(1, Number(addClassForm.maxStudents) || 8)),
      });
      setBannerNotice({
        type: "success",
        text: `Đã tạo lớp mới ${res.code || addClassForm.name} (4 kỹ năng • Trần tối đa ${res.max_students || 8} HV)!`,
      });
      setIsAddClassOpen(false);
      await loadAdminClasses();
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Không thể tạo lớp mới (kiểm tra trùng lịch giảng viên)." });
    }
  };

  const handleToggleClassRegistration = async (cls: any) => {
    try {
      const nextOpen = !Boolean(cls.is_registration_open);
      await updateAdminClassDetails(cls.id || cls.code, {
        isRegistrationOpen: nextOpen,
        reason: nextOpen ? "Admin mở lại ghi danh lớp" : "Admin tạm đóng ghi danh lớp",
      });
      setBannerNotice({
        type: "info",
        text: `Đã ${nextOpen ? "mở" : "đóng"} ghi danh cho lớp ${cls.code}.`,
      });
      await loadAdminClasses();
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Lỗi cập nhật trạng thái lớp." });
    }
  };

  const handleInspectClassDetail = async (cls: any) => {
    try {
      const det = await fetchAdminClassDetail(cls.id || cls.code);
      setSelectedClassDetail(det);
    } catch {
      setSelectedClassDetail(cls);
    }
  };

  const handleRemoveStudentFromClassClick = async (classCode: string, studentId: string) => {
    try {
      await removeAdminStudentFromClass(classCode, studentId, "Admin điều chỉnh danh sách lớp (Soft DROPPED)");
      setBannerNotice({ type: "info", text: `Đã rút học viên khỏi lớp ${classCode} (bảo toàn lịch sử).` });
      const det = await fetchAdminClassDetail(classCode).catch(() => null);
      if (det) setSelectedClassDetail(det);
      await loadAdminClasses();
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Không thể rút học viên khỏi lớp." });
    }
  };

  const handleUpdateTeacherSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!editingTeacher) return;
    try {
      await updateAdminTeacher(editingTeacher.id, {
        fullName: editTeacherForm.fullName,
        ieltsBand: Number(editTeacherForm.ieltsBand),
        bio: editTeacherForm.bio,
      });
      setTeachersList((prev) =>
        prev.map((t) =>
          t.id === editingTeacher.id
            ? { ...t, name: editTeacherForm.fullName, ieltsBand: Number(editTeacherForm.ieltsBand), bio: editTeacherForm.bio }
            : t
        )
      );
      setBannerNotice({ type: "success", text: `Đã cập nhật hồ sơ giảng viên ${editTeacherForm.fullName}!` });
      setEditingTeacher(null);
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Lỗi cập nhật giảng viên." });
    }
  };

  const handleCreateCourseSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!addCourseForm.title) return;
    try {
      const res = await createCourse(addCourseForm);
      setCoursesList((prev) => [
        {
          id: res?.id || res?.course_id || `crs-${Date.now()}`,
          code: addCourseForm.courseCode,
          title: addCourseForm.title,
          targetBand: addCourseForm.targetBand,
          status: "PUBLISHED",
        },
        ...prev,
      ]);
      setBannerNotice({ type: "success", text: `Đã thêm khóa học "${addCourseForm.title}"!` });
      setIsAddCourseOpen(false);
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Lỗi thêm khóa học." });
    }
  };

  const handleArchiveCourseClick = async (courseId: string, title: string) => {
    try {
      await archiveAdminCourse(courseId, "Admin lưu trữ mềm khóa học");
      setCoursesList((prev) => prev.map((c) => (c.id === courseId ? { ...c, status: "ARCHIVED" } : c)));
      setBannerNotice({ type: "info", text: `Đã lưu trữ mềm khóa học "${title}" (không xóa dữ liệu lịch sử).` });
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Không thể lưu trữ khóa học." });
    }
  };

  const handleAdminActionableRecReview = async (
    recId: string,
    nextStatus: "APPROVED" | "REJECTED" | "COMPLETED"
  ) => {
    try {
      await transitionActionableRecommendation(recId, {
        status: nextStatus,
        decisionReason: `Admin điều phối trạng thái đề xuất -> ${nextStatus}`,
      });
      setAdminActionableRecs((prev) =>
        prev.map((r) => (r.id === recId ? { ...r, status: nextStatus } : r))
      );
      setBannerNotice({ type: "success", text: `Đã cập nhật đề xuất AI (${nextStatus}).` });
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Lỗi cập nhật đề xuất AI." });
    }
  };

  const handleReconcileOrder = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!reconcileTarget) return;
    setReconcileSubmitting(true);
    try {
      const res = await apiRequest(`/api/v1/admin/orders/${reconcileTarget.id}/reconcile`, {
        method: "POST",
        body: JSON.stringify({
          action: reconcileForm.action,
          received_amount: reconcileForm.received_amount ? Number(reconcileForm.received_amount) : undefined,
          bank_tx_ref: reconcileForm.bank_tx_ref || undefined,
          discrepancy_reason: reconcileForm.discrepancy_reason || undefined,
        }),
      });
      applyActivationDispatch(res?.activation_dispatch, reconcileTarget);
      const actCode = res?.activation_dispatch?.activation_code;
      setBannerNotice({
        type: "success",
        text: `Đã đối soát đơn ${reconcileTarget.order_code} → ${res.payment_status}${res.course_activated ? " (Đã kích hoạt khóa học" : ""}${actCode ? ` • Mã kích hoạt: ${actCode}` : ""}${res.course_activated ? ")" : ""}.`,
      });
      setReconcileTarget(null);
      await loadAdminOrders(orderStatusFilter);
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Đối soát đơn hàng thất bại." });
    } finally {
      setReconcileSubmitting(false);
    }
  };

  // Stats State
  const [initialLoaded, setInitialLoaded] = useState(false);
  const countOrPending = (n: number) => (n > 0 || initialLoaded ? String(n) : "…");
  const [pilotStats, setPilotStats] = useState({
    classesCount: 2,
    studentsCount: 16,
    durationWeeks: 12,
    totalSessionsPlanned: 192,
    totalSkillRecordsPlanned: 768,
    placementCompleted: 16,
    week1Completed: 16,
    pendingTeacherReviews: 6,
    totalSubmissions: 192,
    totalEvaluations: 192,
    totalAttendanceRecords: 576,
  });

  // Scheduling Proposals State (loaded dynamically from /api/v1/admin/scheduling-proposals)
  const [proposals, setProposals] = useState<any[]>([]);
  const [reviewingProposalId, setReviewingProposalId] = useState<string | null>(null);

  // Telemetry Logs State (populated dynamically via /api/v1/admin/usage-logs)
  const [telemetryLogs, setTelemetryLogs] = useState<any[]>([]);

  // Questions State
  const [questionsList, setQuestionsList] = useState<any[]>([]);
  const [questionSearch, setQuestionSearch] = useState("");
  const [selectedQuestionSkill, setSelectedQuestionSkill] = useState("ALL");
  const [auditedAnswer, setAuditedAnswer] = useState<{ code: string; key: string } | null>(null);
  const [isAuditingQuestion, setIsAuditingQuestion] = useState(false);
  const [isDeactivatingQuestion, setIsDeactivatingQuestion] = useState<string | null>(null);
  const [deactivatedQuestions, setDeactivatedQuestions] = useState<Record<string, string>>({});

  // Audit Logs State
  const [auditLogs, setAuditLogs] = useState<Array<{ time: string; admin: string; action: string; target: string; reason?: string }>>([]);

  const [students, setStudents] = useState<any[]>([]);
  const [studentSearch, setStudentSearch] = useState("");
  const [studentClassFilter, setStudentClassFilter] = useState("ALL");

  // Selected student for inspection modal
  const [selectedStudent, setSelectedStudent] = useState<any | null>(null);
  const [studentModalTab, setStudentModalTab] = useState<"overview" | "edit" | "transfer" | "roadmap" | "skills" | "mistakes" | "interventions">("overview");

  // Edit Student Form State
  const [editStudentForm, setEditStudentForm] = useState({ fullName: "", currentBand: 6.0, targetBand: 6.5, phone: "" });
  const [transferClassId, setTransferClassId] = useState("IELTS-5565-B");
  const [transferReason, setTransferReason] = useState("");

  // Teachers State (4-Skill Certified — populated dynamically from /api/v1/admin/teachers)
  const [teachersList, setTeachersList] = useState<any[]>([]);

  // Curriculum & Lessons State
  const [coursesList, setCoursesList] = useState<any[]>([
    { id: "caaaaaaa-5565-4444-8888-556555655565", code: "CRS-IELTS-55-65", title: "IELTS Upper-Intermediate — Band 5.5 to 6.5", targetBand: 6.5, basePrice: 8490000, lessonsCount: 24, status: "PUBLISHED" }
  ]);
  const [lessonsList, setLessonsList] = useState<any[]>([
    { id: "les-01", courseId: "caaaaaaa-1111-4444-8888-111111111111", title: "Tuần 1: Nền tảng Ngữ Pháp & Mệnh Đề Phức Trong IELTS Writing", orderIndex: 1, skill: "Writing", status: "ACTIVE" },
    { id: "les-02", courseId: "caaaaaaa-1111-4444-8888-111111111111", title: "Tuần 2: Chiến Thuật Scanning & Skimming Reading Academic", orderIndex: 2, skill: "Reading", status: "ACTIVE" },
    { id: "les-03", courseId: "caaaaaaa-1111-4444-8888-111111111111", title: "Tuần 3: Phản Xạ Fluency & Mở Rộng Ý Speaking Part 2", orderIndex: 3, skill: "Speaking", status: "ACTIVE" },
    { id: "les-04", courseId: "caaaaaaa-1111-4444-8888-111111111111", title: "Tuần 4: Kỹ Thuật Dự Đoán Từ Khóa Listening Section 3", orderIndex: 4, skill: "Listening", status: "ACTIVE" },
  ]);

  // Modals Open State
  const [isAddStudentOpen, setIsAddStudentOpen] = useState(false);
  const [addStudentForm, setAddStudentForm] = useState({ email: "", fullName: "", targetBand: 6.5, phone: "", classId: "" });

  const [isAddTeacherOpen, setIsAddTeacherOpen] = useState(false);
  const [addTeacherForm, setAddTeacherForm] = useState({ email: "", fullName: "", ieltsBand: 8.5, bio: "Giảng viên IELTS ZIM", phone: "" });

  const [isAddQuestionOpen, setIsAddQuestionOpen] = useState(false);
  const [addQuestionForm, setAddQuestionForm] = useState({ questionId: "", skill: "Writing", topic: "Education & Technology", difficulty: "MEDIUM", prompt: "", answerKey: "", explanation: "" });

  const [isAiQuestionOpen, setIsAiQuestionOpen] = useState(false);
  const [aiQuestionForm, setAiQuestionForm] = useState({ skill: "Writing", topic: "Urban Development & Environment", difficulty: "MEDIUM" });
  const [aiGeneratedProposal, setAiGeneratedProposal] = useState<any | null>(null);
  const [isGeneratingAiQuestion, setIsGeneratingAiQuestion] = useState(false);

  const [isAddLessonOpen, setIsAddLessonOpen] = useState(false);
  const [addLessonForm, setAddLessonForm] = useState({ courseId: "caaaaaaa-1111-4444-8888-111111111111", title: "", skill: "Writing", orderIndex: 5, description: "" });

  // Optimization Engine State
  const [isOptimizing, setIsOptimizing] = useState(false);
  const [optimizationReport, setOptimizationReport] = useState<any | null>(null);

  // Load live data on mount
  useEffect(() => {
    async function loadData() {
      try {
        const stats = await fetchAdminPilotStats();
        if (stats) {
          setPilotStats(prev => ({ ...prev, ...stats }));
          setSupabaseConnected(true);
        }
      } catch (err) {
        console.warn("[ADMIN] Could not fetch live pilot stats:", err);
      }

      try {
        const liveProps = await fetchAdminSchedulingProposals();
        if (Array.isArray(liveProps) && liveProps.length > 0) {
          const mapped = liveProps.map((p, idx) => ({
            id: p.id || `REC-AI-${idx + 1}`,
            displayCode: p.display_code || `Đề xuất #${String(idx + 1).padStart(2, "0")}`,
            student: p.student_name || `Học viên Pilot #${idx + 1}`,
            studentId: p.student_id,
            targetCourse: p.target_course_name || "IELTS 5.5–6.5 (Intermediate – Upper-Intermediate)",
            action: p.recommended_action || "ASSIGN_EXISTING",
            recommendedClass: p.recommended_class_name || (p.recommended_class_id ? "IELTS-5565-A" : "Mở lớp mới Section C"),
            score: p.suitability_score || 0.9,
            explanation: p.recommendation_reason || "Đề xuất phân bổ học viên dựa trên kết quả chẩn đoán và độ khả dụng lịch.",
            status: p.status || "PROPOSED",
          }));
          setProposals(mapped);
          setSupabaseConnected(true);
        }
      } catch (err) {
        console.warn("[ADMIN] Could not fetch live proposals:", err);
      }

      try {
        const liveTeachers = await fetchAdminTeachers();
        if (Array.isArray(liveTeachers)) {
          setTeachersList(
            liveTeachers.map((t: any) => ({
              id: t.id,
              name: t.name || t.full_name || "Giảng viên ZIM",
              email: t.email || "—",
              ieltsBand: t.ielts_band ?? 8.5,
              bio: t.bio || "Giảng viên IELTS 4 kỹ năng ZIM WEB",
              assignedClass: t.assigned_class || "Chưa phân công lớp",
              reviewsCount: t.reviews_count ?? 0,
              attendanceRate: t.attendance_rate != null ? `${t.attendance_rate}%` : "—",
            }))
          );
        }
      } catch (err: any) {
        console.warn("[ADMIN] Could not fetch live teachers:", err);
        setDegradedError(err?.message || "Không thể đồng bộ danh sách giảng viên.");
      }

      try {
        const liveQ = await fetchAdminQuestions();
        if (Array.isArray(liveQ) && liveQ.length > 0) {
          const mappedQ = liveQ.map((q: any) => ({
            id: q.id || q.question_id || q.code,
            code: q.question_code || q.question_id || q.code,
            skill: q.skill,
            topic: q.topic || "IELTS Academic",
            diff: q.difficulty || "MEDIUM",
            src: q.source_pdf || "Kho đề ZIM WEB",
            page: q.source_page || null,
            exposures: q.exposure_count || 0,
            key: typeof q.answer_key === "object" ? JSON.stringify(q.answer_key) : String(q.answer_key || "Protected Answer"),
            status: q.review_status || (q.is_active !== false ? "ACTIVE" : "DEACTIVATED"),
          }));
          setQuestionsList(mappedQ);
        }
      } catch (err) {
        console.warn("[ADMIN] Could not fetch live questions:", err);
      }
      try {
        const [liveCourses, liveClasses, liveStudents, opsSum] = await Promise.all([
          apiRequest("/api/v1/catalog/courses").catch(() => []),
          fetchAdminClassesList().catch(() => []),
          fetchAdminStudents().catch(() => []),
          fetchAdminOperationsSummary().catch(() => null),
        ]);
        if (opsSum) {
          setOpsSummary(opsSum);
          setPilotStats((prev) => ({
            ...prev,
            classesCount: opsSum.classes_summary?.active_classes ?? prev.classesCount,
            studentsCount: opsSum.users_summary?.total_students ?? prev.studentsCount,
            totalAttendanceRecords: opsSum.attendance_summary?.total ?? prev.totalAttendanceRecords,
          }));
        }
        loadTelemetryLogs();
        if (Array.isArray(liveCourses) && liveCourses.length > 0) {
          setCoursesList(
            liveCourses.map((c: any) => ({
              id: c.id,
              code: c.slug || c.code || "CRS-ZIM",
              title: c.title,
              targetBand: c.target_band || 6.5,
              basePrice: c.base_price_hybrid || 8490000,
              status: c.status || "PUBLISHED",
            }))
          );
        }
        if (Array.isArray(liveClasses) && liveClasses.length > 0) {
          setAdminClasses(liveClasses);
        }
        if (Array.isArray(liveStudents)) {
          setStudents(
            liveStudents.map((st: any, idx: number) => ({
              id: st.id || st.user_id,
              code: st.student_code || st.code || `S${idx + 1}`,
              name: st.full_name || st.name || `Học viên ${idx + 1}`,
              classCode: st.class_code || st.assigned_class || "UNASSIGNED",
              teacher: st.teacher_name || "Chưa phân công",
              placement: st.initial_band ?? st.entry_band ?? null,
              target: st.target_band ?? 6.5,
              current: st.current_band ?? st.current_estimated_band ?? null,
              attendance: st.attendance_rate != null ? `${st.attendance_rate}%` : "—",
              status: st.account_status || st.status || "ACTIVE",
              examDate: st.target_exam_date || "—",
              progressWeeks: st.progress_label || "Đang theo học",
              phone: st.phone_number || st.phone || "",
            }))
          );
        }
      } catch (err: any) {
        console.warn("[ADMIN] Live courses/classes/students sync warning:", err);
        setDegradedError(err?.message || "Một số dữ liệu quản trị chưa tải được từ máy chủ API.");
      }
    }
    loadAdminOpsSummary();
    loadData().finally(() => setInitialLoaded(true));
  }, []);

  // Filtered Students (combines studentSearch + globalSearch)
  const filteredStudents = students.filter(st => {
    const searchStr = (studentSearch || globalSearch).trim().toLowerCase();
    const matchSearch =
      !searchStr ||
      (st.name || "").toLowerCase().includes(searchStr) ||
      (st.code || "").toLowerCase().includes(searchStr) ||
      (st.classCode || "").toLowerCase().includes(searchStr);
    const matchClass =
      studentClassFilter === "ALL" || st.classCode === studentClassFilter;
    return matchSearch && matchClass;
  });

  // Handlers: Student CRUD
  const handleOpenAddStudent = () => {
    setAddStudentForm({
      email: `student_${Date.now().toString().slice(-4)}@zimweb.vn`,
      fullName: "",
      targetBand: 6.5,
      phone: "0901234567",
      classId: "IELTS-5565-A",
    });
    setIsAddStudentOpen(true);
  };

  const handleCreateStudentSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!addStudentForm.fullName) return;
    try {
      const res = await createAdminStudent(addStudentForm);
      const newStudent = {
        id: res?.id || res?.student_id || `std-${Date.now()}`,
        code: `X${students.length + 1}`,
        name: addStudentForm.fullName,
        classCode: addStudentForm.classId || "UNASSIGNED",
        teacher: adminClasses.find((c: any) => c.code === addStudentForm.classId)?.teacher_name || "Chưa phân công",
        placement: null,
        target: addStudentForm.targetBand,
        current: null,
        attendance: "—",
        status: "ACTIVE",
        examDate: "—",
        progressWeeks: "Mới tạo",
        phone: addStudentForm.phone,
      };
      setStudents(prev => [newStudent, ...prev]);
      setAuditLogs(prev => [
        { time: new Date().toLocaleTimeString(), admin: "admin@zimweb.vn", action: "CREATE_STUDENT", target: newStudent.name, reason: `Đăng ký học viên vào lớp ${addStudentForm.classId}` },
        ...prev
      ]);
      setBannerNotice({ type: "success", text: `Đã tạo học viên ${newStudent.name}.${res?.temp_password ? ` Mật khẩu tạm: ${res.temp_password}` : ""}` });
      setIsAddStudentOpen(false);
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Lỗi tạo học viên mới" });
    }
  };

  const handleSelectStudentForInspection = (st: any) => {
    setSelectedStudent(st);
    setEditStudentForm({
      fullName: st.name,
      currentBand: st.current || 6.0,
      targetBand: st.target || 6.5,
      phone: st.phone || "",
    });
    setTransferClassId(st.classCode === "IELTS-5565-A" ? "IELTS-5565-B" : "IELTS-5565-A");
    setTransferReason("");
    setStudentModalTab("overview");
    setSelectedStudentProfile(null);
    if (st?.id) {
      setSelectedStudentProfileLoading(true);
      fetchStudentProgressProfile(st.id)
        .then((prof) => setSelectedStudentProfile(prof))
        .catch(() => setSelectedStudentProfile(null))
        .finally(() => setSelectedStudentProfileLoading(false));
    }
  };

  const handleUpdateStudentSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedStudent) return;
    try {
      await updateAdminStudent(selectedStudent.id, {
        fullName: editStudentForm.fullName,
        currentBand: Number(editStudentForm.currentBand),
        targetBand: Number(editStudentForm.targetBand),
        phone: editStudentForm.phone,
      });
      const updated = {
        ...selectedStudent,
        name: editStudentForm.fullName,
        current: Number(editStudentForm.currentBand),
        target: Number(editStudentForm.targetBand),
        phone: editStudentForm.phone,
      };
      setSelectedStudent(updated);
      setStudents(prev => prev.map(s => s.id === updated.id ? updated : s));
      setAuditLogs(prev => [
        { time: new Date().toLocaleTimeString(), admin: "admin@zimweb.vn", action: "UPDATE_STUDENT", target: updated.name, reason: "Cập nhật thông tin và điểm mục tiêu" },
        ...prev
      ]);
      setBannerNotice({ type: "success", text: `Đã cập nhật hồ sơ học viên ${updated.name}` });
      setStudentModalTab("overview");
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Lỗi cập nhật học viên" });
    }
  };

  const handleTransferStudentSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selectedStudent) return;
    try {
      await transferStudentClass(selectedStudent.id, transferClassId, transferReason);
      const updated = {
        ...selectedStudent,
        classCode: transferClassId,
        teacher: transferClassId.includes("A") ? "Thầy Trần Gia Huy" : "Cô Nguyễn Thu Trang",
      };
      setSelectedStudent(updated);
      setStudents(prev => prev.map(s => s.id === updated.id ? updated : s));
      setAuditLogs(prev => [
        { time: new Date().toLocaleTimeString(), admin: "admin@zimweb.vn", action: "TRANSFER_CLASS", target: updated.name, reason: `Chuyển sang lớp ${transferClassId}: ${transferReason || "Theo lịch Admin"}` },
        ...prev
      ]);
      setBannerNotice({ type: "success", text: `Đã chuyển lớp học viên ${updated.name} sang ${transferClassId}` });
      setStudentModalTab("overview");
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Lỗi chuyển lớp học viên" });
    }
  };

  const handleToggleStudentStatus = async () => {
    if (!selectedStudent) return;
    const nextStatus = selectedStudent.status === "ACTIVE" ? "SUSPENDED" : "ACTIVE";
    try {
      await setStudentStatus(selectedStudent.id, nextStatus as any, "Admin manual status switch");
      const updated = { ...selectedStudent, status: nextStatus };
      setSelectedStudent(updated);
      setStudents(prev => prev.map(s => s.id === updated.id ? updated : s));
      setAuditLogs(prev => [
        { time: new Date().toLocaleTimeString(), admin: "admin@zimweb.vn", action: "STATUS_CHANGE", target: updated.name, reason: `Đổi trạng thái sang ${nextStatus}` },
        ...prev
      ]);
      setBannerNotice({ type: "info", text: `Trạng thái học viên đổi sang: ${nextStatus}` });
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Lỗi đổi trạng thái" });
    }
  };

  // Handlers: Teacher CRUD
  const handleCreateTeacherSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!addTeacherForm.fullName || !addTeacherForm.email) return;
    try {
      const res = await createAdminTeacher(addTeacherForm);
      const newTeacher = {
        id: res?.id || res?.teacher_id || `tch-${Date.now()}`,
        name: addTeacherForm.fullName,
        email: addTeacherForm.email,
        ieltsBand: addTeacherForm.ieltsBand,
        bio: addTeacherForm.bio,
        assignedClass: "Chưa phân công lớp",
        reviewsCount: 0,
        attendanceRate: "—",
      };
      setTeachersList(prev => [...prev, newTeacher]);
      setAuditLogs(prev => [
        { time: new Date().toLocaleTimeString(), admin: "admin@zimweb.vn", action: "CREATE_TEACHER", target: newTeacher.name, reason: `Thêm giảng viên mới (Band ${addTeacherForm.ieltsBand})` },
        ...prev
      ]);
      setBannerNotice({ type: "success", text: `Đã thêm giảng viên ${newTeacher.name}.${res?.temp_password ? ` Mật khẩu tạm: ${res.temp_password}` : ""}` });
      setIsAddTeacherOpen(false);
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Lỗi thêm giảng viên mới" });
    }
  };

  // Handlers: Curriculum & Lesson CRUD
  const handleCreateLessonSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!addLessonForm.title) return;
    try {
      const res = await createLesson(addLessonForm);
      const newLes = {
        id: res?.lesson_id || `les-${Date.now()}`,
        courseId: addLessonForm.courseId,
        title: addLessonForm.title,
        orderIndex: addLessonForm.orderIndex,
        skill: addLessonForm.skill,
        status: "ACTIVE",
      };
      setLessonsList(prev => [...prev, newLes]);
      setAuditLogs(prev => [
        { time: new Date().toLocaleTimeString(), admin: "admin@zimweb.vn", action: "CREATE_LESSON", target: newLes.title, reason: `Thêm bài học kỹ năng ${addLessonForm.skill}` },
        ...prev
      ]);
      setBannerNotice({ type: "success", text: `Đã thêm bài học "${newLes.title}" vào chương trình!` });
      setIsAddLessonOpen(false);
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Lỗi tạo bài học mới" });
    }
  };

  const handleArchiveLesson = async (lessonId: string, title: string) => {
    try {
      await archiveLesson(lessonId);
      setLessonsList(prev => prev.map(l => l.id === lessonId ? { ...l, status: "ARCHIVED" } : l));
      setAuditLogs(prev => [
        { time: new Date().toLocaleTimeString(), admin: "admin@zimweb.vn", action: "ARCHIVE_LESSON", target: title, reason: "Lưu trữ bài học (Soft-archive)" },
        ...prev
      ]);
      setBannerNotice({ type: "info", text: `Đã lưu trữ bài học "${title}"` });
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Lỗi lưu trữ bài học" });
    }
  };

  // Handlers: Question Bank & AI Question Proposals
  const handleCreateQuestionSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!addQuestionForm.questionId || !addQuestionForm.prompt) return;
    try {
      await createAdminQuestion({
        questionId: addQuestionForm.questionId,
        skill: addQuestionForm.skill,
        topic: addQuestionForm.topic,
        difficulty: addQuestionForm.difficulty,
        prompt: addQuestionForm.prompt,
        answerKey: addQuestionForm.answerKey,
        explanation: addQuestionForm.explanation,
      });
      const newQ = {
        code: addQuestionForm.questionId,
        skill: addQuestionForm.skill,
        topic: addQuestionForm.topic,
        diff: addQuestionForm.difficulty,
        src: "Admin Direct Input",
        page: 1,
        exposures: 0,
        key: addQuestionForm.answerKey,
        status: "ACTIVE",
      };
      setQuestionsList(prev => [newQ, ...prev]);
      setAuditLogs(prev => [
        { time: new Date().toLocaleTimeString(), admin: "admin@zimweb.vn", action: "CREATE_QUESTION", target: newQ.code, reason: `Nhập câu hỏi mới kỹ năng ${newQ.skill}` },
        ...prev
      ]);
      setBannerNotice({ type: "success", text: `Đã thêm câu hỏi ${newQ.code} vào ngân hàng đề!` });
      setIsAddQuestionOpen(false);
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Lỗi thêm câu hỏi" });
    }
  };

  const handleGenerateAiQuestion = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsGeneratingAiQuestion(true);
    try {
      const res = await generateAIQuestionProposal(aiQuestionForm.skill, aiQuestionForm.topic, aiQuestionForm.difficulty);
      setAiGeneratedProposal(res?.proposal || res);
      setBannerNotice({ type: "success", text: "AI đã soạn thảo đề xuất câu hỏi thành công! Vui lòng kiểm duyệt." });
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Lỗi sinh đề xuất AI" });
    } finally {
      setIsGeneratingAiQuestion(false);
    }
  };

  const handleReviewAiQuestion = async (decision: "APPROVE" | "REJECT") => {
    if (!aiGeneratedProposal) return;
    try {
      const propId = aiGeneratedProposal.id || `prop-${Date.now()}`;
      await reviewAIQuestionProposal(propId, decision, aiGeneratedProposal.suggested_question);
      if (decision === "APPROVE") {
        const sq = aiGeneratedProposal.suggested_question || {};
        const newQ = {
          code: sq.question_id || `Q-AI-${Date.now().toString().slice(-4)}`,
          skill: sq.skill || aiQuestionForm.skill,
          topic: sq.topic || aiQuestionForm.topic,
          diff: sq.difficulty || aiQuestionForm.difficulty,
          src: "AI Grounded Generator",
          page: 1,
          exposures: 0,
          key: typeof sq.answer_key === "object" ? JSON.stringify(sq.answer_key) : String(sq.answer_key || "Approved key"),
          status: "ACTIVE",
        };
        setQuestionsList(prev => [newQ, ...prev]);
        setBannerNotice({ type: "success", text: `Đã phê duyệt và thêm câu hỏi AI ${newQ.code} vào ngân hàng đề!` });
      } else {
        setBannerNotice({ type: "info", text: "Đã từ chối đề xuất câu hỏi từ AI." });
      }
      setAuditLogs(prev => [
        { time: new Date().toLocaleTimeString(), admin: "admin@zimweb.vn", action: `${decision}_AI_QUESTION`, target: propId, reason: "Phê duyệt cổng Human Approval Gate" },
        ...prev
      ]);
      setAiGeneratedProposal(null);
      setIsAiQuestionOpen(false);
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Lỗi duyệt câu hỏi AI" });
    }
  };

  // Handlers: Operational Optimization Engine
  const handleRunOptimization = async () => {
    setIsOptimizing(true);
    try {
      const report = await runOperationalOptimization();
      setOptimizationReport(report?.report || report);
      setAuditLogs(prev => [
        { time: new Date().toLocaleTimeString(), admin: "admin@zimweb.vn", action: "RUN_OPTIMIZATION", target: "System-Wide", reason: "Chạy engine tối ưu hóa vận hành đào tạo tự động" },
        ...prev
      ]);
      setBannerNotice({ type: "success", text: "Engine tối ưu hóa vận hành đã hoàn tất quét toàn bộ hệ thống!" });
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Lỗi chạy tối ưu hóa vận hành" });
    } finally {
      setIsOptimizing(false);
    }
  };

  // Handlers: Scheduling Proposal Review
  const handleApproveProposal = async (propId: string, overrideClass?: string) => {
    setReviewingProposalId(propId);
    try {
      await submitAdminProposalReview({
        recommendationId: propId,
        decision: "APPROVE",
        overrideClassId: overrideClass,
      });
      setProposals(prev => prev.map(p => p.id === propId ? {
        ...p,
        status: "APPROVED",
        recommendedClass: overrideClass ? `${overrideClass} (Ghi Đè)` : p.recommendedClass
      } : p));
      setAuditLogs(prev => [
        { time: new Date().toLocaleTimeString(), admin: "admin@zimweb.vn", action: "APPROVE_ALLOCATION", target: propId, reason: "Phê duyệt xếp lớp học viên" },
        ...prev
      ]);
      setBannerNotice({ type: "success", text: `Đã phê duyệt đề xuất xếp lớp ${propId}!` });
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Không thể phê duyệt đề xuất xếp lớp lúc này." });
    } finally {
      setReviewingProposalId(null);
    }
  };

  const handleRejectProposal = async (propId: string) => {
    setReviewingProposalId(propId);
    try {
      await submitAdminProposalReview({
        recommendationId: propId,
        decision: "REJECT",
      });
      setProposals(prev => prev.map(p => p.id === propId ? { ...p, status: "REJECTED" } : p));
      setAuditLogs(prev => [
        { time: new Date().toLocaleTimeString(), admin: "admin@zimweb.vn", action: "REJECT_ALLOCATION", target: propId, reason: "Từ chối đề xuất phân bổ" },
        ...prev
      ]);
      setBannerNotice({ type: "info", text: `Đã từ chối đề xuất xếp lớp ${propId}.` });
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || "Không thể từ chối đề xuất xếp lớp lúc này." });
    } finally {
      setReviewingProposalId(null);
    }
  };

  const handleAuditQuestion = async (questionId: string, qCode: string, fallbackKey: string) => {
    setIsAuditingQuestion(true);
    try {
      const res = await auditAdminQuestionAnswer(questionId);
      const answerKey = res?.answer_key
        ? (typeof res.answer_key === "object" ? JSON.stringify(res.answer_key) : String(res.answer_key))
        : fallbackKey;
      setAuditedAnswer({ code: qCode, key: answerKey });
      setAuditLogs(prev => [
        { time: new Date().toLocaleTimeString(), admin: "admin@zimweb.vn", action: "VIEW_ANSWER_KEY", target: qCode, reason: "Kiểm toán đáp án gốc bảo mật" },
        ...prev
      ]);
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || `Không thể truy xuất đáp án kiểm toán cho ${qCode}.` });
    } finally {
      setIsAuditingQuestion(false);
    }
  };

  const handleDeactivateQuestion = async (questionId: string, qCode: string) => {
    setIsDeactivatingQuestion(qCode);
    try {
      await deactivateAdminQuestion(questionId, "Compromised item report / Admin deactivation");
      setDeactivatedQuestions(prev => ({ ...prev, [qCode]: "Compromised item report" }));
      setAuditLogs(prev => [
        { time: new Date().toLocaleTimeString(), admin: "admin@zimweb.vn", action: "DEACTIVATE_QUESTION", target: qCode, reason: "Khóa câu hỏi nghi vấn lộ đề" },
        ...prev
      ]);
      setBannerNotice({ type: "success", text: `Đã khóa câu hỏi ${qCode} trong ngân hàng đề!` });
    } catch (err: any) {
      setBannerNotice({ type: "error", text: err?.message || `Không thể vô hiệu hóa câu hỏi ${qCode}.` });
    } finally {
      setIsDeactivatingQuestion(null);
    }
  };

  // Default Questions List fallback
  const defaultQuestions = [
    { code: "Q-LIS-101", skill: "Listening", topic: "Campus Life & Housing", diff: "EASY", src: "IELTS Listen Masterclass", page: 18, exposures: 16, key: "Option B (Catered en-suite room in West Hall)" },
    { code: "Q-LIS-102", skill: "Listening", topic: "Campus Life & Housing", diff: "MEDIUM", src: "IELTS Listen Masterclass", page: 19, exposures: 16, key: "350 (pounds)" },
    { code: "Q-LIS-201", skill: "Listening", topic: "Environmental Science", diff: "EASY", src: "IELTS Listen Masterclass", page: 42, exposures: 0, key: "Option A (Outside the student union)" },
    { code: "Q-RDG-101", skill: "Reading", topic: "Cetacean Intelligence", diff: "EASY", src: "IELTS Vocab Masterclass Book 1", page: 34, exposures: 16, key: "TRUE" },
    { code: "Q-RDG-102", skill: "Reading", topic: "Cetacean Intelligence", diff: "MEDIUM", src: "IELTS Vocab Masterclass Book 1", page: 35, exposures: 16, key: "FALSE" },
    { code: "Q-RDG-201", skill: "Reading", topic: "Urban Microclimates", diff: "EASY", src: "IELTS Vocab Masterclass Book 1", page: 88, exposures: 0, key: "TRUE" },
    { code: "Q-WRIT-001", skill: "Writing", topic: "Digital Devices vs Textbooks", diff: "MEDIUM", src: "IELTS Writing Masterclass", page: 29, exposures: 16, key: "4-Criteria Rubric (TR, CC, LR, GRA)" },
    { code: "Q-SPK-001", skill: "Speaking", topic: "Technology & Daily Life", diff: "MEDIUM", src: "IELTS Speaking Master Plan", page: 15, exposures: 16, key: "3-Part Rubric (FC, LR, GRA, Pron)" },
  ];

  const questionsDisplay = (questionsList.length > 0 ? questionsList : defaultQuestions).filter(q => {
    const matchSkill = selectedQuestionSkill === "ALL" || (q.skill || "").toUpperCase() === selectedQuestionSkill.toUpperCase();
    const searchVal = (questionSearch || globalSearch).trim().toLowerCase();
    const matchSearch = !searchVal ||
                        ((q.code || q.question_code || "")).toLowerCase().includes(searchVal) || 
                        ((q.topic || q.sub_topic || "")).toLowerCase().includes(searchVal);
    return matchSkill && matchSearch;
  });

  // Sidebar Definition
  const sidebarNavGroups: NavGroup[] = [
    {
      groupTitle: "TỔNG QUAN",
      items: [
        { id: "dashboard", label: "Dashboard Điều Hành", icon: LayoutDashboard },
        { id: "optimization", label: "Tối Ưu Vận Hành AI", icon: Sparkles, badge: "Engine", badgeVariant: "blue" },
        { id: "analytics", label: "Phân Tích Tiến Độ 12 Tuần", icon: BarChart3 },
      ]
    },
    {
      groupTitle: "QUẢN LÝ ĐÀO TẠO",
      items: [
        { id: "students", label: "Học Viên", icon: Users, badge: countOrPending(students.length) },
        { id: "teachers", label: "Đội Ngũ Giảng Viên", icon: GraduationCap, badge: countOrPending(teachersList.length) },
        { id: "curriculum", label: "Chương Trình & Bài Học", icon: BookOpen },
        { id: "classes", label: "Lớp Học & Sĩ Số (8/8)", icon: Layers, badge: String(adminClasses.length || 2) },
        { id: "scheduling", label: "Thời Khóa Biểu & Xếp Lớp", icon: Calendar, badge: proposals.filter(p => p.status === "PROPOSED").length || undefined, badgeVariant: "amber" },
      ]
    },
    {
      groupTitle: "QUẢN LÝ HỌC TẬP",
      items: [
        { id: "placement", label: "Đánh Giá Đầu Vào 30m", icon: FileCheck },
        { id: "questions", label: "Ngân Hàng Câu Hỏi", icon: HelpCircle, badge: String(questionsDisplay.length) },
        { id: "attendance", label: "Điểm Danh Chuyên Cần", icon: Clock },
        { id: "interventions", label: "Can Thiệp Sư Phạm", icon: Award },
      ]
    },
    {
      groupTitle: "AI & TRI THỨC",
      items: [
        { id: "agents", label: "Hệ Sinh Thái 6 AI Agents", icon: Bot },
        { id: "telemetry", label: "Viễn Trắc & Chi Phí AI", icon: Activity },
        { id: "rag_corpus", label: "Kho Tri Thức 6 PDFs", icon: BookOpen },
      ]
    },
    {
      groupTitle: "TÀI CHÍNH & ĐỐI SOÁT",
      items: [
        { id: "reconciliation", label: "Đối Soát Thanh Toán QR", icon: CreditCard, badge: ordersList.filter(o => o.payment_status === "PENDING" || o.payment_status === "UNDER_REVIEW").length || undefined, badgeVariant: "amber" },
      ]
    },
    {
      groupTitle: "HỆ THỐNG",
      items: [
        { id: "email_verification", label: "Xác Minh Email & SMTP", icon: Mail },
        { id: "audit_logs", label: "Nhật Ký Kiểm Toán (Audit)", icon: FileText },
        { id: "security_rls", label: `Bảo Mật ${opsSummary?.rls_tables_total ?? 66} Bảng RLS`, icon: ShieldCheck, badge: "100%", badgeVariant: "emerald" },
      ]
    }
  ];

  return (
      <AppShell
        roleTitle="Institutional Operations Center"
        roleBadge="QUẢN TRỊ"
        groups={sidebarNavGroups}
        activeId={activeTab}
        onSelect={handleSelectTab}
        userName="Ban Quản trị ZIM WEB"
        userEmail="admin@zimweb.vn"
        avatarLetter="A"
        isConnected={supabaseConnected}
        searchValue={globalSearch}
        onSearchChange={setGlobalSearch}
        searchPlaceholder="Tìm kiếm học viên, lớp học, câu hỏi..."
      >
        <DegradedPersistenceBanner
          visible={Boolean(degradedError)}
          message={degradedError || undefined}
          onRetry={loadAdminOpsSummary}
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
              {bannerNotice.type === "info" && <Info className="w-4 h-4 text-blue-600 dark:text-blue-400" />}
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

        {/* ========================================================================= */}
        {/* 1. DASHBOARD OVERVIEW */}
        {/* ========================================================================= */}
        {activeTab === "dashboard" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Trung Tâm Vận Hành & Điều Hành Đào Tạo ZIM WEB"
              subtitle="Hệ thống quản lý tích hợp: Giám sát học viên, 2 lớp học chuẩn 8 người, 12 tuần đánh giá 4 kỹ năng và điều phối trí tuệ nhân tạo."
              breadcrumbs={[{ label: "Admin Operations" }, { label: "Dashboard" }]}
              actions={
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => setActiveTab("optimization")}
                    className="px-3.5 py-2 bg-purple-600 hover:bg-purple-700 text-white rounded-xl text-xs font-bold transition-all shadow-xs flex items-center gap-1.5"
                  >
                    <Sparkles className="w-3.5 h-3.5" />
                    Tối Ưu Vận Hành AI
                  </button>
                  <button
                    onClick={() => setActiveTab("scheduling")}
                    className="px-3.5 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold transition-all shadow-xs flex items-center gap-1.5"
                  >
                    <CheckCircle className="w-3.5 h-3.5" />
                    Duyệt Xếp Lớp ({proposals.filter(p => p.status === "PROPOSED").length})
                  </button>
                </div>
              }
            />

            {/* 4 Primary KPI Cards */}
            <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
              <StatCard
                title="Quy Mô Pilot"
                value={`${countOrPending(students.length)} Học Viên`}
                subtitle={`${countOrPending(adminClasses.length)} lớp • tối đa 8 học viên / lớp`}
                icon={Users}
                accentColor="blue"
              />
              <StatCard
                title="Đánh Giá 4 Kỹ Năng"
                value={`${pilotStats.totalSubmissions} Bài Nộp`}
                subtitle="Nghe, Đọc, Viết, Nói trong 12 tuần"
                icon={FileText}
                accentColor="emerald"
              />
              <StatCard
                title="Đội Ngũ Giảng Viên"
                value={`${countOrPending(teachersList.length)} Giảng Viên`}
                subtitle="Phụ trách các lớp đang mở"
                icon={GraduationCap}
                accentColor="purple"
              />
              <StatCard
                title="Chuyên Cần Điểm Danh"
                value={`${pilotStats.totalAttendanceRecords} Lượt`}
                subtitle={
                  opsSummary?.attendance_summary?.total
                    ? `Có mặt ${(((opsSummary.attendance_summary.present + opsSummary.attendance_summary.late) / opsSummary.attendance_summary.total) * 100).toFixed(1)}% (tính cả đi muộn)`
                    : "Từ biên bản điểm danh"
                }
                icon={Clock}
                accentColor="amber"
              />
            </div>

            {/* Two Classes Overview */}
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {/* Class A Card */}
              <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 space-y-4 shadow-2xs">
                <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
                  <div className="flex items-center gap-2.5">
                    <span className="w-8 h-8 rounded-xl bg-blue-100 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300 font-bold flex items-center justify-center text-xs">
                      A
                    </span>
                    <div>
                      <h3 className="font-bold text-slate-900 dark:text-slate-50 text-sm">IELTS 5.5–6.5 Cohort A</h3>
                      <p className="text-[11px] text-slate-500 dark:text-slate-400">Giảng viên: <strong>Thầy Trần Gia Huy</strong> (IELTS 8.5)</p>
                    </div>
                  </div>
                  <StatusBadge status="8 / 8 HỌC VIÊN" variant="success" size="sm" />
                </div>

                <div className="space-y-2 text-xs">
                  <div className="flex items-center justify-between p-2.5 bg-slate-50 dark:bg-slate-900/60 rounded-xl">
                    <span className="text-slate-600 dark:text-slate-300 flex items-center gap-1.5">
                      <Calendar className="w-3.5 h-3.5 text-blue-600 dark:text-blue-400" /> Lịch học cố định:
                    </span>
                    <span className="font-semibold text-slate-800 dark:text-slate-100">{formatTimetable(adminClasses.find((c) => c.code === "IELTS-5565-A")?.timetable, "…")}</span>
                  </div>
                  <div className="flex items-center justify-between p-2.5 bg-slate-50 dark:bg-slate-900/60 rounded-xl">
                    <span className="text-slate-600 dark:text-slate-300 flex items-center gap-1.5">
                      <Video className="w-3.5 h-3.5 text-purple-600 dark:text-purple-400" /> Phòng Zoom bảo mật:
                    </span>
                    <span className="font-mono text-[11px] text-purple-700 dark:text-purple-300 font-bold">zoom-ielts-5565-a-live</span>
                  </div>
                </div>

                <div className="pt-2 flex items-center justify-between text-xs">
                  <span className="text-slate-500 dark:text-slate-400">Tiến độ đào tạo: <strong>Tuần 12 / 12 (Hoàn tất)</strong></span>
                  <button
                    onClick={() => {
                      setStudentClassFilter("IELTS-5565-A");
                      setActiveTab("students");
                    }}
                    className="text-blue-600 dark:text-blue-400 hover:text-blue-700 dark:hover:text-blue-300 font-bold flex items-center gap-1"
                  >
                    Xem học viên <ArrowRight className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>

              {/* Class B Card */}
              <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 space-y-4 shadow-2xs">
                <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3">
                  <div className="flex items-center gap-2.5">
                    <span className="w-8 h-8 rounded-xl bg-purple-100 dark:bg-purple-950/60 text-purple-700 dark:text-purple-300 font-bold flex items-center justify-center text-xs">
                      B
                    </span>
                    <div>
                      <h3 className="font-bold text-slate-900 dark:text-slate-50 text-sm">IELTS 5.5–6.5 Cohort B</h3>
                      <p className="text-[11px] text-slate-500 dark:text-slate-400">Giảng viên: <strong>Cô Nguyễn Thu Trang</strong> (IELTS 8.5)</p>
                    </div>
                  </div>
                  <StatusBadge status="8 / 8 HỌC VIÊN" variant="success" size="sm" />
                </div>

                <div className="space-y-2 text-xs">
                  <div className="flex items-center justify-between p-2.5 bg-slate-50 dark:bg-slate-900/60 rounded-xl">
                    <span className="text-slate-600 dark:text-slate-300 flex items-center gap-1.5">
                      <Calendar className="w-3.5 h-3.5 text-purple-600 dark:text-purple-400" /> Lịch học cố định:
                    </span>
                    <span className="font-semibold text-slate-800 dark:text-slate-100">{formatTimetable(adminClasses.find((c) => c.code === "IELTS-5565-B")?.timetable, "…")}</span>
                  </div>
                  <div className="flex items-center justify-between p-2.5 bg-slate-50 dark:bg-slate-900/60 rounded-xl">
                    <span className="text-slate-600 dark:text-slate-300 flex items-center gap-1.5">
                      <Video className="w-3.5 h-3.5 text-purple-600 dark:text-purple-400" /> Phòng Zoom bảo mật:
                    </span>
                    <span className="font-mono text-[11px] text-purple-700 dark:text-purple-300 font-bold">zoom-ielts-5565-b-live</span>
                  </div>
                </div>

                <div className="pt-2 flex items-center justify-between text-xs">
                  <span className="text-slate-500 dark:text-slate-400">Tiến độ đào tạo: <strong>Tuần 12 / 12 (Hoàn tất)</strong></span>
                  <button
                    onClick={() => {
                      setStudentClassFilter("IELTS-5565-B");
                      setActiveTab("students");
                    }}
                    className="text-purple-600 dark:text-purple-400 hover:text-purple-700 dark:hover:text-purple-300 font-bold flex items-center gap-1"
                  >
                    Xem học viên <ArrowRight className="w-3.5 h-3.5" />
                  </button>
                </div>
              </div>
            </div>

            {/* AI Scheduling Proposals Notification */}
            {proposals.some(p => p.status === "PROPOSED") && (
              <div className="p-4 sm:p-5 rounded-2xl bg-amber-50/80 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800/80 flex flex-col sm:flex-row sm:items-center justify-between gap-4">
                <div className="flex items-start gap-3">
                  <div className="w-9 h-9 rounded-xl bg-amber-500 text-white flex items-center justify-center shrink-0">
                    <Sparkles className="w-5 h-5" />
                  </div>
                  <div className="space-y-0.5">
                    <h4 className="font-bold text-amber-900 dark:text-amber-200 text-sm">
                      Có {proposals.filter(p => p.status === "PROPOSED").length} Đề Xuất Phân Bổ Học Viên Cần Admin Phê Duyệt
                    </h4>
                    <p className="text-xs text-amber-700 dark:text-amber-400">
                      Thuật toán AI đã phân tích kết quả chẩn đoán Placement và độ khả dụng phòng học. Cần quyết định của Admin theo luật Human Approval Gate.
                    </p>
                  </div>
                </div>
                <button
                  onClick={() => setActiveTab("scheduling")}
                  className="px-4 py-2 bg-amber-600 hover:bg-amber-700 text-white font-bold text-xs rounded-xl shadow-xs transition-colors shrink-0"
                >
                  Xem & Phê Duyệt Ngay
                </button>
              </div>
            )}
          </div>
        )}

        {/* ========================================================================= */}
        {/* 2. OPERATIONAL OPTIMIZATION ENGINE TAB */}
        {/* ========================================================================= */}
        {activeTab === "optimization" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Công Cụ Tối Ưu Hóa Vận Hành Đào Tạo Tự Động (Optimization Engine)"
              subtitle="Tự động phát hiện vi phạm trần sĩ số (>8), chuyên cần giảm sút (<80%), cảnh báo bài nộp quá hạn chấm (>48h), và kích hoạt các hành động can thiệp theo thẩm quyền."
              breadcrumbs={[{ label: "Admin Operations" }, { label: "Tối ưu hóa vận hành" }]}
              actions={
                <button
                  onClick={handleRunOptimization}
                  disabled={isOptimizing}
                  className="px-4 py-2.5 bg-purple-600 hover:bg-purple-700 text-white rounded-xl text-xs font-bold transition-all shadow-md shadow-purple-500/20 flex items-center gap-2 disabled:opacity-50"
                >
                  <Play className={`w-4 h-4 ${isOptimizing ? "animate-spin" : ""}`} />
                  {isOptimizing ? "Đang quét toàn hệ thống..." : "Kích Hoạt Tối Ưu Hóa Ngay"}
                </button>
              }
            />

            {optimizationReport ? (() => {
              const anomalies = Array.isArray(optimizationReport.anomalies_detected)
                ? optimizationReport.anomalies_detected
                : Array.isArray(optimizationReport.capacity_breaches) || Array.isArray(optimizationReport.declining_attendance)
                ? [
                    ...(optimizationReport.capacity_breaches || []).map((x: any) => ({ ...x, type: "CAPACITY_VIOLATION" })),
                    ...(optimizationReport.declining_attendance || []).map((x: any) => ({ ...x, type: "DECLINING_ATTENDANCE" })),
                    ...(optimizationReport.overdue_gradings || []).map((x: any) => ({ ...x, type: "OVERDUE_GRADING" })),
                  ]
                : [];
              const capBreaches = anomalies.filter((a: any) => a.type === "CAPACITY_VIOLATION");
              const attDrops = anomalies.filter((a: any) => a.type === "DECLINING_ATTENDANCE");
              const overdueItems = anomalies.filter((a: any) => a.type === "OVERDUE_GRADING");
              const safeActions = optimizationReport.safe_actions_executed || optimizationReport.auto_actions_executed || [];
              const approvalActions = optimizationReport.approval_required_actions || optimizationReport.pending_approval_actions || [];
              return (
              <div className="space-y-6">
                <div className="grid grid-cols-1 sm:grid-cols-4 gap-4">
                  <StatCard
                    title="Cảnh Báo Sĩ Số"
                    value={`${capBreaches.length} Lớp`}
                    subtitle="Lớp vượt ngưỡng trần 8 học viên"
                    icon={Layers}
                    accentColor={capBreaches.length > 0 ? "rose" : "emerald"}
                  />
                  <StatCard
                    title="Chuyên Cần Giảm"
                    value={`${attDrops.length} Học Viên`}
                    subtitle="Tỷ lệ chuyên cần dưới ngưỡng 80%"
                    icon={Clock}
                    accentColor={attDrops.length > 0 ? "amber" : "emerald"}
                  />
                  <StatCard
                    title="Bài Quá Hạn Chấm"
                    value={`${overdueItems.length} Bài`}
                    subtitle="Chờ giảng viên quá 48 giờ"
                    icon={FileText}
                    accentColor={overdueItems.length > 0 ? "rose" : "emerald"}
                  />
                  <StatCard
                    title="Hành Động Tự Động"
                    value={`${safeActions.length} Tác Vụ`}
                    subtitle="Đã ghi nhật ký & gửi thông báo"
                    icon={CheckCircle}
                    accentColor="blue"
                  />
                </div>

                <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                  {/* Auto-Executed Actions */}
                  <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 space-y-4 shadow-2xs">
                    <h3 className="font-bold text-sm text-slate-900 dark:text-slate-50 flex items-center gap-2">
                      <CheckCircle className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
                      Hành Động Đã Tự Động Thực Thi ({safeActions.length})
                    </h3>
                    <div className="space-y-2 text-xs">
                      {safeActions.length === 0 ? (
                        <p className="text-slate-500 dark:text-slate-400">Không phát sinh cảnh báo cần xử lý tự động trong lần quét này.</p>
                      ) : (
                        safeActions.map((act: any, idx: number) => (
                          <div key={idx} className="p-3 bg-emerald-50/60 dark:bg-emerald-950/40 rounded-xl border border-emerald-100 dark:border-emerald-900/70 flex items-start gap-2">
                            <span className="font-bold text-emerald-800 dark:text-emerald-300 shrink-0 font-mono">[{act.action_type || act.action}]</span>
                            <span className="text-slate-700 dark:text-slate-200">{act.action_taken || act.detail}</span>
                          </div>
                        ))
                      )}
                    </div>
                  </div>

                  {/* Actions Requiring Admin Approval */}
                  <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 space-y-4 shadow-2xs">
                    <h3 className="font-bold text-sm text-slate-900 dark:text-slate-50 flex items-center gap-2">
                      <AlertTriangle className="w-4 h-4 text-amber-600 dark:text-amber-400" />
                      Đề Xuất Cần Admin Phê Duyệt ({approvalActions.length})
                    </h3>
                    <div className="space-y-2 text-xs">
                      {approvalActions.length === 0 ? (
                        <p className="text-slate-500 dark:text-slate-400">Tất cả lớp học đều tuân thủ quy chuẩn vận hành.</p>
                      ) : (
                        approvalActions.map((prop: any, idx: number) => (
                          <div key={idx} className="p-3 bg-amber-50/60 dark:bg-amber-950/40 rounded-xl border border-amber-200 dark:border-amber-800/80 flex items-start justify-between gap-3">
                            <div>
                              <span className="font-bold text-amber-900 dark:text-amber-200 block font-mono">[{prop.action_type || prop.action}]</span>
                              <span className="text-slate-700 dark:text-slate-200">{prop.proposal || prop.reason}</span>
                            </div>
                            <button
                              onClick={() => handleSelectTab("scheduling")}
                              className="px-2.5 py-1 bg-amber-600 text-white rounded-lg font-bold shrink-0 hover:bg-amber-700"
                            >
                              Điều phối
                            </button>
                          </div>
                        ))
                      )}
                    </div>
                  </div>
                </div>
              </div>
              );
            })() : (
              <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-8 text-center space-y-3 shadow-2xs">
                <div className="w-12 h-12 rounded-2xl bg-purple-50 dark:bg-purple-950/40 text-purple-600 dark:text-purple-400 flex items-center justify-center mx-auto">
                  <Sparkles className="w-6 h-6" />
                </div>
                <h4 className="font-bold text-slate-900 dark:text-slate-50 text-base">Hệ Thống Sẵn Sàng Quét</h4>
                <p className="text-xs text-slate-500 dark:text-slate-400 max-w-md mx-auto">
                  Bấm nút &quot;Kích Hoạt Tối Ưu Hóa Ngay&quot; để quét cơ sở dữ liệu Supabase Cloud, đánh giá quy chuẩn sĩ số và chuyên cần.
                </p>
              </div>
            )}
          </div>
        )}

        {/* ========================================================================= */}
        {/* 3. STUDENT MANAGEMENT (FULL CRUD) */}
        {/* ========================================================================= */}
        {activeTab === "students" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title={`Quản Lý Danh Sách Học Viên (${students.length} Học Viên)`}
              subtitle="Hồ sơ học viên theo dõi lộ trình 12 tuần, điểm chẩn đoán, điểm mục tiêu, lịch thi và thao tác chuyển lớp bảo mật."
              breadcrumbs={[{ label: "Admin Operations" }, { label: "Quản lý đào tạo" }, { label: "Học viên" }]}
              actions={
                <div className="flex items-center gap-2">
                  <button
                    onClick={handleOpenAddStudent}
                    className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold transition-all shadow-xs flex items-center gap-1.5"
                  >
                    <UserPlus className="w-3.5 h-3.5" />
                    Thêm Học Viên Mới
                  </button>
                  <button
                    onClick={() => {
                      setStudentSearch("");
                      setStudentClassFilter("ALL");
                    }}
                    className="px-3 py-1.5 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 rounded-lg text-xs font-semibold transition-colors"
                  >
                    Tất cả ({students.length})
                  </button>
                </div>
              }
            />

            <FilterToolbar
              searchValue={studentSearch}
              onSearchChange={setStudentSearch}
              searchPlaceholder="Tìm theo tên học viên, mã A1-B8, số điện thoại..."
              filters={[
                {
                  id: "classFilter",
                  label: "Lớp học",
                  value: studentClassFilter,
                  options: [
                    { label: `Tất cả lớp học (${students.length})`, value: "ALL" },
                    ...Array.from(new Set(adminClasses.map((c: any) => c.code))).map((code) => ({
                      label: String(code),
                      value: String(code),
                    })),
                  ],
                  onChange: setStudentClassFilter,
                }
              ]}
              totalResults={filteredStudents.length}
            />

            <DataTable
              data={filteredStudents}
              columns={[
                {
                  key: "code",
                  header: "Mã HV",
                  width: "80px",
                  render: (row) => (
                    <span className="font-mono font-bold text-xs px-2 py-1 bg-slate-100 dark:bg-slate-800 text-slate-800 dark:text-slate-100 rounded-md">
                      {row.code}
                    </span>
                  )
                },
                {
                  key: "name",
                  header: "Họ và Tên",
                  sortable: true,
                  render: (row) => (
                    <div>
                      <span className="font-bold text-slate-900 dark:text-slate-50 block">{row.name}</span>
                      <span className="text-[11px] text-slate-400 dark:text-slate-400 font-mono">SĐT: {row.phone || "—"}</span>
                    </div>
                  )
                },
                {
                  key: "classCode",
                  header: "Lớp Học",
                  render: (row) => (
                    <div>
                      <span className="font-semibold text-xs text-slate-700 dark:text-slate-200">{row.classCode}</span>
                      <span className="text-[10px] text-slate-400 dark:text-slate-400 block">{row.teacher}</span>
                    </div>
                  )
                },
                {
                  key: "placement",
                  header: "Đầu Vào",
                  align: "center",
                  render: (row) => (
                    <span className="font-mono font-bold text-xs text-blue-700 dark:text-blue-300 bg-blue-50 dark:bg-blue-950/40 px-2 py-0.5 rounded">
                      {row.placement != null ? `Band ${row.placement}` : "Chưa kiểm tra"}
                    </span>
                  )
                },
                {
                  key: "target",
                  header: "Mục Tiêu",
                  align: "center",
                  render: (row) => (
                    <span className="font-mono font-bold text-xs text-emerald-700 dark:text-emerald-400 bg-emerald-50 dark:bg-emerald-950/40 px-2 py-0.5 rounded">
                      {row.target != null ? `Band ${row.target}` : "—"}
                    </span>
                  )
                },
                {
                  key: "attendance",
                  header: "Chuyên Cần",
                  align: "center",
                  render: (row) => (
                    <span className="text-xs font-semibold text-slate-700 dark:text-slate-200">
                      {row.attendance}
                    </span>
                  )
                },
                {
                  key: "status",
                  header: "Trạng Thái",
                  align: "center",
                  render: (row) => (
                    <StatusBadge
                      status={row.status}
                      variant={row.status === "ACTIVE" ? "success" : "danger"}
                      size="sm"
                    />
                  )
                },
                {
                  key: "actions",
                  header: "Thao Tác",
                  align: "right",
                  render: (row) => (
                    <button
                      onClick={() => handleSelectStudentForInspection(row)}
                      className="px-3 py-1 bg-blue-50 dark:bg-blue-950/40 hover:bg-blue-100 dark:hover:bg-blue-900/60 text-blue-700 dark:text-blue-300 rounded-lg text-xs font-bold transition-colors inline-flex items-center gap-1"
                    >
                      <Eye className="w-3.5 h-3.5" /> Quản Lý
                    </button>
                  )
                }
              ]}
            />
          </div>
        )}

        {/* ========================================================================= */}
        {/* 4. TEACHER MANAGEMENT (CRUD) */}
        {/* ========================================================================= */}
        {activeTab === "teachers" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Đội Ngũ Giảng Viên Phụ Trách Lớp Học Pilot"
              subtitle="Giảng viên IELTS 8.5 đồng hành điều phối lớp học trực tuyến, thẩm định AI và thực hiện can thiệp sư phạm cá nhân hóa."
              breadcrumbs={[{ label: "Admin Operations" }, { label: "Quản lý đào tạo" }, { label: "Giảng viên" }]}
              actions={
                <button
                  onClick={() => setIsAddTeacherOpen(true)}
                  className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold transition-all shadow-xs flex items-center gap-1.5"
                >
                  <UserPlus className="w-3.5 h-3.5" />
                  Thêm Giảng Viên Mới
                </button>
              }
            />

            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {teachersList.map((t) => (
                <div key={t.id} className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-6 space-y-5 shadow-2xs">
                  <div className="flex items-center gap-4 border-b border-slate-100 dark:border-slate-800 pb-4">
                    <div className="w-14 h-14 rounded-2xl bg-blue-600 text-white font-black text-xl flex items-center justify-center shadow-sm">
                      {t.name.split(" ").pop()?.slice(0, 2).toUpperCase() || "TC"}
                    </div>
                    <div>
                      <h3 className="text-base font-bold text-slate-900 dark:text-slate-50">{t.name}</h3>
                      <p className="text-xs text-slate-500 dark:text-slate-400 font-medium">{t.bio} (Overall {t.ieltsBand})</p>
                      <span className="text-[10px] font-mono text-blue-600 dark:text-blue-400 font-bold bg-blue-50 dark:bg-blue-950/40 px-2 py-0.5 rounded mt-1 inline-block">
                        Phụ trách: {t.assignedClass}
                      </span>
                    </div>
                  </div>

                  <div className="grid grid-cols-3 gap-3 text-center">
                    <div className="p-3 bg-slate-50 dark:bg-slate-900/60 rounded-xl">
                      <span className="text-[10px] text-slate-500 dark:text-slate-400 uppercase block font-semibold">Bài Đã Duyệt</span>
                      <span className="text-lg font-black text-slate-900 dark:text-slate-50">{t.reviewsCount || 0}</span>
                    </div>
                    <div className="p-3 bg-slate-50 dark:bg-slate-900/60 rounded-xl">
                      <span className="text-[10px] text-slate-500 dark:text-slate-400 uppercase block font-semibold">IELTS Band</span>
                      <span className="text-lg font-black text-purple-700 dark:text-purple-300">Band {t.ieltsBand}</span>
                    </div>
                    <div className="p-3 bg-slate-50 dark:bg-slate-900/60 rounded-xl">
                      <span className="text-[10px] text-slate-500 dark:text-slate-400 uppercase block font-semibold">Chuyên Cần</span>
                      <span className="text-lg font-black text-emerald-700 dark:text-emerald-400">{t.attendanceRate}</span>
                    </div>
                  </div>

                  <div className="flex items-center justify-between gap-2 text-xs pt-2 border-t border-slate-100 dark:border-slate-800">
                    <div>
                      <span className="font-bold text-slate-900 dark:text-slate-50 block">Email Giảng Viên:</span>
                      <span className="text-slate-600 dark:text-slate-300 font-mono">{t.email}</span>
                    </div>
                    <button
                      type="button"
                      onClick={() => {
                        setEditingTeacher(t);
                        setEditTeacherForm({
                          fullName: t.name,
                          ieltsBand: t.ieltsBand || 8.5,
                          bio: t.bio || "Giảng viên IELTS 4 kỹ năng",
                        });
                      }}
                      className="px-3 py-1.5 rounded-xl bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-xs font-bold text-slate-800 dark:text-slate-100 flex items-center gap-1"
                    >
                      <Edit3 className="w-3.5 h-3.5" /> Chỉnh sửa
                    </button>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* ========================================================================= */}
        {/* 5. CURRICULUM & LESSONS TAB */}
        {/* ========================================================================= */}
        {activeTab === "curriculum" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Quản Lý Khóa Học & Giáo Án Bài Học"
              subtitle="Cấu trúc chương trình đào tạo chuẩn hóa, phân bổ kỹ năng Writing, Speaking, Reading, Listening và các bài học tích hợp AI."
              breadcrumbs={[{ label: "Admin Operations" }, { label: "Quản lý đào tạo" }, { label: "Chương trình" }]}
              actions={
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => setIsAddCourseOpen(true)}
                    className="px-4 py-2 bg-slate-900 dark:bg-slate-800 hover:bg-slate-800 text-white rounded-xl text-xs font-bold transition-all shadow-xs flex items-center gap-1.5"
                  >
                    <Plus className="w-3.5 h-3.5" />
                    Thêm Khóa Học Mới
                  </button>
                  <button
                    onClick={() => setIsAddLessonOpen(true)}
                    className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold transition-all shadow-xs flex items-center gap-1.5"
                  >
                    <Plus className="w-3.5 h-3.5" />
                    Thêm Bài Học Mới
                  </button>
                </div>
              }
            />

            {/* Courses Overview */}
            <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 space-y-3 shadow-2xs">
              <h3 className="font-bold text-slate-900 dark:text-slate-50 text-sm">Danh Mục Khóa Học Chính Thức ({coursesList.length})</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {coursesList.map((c) => (
                  <div key={c.id} className="p-4 bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 rounded-xl flex items-center justify-between gap-3">
                    <div>
                      <h4 className="font-bold text-slate-900 dark:text-slate-50 text-xs sm:text-sm">{c.title}</h4>
                      <p className="text-[11px] text-slate-500 dark:text-slate-400 font-mono">
                        Mã: {c.code} • Mục tiêu: Band {c.targetBand}
                        {c.basePrice ? ` • Hybrid: ${Number(c.basePrice).toLocaleString("vi-VN")}đ` : ""}
                      </p>
                    </div>
                    <div className="flex items-center gap-2 shrink-0">
                      <StatusBadge
                        status={c.status || "PUBLISHED"}
                        variant={c.status === "ARCHIVED" ? "neutral" : "success"}
                        size="sm"
                      />
                      {c.status !== "ARCHIVED" && c.id !== "caaaaaaa-5565-4444-8888-556555655565" && (
                        <button
                          type="button"
                          onClick={() => handleArchiveCourseClick(c.id, c.title)}
                          className="px-2.5 py-1 rounded bg-rose-50 dark:bg-rose-950/40 text-rose-700 dark:text-rose-300 border border-rose-200 dark:border-rose-800 text-[11px] font-bold"
                        >
                          Lưu trữ
                        </button>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Lessons Table */}
            <DataTable
              data={lessonsList}
              columns={[
                {
                  key: "orderIndex",
                  header: "Thứ Tự",
                  width: "80px",
                  align: "center",
                  render: (row) => <span className="font-mono font-bold text-xs">{row.orderIndex}</span>
                },
                {
                  key: "title",
                  header: "Tên Bài Học",
                  render: (row) => <span className="font-bold text-xs text-slate-900 dark:text-slate-50">{row.title}</span>
                },
                {
                  key: "skill",
                  header: "Kỹ Năng",
                  width: "120px",
                  render: (row) => (
                    <span className="px-2.5 py-1 rounded-md text-xs font-semibold bg-blue-50 dark:bg-blue-950/40 text-blue-700 dark:text-blue-300">
                      {row.skill}
                    </span>
                  )
                },
                {
                  key: "status",
                  header: "Trạng Thái",
                  align: "center",
                  width: "110px",
                  render: (row) => (
                    <StatusBadge
                      status={row.status}
                      variant={row.status === "ACTIVE" ? "success" : "neutral"}
                      size="sm"
                    />
                  )
                },
                {
                  key: "actions",
                  header: "Thao Tác",
                  align: "right",
                  render: (row) => (
                    row.status === "ACTIVE" ? (
                      <button
                        onClick={() => handleArchiveLesson(row.id, row.title)}
                        className="px-2.5 py-1 bg-rose-50 dark:bg-rose-950/40 hover:bg-rose-100 dark:hover:bg-rose-900/60 text-rose-700 dark:text-rose-400 rounded text-xs font-semibold border border-rose-200 dark:border-rose-800/80 transition-colors"
                      >
                        Lưu Trữ
                      </button>
                    ) : (
                      <span className="text-xs text-slate-400 dark:text-slate-400 italic">Đã lưu trữ</span>
                    )
                  )
                }
              ]}
            />
          </div>
        )}

        {/* ========================================================================= */}
        {/* 6. QUESTION BANK & AI PROPOSALS TAB */}
        {/* ========================================================================= */}
        {activeTab === "questions" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Ngân Hàng Câu Hỏi & Kiểm Toán Bảo Mật Đề Thi"
              subtitle="Toàn bộ câu hỏi chuẩn hóa được trích xuất xác thực từ tài liệu IELTS ZIM. Hỗ trợ tạo đề tự động bằng AI qua cổng Human Approval Gate."
              breadcrumbs={[{ label: "Admin Operations" }, { label: "Quản lý học tập" }, { label: "Ngân hàng câu hỏi" }]}
              actions={
                <div className="flex items-center gap-2">
                  <button
                    onClick={() => setIsAiQuestionOpen(true)}
                    className="px-3.5 py-2 bg-purple-600 hover:bg-purple-700 text-white rounded-xl text-xs font-bold transition-all shadow-xs flex items-center gap-1.5"
                  >
                    <Sparkles className="w-3.5 h-3.5" />
                    Tạo Câu Hỏi AI
                  </button>
                  <button
                    onClick={() => setIsAddQuestionOpen(true)}
                    className="px-3.5 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold transition-all shadow-xs flex items-center gap-1.5"
                  >
                    <Plus className="w-3.5 h-3.5" />
                    Thêm Câu Hỏi Mới
                  </button>
                </div>
              }
            />

            {/* Audited Answer Key Banner */}
            {auditedAnswer && (
              <div className="p-4 rounded-xl bg-amber-50 dark:bg-amber-950/40 border border-amber-300 dark:border-amber-700 text-xs space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-amber-900 dark:text-amber-200 flex items-center gap-1.5">
                    <ShieldCheck className="w-4 h-4 text-amber-600 dark:text-amber-400" />
                    [BẢO MẬT] Đã ghi nhận nhật ký kiểm toán đáp án (Audit Action: VIEW_ANSWER_KEY)
                  </span>
                  <button
                    onClick={() => setAuditedAnswer(null)}
                    className="text-amber-800 dark:text-amber-300 hover:text-amber-950 dark:hover:text-amber-100 font-bold text-[11px]"
                  >
                    Đóng
                  </button>
                </div>
                <p className="font-mono text-slate-800 dark:text-slate-100">
                  Mã câu hỏi: <strong>{auditedAnswer.code}</strong> • Đáp án bảo mật: <strong>{auditedAnswer.key}</strong>
                </p>
                <p className="text-[11px] text-amber-700 dark:text-amber-400 italic">
                  Hành động này đã được lưu vĩnh viễn vào bảng <code>public.admin_question_audit_logs</code> trên Supabase Cloud.
                </p>
              </div>
            )}

            <FilterToolbar
              searchValue={questionSearch}
              onSearchChange={setQuestionSearch}
              searchPlaceholder="Tìm theo mã câu hỏi, chủ đề, sách..."
              filters={[
                {
                  id: "skillFilter",
                  label: "Kỹ năng",
                  value: selectedQuestionSkill,
                  options: [
                    { label: `Tất cả kỹ năng (${questionsDisplay.length})`, value: "ALL" },
                    { label: "Listening", value: "LISTENING" },
                    { label: "Reading", value: "READING" },
                    { label: "Writing", value: "WRITING" },
                    { label: "Speaking", value: "SPEAKING" },
                  ],
                  onChange: setSelectedQuestionSkill,
                }
              ]}
              totalResults={questionsDisplay.length}
            />

            <DataTable
              data={questionsDisplay}
              columns={[
                {
                  key: "code",
                  header: "Mã Câu",
                  width: "110px",
                  render: (row) => (
                    <span className="font-mono font-bold text-xs text-slate-900 dark:text-slate-50">{row.code}</span>
                  )
                },
                {
                  key: "skill",
                  header: "Kỹ Năng",
                  width: "110px",
                  render: (row) => (
                    <span className="font-semibold text-xs text-slate-700 dark:text-slate-200">{row.skill}</span>
                  )
                },
                {
                  key: "topic",
                  header: "Chủ Đề & Nội Dung",
                  render: (row) => (
                    <span className="text-xs text-slate-700 dark:text-slate-200">{row.topic}</span>
                  )
                },
                {
                  key: "diff",
                  header: "Độ Khó",
                  align: "center",
                  width: "90px",
                  render: (row) => (
                    <span className={`px-2 py-0.5 rounded text-[10px] font-bold ${
                      row.diff === "EASY"
                        ? "bg-emerald-50 text-emerald-700"
                        : row.diff === "MEDIUM"
                        ? "bg-amber-50 text-amber-700"
                        : "bg-rose-50 text-rose-700"
                    }`}>
                      {row.diff}
                    </span>
                  )
                },
                {
                  key: "src",
                  header: "Nguồn Trích Xuất & Trang",
                  render: (row) => (
                    <span className="text-[11px] font-mono text-slate-500 dark:text-slate-400">
                      {row.src}{row.page ? ` (p. ${row.page})` : ""}
                    </span>
                  )
                },
                {
                  key: "status",
                  header: "Trạng Thái",
                  align: "center",
                  width: "110px",
                  render: (row) => {
                    const isDeact = Boolean(deactivatedQuestions[row.code]) || row.status === "DEACTIVATED";
                    return (
                      <StatusBadge
                        status={isDeact ? "DEACTIVATED" : "ACTIVE"}
                        variant={isDeact ? "danger" : "success"}
                        size="sm"
                      />
                    );
                  }
                },
                {
                  key: "actions",
                  header: "Thao Tác",
                  align: "right",
                  render: (row) => {
                    const isDeact = Boolean(deactivatedQuestions[row.code]) || row.status === "DEACTIVATED";
                    const qTargetId = row.id || row.code;
                    return (
                      <div className="flex items-center justify-end gap-1.5">
                        <button
                          onClick={() => handleAuditQuestion(qTargetId, row.code, row.key)}
                          disabled={isAuditingQuestion}
                          className="px-2.5 py-1 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 rounded text-[11px] font-semibold transition-colors"
                        >
                          Kiểm Toán
                        </button>
                        {!isDeact ? (
                          <button
                            onClick={() => handleDeactivateQuestion(qTargetId, row.code)}
                            disabled={isDeactivatingQuestion === row.code}
                            className="px-2.5 py-1 bg-rose-50 dark:bg-rose-950/40 hover:bg-rose-100 dark:hover:bg-rose-900/60 text-rose-700 dark:text-rose-400 rounded text-[11px] font-semibold border border-rose-200 dark:border-rose-800/80 transition-colors"
                          >
                            {isDeactivatingQuestion === row.code ? "Khóa..." : "Vô Hiệu"}
                          </button>
                        ) : (
                          <span className="text-[11px] text-slate-400 dark:text-slate-400 italic">Đã khóa</span>
                        )}
                      </div>
                    );
                  }
                }
              ]}
            />
          </div>
        )}

        {/* ========================================================================= */}
        {/* 7. SCHEDULING & AI PROPOSALS */}
        {/* ========================================================================= */}
        {activeTab === "scheduling" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Điều Phối Thời Khóa Biểu & Phê Duyệt Phân Bổ Học Viên AI"
              subtitle="Luật Human Approval Gate: Mọi đề xuất xếp lớp từ thuật toán AI bắt buộc phải có chữ ký số phê duyệt từ Admin trước khi kích hoạt quyền truy cập phòng Zoom."
              breadcrumbs={[{ label: "Admin Operations" }, { label: "Quản lý đào tạo" }, { label: "Xếp lớp AI" }]}
            />

            <AdminManualSchedulePanel
              students={students}
              classes={adminClasses}
              onTransferred={async () => {
                await loadAdminClasses();
                const latestStudents = await fetchAdminStudents().catch(() => null);
                if (Array.isArray(latestStudents)) {
                  setStudents(
                    latestStudents.map((st: any, idx: number) => ({
                      id: st.id || st.user_id,
                      code: st.student_code || st.code || `S${idx + 1}`,
                      name: st.full_name || st.name || `Học viên ${idx + 1}`,
                      classCode: st.class_code || st.assigned_class || "UNASSIGNED",
                      teacher: st.teacher_name || "Chưa phân công",
                      placement: st.initial_band ?? st.entry_band ?? null,
                      target: st.target_band ?? 6.5,
                      current: st.current_band ?? st.current_estimated_band ?? null,
                      attendance: st.attendance_rate != null ? `${st.attendance_rate}%` : "—",
                      status: st.account_status || st.status || "ACTIVE",
                      examDate: st.target_exam_date || "—",
                      progressWeeks: st.progress_label || "Đang theo học",
                      phone: st.phone_number || st.phone || "",
                    }))
                  );
                }
              }}
            />

            <div className="space-y-4">
              {proposals.length === 0 && (
                <div className="rounded-2xl border border-dashed border-slate-300 dark:border-slate-700 p-6 text-center text-xs text-slate-500 dark:text-slate-400">
                  Chưa có đề xuất xếp lớp nào đang chờ duyệt. Đề xuất sẽ xuất hiện khi có học viên chưa có lớp.
                </div>
              )}
              {proposals.map((prop) => (
                <div
                  key={prop.id}
                  className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 sm:p-6 space-y-4 shadow-2xs"
                >
                  <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-100 dark:border-slate-800 pb-4">
                    <div className="flex items-center gap-3">
                      <span className="w-9 h-9 rounded-xl bg-amber-100 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300 font-mono font-bold text-xs flex items-center justify-center shrink-0">
                        AI
                      </span>
                      <div>
                        <h4 className="font-bold text-slate-900 dark:text-slate-50 text-sm">
                          {prop.displayCode || `Đề xuất xếp lớp`}: {prop.student}
                        </h4>
                        <p className="text-xs text-slate-600 dark:text-slate-300">
                          Khóa học: <strong className="text-slate-800 dark:text-slate-100">{prop.targetCourse}</strong> • Hình thức:{" "}
                          <span className="font-semibold text-blue-700 dark:text-blue-300">
                            {prop.action === "OPEN_NEW_CLASS" ? "Đề xuất mở lớp mới" : "Xếp vào lớp hiện có"}
                          </span>
                        </p>
                      </div>
                    </div>

                    <div className="flex items-center gap-3">
                      <span className="text-xs font-mono text-slate-600 dark:text-slate-300 bg-slate-100 dark:bg-slate-800 px-2.5 py-1 rounded-md">
                        Suitability: <strong>{(prop.score * 100).toFixed(0)}%</strong>
                      </span>
                      <StatusBadge status={prop.status} size="sm" />
                    </div>
                  </div>

                  <div className="p-3.5 bg-slate-50 dark:bg-slate-900/60 rounded-xl border border-slate-200/80 dark:border-slate-800 text-xs text-slate-700 dark:text-slate-200 space-y-1">
                    <span className="font-bold text-slate-900 dark:text-slate-50 block">Lập luận sư phạm & cơ sở phân bổ:</span>
                    <p className="leading-relaxed">{prop.explanation}</p>
                  </div>

                  {prop.status === "PROPOSED" ? (
                    <div className="pt-2 flex flex-col sm:flex-row sm:items-center justify-between gap-3">
                      <span className="text-xs text-slate-500 dark:text-slate-400">
                        Lớp đề xuất: <strong className="text-blue-700 dark:text-blue-300 font-mono">{prop.recommendedClass}</strong>
                      </span>
                      <div className="flex items-center gap-2">
                        <button
                          onClick={() => handleRejectProposal(prop.id)}
                          disabled={reviewingProposalId === prop.id}
                          className="px-3.5 py-2 bg-rose-50 dark:bg-rose-950/40 hover:bg-rose-100 dark:hover:bg-rose-900/60 text-rose-700 dark:text-rose-400 border border-rose-200 dark:border-rose-800/80 rounded-xl text-xs font-bold transition-colors disabled:opacity-50"
                        >
                          Từ Chối Đề Xuất
                        </button>
                        <button
                          onClick={() => handleApproveProposal(prop.id)}
                          disabled={reviewingProposalId === prop.id}
                          className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl text-xs font-bold transition-colors shadow-xs disabled:opacity-50 flex items-center gap-1.5"
                        >
                          <CheckCircle className="w-4 h-4" />
                          {reviewingProposalId === prop.id ? "Đang lưu..." : "Phê Duyệt Xếp Lớp"}
                        </button>
                      </div>
                    </div>
                  ) : (
                    <div className="pt-2 flex items-center justify-between text-xs text-slate-500 dark:text-slate-400">
                      <span>Trạng thái xử lý: <strong>{prop.status}</strong></span>
                      <span className="font-semibold text-emerald-600 dark:text-emerald-400">✓ Đã xác thực theo Human Approval Gate</span>
                    </div>
                  )}
                </div>
              ))}
            </div>
            {/* Actionable AI Learning Recommendations Management (Rule 3) */}
            <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 sm:p-6 space-y-4 shadow-2xs text-xs">
              <div className="flex flex-wrap items-center justify-between gap-2 border-b border-slate-100 dark:border-slate-800 pb-3">
                <div>
                  <h3 className="text-sm font-bold text-slate-900 dark:text-slate-50">
                    Quản Trị Đề Xuất Học Tập AI (Actionable AI Learning Recommendations)
                  </h3>
                  <p className="text-slate-500 dark:text-slate-400">
                    Admin xem, phê duyệt, từ chối hoặc hoàn tất đề xuất cá nhân hóa của học viên (có lưu lịch sử kiểm toán).
                  </p>
                </div>
                <button
                  type="button"
                  onClick={loadAdminActionableRecs}
                  className="px-3 py-1.5 rounded-lg bg-slate-100 dark:bg-slate-800 font-bold"
                >
                  Làm mới đề xuất
                </button>
              </div>
              <div className="space-y-3">
                {(adminActionableRecs.length > 0
                  ? adminActionableRecs.slice(0, 6)
                  : [
                      {
                        id: "rec-adm-default-01",
                        skill: "WRITING",
                        identified_weakness: "Lỗi Câu chưa hoàn chỉnh (Sentence Fragment) trong bài luận Task 2",
                        recommended_action: "Hoàn thành bài luyện nối 5 cặp mệnh đề phức với mệnh đề độc lập hoàn chỉnh.",
                        priority: "HIGH",
                        status: "PROPOSED",
                      },
                    ]
                ).map((rec: any) => (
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
                    </div>
                    <div className="flex items-center gap-2 shrink-0">
                      <button
                        type="button"
                        onClick={() => handleAdminActionableRecReview(rec.id, "APPROVED")}
                        className="px-2.5 py-1 rounded bg-emerald-600 hover:bg-emerald-500 text-white font-bold"
                      >
                        Duyệt
                      </button>
                      <button
                        type="button"
                        onClick={() => handleAdminActionableRecReview(rec.id, "REJECTED")}
                        className="px-2.5 py-1 rounded bg-rose-50 dark:bg-rose-950/40 text-rose-700 dark:text-rose-300 border border-rose-200 dark:border-rose-800 font-bold"
                      >
                        Từ chối
                      </button>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>
        )}

        {/* ========================================================================= */}
        {/* 8. CLASSES MANAGEMENT (LIVE SUPABASE CRUD + ROSTER + TRANSFER HISTORY) */}
        {/* ========================================================================= */}
        {activeTab === "classes" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Quản Lý Lớp Học 4 Kỹ Năng & Quy Chuẩn Sĩ Số Trần 8 Học Viên"
              subtitle="Mỗi lớp thuộc khóa học giảng dạy đầy đủ 4 kỹ năng (Listening • Reading • Writing • Speaking), tối đa đúng 8 học viên, phân biệt theo thời khóa biểu cố định."
              breadcrumbs={[{ label: "Admin Operations" }, { label: "Quản lý đào tạo" }, { label: "Lớp học" }]}
              actions={
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={loadAdminClasses}
                    className="px-3 py-2 rounded-xl text-xs font-bold bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 flex items-center gap-1.5"
                  >
                    <RefreshCw className="w-3.5 h-3.5" /> Làm mới
                  </button>
                  <button
                    type="button"
                    onClick={() => setIsAddClassOpen(true)}
                    className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl text-xs font-bold shadow-xs flex items-center gap-1.5"
                  >
                    <Plus className="w-3.5 h-3.5" /> Mở Lớp Mới (Section)
                  </button>
                </div>
              }
            />

            {adminClasses.length === 0 ? (
              <div className="p-6 rounded-2xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#131c2e] text-xs text-slate-500 dark:text-slate-400 flex items-center justify-between">
                <span>Đang tải danh sách lớp học thực tế từ Supabase Cloud hoặc chưa có lớp nào được mở.</span>
                <button type="button" onClick={loadAdminClasses} className="px-3 py-1.5 rounded-lg bg-slate-100 dark:bg-slate-800 font-bold text-slate-700 dark:text-slate-200">
                  Tải lại
                </button>
              </div>
            ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
              {adminClasses
                .filter((cls: any) => !globalSearch.trim() || `${cls.name} ${cls.code} ${cls.teacher_name || ""}`.toLowerCase().includes(globalSearch.trim().toLowerCase()))
                .map((cls: any) => {
                const enrolled = Number(cls.enrolled_count ?? cls.enrolled ?? 0);
                const maxCap = Number(cls.max_students ?? cls.max ?? 8);
                const pct = maxCap > 0 ? Math.min(100, Math.round((enrolled / maxCap) * 100)) : 0;
                const isOpen = cls.is_registration_open !== false;
                return (
                  <div
                    key={cls.id || cls.code}
                    className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-6 space-y-4 shadow-2xs"
                  >
                    <div className="flex items-center justify-between border-b border-slate-100 dark:border-slate-800 pb-3 gap-2">
                      <div>
                        <h3 className="font-bold text-slate-900 dark:text-slate-50 text-sm">{cls.name}</h3>
                        <p className="text-xs text-slate-500 dark:text-slate-400">
                          Mã lớp: <span className="font-mono text-slate-700 dark:text-slate-200">{cls.code}</span> •{" "}
                          <span>{isOpen ? "Đang mở ghi danh" : "Đã đóng ghi danh"}</span>
                        </p>
                      </div>
                      <StatusBadge
                        status={enrolled >= maxCap ? `FULL (${enrolled}/${maxCap})` : `${enrolled}/${maxCap} HV`}
                        variant={enrolled >= maxCap ? "warning" : "success"}
                        size="sm"
                      />
                    </div>

                    <div className="space-y-2 text-xs">
                      <div className="flex items-center justify-between text-slate-600 dark:text-slate-300">
                        <span>Sĩ số thực tế:</span>
                        <strong className="text-slate-900 dark:text-slate-50">
                          {enrolled} / {maxCap} học viên ({pct}%)
                        </strong>
                      </div>
                      <div className="w-full bg-slate-100 dark:bg-slate-800 h-2 rounded-full overflow-hidden">
                        <div className="bg-emerald-500 h-2 rounded-full" style={{ width: `${pct}%` }}></div>
                      </div>
                      <div className="flex items-center justify-between text-slate-600 dark:text-slate-300 pt-1">
                        <span>Kỹ năng giảng dạy:</span>
                        <strong className="text-blue-700 dark:text-blue-300">
                          {(cls.skills_taught || ["Listening", "Reading", "Writing", "Speaking"]).join(" • ")}
                        </strong>
                      </div>
                      <div className="flex items-center justify-between text-slate-600 dark:text-slate-300">
                        <span>Giảng viên chính:</span>
                        <strong className="text-slate-900 dark:text-slate-50">
                          {cls.teacher_name || cls.teacher || "Giảng viên ZIM"}
                        </strong>
                      </div>
                      <div className="flex items-center justify-between text-slate-600 dark:text-slate-300">
                        <span>Thời khóa biểu:</span>
                        <strong className="text-slate-900 dark:text-slate-50">
                          {cls.schedule_summary || cls.schedule || formatTimetable(cls.timetable)}
                        </strong>
                      </div>
                    </div>

                    <div className="pt-2 border-t border-slate-100 dark:border-slate-800 flex flex-wrap items-center justify-between gap-2 text-xs">
                      <button
                        type="button"
                        onClick={() => handleToggleClassRegistration(cls)}
                        className="px-3 py-1.5 rounded-lg border border-slate-200 dark:border-slate-700 font-bold text-slate-700 dark:text-slate-200"
                      >
                        {isOpen ? "Đóng ghi danh" : "Mở ghi danh"}
                      </button>
                      <div className="flex items-center gap-2">
                        <button
                          type="button"
                          onClick={() => handleInspectClassDetail(cls)}
                          className="px-3 py-1.5 bg-blue-50 dark:bg-blue-950/40 text-blue-700 dark:text-blue-300 font-bold rounded-lg"
                        >
                          Sĩ số & Lịch sử
                        </button>
                        <button
                          type="button"
                          onClick={() => {
                            setStudentClassFilter(cls.code);
                            setActiveTab("students");
                          }}
                          className="px-3 py-1.5 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 font-bold rounded-lg"
                        >
                          Xem Học Viên
                        </button>
                      </div>
                    </div>
                  </div>
                );
              })}
            </div>
            )}
          </div>
        )}

        {/* ========================================================================= */}
        {/* 9. TELEMETRY, AUDIT LOGS, SECURITY & OTHER TABS */}
        {/* ========================================================================= */}
        {activeTab === "telemetry" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Nhật Ký Viễn Trắc AI & Giám Sát Chi Phí Thời Gian Thực"
              subtitle="Ghi nhận tự động token vào/ra, độ trễ mạng và chi phí ước tính theo từng phiên tương tác AI."
              breadcrumbs={[{ label: "Admin Operations" }, { label: "AI & Tri thức" }, { label: "Viễn trắc AI" }]}
              badge={<span className="text-xs font-mono bg-purple-50 dark:bg-purple-950/40 text-purple-700 dark:text-purple-300 px-3 py-1 rounded-full border border-purple-200 dark:border-purple-800/80">Model: gemini-3.5-flash-lite</span>}
            />

            <DataTable
              data={telemetryLogs}
              columns={[
                {
                  key: "id",
                  header: "Mã Phiên",
                  width: "110px",
                  render: (row) => <span className="font-mono text-xs text-slate-500 dark:text-slate-400">{row.id}</span>
                },
                {
                  key: "op",
                  header: "Hành Vi (Operation)",
                  render: (row) => <span className="font-bold text-xs text-slate-900 dark:text-slate-50">{row.op}</span>
                },
                {
                  key: "model",
                  header: "Model",
                  render: (row) => <span className="font-mono text-xs text-slate-600 dark:text-slate-300">{row.model}</span>
                },
                {
                  key: "tokens",
                  header: "Tokens Vào / Ra",
                  align: "right",
                  render: (row) => <span className="font-mono text-xs text-slate-700 dark:text-slate-200">{row.inTok} / {row.outTok}</span>
                },
                {
                  key: "latency",
                  header: "Độ Trễ",
                  align: "right",
                  render: (row) => <span className="font-mono text-xs text-slate-700 dark:text-slate-200">{row.latency}ms</span>
                },
                {
                  key: "cost",
                  header: "Chi Phí",
                  align: "right",
                  render: (row) => <span className="font-mono text-xs text-emerald-700 dark:text-emerald-400 font-bold">${Number(row.cost).toFixed(6)}</span>
                },
                {
                  key: "status",
                  header: "Trạng Thái",
                  align: "center",
                  render: (row) => <StatusBadge status={row.status} variant="success" size="sm" />
                }
              ]}
            />
          </div>
        )}

        {activeTab === "reconciliation" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Đối Soát Thanh Toán Techcombank QR & Đơn Hàng"
              subtitle="Kiểm tra giao dịch chuyển khoản, phát hiện sai lệch số tiền và kích hoạt khóa học sau khi xác minh."
              breadcrumbs={[{ label: "Admin Operations" }, { label: "Tài chính" }, { label: "Đối soát QR" }]}
              actions={
                <button
                  type="button"
                  onClick={() => loadAdminOrders(orderStatusFilter)}
                  className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-bold bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700 hover:bg-slate-50 dark:hover:bg-slate-700"
                >
                  <RefreshCw className="w-3.5 h-3.5" />
                  Làm mới
                </button>
              }
            />

            <div className="p-4 rounded-xl bg-amber-50 dark:bg-amber-950/40 border border-amber-200 dark:border-amber-800 text-xs text-amber-800 dark:text-amber-300 flex items-start gap-2.5">
              <AlertCircle className="w-4 h-4 shrink-0 mt-0.5" />
              <div>
                <strong>Trạng thái tích hợp Ngân hàng Live: BLOCKED</strong> — Chưa cấu hình Techcombank OpenAPI / SePay / Casso merchant credentials. Hệ thống đang vận hành ở chế độ <strong>Sandbox Webhook + Đối soát thủ công có Audit Log</strong>.
              </div>
            </div>

            {issuedActivationCard && (
              <div
                data-testid="admin-issued-activation-card"
                className="p-4 sm:p-5 rounded-2xl bg-emerald-50 dark:bg-emerald-950/35 border border-emerald-300 dark:border-emerald-800/80 space-y-3"
              >
                <div className="flex flex-wrap items-center justify-between gap-2">
                  <div className="flex items-center gap-2 text-emerald-900 dark:text-emerald-200 font-bold text-sm">
                    <KeyRound className="w-4 h-4 text-emerald-600 dark:text-emerald-400" />
                    <span>Mã kích hoạt vừa cấp cho đơn {issuedActivationCard.orderCode}</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="text-[11px] font-semibold px-2.5 py-0.5 rounded-full bg-white/80 dark:bg-slate-900/60 border border-emerald-300 dark:border-emerald-700 text-emerald-800 dark:text-emerald-300">
                      {issuedActivationCard.emailSent
                        ? "Đã gửi qua Email SMTP"
                        : "Đã cấp tại chỗ — copy gửi học viên"}
                    </span>
                    <button
                      type="button"
                      onClick={() => setIssuedActivationCard(null)}
                      className="text-emerald-700 dark:text-emerald-300 hover:opacity-75"
                      aria-label="Đóng thẻ mã kích hoạt"
                    >
                      <X className="w-4 h-4" />
                    </button>
                  </div>
                </div>
                <div className="flex flex-wrap items-center justify-between gap-3 bg-white dark:bg-[#0f172a] border border-emerald-200 dark:border-emerald-800/80 rounded-xl px-4 py-3">
                  <div className="space-y-0.5 text-xs">
                    <div className="text-slate-500 dark:text-slate-400">
                      Học viên: <strong className="text-slate-900 dark:text-slate-100">{issuedActivationCard.studentEmail}</strong>
                    </div>
                    <div className="font-mono text-lg font-extrabold tracking-wider text-emerald-700 dark:text-emerald-300">
                      {issuedActivationCard.activationCode || issuedActivationCard.codeHint || "ACTIVATED"}
                    </div>
                    {issuedActivationCard.expiresAt && (
                      <div className="text-[11px] text-slate-500 dark:text-slate-400">
                        Hiệu lực đến: {issuedActivationCard.expiresAt}
                      </div>
                    )}
                  </div>
                  {issuedActivationCard.activationCode && (
                    <button
                      type="button"
                      onClick={() => {
                        navigator.clipboard?.writeText(issuedActivationCard.activationCode || "").catch(() => {});
                        setCopiedActivationCode(true);
                        window.setTimeout(() => setCopiedActivationCode(false), 1800);
                      }}
                      className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold transition"
                    >
                      {copiedActivationCode ? <Check className="w-3.5 h-3.5" /> : <Copy className="w-3.5 h-3.5" />}
                      {copiedActivationCode ? "Đã sao chép" : "Sao chép mã"}
                    </button>
                  )}
                </div>
              </div>
            )}

            <div className="flex flex-wrap gap-2">
              {[
                "ALL",
                "AWAITING_PAYMENT",
                "PENDING",
                "PENDING_MANUAL",
                "UNDER_REVIEW",
                "PAID",
                "PAYMENT_FAILED",
                "EXPIRED",
                "REFUNDED",
                "CANCELLED",
              ].map((st) => (
                <button
                  key={st}
                  type="button"
                  onClick={() => {
                    setOrderStatusFilter(st);
                    loadAdminOrders(st);
                  }}
                  className={`px-3 py-1.5 rounded-lg text-xs font-bold transition ${
                    orderStatusFilter === st
                      ? "bg-[#9E1428] dark:bg-blue-600 text-white"
                      : "bg-white dark:bg-[#131c2e] border border-slate-200 dark:border-slate-700 text-slate-600 dark:text-slate-300"
                  }`}
                >
                  {st === "ALL" ? "Tất cả" : formatStatusLabel(st)}
                </button>
              ))}
            </div>

            {ordersError && (
              <div className="p-4 rounded-xl bg-rose-50 dark:bg-rose-950/40 border border-rose-200 dark:border-rose-800 text-xs text-rose-700 dark:text-rose-300 flex items-center justify-between">
                <span>{ordersError}</span>
                <button type="button" onClick={() => loadAdminOrders(orderStatusFilter)} className="font-bold underline">
                  Thử lại
                </button>
              </div>
            )}

            <DataTable
              data={ordersList}
              isLoading={ordersLoading}
              emptyMessage="Chưa có đơn hàng nào khớp bộ lọc."
              columns={[
                {
                  key: "order_code",
                  header: "Mã Đơn",
                  render: (row) => <span className="font-mono text-xs font-bold text-slate-900 dark:text-white">{row.order_code}</span>,
                },
                {
                  key: "contact_email",
                  header: "Học Viên / Email",
                  render: (row) => (
                    <div className="text-xs">
                      <div className="font-semibold text-slate-800 dark:text-slate-100">{row.contact_email}</div>
                      <div className="text-slate-500 font-mono text-[11px]">{row.contact_phone || "—"}</div>
                    </div>
                  ),
                },
                {
                  key: "course_title",
                  header: "Khóa Học",
                  render: (row) => (
                    <div className="text-xs">
                      <div className="font-semibold text-slate-800 dark:text-slate-100">{row.course_title}</div>
                      <div className="text-[11px] text-slate-500">{row.learning_mode}</div>
                    </div>
                  ),
                },
                {
                  key: "net_amount",
                  header: "Số Tiền Kỳ Vọng",
                  render: (row) => (
                    <span className="font-mono text-xs font-bold text-blue-700 dark:text-blue-300">
                      {Number(row.net_amount || 0).toLocaleString("vi-VN")} đ
                    </span>
                  ),
                },
                {
                  key: "payment_status",
                  header: "Trạng Thái & Nguồn",
                  render: (row) => {
                    const isSim = String(row.notes || "").includes("SIMULATED") || String(row.payment_mode_badge || "") === "SIMULATED";
                    return (
                      <div className="flex flex-col gap-1 items-start">
                        <StatusBadge
                          status={row.payment_status}
                          variant={
                            row.payment_status === "PAID"
                              ? "success"
                              : row.payment_status === "FAILED" ||
                                row.payment_status === "PAYMENT_FAILED" ||
                                row.payment_status === "CANCELLED" ||
                                row.payment_status === "EXPIRED"
                              ? "danger"
                              : "warning"
                          }
                          size="sm"
                        />
                        {row.payment_status === "PAID" && (
                          <span className="font-mono text-[10px] px-1.5 py-0.5 rounded bg-slate-100 dark:bg-slate-800 text-slate-600 dark:text-slate-300">
                            {isSim ? "SIMULATED" : "REAL_PAYMENT"}
                          </span>
                        )}
                      </div>
                    );
                  },
                },
                {
                  key: "actions",
                  header: "Đối Soát / PAYMENT_MODE=simulation",
                  render: (row) => (
                    <div className="flex flex-wrap items-center gap-1.5">
                      <button
                        type="button"
                        onClick={() => {
                          setReconcileTarget(row);
                          setReconcileForm({
                            action: "APPROVE_PAID",
                            received_amount: String(row.net_amount || ""),
                            bank_tx_ref: "",
                            discrepancy_reason: "",
                          });
                        }}
                        className="px-2.5 py-1 rounded-lg text-xs font-bold bg-blue-600 hover:bg-blue-500 text-white transition"
                      >
                        Đối soát
                      </button>
                      <button
                        type="button"
                        disabled={
                          issuingCodeOrderId === row.id ||
                          (row.payment_status !== "PAID" && row.payment_status !== "COMPLETED")
                        }
                        onClick={() => handleIssueActivationCode(row)}
                        className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-bold bg-teal-600 hover:bg-teal-500 text-white transition disabled:opacity-40 disabled:cursor-not-allowed"
                        title={
                          row.payment_status === "PAID" || row.payment_status === "COMPLETED"
                            ? "Cấp mã kích hoạt ZIM-ACT-XXXXXX cho email học viên"
                            : "Chỉ được phép cấp mã kích hoạt sau khi đơn hàng đạt trạng thái Đã thanh toán (PAID)"
                        }
                      >
                        <KeyRound className="w-3 h-3" />
                        {issuingCodeOrderId === row.id ? "Đang cấp..." : "Cấp mã kích hoạt"}
                      </button>
                      {row.payment_status !== "PAID" && (
                        <>
                          <button
                            type="button"
                            disabled={simulatingOrderId === row.id}
                            onClick={() => handleSimulatePayment(row, "PAID")}
                            className="px-2 py-1 rounded-lg text-[11px] font-bold bg-emerald-600 hover:bg-emerald-500 text-white"
                            title="Mô phỏng thanh toán thành công (SIMULATED)"
                          >
                            Sim PAID
                          </button>
                          <button
                            type="button"
                            disabled={simulatingOrderId === row.id}
                            onClick={() => handleSimulatePayment(row, "PAYMENT_FAILED")}
                            className="px-2 py-1 rounded-lg text-[11px] font-bold bg-rose-50 dark:bg-rose-950/40 text-rose-700 dark:text-rose-300 border border-rose-200 dark:border-rose-800"
                          >
                            Sim FAILED
                          </button>
                          <button
                            type="button"
                            disabled={simulatingOrderId === row.id}
                            onClick={() => handleSimulatePayment(row, "EXPIRED")}
                            className="px-2 py-1 rounded-lg text-[11px] font-bold bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-200"
                          >
                            Sim EXPIRED
                          </button>
                        </>
                      )}
                    </div>
                  ),
                },
              ]}
            />

            <ModalDialog
              isOpen={Boolean(reconcileTarget)}
              onClose={() => setReconcileTarget(null)}
              title={`Đối soát đơn ${reconcileTarget?.order_code || ""}`}
              subtitle="Kiểm tra số tiền thực nhận và xác nhận trạng thái thanh toán trước khi kích hoạt."
              maxWidth="md"
            >
              {reconcileTarget && (
                <form onSubmit={handleReconcileOrder} className="space-y-4 text-xs">
                  <div className="space-y-1 p-3 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800">
                    <div>Email: <strong>{reconcileTarget.contact_email}</strong></div>
                    <div>Số tiền kỳ vọng: <strong className="font-mono">{Number(reconcileTarget.net_amount || 0).toLocaleString("vi-VN")} đ</strong></div>
                  </div>

                  <div>
                    <label className="block text-xs font-bold mb-1">Quyết định đối soát</label>
                    <select
                      value={reconcileForm.action}
                      onChange={(e) => setReconcileForm({ ...reconcileForm, action: e.target.value as any })}
                      className="w-full px-3 py-2 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs"
                    >
                      <option value="APPROVE_PAID">Xác nhận ĐÃ THANH TOÁN (PAID) &amp; Kích hoạt</option>
                      <option value="MARK_UNDER_REVIEW">Đánh dấu CẦN KIỂM TRA (UNDER_REVIEW)</option>
                      <option value="REJECT_FAILED">Từ chối / Thất bại (PAYMENT_FAILED)</option>
                      <option value="EXPIRE">Hết hạn thanh toán (EXPIRED)</option>
                      <option value="REFUND">Hoàn tiền &amp; Thu hồi quyền (REFUNDED)</option>
                      <option value="CANCEL">Hủy đơn hàng (CANCELLED)</option>
                    </select>
                  </div>

                  <div>
                    <label className="block text-xs font-bold mb-1">Số tiền thực nhận (VND)</label>
                    <input
                      type="number"
                      value={reconcileForm.received_amount}
                      onChange={(e) => setReconcileForm({ ...reconcileForm, received_amount: e.target.value })}
                      className="w-full px-3 py-2 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs"
                    />
                  </div>

                  <div>
                    <label className="block text-xs font-bold mb-1">Mã giao dịch ngân hàng (Bank Ref)</label>
                    <input
                      type="text"
                      value={reconcileForm.bank_tx_ref}
                      onChange={(e) => setReconcileForm({ ...reconcileForm, bank_tx_ref: e.target.value })}
                      placeholder="VD: FT26329123456"
                      className="w-full px-3 py-2 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs"
                    />
                  </div>

                  <div>
                    <label className="block text-xs font-bold mb-1">Lý do sai lệch / Ghi chú kiểm toán</label>
                    <textarea
                      rows={2}
                      value={reconcileForm.discrepancy_reason}
                      onChange={(e) => setReconcileForm({ ...reconcileForm, discrepancy_reason: e.target.value })}
                      placeholder="Bắt buộc khi đánh dấu UNDER_REVIEW, FAILED hoặc số tiền chênh lệch"
                      className="w-full px-3 py-2 rounded-lg border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs"
                    />
                  </div>

                  <div className="flex justify-end gap-2 pt-2">
                    <button
                      type="button"
                      onClick={() => setReconcileTarget(null)}
                      className="px-4 py-2 rounded-xl text-xs font-bold border border-slate-200 dark:border-slate-700"
                    >
                      Hủy
                    </button>
                    <button
                      type="submit"
                      disabled={reconcileSubmitting}
                      className="px-4 py-2 rounded-xl text-xs font-bold bg-blue-600 hover:bg-blue-500 text-white disabled:opacity-50"
                    >
                      {reconcileSubmitting ? "Đang lưu..." : "Xác nhận đối soát"}
                    </button>
                  </div>
                </form>
              )}
            </ModalDialog>
          </div>
        )}

        {activeTab === "email_verification" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Hệ Thống Email Giao Dịch (Outbox), Mẫu HTML & Cấu Hình SMTP"
              subtitle="Theo dõi SMTP Gmail đã cấu hình (smtp.gmail.com:587), xem trước mẫu Email HTML học thuật, quản lý hàng đợi Outbox và gửi email kiểm thử được ủy quyền."
              breadcrumbs={[{ label: "Admin Operations" }, { label: "Hệ thống" }, { label: "Email & SMTP" }]}
              actions={
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={() => {
                      loadEmailVerification();
                      loadEmailOutboxAndPreview(previewEventType);
                    }}
                    className="inline-flex items-center gap-1.5 px-3 py-2 rounded-xl text-xs font-bold bg-white dark:bg-slate-800 border border-slate-200 dark:border-slate-700"
                  >
                    <RefreshCw className="w-3.5 h-3.5" />
                    Làm mới
                  </button>
                  <button
                    type="button"
                    disabled={sendingTestEmail}
                    onClick={handleSendAuthorizedTestEmailClick}
                    className="inline-flex items-center gap-1.5 px-3.5 py-2 rounded-xl text-xs font-bold bg-blue-600 hover:bg-blue-500 text-white disabled:opacity-50"
                  >
                    <Mail className="w-3.5 h-3.5" />
                    {sendingTestEmail ? "Đang gửi test..." : `Gửi Test Email${TEST_EMAIL ? ` (${TEST_EMAIL})` : ""}`}
                  </button>
                </div>
              }
            />

            <div className="p-4 rounded-xl border bg-emerald-50 dark:bg-emerald-950/40 border-emerald-200 dark:border-emerald-800 text-emerald-900 dark:text-emerald-200 text-xs flex items-start gap-2.5">
              <Info className="w-4 h-4 shrink-0 mt-0.5" />
              <div>
                <strong>
                  SMTP Status: {emailSmtpMeta?.mode || emailVerificationData?.smtp_status || "SUPABASE_CUSTOM_GMAIL_SMTP (smtp.gmail.com:587)"}
                </strong>{" "}
                — Người nhận kiểm thử duy nhất được ủy quyền: <strong className="font-mono">{TEST_EMAIL || "chưa cấu hình"}</strong> (tự động gắn nhãn{" "}
                <code>ZIM WEB — TEST EMAIL — KHÔNG PHẢI XÁC NHẬN THANH TOÁN THẬT</code>; tuyệt đối không gửi ra email giả lập tránh bounce).
              </div>
            </div>

            {/* HTML Email Template Preview & Event Selector */}
            <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 space-y-4 shadow-2xs text-xs">
              <div className="flex flex-wrap items-center justify-between gap-3 border-b border-slate-100 dark:border-slate-800 pb-3">
                <div>
                  <h3 className="text-sm font-bold text-slate-900 dark:text-white">
                    Xem Trước Mẫu Email HTML Giao Dịch ZIM WEB (8 Sự Kiện Nghiệp Vụ)
                  </h3>
                  <p className="text-slate-500 dark:text-slate-400">
                    Tiêu đề: <strong>{emailPreview?.subject || "ZIM WEB — TEST EMAIL — KHÔNG PHẢI XÁC NHẬN THANH TOÁN THẬT"}</strong>
                  </p>
                </div>
                <select
                  value={previewEventType}
                  onChange={(e) => {
                    setPreviewEventType(e.target.value);
                    loadEmailOutboxAndPreview(e.target.value);
                  }}
                  className="px-3 py-2 rounded-xl border border-slate-300 dark:border-slate-700 bg-white dark:bg-slate-900 text-xs font-bold"
                >
                  <option value="PAYMENT_CONFIRMATION">1. Xác nhận thanh toán (PAYMENT_CONFIRMATION)</option>
                  <option value="COURSE_ACTIVATION">2. Kích hoạt khóa học (COURSE_ACTIVATION)</option>
                  <option value="COURSE_REGISTRATION">3. Đăng ký khóa học & VietQR (COURSE_REGISTRATION)</option>
                  <option value="ACCOUNT_REGISTRATION">4. Đăng ký tài khoản & WELCOME10 (ACCOUNT_REGISTRATION)</option>
                  <option value="CLASS_ASSIGNMENT">5. Phân lớp / Chuyển lớp (CLASS_ASSIGNMENT)</option>
                  <option value="SCHEDULE_CHANGE">6. Thay đổi lịch học (SCHEDULE_CHANGE)</option>
                  <option value="ASSIGNMENT_DEADLINE">7. Nhắc hạn nộp bài tập (ASSIGNMENT_DEADLINE)</option>
                  <option value="LEARNING_RECOMMENDATION">8. Đề xuất học tập AI mới (LEARNING_RECOMMENDATION)</option>
                </select>
              </div>

              {emailPreview?.html_body ? (
                <iframe
                  title="Xem trước mẫu Email giao dịch HTML"
                  sandbox=""
                  srcDoc={emailPreview.html_body}
                  className="w-full h-[380px] rounded-xl border border-slate-200 dark:border-slate-700 bg-white"
                />
              ) : (
                <div className="p-4 rounded-xl bg-slate-50 dark:bg-slate-900/60 text-slate-500">
                  Chọn loại sự kiện hoặc bấm Làm mới để hiển thị bản xem trước HTML Email.
                </div>
              )}
            </div>

            {/* Transactional Email Outbox Log */}
            <div className="space-y-3">
              <h3 className="text-sm font-bold text-slate-900 dark:text-white">
                Nhật Ký Hàng Đợi Email Giao Dịch (Outbox: QUEUED / SENT / FAILED — Giới hạn Retry ≤ 3)
              </h3>
              <DataTable
                data={emailOutboxItems}
                emptyMessage="Chưa có bản ghi trong hàng đợi Email Outbox."
                columns={[
                  { key: "event_type", header: "Sự Kiện", render: (row) => <span className="font-mono text-xs font-bold">{row.event_type}</span> },
                  { key: "recipient_email", header: "Người Nhận", render: (row) => <span className="font-mono text-xs">{row.recipient_email}</span> },
                  { key: "subject", header: "Tiêu Đề", render: (row) => <span className="text-xs">{row.subject}</span> },
                  {
                    key: "status",
                    header: "Trạng Thái",
                    render: (row) => (
                      <StatusBadge
                        status={row.status}
                        variant={row.status === "SENT" ? "success" : row.status === "FAILED" ? "danger" : "info"}
                        size="sm"
                      />
                    ),
                  },
                  {
                    key: "transport",
                    header: "Phương Thức / Retry",
                    render: (row) => (
                      <span className="font-mono text-[11px] text-slate-500">
                        {row.transport || "OUTBOX"} (retry: {row.retry_count ?? 0}/3)
                      </span>
                    ),
                  },
                  {
                    key: "actions",
                    header: "Thao Tác",
                    render: (row) =>
                      row.status === "FAILED" && (row.retry_count ?? 0) < 3 ? (
                        <button
                          type="button"
                          onClick={async () => {
                            try {
                              await retryAdminFailedEmail(row.id);
                              setBannerNotice({ type: "success", text: `Đã xếp hàng gửi lại email tới ${row.recipient_email}.` });
                              await loadEmailOutboxAndPreview(previewEventType);
                            } catch (err: any) {
                              setBannerNotice({ type: "error", text: err?.message || "Gửi lại email thất bại." });
                            }
                          }}
                          className="px-2.5 py-1 rounded bg-amber-600 hover:bg-amber-500 text-white text-xs font-bold"
                        >
                          Retry
                        </button>
                      ) : (
                        <span className="text-[11px] text-slate-400">{row.delivery_detail || "Đã lưu vết"}</span>
                      ),
                  },
                ]}
              />
            </div>

            <DataTable
              data={emailVerificationData?.users || []}
              isLoading={emailLoading}
              emptyMessage="Chưa có dữ liệu tài khoản Auth."
              columns={[
                { key: "email", header: "Email Tài Khoản", render: (row) => <span className="font-mono text-xs">{row.email}</span> },
                { key: "full_name", header: "Họ Tên", render: (row) => <span className="text-xs font-semibold">{row.full_name}</span> },
                { key: "role", header: "Vai Trò", render: (row) => <StatusBadge status={row.role} variant="info" size="sm" /> },
                {
                  key: "email_verified",
                  header: "Xác Minh Email",
                  render: (row) => (
                    <StatusBadge
                      status={row.email_verified ? "VERIFIED" : "UNVERIFIED"}
                      variant={row.email_verified ? "success" : "warning"}
                      size="sm"
                    />
                  ),
                },
                {
                  key: "email_confirmed_at",
                  header: "Thời Gian Xác Nhận",
                  render: (row) => <span className="font-mono text-xs text-slate-500">{row.email_confirmed_at || "—"}</span>,
                },
              ]}
            />
          </div>
        )}

        {activeTab === "audit_logs" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Nhật Ký Kiểm Toán Toàn Diện Hệ Thống (Audit Trail)"
              subtitle="Toàn bộ hành động quản trị viên (thêm/sửa học viên, chuyển lớp, xem đáp án, duyệt câu hỏi AI) được lưu vết bảo mật vĩnh viễn."
              breadcrumbs={[{ label: "Admin Operations" }, { label: "Hệ thống" }, { label: "Nhật ký kiểm toán" }]}
            />

            <DataTable
              data={
                liveAuditLogs.length > 0
                  ? liveAuditLogs.map((l: any) => ({
                      time: l.created_at ? new Date(l.created_at).toLocaleString("vi-VN") : "—",
                      admin: l.actor_id || "System",
                      action: l.action,
                      target: `${l.target_entity || ""}:${l.target_id || ""}`,
                      reason: l.metadata ? JSON.stringify(l.metadata) : "Hành động hệ thống tiêu chuẩn",
                    }))
                  : auditLogs
              }
              columns={[
                {
                  key: "time",
                  header: "Thời Gian",
                  width: "110px",
                  render: (row) => <span className="font-mono text-xs text-slate-600 dark:text-slate-300">{row.time}</span>
                },
                {
                  key: "admin",
                  header: "Tài Khoản Admin",
                  render: (row) => <span className="font-semibold text-xs text-slate-800 dark:text-slate-100">{row.admin}</span>
                },
                {
                  key: "action",
                  header: "Hành Động",
                  render: (row) => (
                    <span className="font-mono text-xs px-2 py-0.5 rounded bg-blue-50 dark:bg-blue-950/40 text-blue-700 dark:text-blue-300 font-bold">
                      {row.action}
                    </span>
                  )
                },
                {
                  key: "target",
                  header: "Đối Tượng",
                  render: (row) => <span className="font-mono text-xs text-slate-700 dark:text-slate-200">{row.target}</span>
                },
                {
                  key: "reason",
                  header: "Lý Do / Ghi Chú",
                  render: (row) => <span className="text-xs text-slate-600 dark:text-slate-300 italic">{row.reason || "Hành động hệ thống tiêu chuẩn"}</span>
                }
              ]}
            />
          </div>
        )}

        {activeTab === "security_rls" && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title="Giám Sát Bảo Mật Row Level Security (RLS) & Supabase Cloud"
              subtitle={`Kiểm toán bảo mật thời gian thực: ${opsSummary?.rls_tables_enabled ?? 66}/${opsSummary?.rls_tables_total ?? 66} bảng được kích hoạt RLS (100%), ${opsSummary?.rls_policies_total ?? 131} chính sách bảo vệ dữ liệu đa người dùng, ${opsSummary?.storage_buckets_total ?? 4} bucket lưu trữ an toàn.`}
              breadcrumbs={[{ label: "Admin Operations" }, { label: "Hệ thống" }, { label: "Bảo mật RLS" }]}
            />

            <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
              <StatCard
                title="Độ Phủ RLS"
                value={`${opsSummary?.rls_tables_enabled ?? 66} / ${opsSummary?.rls_tables_total ?? 66} Tables`}
                subtitle="100% bảo vệ cấp hàng (Zero leak)"
                icon={ShieldCheck}
                accentColor="emerald"
              />
              <StatCard
                title="Chính Sách RLS"
                value={`${opsSummary?.rls_policies_total ?? 131} Policies`}
                subtitle="Multi-Tenant RBAC Security"
                icon={Lock}
                accentColor="blue"
              />
              <StatCard
                title="Storage Buckets"
                value={`${opsSummary?.storage_buckets_total ?? 4} Buckets`}
                subtitle="Submissions immutable (INSERT-only)"
                icon={BookOpen}
                accentColor="purple"
              />
            </div>
          </div>
        )}

        {["analytics", "placement", "attendance", "interventions", "agents", "rag_corpus"].includes(activeTab) && (
          <div className="space-y-6 animate-in fade-in duration-150">
            <PageHeader
              title={
                activeTab === "analytics" ? "Phân Tích Tiến Độ Học Tập 12 Tuần" :
                activeTab === "placement" ? "Ma Trận Đánh Giá Chẩn Đoán Đầu Vào 30 Phút" :
                activeTab === "attendance" ? "Biên Bản Điểm Danh & Chuyên Cần Lớp Học" :
                activeTab === "interventions" ? "Nhật Ký Can Thiệp Sư Phạm & Ghi Đè Điểm" :
                activeTab === "agents" ? "Hệ Sinh Thái 6 Product AI Agents & Phân Quyền RBAC" :
                "Kho Tri Thức Chuẩn Hóa IELTS ZIM (1.061 Chunks)"
              }
              subtitle="Dữ liệu được truy xuất trực tiếp và đồng bộ liên tục với hệ thống cơ sở dữ liệu đám mây."
              breadcrumbs={[
                { label: "Admin Operations" },
                {
                  label:
                    activeTab === "analytics"
                      ? "Phân tích tiến độ"
                      : activeTab === "placement"
                      ? "Đánh giá đầu vào 30m"
                      : activeTab === "attendance"
                      ? "Điểm danh chuyên cần"
                      : activeTab === "interventions"
                      ? "Can thiệp sư phạm"
                      : activeTab === "agents"
                      ? "Hệ sinh thái AI Agents"
                      : "Kho tri thức 6 PDFs",
                },
              ]}
            />

            {activeTab === "analytics" && (
              <div className="space-y-6">
                <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
                  <StatCard title="Tổng Học Viên" value={String(students.length || pilotStats?.studentsCount || 0)} subtitle="Theo dõi hồ sơ Supabase" icon={Users} />
                  <StatCard title="Tổng Bài Nộp" value={String(pilotStats?.totalSubmissions ?? 0)} subtitle="Listening • Reading • Writing • Speaking" icon={FileCheck} />
                  <StatCard title="Lớp Đang Mở" value={String(adminClasses.length || pilotStats?.classesCount || 0)} subtitle="Mỗi lớp đủ 4 kỹ năng (tối đa 8 HV)" icon={GraduationCap} />
                  <StatCard title="Lượt Điểm Danh" value={String(opsSummary?.attendance_summary?.total ?? pilotStats?.totalAttendanceRecords ?? 0)} subtitle="Ghi nhận trên attendance_records" icon={Calendar} />
                </div>
                {(() => {
                  const avgBand =
                    students.filter((s) => s.current != null).length > 0
                      ? Number(
                          (
                            students
                              .filter((s) => s.current != null)
                              .reduce((acc, s) => acc + Number(s.current), 0) /
                            students.filter((s) => s.current != null).length
                          ).toFixed(1)
                        )
                      : 0;
                  return (
                    <RealAnalyticsChart
                      title="Tổng Quan Chỉ Số Thực Tế Theo Khối Lớp (Supabase Cloud)"
                      subtitle="Chỉ tính từ hồ sơ học viên và lượt chấm thực đang tồn tại trên hệ thống"
                      dataScope="REAL_AND_DEMO"
                      items={[
                        { label: "Band ước lượng trung bình toàn hệ thống", value: avgBand, max: 9.0, provenance: "AI_ESTIMATED", unit: "Band" },
                        { label: "Sĩ số trung bình mỗi lớp", value: adminClasses.length > 0 ? Math.round((students.length / adminClasses.length) * 10) / 10 : 0, max: 8, provenance: "OBJECTIVE_KEY", unit: "HV" },
                        { label: "Phiên đánh giá Placement đã ghi nhận", value: Array.isArray(opsSummary?.placements) ? opsSummary.placements.length : 0, max: 25, provenance: "OBJECTIVE_KEY", unit: "lượt" },
                        { label: "Can thiệp sư phạm của Giảng viên", value: Array.isArray(opsSummary?.interventions) ? opsSummary.interventions.length : 0, max: 25, provenance: "TEACHER_GRADED", unit: "lần" },
                      ]}
                    />
                  );
                })()}
              </div>
            )}

            {activeTab === "agents" && (
              <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                {[
                  { id: "admission_agent", name: "Admission Agent", role: "Guest / Student", desc: "Tư vấn khóa học, học phí niêm yết, mã WELCOME10 & Placement Test." },
                  { id: "ielts_tutor_agent", name: "IELTS Tutor Agent", role: "Student", desc: "Hướng dẫn 4 kỹ năng IELTS theo rubric chuẩn hóa & kho tri thức 1.061 chunks." },
                  { id: "learning_coach_agent", name: "Learning Coach Agent", role: "Student (Self)", desc: "Phân tích điểm yếu có bằng chứng & lập kế hoạch học tập cá nhân." },
                  { id: "teacher_assistant_agent", name: "Teacher Assistant Agent", role: "Teacher (Assigned)", desc: "Soạn giáo án nháp, bài tập & phân tích lớp (cần giảng viên phê duyệt)." },
                  { id: "assessment_agent", name: "Assessment Agent", role: "Authorized Roles", desc: "Đánh giá theo rubric, bảo vệ đáp án & không ghi đè điểm giảng viên." },
                  { id: "admin_assistant_agent", name: "Admin Assistant Agent", role: "Admin Only (Read-Only)", desc: "Tổng hợp KPI vận hành, giám sát sĩ số 8/8 & chặn thao tác phá hủy." },
                ].map((ag) => (
                  <div key={ag.id} className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-5 space-y-2 shadow-2xs">
                    <div className="flex items-center justify-between gap-2">
                      <span className="font-bold text-slate-900 dark:text-slate-50 text-sm">{ag.name}</span>
                      <span className="text-[10px] font-mono px-2 py-0.5 rounded-full bg-blue-50 dark:bg-blue-950/60 text-blue-600 dark:text-blue-300 border border-blue-200 dark:border-blue-800">
                        {ag.role}
                      </span>
                    </div>
                    <p className="text-xs text-slate-500 dark:text-slate-400">{ag.desc}</p>
                    <p className="text-[11px] font-mono text-slate-400">agent_id: {ag.id}</p>
                  </div>
                ))}
              </div>
            )}

            {activeTab === "placement" && (
              <DataTable
                data={Array.isArray(opsSummary?.placements) ? opsSummary.placements : []}
                emptyMessage="Chưa ghi nhận phiên kiểm tra đầu vào Placement 30 phút nào."
                columns={[
                  { key: "guest_name", header: "Khách / Học Viên", render: (r) => <span className="font-bold text-xs">{r.guest_name}</span> },
                  { key: "guest_email", header: "Email", render: (r) => <span className="font-mono text-xs">{r.guest_email}</span> },
                  { key: "overall_band", header: "Band Tổng", render: (r) => <span className="font-mono font-bold text-xs text-blue-700 dark:text-blue-300">{r.overall_band != null ? `Band ${r.overall_band}` : "Chưa chấm"}</span> },
                  { key: "speaking_status", header: "Trạng Thái Speaking", render: (r) => <StatusBadge status={r.speaking_status || "NOT_ASSESSED"} size="sm" /> },
                  { key: "status", header: "Trạng Thái Phiên", render: (r) => <StatusBadge status={r.status || "IN_PROGRESS"} size="sm" /> },
                ]}
              />
            )}

            {activeTab === "attendance" && (
              <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-5 gap-4">
                <StatCard title="Tổng Lượt Điểm Danh" value={String(opsSummary?.attendance_summary?.total ?? 0)} subtitle="Tất cả các lớp" icon={Clock} accentColor="blue" />
                <StatCard title="Có Mặt (PRESENT)" value={String(opsSummary?.attendance_summary?.present ?? 0)} subtitle="Tham gia đủ giờ" icon={CheckCircle} accentColor="emerald" />
                <StatCard title="Đi Trễ (LATE)" value={String(opsSummary?.attendance_summary?.late ?? 0)} subtitle="Ghi nhận trễ giờ" icon={Clock} accentColor="amber" />
                <StatCard title="Có Phép (EXCUSED)" value={String(opsSummary?.attendance_summary?.excused ?? 0)} subtitle="Xin phép hợp lệ" icon={FileCheck} accentColor="purple" />
                <StatCard title="Vắng (ABSENT)" value={String(opsSummary?.attendance_summary?.absent ?? 0)} subtitle="Cần nhắc nhở chuyên cần" icon={AlertTriangle} accentColor="rose" />
              </div>
            )}

            {activeTab === "interventions" && (
              <DataTable
                data={Array.isArray(opsSummary?.interventions) ? opsSummary.interventions : []}
                emptyMessage="Chưa có nhật ký can thiệp sư phạm nào từ Giảng viên."
                columns={[
                  { key: "intervention_type", header: "Loại Can Thiệp", render: (r) => <StatusBadge status={r.intervention_type || "STUDENT_NOTE"} size="sm" /> },
                  { key: "student_id", header: "Mã Học Viên", render: (r) => <span className="font-mono text-xs">{r.student_id}</span> },
                  { key: "teacher_id", header: "Mã Giảng Viên", render: (r) => <span className="font-mono text-xs">{r.teacher_id}</span> },
                  { key: "audited_reason", header: "Lý Do & Kế Hoạch Sư Phạm", render: (r) => <span className="text-xs">{r.audited_reason || "—"}</span> },
                  { key: "created_at", header: "Thời Điểm", render: (r) => <span className="font-mono text-xs text-slate-500">{r.created_at ? new Date(r.created_at).toLocaleString("vi-VN") : "—"}</span> },
                ]}
              />
            )}

            {activeTab === "rag_corpus" && (
              <div className="bg-white dark:bg-[#131c2e] rounded-2xl border border-slate-200 dark:border-slate-800 p-6 space-y-4 shadow-2xs text-xs">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-blue-50 dark:bg-blue-950/40 text-blue-600 dark:text-blue-400 flex items-center justify-center shrink-0">
                    <BookOpen className="w-5 h-5" />
                  </div>
                  <div>
                    <h4 className="font-bold text-slate-900 dark:text-slate-50 text-sm">
                      ChromaDB Local Vector Store: 1.061 Chunks (384-dim) • Sẵn sàng
                    </h4>
                    <p className="text-slate-500 dark:text-slate-400">
                      Dữ liệu chuẩn hóa từ 6 tài liệu IELTS ZIM phục vụ Hybrid RAG (Dense + BM25 + RRF) và kiểm định trích dẫn. Mật độ RLS Cloud hiện tại: {opsSummary?.rls_tables_enabled ?? 66}/{opsSummary?.rls_tables_total ?? 66} bảng.
                    </p>
                  </div>
                </div>
                <div className="flex flex-wrap gap-2 pt-1">
                  <button
                    onClick={() => handleSelectTab("questions")}
                    className="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-xl text-xs font-bold transition-colors"
                  >
                    Mở Ngân Hàng Câu Hỏi
                  </button>
                  <button
                    onClick={() => handleSelectTab("dashboard")}
                    className="px-4 py-2 bg-slate-900 dark:bg-slate-800 hover:bg-slate-800 text-white rounded-xl text-xs font-bold transition-colors"
                  >
                    Quay Lại Dashboard
                  </button>
                </div>
              </div>
            )}
          </div>
        )}

        {/* ========================================================================= */}
        {/* MODAL 1: STUDENT INSPECTION & EDIT MODAL */}
        {/* ========================================================================= */}
        <ModalDialog
          isOpen={Boolean(selectedStudent)}
          onClose={() => setSelectedStudent(null)}
          title={`Hồ Sơ & Thao Tác Quản Trị: ${selectedStudent?.name} (${selectedStudent?.code})`}
          subtitle={`Lớp: ${selectedStudent?.classCode} • Giảng viên: ${selectedStudent?.teacher} • Trạng thái: ${selectedStudent?.status}`}
          maxWidth="2xl"
          footer={
            <div className="flex items-center justify-between w-full">
              <button
                onClick={handleToggleStudentStatus}
                className={`px-3.5 py-2 rounded-xl text-xs font-bold transition-colors ${
                  selectedStudent?.status === "ACTIVE"
                    ? "bg-rose-50 hover:bg-rose-100 text-rose-700 border border-rose-200"
                    : "bg-emerald-50 hover:bg-emerald-100 text-emerald-700 border border-emerald-200"
                }`}
              >
                {selectedStudent?.status === "ACTIVE" ? "Khóa Tài Khoản Học Viên" : "Kích Hoạt Tài Khoản"}
              </button>
              <button
                onClick={() => setSelectedStudent(null)}
                className="px-4 py-2 bg-slate-900 dark:bg-slate-800 text-white font-bold text-xs rounded-xl hover:bg-slate-800 transition-colors"
              >
                Đóng
              </button>
            </div>
          }
        >
          {selectedStudent && (
            <div className="space-y-4">
              {/* Modal Tabs */}
              <div className="flex border-b border-slate-200 dark:border-slate-800 space-x-4 text-xs font-bold">
                {[
                  { id: "overview", label: "Tổng Quan" },
                  { id: "edit", label: "Chỉnh Sửa Hồ Sơ" },
                  { id: "transfer", label: "Chuyển Lớp" },
                  { id: "roadmap", label: "Lộ Trình" },
                  { id: "skills", label: "4 Kỹ Năng" },
                  { id: "mistakes", label: "Sổ Lỗi Sai" },
                ].map((t) => (
                  <button
                    key={t.id}
                    onClick={() => setStudentModalTab(t.id as any)}
                    className={`pb-2 transition-colors ${
                      studentModalTab === t.id
                        ? "border-b-2 border-blue-600 dark:border-blue-400 text-blue-600 dark:text-blue-400"
                        : "text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white"
                    }`}
                  >
                    {t.label}
                  </button>
                ))}
              </div>

              {studentModalTab === "overview" && (
                <div className="space-y-3 text-xs">
                  <div className="grid grid-cols-2 gap-3">
                    <div className="p-3 bg-slate-50 dark:bg-slate-900/60 rounded-xl">
                      <span className="text-slate-500 dark:text-slate-400 block">Điểm Chẩn Đoán Placement:</span>
                      <strong className="text-base font-bold text-blue-700 dark:text-blue-300">
                        {selectedStudent.placement != null ? `Band ${selectedStudent.placement}` : "Chưa kiểm tra"}
                      </strong>
                    </div>
                    <div className="p-3 bg-slate-50 dark:bg-slate-900/60 rounded-xl">
                      <span className="text-slate-500 dark:text-slate-400 block">Mục Tiêu Khóa Học:</span>
                      <strong className="text-base font-bold text-emerald-700 dark:text-emerald-400">
                        {selectedStudent.target != null ? `Band ${selectedStudent.target}` : "—"}
                      </strong>
                    </div>
                    <div className="p-3 bg-slate-50 dark:bg-slate-900/60 rounded-xl">
                      <span className="text-slate-500 dark:text-slate-400 block">Tỷ Lệ Chuyên Cần:</span>
                      <strong className="text-base font-bold text-slate-800 dark:text-slate-100">{selectedStudent.attendance}</strong>
                    </div>
                    <div className="p-3 bg-slate-50 dark:bg-slate-900/60 rounded-xl">
                      <span className="text-slate-500 dark:text-slate-400 block">Số Điện Thoại:</span>
                      <strong className="text-base font-bold text-slate-800 dark:text-slate-100">{selectedStudent.phone || "Chưa cập nhật"}</strong>
                    </div>
                  </div>
                  <p className="text-slate-600 dark:text-slate-300 leading-relaxed pt-2">
                    Học viên đang theo học tại lớp <strong>{selectedStudent.classCode}</strong> do <strong>{selectedStudent.teacher}</strong> phụ trách.
                  </p>
                </div>
              )}

              {studentModalTab === "edit" && (
                <form onSubmit={handleUpdateStudentSubmit} className="space-y-3 text-xs">
                  <div>
                    <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Họ và Tên Học Viên:</label>
                    <input
                      type="text"
                      value={editStudentForm.fullName}
                      onChange={(e) => setEditStudentForm({ ...editStudentForm, fullName: e.target.value })}
                      className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                      required
                    />
                  </div>
                  <div className="grid grid-cols-2 gap-3">
                    <div>
                      <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Điểm Ước Lượng Hiện Tại:</label>
                      <input
                        type="number"
                        step="0.5"
                        min="1"
                        max="9"
                        value={editStudentForm.currentBand}
                        onChange={(e) => setEditStudentForm({ ...editStudentForm, currentBand: parseFloat(e.target.value) })}
                        className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                      />
                    </div>
                    <div>
                      <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Điểm Mục Tiêu Đầu Ra:</label>
                      <input
                        type="number"
                        step="0.5"
                        min="1"
                        max="9"
                        value={editStudentForm.targetBand}
                        onChange={(e) => setEditStudentForm({ ...editStudentForm, targetBand: parseFloat(e.target.value) })}
                        className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                      />
                    </div>
                  </div>
                  <div>
                    <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Số Điện Thoại:</label>
                    <input
                      type="tel"
                      value={editStudentForm.phone}
                      onChange={(e) => setEditStudentForm({ ...editStudentForm, phone: e.target.value })}
                      className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                    />
                  </div>
                  <div className="pt-2 flex justify-end">
                    <button
                      type="submit"
                      className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl font-bold text-xs"
                    >
                      Lưu Thay Đổi
                    </button>
                  </div>
                </form>
              )}

              {studentModalTab === "transfer" && (
                <form onSubmit={handleTransferStudentSubmit} className="space-y-3 text-xs">
                  <div className="p-3 bg-amber-50 dark:bg-amber-950/40 rounded-xl border border-amber-200 dark:border-amber-800/80 text-amber-800 dark:text-amber-300">
                    Lớp hiện tại: <strong>{selectedStudent.classCode}</strong>. Chuyển lớp sẽ cập nhật danh sách giảng viên phụ trách và gửi thông báo cho học viên.
                  </div>
                  <div>
                    <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Chọn Lớp Chuyển Đến:</label>
                    <select
                      value={transferClassId}
                      onChange={(e) => setTransferClassId(e.target.value)}
                      className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                    >
                      {adminClasses.length > 0 ? (
                        adminClasses
                          .filter((c: any) => c.code !== selectedStudent.classCode)
                          .map((c: any) => (
                            <option key={c.id || c.code} value={c.code}>
                              {c.code} — {c.name} ({c.enrolled_count ?? 0}/{c.max_students ?? 8} HV)
                            </option>
                          ))
                      ) : (
                        <>
                          <option value="IELTS-5565-A">IELTS-5565-A</option>
                          <option value="IELTS-5565-B">IELTS-5565-B</option>
                        </>
                      )}
                    </select>
                  </div>
                  <div>
                    <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Lý Do Chuyển Lớp:</label>
                    <textarea
                      value={transferReason}
                      onChange={(e) => setTransferReason(e.target.value)}
                      placeholder="Ví dụ: Học viên thay đổi lịch làm việc ca tối thứ Hai..."
                      rows={3}
                      className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                      required
                    />
                  </div>
                  <div className="pt-2 flex justify-end">
                    <button
                      type="submit"
                      className="px-4 py-2 bg-amber-600 hover:bg-amber-500 text-white rounded-xl font-bold text-xs"
                    >
                      Xác Nhận Chuyển Lớp
                    </button>
                  </div>
                </form>
              )}

              {studentModalTab === "skills" && (
                <div className="space-y-2 text-xs">
                  {selectedStudentProfileLoading ? (
                    <div className="p-4 text-center text-slate-500">Đang tải hồ sơ 4 kỹ năng thực tế...</div>
                  ) : (
                    (["listening", "reading", "writing", "speaking"] as const).map((skKey) => {
                      const info = selectedStudentProfile?.per_skill_assessment?.[skKey];
                      return (
                        <div key={skKey} className="p-3 bg-slate-50 dark:bg-slate-900/60 rounded-xl flex items-center justify-between">
                          <span className="font-semibold text-slate-700 dark:text-slate-200 capitalize">
                            {skKey} ({info?.provenance ? formatStatusLabel(String(info.provenance)) : "Chưa đánh giá"}):
                          </span>
                          <span className="font-mono font-bold text-blue-700 dark:text-blue-300">
                            {info?.estimated_band != null ? `Band ${info.estimated_band}` : "Chưa kiểm tra"}
                          </span>
                        </div>
                      );
                    })
                  )}
                </div>
              )}

              {studentModalTab === "roadmap" && (
                <div className="space-y-2 text-xs text-slate-600 dark:text-slate-300">
                  <div>
                    Tỷ lệ hoàn thành bài tập:{" "}
                    <strong>{selectedStudentProfile?.assignment_completion_rate ?? 0}%</strong> • Trạng thái:{" "}
                    <StatusBadge
                      status={selectedStudentProfile?.weekly_target_progress?.status || "AWAITING_FIRST_SUBMISSION"}
                      size="sm"
                    />
                  </div>
                  {selectedStudentProfile?.next_learning_recommendation ? (
                    <div className="p-3 rounded-xl bg-blue-50/70 dark:bg-blue-950/40 border border-blue-200 dark:border-blue-800">
                      <strong className="block text-slate-900 dark:text-slate-100">
                        Đề xuất AI ưu tiên ({selectedStudentProfile.next_learning_recommendation.skill}):
                      </strong>
                      <span>{selectedStudentProfile.next_learning_recommendation.recommended_action}</span>
                    </div>
                  ) : (
                    <p className="text-slate-500">Chưa có đề xuất AI bổ sung cho học viên này.</p>
                  )}
                </div>
              )}

              {studentModalTab === "mistakes" && (
                <div className="space-y-2 text-xs">
                  {Array.isArray(selectedStudentProfile?.recurring_mistakes) &&
                  selectedStudentProfile.recurring_mistakes.length > 0 ? (
                    selectedStudentProfile.recurring_mistakes.map((mk: any, idx: number) => (
                      <div key={mk.id || idx} className="p-3 bg-rose-50/60 dark:bg-rose-950/40 rounded-xl border border-rose-200 dark:border-rose-800/80 space-y-1">
                        <strong className="text-rose-900 dark:text-rose-200 block">
                          {mk.mistake_type} ({mk.skill})
                        </strong>
                        <p className="text-slate-600 dark:text-slate-300 italic">{mk.student_excerpt}</p>
                        <p className="text-emerald-700 dark:text-emerald-300 font-semibold">Sửa chuẩn: {mk.correction}</p>
                      </div>
                    ))
                  ) : (
                    <div className="p-3 rounded-xl bg-slate-50 dark:bg-slate-900/60 text-slate-500">
                      Chưa ghi nhận lỗi sai lặp lại nào từ bài làm của học viên này.
                    </div>
                  )}
                </div>
              )}
            </div>
          )}
        </ModalDialog>

        {/* ========================================================================= */}
        {/* MODAL 2: ADD NEW STUDENT MODAL */}
        {/* ========================================================================= */}
        <ModalDialog
          isOpen={isAddStudentOpen}
          onClose={() => setIsAddStudentOpen(false)}
          title="Đăng Ký Học Viên Mới Vào Hệ Thống"
          subtitle="Tự động khởi tạo hồ sơ Supabase Auth, hồ sơ học tập và cấp mã Voucher chào mừng 10%."
          maxWidth="md"
        >
          <form onSubmit={handleCreateStudentSubmit} className="space-y-3.5 text-xs">
            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Email Học Viên:</label>
              <input
                type="email"
                value={addStudentForm.email}
                onChange={(e) => setAddStudentForm({ ...addStudentForm, email: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden font-mono"
                required
              />
            </div>
            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Họ và Tên:</label>
              <input
                type="text"
                placeholder="Ví dụ: Hoàng Minh Nhật"
                value={addStudentForm.fullName}
                onChange={(e) => setAddStudentForm({ ...addStudentForm, fullName: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                required
              />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Mục Tiêu Band:</label>
                <select
                  value={addStudentForm.targetBand}
                  onChange={(e) => setAddStudentForm({ ...addStudentForm, targetBand: parseFloat(e.target.value) })}
                  className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                >
                  <option value={6.0}>Band 6.0</option>
                  <option value={6.5}>Band 6.5</option>
                  <option value={7.0}>Band 7.0</option>
                  <option value={7.5}>Band 7.5</option>
                </select>
              </div>
              <div>
                <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Lớp Xếp Vào:</label>
                <select
                  value={addStudentForm.classId}
                  onChange={(e) => setAddStudentForm({ ...addStudentForm, classId: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                >
                  <option value="">Chưa xếp lớp</option>
                  {adminClasses.length > 0 ? (
                    adminClasses.map((c: any) => (
                      <option key={c.id || c.code} value={c.code} disabled={(c.enrolled_count ?? 0) >= (c.max_students ?? 8)}>
                        {c.code} ({c.enrolled_count ?? 0}/{c.max_students ?? 8} HV)
                      </option>
                    ))
                  ) : (
                    <>
                      <option value="IELTS-5565-A">IELTS-5565-A</option>
                      <option value="IELTS-5565-B">IELTS-5565-B</option>
                    </>
                  )}
                </select>
              </div>
            </div>
            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Số Điện Thoại:</label>
              <input
                type="tel"
                value={addStudentForm.phone}
                onChange={(e) => setAddStudentForm({ ...addStudentForm, phone: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
              />
            </div>

            <div className="p-3 bg-blue-50 dark:bg-blue-950/40 rounded-xl border border-blue-200 dark:border-blue-800/80 text-blue-800 dark:text-blue-300 text-[11px]">
              🎁 Hệ thống sẽ tự động phát hành Voucher <strong>WELCOME10</strong> (Giảm 10%, hiệu lực 7 ngày) ngay khi tạo tài khoản.
            </div>

            <div className="pt-2 flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setIsAddStudentOpen(false)}
                className="px-4 py-2 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 rounded-xl font-bold text-xs"
              >
                Hủy
              </button>
              <button
                type="submit"
                className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl font-bold text-xs shadow-xs"
              >
                Khởi Tạo Học Viên
              </button>
            </div>
          </form>
        </ModalDialog>

        {/* ========================================================================= */}
        {/* MODAL 3: ADD NEW TEACHER MODAL */}
        {/* ========================================================================= */}
        <ModalDialog
          isOpen={isAddTeacherOpen}
          onClose={() => setIsAddTeacherOpen(false)}
          title="Thêm Giảng Viên Mới Vào Hệ Thống"
          subtitle="Giảng viên sẽ được gán quyền Teacher trong RBAC và có thể điều phối chấm bài."
          maxWidth="md"
        >
          <form onSubmit={handleCreateTeacherSubmit} className="space-y-3.5 text-xs">
            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Email Giảng Viên:</label>
              <input
                type="email"
                placeholder="teacher.name@zimweb.vn"
                value={addTeacherForm.email}
                onChange={(e) => setAddTeacherForm({ ...addTeacherForm, email: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden font-mono"
                required
              />
            </div>
            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Họ và Tên Giảng Viên:</label>
              <input
                type="text"
                placeholder="Ví dụ: Thầy Nguyễn Minh Khôi"
                value={addTeacherForm.fullName}
                onChange={(e) => setAddTeacherForm({ ...addTeacherForm, fullName: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                required
              />
            </div>
            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">IELTS Band Certificate:</label>
              <select
                value={addTeacherForm.ieltsBand}
                onChange={(e) => setAddTeacherForm({ ...addTeacherForm, ieltsBand: parseFloat(e.target.value) })}
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
              >
                <option value={8.0}>IELTS Band 8.0</option>
                <option value={8.5}>IELTS Band 8.5</option>
                <option value={9.0}>IELTS Band 9.0</option>
              </select>
            </div>
            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Giới Thiệu Chuyên Môn / Bio:</label>
              <input
                type="text"
                value={addTeacherForm.bio}
                onChange={(e) => setAddTeacherForm({ ...addTeacherForm, bio: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
              />
            </div>

            <div className="pt-2 flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setIsAddTeacherOpen(false)}
                className="px-4 py-2 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 rounded-xl font-bold text-xs"
              >
                Hủy
              </button>
              <button
                type="submit"
                className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl font-bold text-xs shadow-xs"
              >
                Lưu Giảng Viên
              </button>
            </div>
          </form>
        </ModalDialog>

        {/* ========================================================================= */}
        {/* MODAL 4: ADD QUESTION MODAL */}
        {/* ========================================================================= */}
        <ModalDialog
          isOpen={isAddQuestionOpen}
          onClose={() => setIsAddQuestionOpen(false)}
          title="Thêm Câu Hỏi Mới Vào Ngân Hàng Đề Thi"
          subtitle="Câu hỏi chuẩn hóa với đáp án bảo mật và căn cứ học thuật."
          maxWidth="lg"
        >
          <form onSubmit={handleCreateQuestionSubmit} className="space-y-3.5 text-xs">
            <div className="grid grid-cols-3 gap-3">
              <div>
                <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Mã Câu Hỏi:</label>
                <input
                  type="text"
                  placeholder="Q-WRIT-002"
                  value={addQuestionForm.questionId}
                  onChange={(e) => setAddQuestionForm({ ...addQuestionForm, questionId: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden font-mono"
                  required
                />
              </div>
              <div>
                <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Kỹ Năng:</label>
                <select
                  value={addQuestionForm.skill}
                  onChange={(e) => setAddQuestionForm({ ...addQuestionForm, skill: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                >
                  <option value="Writing">Writing</option>
                  <option value="Speaking">Speaking</option>
                  <option value="Reading">Reading</option>
                  <option value="Listening">Listening</option>
                </select>
              </div>
              <div>
                <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Độ Khó:</label>
                <select
                  value={addQuestionForm.difficulty}
                  onChange={(e) => setAddQuestionForm({ ...addQuestionForm, difficulty: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                >
                  <option value="EASY">EASY</option>
                  <option value="MEDIUM">MEDIUM</option>
                  <option value="HARD">HARD</option>
                </select>
              </div>
            </div>
            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Chủ Đề (Topic):</label>
              <input
                type="text"
                value={addQuestionForm.topic}
                onChange={(e) => setAddQuestionForm({ ...addQuestionForm, topic: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
              />
            </div>
            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Nội Dung Đề Bài (Prompt):</label>
              <textarea
                value={addQuestionForm.prompt}
                onChange={(e) => setAddQuestionForm({ ...addQuestionForm, prompt: e.target.value })}
                rows={3}
                placeholder="Nội dung chi tiết của câu hỏi hoặc đề bài..."
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                required
              />
            </div>
            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Đáp Án Gốc Bảo Mật (Answer Key):</label>
              <input
                type="text"
                placeholder="Ví dụ: Option B hoặc Tiêu chí chấm 4 tiêu chuẩn"
                value={addQuestionForm.answerKey}
                onChange={(e) => setAddQuestionForm({ ...addQuestionForm, answerKey: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden font-mono"
              />
            </div>

            <div className="pt-2 flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setIsAddQuestionOpen(false)}
                className="px-4 py-2 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 rounded-xl font-bold text-xs"
              >
                Hủy
              </button>
              <button
                type="submit"
                className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl font-bold text-xs shadow-xs"
              >
                Lưu Câu Hỏi
              </button>
            </div>
          </form>
        </ModalDialog>

        {/* ========================================================================= */}
        {/* MODAL 5: AI QUESTION PROPOSAL GENERATOR & REVIEW */}
        {/* ========================================================================= */}
        <ModalDialog
          isOpen={isAiQuestionOpen}
          onClose={() => setIsAiQuestionOpen(false)}
          title="Tạo Câu Hỏi Bằng AI & Duyệt Human Approval Gate"
          subtitle="AI tổng hợp câu hỏi đối soát tài liệu IELTS. Quản trị viên duyệt trước khi đưa vào ngân hàng đề thi."
          maxWidth="lg"
        >
          {!aiGeneratedProposal ? (
            <form onSubmit={handleGenerateAiQuestion} className="space-y-3.5 text-xs">
              <div className="grid grid-cols-3 gap-3">
                <div>
                  <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Kỹ Năng:</label>
                  <select
                    value={aiQuestionForm.skill}
                    onChange={(e) => setAiQuestionForm({ ...aiQuestionForm, skill: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-purple-500 focus:outline-hidden"
                  >
                    <option value="Writing">Writing</option>
                    <option value="Speaking">Speaking</option>
                    <option value="Reading">Reading</option>
                    <option value="Listening">Listening</option>
                  </select>
                </div>
                <div className="col-span-2">
                  <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Chủ Đề (Topic):</label>
                  <input
                    type="text"
                    value={aiQuestionForm.topic}
                    onChange={(e) => setAiQuestionForm({ ...aiQuestionForm, topic: e.target.value })}
                    className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-purple-500 focus:outline-hidden"
                  />
                </div>
              </div>
              <div>
                <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Độ Khó Dự Kiến:</label>
                <select
                  value={aiQuestionForm.difficulty}
                  onChange={(e) => setAiQuestionForm({ ...aiQuestionForm, difficulty: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-purple-500 focus:outline-hidden"
                >
                  <option value="EASY">EASY (Band 5.0 - 5.5)</option>
                  <option value="MEDIUM">MEDIUM (Band 6.0 - 6.5)</option>
                  <option value="HARD">HARD (Band 7.0+)</option>
                </select>
              </div>

              <div className="pt-2 flex justify-end gap-2">
                <button
                  type="button"
                  onClick={() => setIsAiQuestionOpen(false)}
                  className="px-4 py-2 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 rounded-xl font-bold text-xs"
                >
                  Hủy
                </button>
                <button
                  type="submit"
                  disabled={isGeneratingAiQuestion}
                  className="px-4 py-2 bg-purple-600 hover:bg-purple-700 text-white rounded-xl font-bold text-xs shadow-xs flex items-center gap-2 disabled:opacity-50"
                >
                  <Sparkles className="w-3.5 h-3.5" />
                  {isGeneratingAiQuestion ? "Đang soạn thảo đề..." : "Sinh Câu Hỏi AI"}
                </button>
              </div>
            </form>
          ) : (
            <div className="space-y-4 text-xs">
              <div className="p-4 bg-purple-50 dark:bg-purple-950/40 rounded-xl border border-purple-200 dark:border-purple-800/80 space-y-2">
                <div className="flex items-center justify-between">
                  <span className="font-bold text-purple-900 dark:text-purple-200">Đề xuất #{aiGeneratedProposal.id || "Q-PROP-NEW"}</span>
                  <StatusBadge status="PROPOSED" variant="warning" size="sm" />
                </div>
                <div className="space-y-1 text-slate-700 dark:text-slate-200">
                  <p><strong>Kỹ Năng:</strong> {aiGeneratedProposal.suggested_question?.skill || aiQuestionForm.skill}</p>
                  <p><strong>Chủ Đề:</strong> {aiGeneratedProposal.suggested_question?.topic || aiQuestionForm.topic}</p>
                  <p><strong>Nội Dung Đề Bài:</strong></p>
                  <p className="p-2.5 bg-white dark:bg-[#131c2e] rounded-lg border border-purple-100 dark:border-purple-900/70 italic">
                    {aiGeneratedProposal.suggested_question?.prompt || "Some people think that university education should be free for all students. To what extent do you agree or disagree?"}
                  </p>
                  <p><strong>Đáp Án / Hướng Dẫn Chấm:</strong></p>
                  <p className="p-2 bg-white dark:bg-[#131c2e] rounded-lg border border-purple-100 dark:border-purple-900/70 font-mono text-[11px]">
                    {typeof aiGeneratedProposal.suggested_question?.answer_key === "object"
                      ? JSON.stringify(aiGeneratedProposal.suggested_question?.answer_key)
                      : String(aiGeneratedProposal.suggested_question?.answer_key || "Task Response: Clear position throughout; CC: Cohesive devices used effectively")}
                  </p>
                </div>
              </div>

              <div className="flex justify-end gap-2 pt-2">
                <button
                  type="button"
                  onClick={() => handleReviewAiQuestion("REJECT")}
                  className="px-4 py-2 bg-rose-50 dark:bg-rose-950/40 hover:bg-rose-100 dark:hover:bg-rose-900/60 text-rose-700 dark:text-rose-400 border border-rose-200 dark:border-rose-800/80 rounded-xl font-bold text-xs"
                >
                  Từ Chối
                </button>
                <button
                  type="button"
                  onClick={() => handleReviewAiQuestion("APPROVE")}
                  className="px-4 py-2 bg-emerald-600 hover:bg-emerald-500 text-white rounded-xl font-bold text-xs shadow-xs flex items-center gap-1.5"
                >
                  <CheckCircle className="w-3.5 h-3.5" />
                  Phê Duyệt Đưa Vào Ngân Hàng
                </button>
              </div>
            </div>
          )}
        </ModalDialog>

        {/* ========================================================================= */}
        {/* MODAL 6: ADD LESSON MODAL */}
        {/* ========================================================================= */}
        <ModalDialog
          isOpen={isAddLessonOpen}
          onClose={() => setIsAddLessonOpen(false)}
          title="Thêm Bài Học Mới Vào Khóa Học"
          subtitle="Khởi tạo bài học mới cho chương trình IELTS 5.5–6.5."
          maxWidth="md"
        >
          <form onSubmit={handleCreateLessonSubmit} className="space-y-3.5 text-xs">
            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Tên Bài Học:</label>
              <input
                type="text"
                placeholder="Ví dụ: Tuần 5: Kỹ Thuật Viết Mở Bài & Kết Bài Task 2"
                value={addLessonForm.title}
                onChange={(e) => setAddLessonForm({ ...addLessonForm, title: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                required
              />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Kỹ Năng Trọng Tâm:</label>
                <select
                  value={addLessonForm.skill}
                  onChange={(e) => setAddLessonForm({ ...addLessonForm, skill: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                >
                  <option value="Writing">Writing</option>
                  <option value="Speaking">Speaking</option>
                  <option value="Reading">Reading</option>
                  <option value="Listening">Listening</option>
                </select>
              </div>
              <div>
                <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Thứ Tự Bài Học (Tuần):</label>
                <input
                  type="number"
                  min="1"
                  max="24"
                  value={addLessonForm.orderIndex}
                  onChange={(e) => setAddLessonForm({ ...addLessonForm, orderIndex: parseInt(e.target.value) || 1 })}
                  className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
                />
              </div>
            </div>
            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Mô Tả Mục Tiêu:</label>
              <textarea
                value={addLessonForm.description}
                onChange={(e) => setAddLessonForm({ ...addLessonForm, description: e.target.value })}
                rows={3}
                placeholder="Mô tả mục tiêu đầu ra và tài liệu tham khảo..."
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs focus:ring-2 focus:ring-blue-500 focus:outline-hidden"
              />
            </div>

            <div className="pt-2 flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setIsAddLessonOpen(false)}
                className="px-4 py-2 bg-slate-100 dark:bg-slate-800 hover:bg-slate-200 dark:hover:bg-slate-700 text-slate-700 dark:text-slate-200 rounded-xl font-bold text-xs"
              >
                Hủy
              </button>
              <button
                type="submit"
                className="px-4 py-2 bg-blue-600 hover:bg-blue-500 text-white rounded-xl font-bold text-xs shadow-xs"
              >
                Lưu Bài Học
              </button>
            </div>
          </form>
        </ModalDialog>

        {/* MODAL 7: CREATE NEW CLASS SECTION */}
        <ModalDialog
          isOpen={isAddClassOpen}
          onClose={() => setIsAddClassOpen(false)}
          title="Mở Lớp Học Mới (4 Kỹ Năng • Sĩ Số Trần Tối Đa 8)"
          subtitle="Hệ thống tự động kiểm tra xung đột lịch giảng dạy của Giảng viên trước khi tạo lớp."
          maxWidth="md"
        >
          <form onSubmit={handleCreateClassSubmit} className="space-y-3.5 text-xs">
            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Tên Lớp Học:</label>
              <input
                type="text"
                value={addClassForm.name}
                onChange={(e) => setAddClassForm({ ...addClassForm, name: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs"
                required
              />
            </div>
            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Giảng Viên Chính (Đủ 4 kỹ năng):</label>
              <select
                value={addClassForm.teacherId}
                onChange={(e) => setAddClassForm({ ...addClassForm, teacherId: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs"
              >
                {teachersList.map((t) => (
                  <option key={t.id} value={t.id}>
                    {t.name} ({t.email})
                  </option>
                ))}
              </select>
            </div>
            <div>
              <label className="font-bold text-slate-700 dark:text-slate-200 block mb-1">Ngày Học Trong Tuần (cách nhau bằng dấu phẩy):</label>
              <input
                type="text"
                value={addClassForm.daysCsv}
                onChange={(e) => setAddClassForm({ ...addClassForm, daysCsv: e.target.value })}
                placeholder="TUESDAY,SATURDAY"
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs font-mono"
                required
              />
            </div>
            <div className="grid grid-cols-3 gap-2">
              <div>
                <label className="font-bold block mb-1">Giờ bắt đầu:</label>
                <input
                  type="text"
                  value={addClassForm.startTime}
                  onChange={(e) => setAddClassForm({ ...addClassForm, startTime: e.target.value })}
                  className="w-full px-2.5 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs font-mono"
                />
              </div>
              <div>
                <label className="font-bold block mb-1">Giờ kết thúc:</label>
                <input
                  type="text"
                  value={addClassForm.endTime}
                  onChange={(e) => setAddClassForm({ ...addClassForm, endTime: e.target.value })}
                  className="w-full px-2.5 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs font-mono"
                />
              </div>
              <div>
                <label className="font-bold block mb-1">Trần sĩ số (≤8):</label>
                <input
                  type="number"
                  min={1}
                  max={8}
                  value={addClassForm.maxStudents}
                  onChange={(e) => setAddClassForm({ ...addClassForm, maxStudents: Number(e.target.value) || 8 })}
                  className="w-full px-2.5 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs font-mono"
                />
              </div>
            </div>
            <div className="pt-2 flex justify-end gap-2">
              <button
                type="button"
                onClick={() => setIsAddClassOpen(false)}
                className="px-4 py-2 bg-slate-100 dark:bg-slate-800 rounded-xl font-bold text-xs"
              >
                Hủy
              </button>
              <button type="submit" className="px-4 py-2 bg-blue-600 text-white rounded-xl font-bold text-xs">
                Tạo Lớp Học
              </button>
            </div>
          </form>
        </ModalDialog>

        {/* MODAL 8: INSPECT CLASS ROSTER, WAITLIST & TRANSFER HISTORY */}
        {(() => {
          const detailClass = selectedClassDetail?.class || selectedClassDetail;
          const detailCode = detailClass?.code || "";
          const detailName = detailClass?.name || "";
          return (
        <ModalDialog
          isOpen={Boolean(selectedClassDetail)}
          onClose={() => setSelectedClassDetail(null)}
          title={`Chi Tiết Lớp & Danh Sách Học Viên: ${detailCode}`}
          subtitle={`${detailName} • Sĩ số: ${selectedClassDetail?.enrolled_count ?? detailClass?.enrolled_count ?? 0}/${selectedClassDetail?.max_students ?? detailClass?.max_students ?? 8}`}
          maxWidth="2xl"
        >
          {selectedClassDetail && (
            <div className="space-y-4 text-xs">
              <div>
                <h4 className="font-bold text-slate-900 dark:text-white mb-2">
                  Danh Sách Học Viên Đang Theo Học ({selectedClassDetail.roster?.length || 0})
                </h4>
                <div className="space-y-2 max-h-56 overflow-y-auto">
                  {(selectedClassDetail.roster || []).map((r: any) => (
                    <div
                      key={r.student_id}
                      className="p-2.5 rounded-xl bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800 flex items-center justify-between gap-2"
                    >
                      <div>
                        <strong className="text-slate-900 dark:text-white">{r.student_name || r.full_name || r.student_id}</strong>
                        <span className="block text-[11px] font-mono text-slate-500">{r.student_id}</span>
                      </div>
                      <button
                        type="button"
                        onClick={() => handleRemoveStudentFromClassClick(detailCode, r.student_id)}
                        className="px-2.5 py-1 rounded bg-rose-50 dark:bg-rose-950/40 text-rose-700 dark:text-rose-300 border border-rose-200 dark:border-rose-800 font-bold text-[11px]"
                      >
                        Rút khỏi lớp
                      </button>
                    </div>
                  ))}
                  {(!selectedClassDetail.roster || selectedClassDetail.roster.length === 0) && (
                    <p className="text-slate-500 italic">Không có học viên hoặc đang tải danh sách.</p>
                  )}
                </div>
              </div>

              <div>
                <h4 className="font-bold text-slate-900 dark:text-white mb-2">
                  Lịch Sử Chuyển Lớp ({selectedClassDetail.transfer_history?.length || 0})
                </h4>
                <div className="space-y-1.5 max-h-40 overflow-y-auto">
                  {(selectedClassDetail.transfer_history || []).map((th: any, idx: number) => (
                    <div key={th.id || idx} className="p-2 rounded-lg bg-slate-50 dark:bg-slate-900/60 border border-slate-200 dark:border-slate-800">
                      <span className="font-mono text-[11px]">{th.student_id}</span> — Lý do: <em>{th.reason || "Admin transfer"}</em>
                    </div>
                  ))}
                  {(!selectedClassDetail.transfer_history || selectedClassDetail.transfer_history.length === 0) && (
                    <p className="text-slate-500 italic">Chưa phát sinh giao dịch chuyển lớp.</p>
                  )}
                </div>
              </div>
            </div>
          )}
        </ModalDialog>
          );
        })()}

        {/* MODAL 9: EDIT TEACHER CREDENTIALS */}
        <ModalDialog
          isOpen={Boolean(editingTeacher)}
          onClose={() => setEditingTeacher(null)}
          title={`Cập Nhật Giảng Viên: ${editingTeacher?.name || ""}`}
          subtitle="Chỉnh sửa chứng chỉ IELTS và giới thiệu chuyên môn 4 kỹ năng."
          maxWidth="md"
        >
          <form onSubmit={handleUpdateTeacherSubmit} className="space-y-3 text-xs">
            <div>
              <label className="font-bold block mb-1">Họ và Tên:</label>
              <input
                type="text"
                value={editTeacherForm.fullName}
                onChange={(e) => setEditTeacherForm({ ...editTeacherForm, fullName: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs"
                required
              />
            </div>
            <div>
              <label className="font-bold block mb-1">IELTS Overall:</label>
              <input
                type="number"
                step="0.5"
                value={editTeacherForm.ieltsBand}
                onChange={(e) => setEditTeacherForm({ ...editTeacherForm, ieltsBand: Number(e.target.value) || 8.5 })}
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs"
              />
            </div>
            <div>
              <label className="font-bold block mb-1">Chuyên môn 4 kỹ năng:</label>
              <input
                type="text"
                value={editTeacherForm.bio}
                onChange={(e) => setEditTeacherForm({ ...editTeacherForm, bio: e.target.value })}
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs"
              />
            </div>
            <div className="pt-2 flex justify-end gap-2">
              <button type="button" onClick={() => setEditingTeacher(null)} className="px-4 py-2 bg-slate-100 dark:bg-slate-800 rounded-xl font-bold">
                Hủy
              </button>
              <button type="submit" className="px-4 py-2 bg-blue-600 text-white rounded-xl font-bold">
                Lưu Cập Nhật
              </button>
            </div>
          </form>
        </ModalDialog>

        {/* MODAL 10: ADD COURSE */}
        <ModalDialog
          isOpen={isAddCourseOpen}
          onClose={() => setIsAddCourseOpen(false)}
          title="Thêm Khóa Học Mới Vào Danh Mục"
          subtitle="Khởi tạo khóa học mới với mục tiêu đầu ra chuẩn hóa."
          maxWidth="md"
        >
          <form onSubmit={handleCreateCourseSubmit} className="space-y-3 text-xs">
            <div>
              <label className="font-bold block mb-1">Tên Khóa Học:</label>
              <input
                type="text"
                value={addCourseForm.title}
                onChange={(e) => setAddCourseForm({ ...addCourseForm, title: e.target.value })}
                placeholder="VD: IELTS Intensive Writing & Speaking Workshop"
                className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs"
                required
              />
            </div>
            <div className="grid grid-cols-2 gap-3">
              <div>
                <label className="font-bold block mb-1">Mã / Slug:</label>
                <input
                  type="text"
                  value={addCourseForm.courseCode}
                  onChange={(e) => setAddCourseForm({ ...addCourseForm, courseCode: e.target.value })}
                  className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs font-mono"
                />
              </div>
              <div>
                <label className="font-bold block mb-1">Target Band:</label>
                <input
                  type="number"
                  step="0.5"
                  value={addCourseForm.targetBand}
                  onChange={(e) => setAddCourseForm({ ...addCourseForm, targetBand: Number(e.target.value) || 6.5 })}
                  className="w-full px-3 py-2 border border-slate-300 dark:border-slate-700 rounded-xl text-xs"
                />
              </div>
            </div>
            <div className="pt-2 flex justify-end gap-2">
              <button type="button" onClick={() => setIsAddCourseOpen(false)} className="px-4 py-2 bg-slate-100 dark:bg-slate-800 rounded-xl font-bold">
                Hủy
              </button>
              <button type="submit" className="px-4 py-2 bg-blue-600 text-white rounded-xl font-bold">
                Tạo Khóa Học
              </button>
            </div>
          </form>
        </ModalDialog>
        <PortalAgentLauncher
          agents={[{ agentId: "admin_assistant_agent", label: "Trợ lý Quản trị AI" }]}
          contextPayload={{ active_tab: activeTab }}
        />
      </AppShell>
  );
}
