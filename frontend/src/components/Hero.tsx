"use client";

import React from "react";
import Link from "next/link";
import ActionButton from "@/components/ui/ActionButton";
import {
  ArrowRight,
  Award,
  BarChart3,
  BookOpen,
  Bot,
  CheckCircle2,
  ChevronRight,
  ClipboardCheck,
  Clock,
  Crown,
  Gem,
  GraduationCap,
  Headphones,
  Mic,
  PenTool,
  PlayCircle,
  ShieldCheck,
  Sprout,
  Star,
  Target,
  Trophy,
} from "lucide-react";

interface HeroProps {
  onOpenChatbot: () => void;
}

export default function Hero({ onOpenChatbot }: HeroProps) {
  const pathwayBands = [
    {
      label: "Foundation",
      band: "0 – 3.5",
      href: "/courses/ielts-foundation-35",
      icon: Sprout,
      iconWrap: "bg-emerald-50 text-emerald-600 dark:bg-emerald-950/60 dark:text-emerald-300",
      recommended: false,
    },
    {
      label: "Pre-Intermediate",
      band: "3.5 – 4.5",
      href: "/courses/ielts-pre-intermediate-45",
      icon: BarChart3,
      iconWrap: "bg-teal-50 text-teal-600 dark:bg-teal-950/60 dark:text-teal-300",
      recommended: false,
    },
    {
      label: "Intermediate",
      band: "4.5 – 5.5",
      href: "/courses/ielts-intermediate-55",
      icon: Trophy,
      iconWrap: "bg-indigo-50 text-indigo-600 dark:bg-indigo-950/60 dark:text-indigo-300",
      recommended: false,
    },
    {
      label: "Upper-Intermediate",
      band: "5.5 – 6.5",
      href: "/courses/ielts-upper-intermediate-65",
      icon: Star,
      iconWrap: "bg-blue-100 text-[#DA1E39] dark:bg-blue-900/70 dark:text-blue-300",
      recommended: true,
    },
    {
      label: "Advanced",
      band: "6.5 – 7.0",
      href: "/courses/ielts-advanced-70",
      icon: Gem,
      iconWrap: "bg-cyan-50 text-cyan-600 dark:bg-cyan-950/60 dark:text-cyan-300",
      recommended: false,
    },
    {
      label: "Master",
      band: "7.0 – 7.5+",
      href: "/courses/ielts-master-75",
      icon: Crown,
      iconWrap: "bg-amber-50 text-amber-500 dark:bg-amber-950/60 dark:text-amber-300",
      recommended: false,
    },
  ];

  const diagnosticSkills = [
    {
      skill: "Listening",
      duration: "6 phút",
      icon: Headphones,
      cardBg: "bg-[#FFF1F4] dark:bg-blue-950/50 border-blue-100/90 dark:border-blue-800/60",
      iconColor: "text-blue-600 dark:text-blue-300",
    },
    {
      skill: "Reading",
      duration: "7 phút",
      icon: BookOpen,
      cardBg: "bg-[#ECFDF5] dark:bg-emerald-950/50 border-emerald-100/90 dark:border-emerald-800/60",
      iconColor: "text-emerald-600 dark:text-emerald-300",
    },
    {
      skill: "Writing",
      duration: "9 phút",
      icon: PenTool,
      cardBg: "bg-[#F5F3FF] dark:bg-indigo-950/50 border-indigo-100/90 dark:border-indigo-800/60",
      iconColor: "text-indigo-600 dark:text-indigo-300",
    },
    {
      skill: "Speaking",
      duration: "8 phút",
      icon: Mic,
      cardBg: "bg-[#FFF7ED] dark:bg-amber-950/50 border-amber-100/90 dark:border-amber-800/60",
      iconColor: "text-amber-600 dark:text-amber-300",
    },
  ];

  return (
    <section className="relative bg-white dark:bg-[#0D1526] border-b border-slate-200/80 dark:border-slate-800 transition-colors motion-reduce:transition-none">
      {/* 1. HERO BANNER (100% Blue-Wave Swooping Backdrop + Student + Big Ben) */}
      <div className="relative overflow-hidden bg-gradient-to-br from-[#F4F9FF] via-[#DCEBFF] to-[#C8E1FF] dark:bg-none dark:bg-[#0B1426]">
        {/* Background: Vietnamese Student + Subtle London/Big Ben + Blue Waves (visible on sm+ too!) */}
        <div
          className="absolute inset-0 bg-no-repeat bg-cover bg-[position:62%_center] md:bg-center pointer-events-none opacity-35 md:opacity-90 lg:opacity-100 dark:opacity-25"
          style={{ backgroundImage: "url('/images/hero-zim-academic-bg.jpg')" }}
          aria-hidden="true"
        />
        {/* Soft Left Readability Veil (preserves student & blue waves in center/right) */}
        <div
          className="absolute inset-0 bg-gradient-to-r from-[#F4F9FF]/95 via-[#EAF3FF]/55 to-transparent pointer-events-none dark:from-[#0B1426]/95 dark:via-[#0B1426]/70"
          aria-hidden="true"
        />
        {/* Signature Soft Blue Swooping Wave ("Gợn xanh") at bottom edge */}
        <svg
          aria-hidden="true"
          viewBox="0 0 1440 110"
          preserveAspectRatio="none"
          className="absolute bottom-0 left-0 w-full h-14 sm:h-20 pointer-events-none"
        >
          <path
            d="M0,70 C280,120 560,15 920,65 C1180,100 1340,40 1440,55 L1440,110 L0,110 Z"
            className="fill-[#93C5FD]/35 dark:fill-blue-900/25"
          />
          <path
            d="M0,92 C360,48 760,115 1140,68 C1290,50 1380,62 1440,72 L1440,110 L0,110 Z"
            className="fill-white/95 dark:fill-[#0D1526]"
          />
        </svg>
        <div className="relative max-w-[1280px] mx-auto px-4 sm:px-5 lg:px-6 pt-8 pb-12 lg:pt-10 lg:pb-14">
          <div className="flex flex-col lg:flex-row items-center justify-between gap-6 lg:gap-4">
            {/* Left Column: Exact Two-Tone Headline + CTAs + 3 Feature Badges */}
            <div className="w-full lg:w-[42%] space-y-4 text-left">
              {/* Headline: Exact 2-tone navy + blue */}
              <h1 className="zim-heading-display !text-[34px] sm:!text-[40px] lg:!text-[44px] !leading-[1.18] tracking-tight">
                <span className="block font-extrabold text-[#0F172A] dark:text-white">
                  Học IELTS
                </span>
                <span className="block font-extrabold text-[#0F172A] dark:text-white">
                  có lộ trình.
                </span>
                <span className="block font-extrabold text-[#DA1E39] dark:text-blue-400 !text-[26px] sm:!text-[30px] lg:!text-[32px] !leading-[1.22] mt-1">
                  Biết mình cần cải thiện
                  <span className="block">điều gì.</span>
                </span>
              </h1>

              {/* Description */}
              <p className="text-[13.5px] text-slate-600 dark:text-slate-300 leading-relaxed max-w-[410px]">
                AI Agent cá nhân hóa lộ trình, bài tập 4 kỹ năng và phản hồi lỗi sai theo từng học viên — đồng hành cùng giảng viên IELTS 8.5.
              </p>

              {/* Primary & Secondary CTAs */}
              <div className="pt-0.5 flex flex-wrap items-center gap-2.5">
                <ActionButton
                  href="/placement"
                  variant="primary"
                  size="md"
                  className="rounded-full !px-5 !py-2.5 !text-[13px] bg-gradient-to-r from-[#FF2E6D] to-[#DA1E39] shadow-md"
                >
                  <ClipboardCheck className="w-4 h-4 shrink-0" />
                  <span>Làm bài đánh giá 30 phút</span>
                  <ArrowRight className="w-4 h-4 zim-icon-shift" />
                </ActionButton>

                <ActionButton
                  href="/courses"
                  variant="secondary"
                  size="md"
                  className="rounded-full !px-4 !py-2.5 !text-[13px] bg-white/95 dark:bg-slate-800/90 border-blue-200/80 dark:border-slate-700"
                >
                  <PlayCircle className="w-4 h-4 text-[#DA1E39] dark:text-blue-400 shrink-0" />
                  <span>Khám phá khóa học</span>
                </ActionButton>

                <button
                  type="button"
                  onClick={onOpenChatbot}
                  className="zim-action inline-flex items-center gap-1.5 rounded-full px-4 py-2.5 text-[13px] font-semibold bg-white/95 dark:bg-slate-800/90 text-[#DA1E39] dark:text-rose-300 border border-rose-200/80 dark:border-rose-800/70 hover:bg-[#FFF1F4] dark:hover:bg-slate-800 cursor-pointer transition-colors"
                >
                  <Bot className="w-4 h-4 shrink-0" />
                  <span>Hỏi Tư vấn AI</span>
                </button>
              </div>

              {/* 3 Feature Badges */}
              <div className="pt-1 flex flex-wrap items-center gap-2">
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/90 dark:bg-slate-800/90 border border-blue-100/90 dark:border-slate-700 text-[11.5px] font-semibold text-slate-700 dark:text-slate-200 shadow-2xs">
                  <ShieldCheck className="w-3.5 h-3.5 text-[#DA1E39] dark:text-blue-400 shrink-0" />
                  AI Agent cá nhân hóa 1-1
                </span>
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/90 dark:bg-slate-800/90 border border-blue-100/90 dark:border-slate-700 text-[11.5px] font-semibold text-slate-700 dark:text-slate-200 shadow-2xs">
                  <Award className="w-3.5 h-3.5 text-[#DA1E39] dark:text-blue-400 shrink-0" />
                  Luyện đủ 4 kỹ năng IELTS
                </span>
                <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-white/90 dark:bg-slate-800/90 border border-blue-100/90 dark:border-slate-700 text-[11.5px] font-semibold text-slate-700 dark:text-slate-200 shadow-2xs">
                  <Headphones className="w-3.5 h-3.5 text-[#DA1E39] dark:text-blue-400 shrink-0" />
                  Giảng viên dẫn dắt chuyên môn
                </span>
              </div>
            </div>

            {/* Right Column: Floating IELTS Assessment Card (Exact Match) */}
            <div className="w-full lg:w-[40%]">
              <div className="rounded-2xl border border-white/90 dark:border-slate-700/80 bg-white/95 dark:bg-[#131E33]/95 shadow-xl backdrop-blur-md overflow-hidden">
                {/* Deep Blue Header */}
                <div className="px-4 py-3 bg-gradient-to-r from-[#9E1428] via-[#DA1E39] to-[#FF2E6D] text-white flex items-center justify-between gap-2">
                  <div className="flex items-center gap-2 text-[13px] font-bold">
                    <ClipboardCheck className="w-4 h-4 shrink-0 text-blue-200" />
                    <span>Bài đánh giá đầu vào IELTS • 30 phút</span>
                  </div>
                  <span className="px-2.5 py-0.5 rounded-full bg-white/20 text-white text-[11px] font-semibold shrink-0">
                    Miễn phí
                  </span>
                </div>

                {/* 4 Skill Cards + Progress Bar + 2 Checkmarks */}
                <div className="p-4 space-y-3.5">
                  <div className="grid grid-cols-2 sm:grid-cols-4 gap-2">
                    {diagnosticSkills.map((item) => {
                      const Icon = item.icon;
                      return (
                        <div
                          key={item.skill}
                          className={`rounded-xl border p-2.5 text-center space-y-1.5 ${item.cardBg}`}
                        >
                          <div className="w-8 h-8 mx-auto rounded-full bg-white dark:bg-slate-900/90 shadow-2xs flex items-center justify-center">
                            <Icon className={`w-4 h-4 ${item.iconColor}`} />
                          </div>
                          <div>
                            <p className="text-[12px] font-bold text-slate-900 dark:text-slate-100 leading-tight">
                              {item.skill}
                            </p>
                            <p className="zim-num text-[11px] font-semibold text-slate-600 dark:text-slate-300 mt-0.5">
                              {item.duration}
                            </p>
                          </div>
                        </div>
                      );
                    })}
                  </div>

                  {/* 2 Checkmarks Row */}
                  <div className="flex flex-wrap items-center justify-between gap-2 text-[11.5px] font-semibold text-slate-800 dark:text-slate-200">
                    <span className="inline-flex items-center gap-1.5">
                      <CheckCircle2 className="w-4 h-4 text-emerald-500 shrink-0" />
                      Đánh giá 4 kỹ năng toàn diện
                    </span>
                    <span className="inline-flex items-center gap-1.5">
                      <CheckCircle2 className="w-4 h-4 text-[#DA1E39] dark:text-blue-400 shrink-0" />
                      Gợi ý lộ trình học phù hợp
                    </span>
                  </div>

                  <Link
                    href="/placement"
                    className="mt-1 flex items-center justify-between px-3 py-2 rounded-xl bg-[#FFF1F4] dark:bg-slate-800/80 border border-rose-200/80 dark:border-slate-700 text-[12px] font-bold text-[#DA1E39] dark:text-rose-300 hover:bg-[#FFE0E7] dark:hover:bg-slate-800 transition-colors"
                  >
                    <span>Bắt đầu bài kiểm tra 30 phút miễn phí</span>
                    <ArrowRight className="w-3.5 h-3.5 shrink-0" />
                  </Link>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* 2. IELTS ROADMAP + 3. AI & TEACHER SECTION */}
      <div className="max-w-[1280px] mx-auto px-4 sm:px-5 lg:px-6 pt-5 pb-6 space-y-5">
        {/* 6-Level Comprehensive IELTS Pathway */}
        <div className="space-y-3.5">
          <div className="text-center space-y-1">
            <div className="flex items-center justify-center gap-3">
              <span className="hidden sm:block h-px w-16 bg-gradient-to-r from-transparent to-slate-300 dark:to-slate-700" />
              <h2 className="text-[20px] sm:text-[22px] font-extrabold text-[#0F172A] dark:text-white tracking-tight">
                Lộ trình học IELTS toàn diện
              </h2>
              <span className="hidden sm:block h-px w-16 bg-gradient-to-l from-transparent to-slate-300 dark:to-slate-700" />
            </div>
            <p className="text-[12.5px] text-slate-600 dark:text-slate-400">
              Từ nền tảng đến thành thạo, phù hợp với mọi mục tiêu học tập
            </p>
          </div>

          {/* 6 Level Cards with Progression Connectors */}
          <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-2.5 lg:gap-3 relative">
            {pathwayBands.map((item, idx) => {
              const Icon = item.icon;
              return (
                <div key={item.href} className="relative flex items-stretch">
                  <Link
                    href={item.href}
                    className={`zim-card-interactive group relative w-full rounded-xl p-3 text-center flex flex-col items-center justify-center gap-1.5 transition-all ${
                      item.recommended
                        ? "bg-gradient-to-b from-[#FFF1F4] to-[#FFE0E7]/70 dark:from-blue-950/70 dark:to-blue-900/40 border-2 border-[#FF2E6D] shadow-md shadow-blue-500/15"
                        : "bg-white dark:bg-[#131E33] border border-slate-200/90 dark:border-slate-700/80 hover:border-blue-300 dark:hover:border-blue-500/60 shadow-2xs"
                    }`}
                  >
                    {item.recommended && (
                      <span className="absolute -top-2.5 right-2 px-2 py-0.5 rounded-full bg-gradient-to-r from-[#FF2E6D] to-[#DA1E39] text-white text-[10px] font-bold shadow-xs">
                        Đề xuất
                      </span>
                    )}
                    <div
                      className={`w-8 h-8 rounded-full flex items-center justify-center transition-transform group-hover:scale-110 ${item.iconWrap}`}
                    >
                      <Icon className="w-4 h-4" />
                    </div>
                    <div>
                      <p className="text-[12.5px] font-bold text-[#0F172A] dark:text-white group-hover:text-[#DA1E39] dark:group-hover:text-blue-400 transition-colors leading-tight">
                        {item.label}
                      </p>
                      <p className="zim-num text-[11.5px] font-semibold text-slate-600 dark:text-slate-300 mt-0.5">
                        {item.band}
                      </p>
                    </div>
                  </Link>

                  {/* Circular Progression Connector Node between levels on lg+ */}
                  {idx < pathwayBands.length - 1 && (
                    <div
                      aria-hidden="true"
                      className="hidden lg:flex absolute -right-2.5 top-1/2 -translate-y-1/2 z-10 w-5 h-5 rounded-full bg-white dark:bg-slate-800 border border-blue-200 dark:border-slate-600 text-[#DA1E39] dark:text-blue-300 items-center justify-center shadow-2xs pointer-events-none"
                    >
                      <ChevronRight className="w-3 h-3" />
                    </div>
                  )}
                </div>
              );
            })}
          </div>
        </div>

        {/* 3. AI + TEACHER SECTION ("Sức mạnh từ ZIM") */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-12 gap-3.5 items-stretch">
          {/* Left Intro Block */}
          <div className="lg:col-span-3 rounded-2xl bg-slate-50/90 dark:bg-[#131E33] border border-slate-200/80 dark:border-slate-700/80 p-4 flex flex-col justify-between gap-2.5">
            <div className="space-y-2">
              <span className="inline-block px-3 py-0.5 rounded-full bg-gradient-to-r from-[#FF2E6D] to-[#DA1E39] text-white text-[11px] font-bold">
                Sức mạnh từ ZIM
              </span>
              <h3 className="text-[18px] font-extrabold text-[#0F172A] dark:text-white leading-snug">
                AI đồng hành,
                <span className="block">Giáo viên dẫn dắt</span>
              </h3>
              <p className="text-[12px] text-slate-600 dark:text-slate-300 leading-relaxed">
                Kết hợp công nghệ hiện đại và chuyên môn giáo dục để mang đến trải nghiệm học tập hiệu quả nhất.
              </p>
            </div>
            <div>
              <ActionButton
                href="/learning-method"
                variant="primary"
                size="sm"
                className="rounded-full !px-4 !py-1.5 !text-[12px] bg-gradient-to-r from-[#FF2E6D] to-[#DA1E39]"
              >
                <span>Tìm hiểu thêm</span>
                <ArrowRight className="w-3.5 h-3.5 zim-icon-shift" />
              </ActionButton>
            </div>
          </div>

          {/* Card 1: AI Tutor thông minh (Clean Icon, No Photo) */}
          <button
            type="button"
            onClick={onOpenChatbot}
            className="lg:col-span-3 zim-card-interactive group text-left rounded-2xl bg-gradient-to-br from-[#EBF4FF] to-[#F7FBFF] dark:from-blue-950/60 dark:to-[#131E33] border border-blue-100 dark:border-blue-900/60 p-4 flex items-center gap-3.5 cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand"
          >
            <div className="w-14 h-14 rounded-2xl shrink-0 bg-blue-100/80 dark:bg-blue-900/50 text-[#DA1E39] dark:text-blue-300 flex items-center justify-center shadow-2xs">
              <Bot className="w-7 h-7 group-hover:scale-110 transition-transform duration-300" />
            </div>
            <div className="space-y-1.5 min-w-0">
              <h4 className="text-[13.5px] font-extrabold text-[#0F172A] dark:text-white leading-tight group-hover:text-[#DA1E39] dark:group-hover:text-blue-400 transition-colors">
                AI Tutor thông minh
              </h4>
              <ul className="space-y-1 text-[11.5px] text-slate-700 dark:text-slate-300">
                <li className="flex items-center gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 shrink-0" />
                  <span>Cá nhân hóa lộ trình</span>
                </li>
                <li className="flex items-center gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 shrink-0" />
                  <span>Luyện tập mọi lúc</span>
                </li>
                <li className="flex items-center gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 shrink-0" />
                  <span>Phản hồi tức thì</span>
                </li>
              </ul>
            </div>
          </button>

          {/* Card 2: Giáo viên chuyên môn (Clean Icon, No Photo) */}
          <Link
            href="/learning-method"
            className="lg:col-span-3 zim-card-interactive group rounded-2xl bg-gradient-to-br from-[#F4EEFA] to-[#FBF8FE] dark:from-purple-950/50 dark:to-[#131E33] border border-purple-100 dark:border-purple-900/60 p-4 flex items-center gap-3.5 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand"
          >
            <div className="w-14 h-14 rounded-2xl shrink-0 bg-purple-100/80 dark:bg-purple-900/50 text-purple-700 dark:text-purple-300 flex items-center justify-center shadow-2xs">
              <GraduationCap className="w-7 h-7 group-hover:scale-110 transition-transform duration-300" />
            </div>
            <div className="space-y-1.5 min-w-0">
              <h4 className="text-[13.5px] font-extrabold text-[#0F172A] dark:text-white leading-tight group-hover:text-[#DA1E39] dark:group-hover:text-blue-400 transition-colors">
                Giáo viên chuyên môn
              </h4>
              <ul className="space-y-1 text-[11.5px] text-slate-700 dark:text-slate-300">
                <li className="flex items-center gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 shrink-0" />
                  <span>Giảng dạy bài bản</span>
                </li>
                <li className="flex items-center gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 shrink-0" />
                  <span>Theo dõi sát sao</span>
                </li>
                <li className="flex items-center gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 shrink-0" />
                  <span>Đánh giá chi tiết</span>
                </li>
              </ul>
            </div>
          </Link>

          {/* Card 3: Theo dõi tiến độ rõ ràng (Clean Icon) */}
          <Link
            href="/lessons"
            className="lg:col-span-3 zim-card-interactive group rounded-2xl bg-gradient-to-br from-[#ECFBF4] to-[#F6FEFA] dark:from-emerald-950/50 dark:to-[#131E33] border border-emerald-100 dark:border-emerald-900/60 p-4 flex items-center gap-3.5 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand"
          >
            <div className="w-14 h-14 rounded-2xl shrink-0 bg-emerald-100/80 dark:bg-emerald-900/50 flex items-center justify-center p-2 shadow-2xs">
              <svg
                viewBox="0 0 64 64"
                className="w-9 h-9 text-emerald-500 group-hover:scale-110 transition-transform duration-300"
                fill="none"
                aria-hidden="true"
              >
                <rect x="8" y="38" width="10" height="18" rx="3" fill="#34D399" />
                <rect x="24" y="28" width="10" height="28" rx="3" fill="#10B981" />
                <rect x="40" y="18" width="10" height="38" rx="3" fill="#059669" />
                <path
                  d="M10 30L26 19L38 22L54 8M54 8H43M54 8V19"
                  stroke="#059669"
                  strokeWidth="4"
                  strokeLinecap="round"
                  strokeLinejoin="round"
                />
              </svg>
            </div>
            <div className="space-y-1.5 min-w-0">
              <h4 className="text-[13.5px] font-extrabold text-[#0F172A] dark:text-white leading-tight group-hover:text-[#DA1E39] dark:group-hover:text-blue-400 transition-colors">
                Theo dõi tiến độ rõ ràng
              </h4>
              <ul className="space-y-1 text-[11.5px] text-slate-700 dark:text-slate-300">
                <li className="flex items-center gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 shrink-0" />
                  <span>Biết được điểm mạnh</span>
                </li>
                <li className="flex items-center gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 shrink-0" />
                  <span>Cải thiện điểm yếu</span>
                </li>
                <li className="flex items-center gap-1.5">
                  <CheckCircle2 className="w-3.5 h-3.5 text-emerald-500 shrink-0" />
                  <span>Đạt mục tiêu IELTS</span>
                </li>
              </ul>
            </div>
          </Link>
        </div>
      </div>
    </section>
  );
}
