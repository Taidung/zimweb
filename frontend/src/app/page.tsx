"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import Header from "@/components/Header";
import Hero from "@/components/Hero";
import CourseIntro from "@/components/CourseIntro";
import FourSkillsCurriculum from "@/components/FourSkillsCurriculum";
import HybridMethodology from "@/components/HybridMethodology";
import PersonalizedRoadmapSection from "@/components/PersonalizedRoadmapSection";
import TeacherSection from "@/components/TeacherSection";
import FAQSection from "@/components/FAQSection";
import Footer from "@/components/Footer";
import AIConsultationModal from "@/components/AIConsultationModal";
import ActionButton from "@/components/ui/ActionButton";
import { useAuth } from "@/context/AuthContext";
import { apiClient } from "@/lib/api-client";
import { ArrowRight, Compass, GraduationCap, MessageSquareText, ShieldCheck, Sparkles, Users } from "lucide-react";

const ROLE_HOMEPAGE_QUICKBAR: Record<
  "student" | "teacher" | "admin",
  {
    badge: string;
    agentId: string;
    agentLabel: string;
    links: Array<{ label: string; href: string }>;
  }
> = {
  student: {
    badge: "Học viên",
    agentId: "ielts_tutor_agent",
    agentLabel: "Gia sư IELTS AI",
    links: [
      { label: "Vào Cổng Học viên", href: "/portal/student" },
      { label: "AI Learning Center", href: "/portal/student?tab=ai_classroom" },
      { label: "Tiến độ cá nhân", href: "/portal/student?tab=progress" },
    ],
  },
  teacher: {
    badge: "Giảng viên",
    agentId: "teacher_assistant_agent",
    agentLabel: "Trợ lý Giảng viên AI",
    links: [
      { label: "Vào Cổng Giảng viên", href: "/portal/teacher" },
      { label: "Hàng đợi chấm bài", href: "/portal/teacher?tab=grading_queue" },
      { label: "Giáo án 4 kỹ năng", href: "/portal/teacher?tab=lesson_plan" },
    ],
  },
  admin: {
    badge: "Quản trị",
    agentId: "admin_assistant_agent",
    agentLabel: "Trợ lý Quản trị AI",
    links: [
      { label: "Vào Cổng Quản trị", href: "/portal/admin" },
      { label: "Lớp học & Sĩ số (8/8)", href: "/portal/admin?tab=classes" },
      { label: "Đối soát Thanh toán", href: "/portal/admin?tab=reconciliation" },
    ],
  },
};

export default function HomePage() {
  const { user } = useAuth();
  const roleKey = user?.role === "student" || user?.role === "teacher" || user?.role === "admin" ? user.role : null;
  const [studentActivated, setStudentActivated] = useState(false);

  useEffect(() => {
    let active = true;
    if (roleKey !== "student") {
      setStudentActivated(false);
      return;
    }
    apiClient
      .get("/api/v1/student/activation/status")
      .then((res: any) => {
        if (active) setStudentActivated(Boolean(res?.unlocked));
      })
      .catch(() => {
        if (active) setStudentActivated(false);
      });
    return () => {
      active = false;
    };
  }, [roleKey, user?.id]);

  const roleCfg =
    roleKey === "student" && !studentActivated
      ? {
          badge: "Học viên mới",
          agentId: "admission_agent",
          agentLabel: "Tư vấn Tuyển sinh AI",
          links: [
            { label: "Làm Placement Test 30p", href: "/placement" },
            { label: "Chọn khóa học IELTS", href: "/courses" },
            { label: "Kích hoạt lớp học", href: "/portal/student" },
          ],
        }
      : roleKey
      ? ROLE_HOMEPAGE_QUICKBAR[roleKey]
      : null;
  const defaultAgentId = roleCfg?.agentId || "admission_agent";
  const launcherLabel = roleCfg?.agentLabel || "Tư vấn lộ trình";

  const [chatbotOpen, setChatbotOpen] = useState(false);
  const [chatbotAgentId, setChatbotAgentId] = useState<string>(defaultAgentId);

  useEffect(() => {
    setChatbotAgentId(defaultAgentId);
  }, [defaultAgentId]);

  const openAssistant = (agentOverride?: string) => {
    setChatbotAgentId(agentOverride || defaultAgentId);
    setChatbotOpen(true);
  };

  return (
    <div className="flex flex-col min-h-screen relative overflow-x-hidden w-full max-w-full bg-canvas text-ink transition-colors motion-reduce:transition-none">
      {/* 1. Unified Sticky Academic Header */}
      <Header onOpenConsultation={() => openAssistant()} />

      {/* 1b. Authenticated Role Quick-Action Bar */}
      {user && roleCfg && (
        <div
          data-testid="homepage-role-bar"
          className="bg-gradient-to-r from-[#FFF1F4] via-white to-[#F4F9FF] dark:from-[#131E33] dark:via-[#0F172A] dark:to-[#131E33] border-b border-edge-strong"
        >
          <div className="max-w-[1280px] mx-auto px-4 sm:px-5 lg:px-6 py-2.5 flex flex-wrap items-center justify-between gap-2.5 text-xs">
            <div className="flex items-center gap-2 min-w-0">
              <span className="inline-flex items-center gap-1 px-2.5 py-0.5 rounded-full bg-brand-solid text-brand-fg font-bold text-[11px] shrink-0">
                {roleKey === "admin" ? (
                  <ShieldCheck className="w-3.5 h-3.5" />
                ) : roleKey === "teacher" ? (
                  <Users className="w-3.5 h-3.5" />
                ) : (
                  <GraduationCap className="w-3.5 h-3.5" />
                )}
                <span>{roleCfg.badge}</span>
              </span>
              <span className="font-semibold text-ink truncate">
                Xin chào, {user.fullName}
              </span>
            </div>

            <div className="flex flex-wrap items-center gap-1.5 sm:gap-2">
              {roleCfg.links.map((lk, idx) => (
                <Link
                  key={lk.href}
                  href={lk.href}
                  className={
                    idx === 0
                      ? "inline-flex items-center gap-1 px-3 py-1 rounded-full bg-brand-solid hover:bg-brand-solid-hover text-brand-fg font-semibold transition-colors"
                      : "inline-flex items-center gap-1 px-3 py-1 rounded-full bg-white dark:bg-slate-800 border border-edge-strong hover:border-brand text-ink font-semibold transition-colors"
                  }
                >
                  <span>{lk.label}</span>
                  {idx === 0 && <ArrowRight className="w-3 h-3" />}
                </Link>
              ))}
              <button
                type="button"
                onClick={() => openAssistant(roleCfg.agentId)}
                className="inline-flex items-center gap-1 px-3 py-1 rounded-full bg-gradient-to-r from-[#DA1E39] to-[#FF2E6D] text-white font-semibold shadow-2xs hover:opacity-95 cursor-pointer"
              >
                <Sparkles className="w-3 h-3" />
                <span>{roleCfg.agentLabel}</span>
              </button>
            </div>
          </div>
        </div>
      )}

      <main className="flex-1 w-full max-w-full overflow-x-hidden">
        {/* 2. Institutional Hero Section */}
        <Hero onOpenChatbot={() => openAssistant()} />

        {/* 3. Primary Educational Journey: 6-Level Course Discovery Ledger */}
        <CourseIntro />

        {/* 4. Integrated 4-Skill + 4-Foundation Syllabus */}
        <FourSkillsCurriculum />

        {/* 5. Teacher-Led Classroom vs. Reference-Grounded Self-Study */}
        <HybridMethodology />

        {/* 6. 12-Week Progress & Skill Balance Specimen */}
        <PersonalizedRoadmapSection />

        {/* 7. Academic Standards & Faculty Divisions */}
        <TeacherSection />

        {/* 8. Academic FAQ */}
        <FAQSection onOpenChatbot={() => setChatbotOpen(true)} />

        {/* 9. Restrained Closing Academic Action */}
        <section className="py-16 lg:py-20 bg-footer text-white border-b border-footer-edge">
          <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 text-center space-y-5">
            <span className="text-xs font-semibold tracking-wide text-white/75 block">
              Bước khởi đầu học thuật
            </span>
            <h2 className="zim-heading-h1 text-white">
              Bắt đầu từ bài đánh giá năng lực 4 kỹ năng miễn phí
            </h2>
            <p className="text-sm sm:text-base text-white/80 max-w-2xl mx-auto leading-relaxed">
              Hoàn thành bài chẩn đoán <span className="zim-num">30</span> phút không cần đăng nhập trước để biết rõ mặt bằng năng lực, kỹ năng nghẽn và cấp độ khóa học phù hợp với mục tiêu IELTS của bạn.
            </p>
            <div className="flex flex-col sm:flex-row items-center justify-center gap-3 pt-2">
              <ActionButton href="/placement" variant="primary" size="lg" onDark className="w-full sm:w-auto">
                <span>Làm bài đánh giá 30 phút</span>
                <ArrowRight className="w-4 h-4 zim-icon-shift" />
              </ActionButton>
              <ActionButton href="/courses" variant="secondary" size="lg" onDark className="w-full sm:w-auto">
                <Compass className="w-4 h-4" />
                <span>Khám phá khóa học</span>
              </ActionButton>
            </div>
          </div>
        </section>
      </main>

      {/* 10. Footer */}
      <Footer />

      {/* Restrained Consultation Launcher */}
      <button
        type="button"
        onClick={() => setChatbotOpen(true)}
        className="zim-action fixed bottom-20 sm:bottom-5 right-4 sm:right-5 z-40 bg-brand-solid hover:bg-brand-solid-hover text-brand-fg px-3.5 py-2.5 sm:px-4 sm:py-2.5 rounded-lg shadow-md border border-edge-strong flex items-center gap-2 cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985]"
        aria-label={`Mở ${launcherLabel} ZIM`}
      >
        <MessageSquareText className="w-4 h-4 shrink-0" />
        <span className="hidden sm:inline text-xs sm:text-sm font-semibold tracking-tight pr-0.5">
          {launcherLabel}
        </span>
      </button>

      {/* Interactive Consultation Modal */}
      <AIConsultationModal
        isOpen={chatbotOpen}
        onClose={() => setChatbotOpen(false)}
        agentId={chatbotAgentId}
      />
    </div>
  );
}
