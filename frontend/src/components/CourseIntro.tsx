"use client";

import React, { useEffect, useState } from "react";
import Link from "next/link";
import ActionButton from "@/components/ui/ActionButton";
import { SectionWaveBackdrop } from "@/components/ui/SectionWaveBackdrop";
import { ArrowRight, Clock, Users, BookOpen } from "lucide-react";

interface CatalogCoursePreview {
  id: string;
  slug: string;
  title: string;
  target_band: number;
  entry_band_range: string;
  duration_weeks: number;
  base_price_hybrid: number;
  price_ai_self_study: number;
  description: string;
}

const CANONICAL_COURSES_INITIAL: CatalogCoursePreview[] = [
  {
    id: "c0000001-0000-0000-0000-000000000001",
    slug: "ielts-foundation-35",
    title: "IELTS Foundation — Band 0 to 3.5",
    target_band: 3.5,
    entry_band_range: "0-3.0",
    duration_weeks: 8,
    base_price_hybrid: 3490000,
    price_ai_self_study: 1745000,
    description: "Xây dựng nền tảng từ vựng, ngữ pháp cơ bản và làm quen với định dạng 4 kỹ năng IELTS.",
  },
  {
    id: "c0000002-0000-0000-0000-000000000002",
    slug: "ielts-pre-intermediate-45",
    title: "IELTS Pre-Intermediate — Band 3.5 to 4.5",
    target_band: 4.5,
    entry_band_range: "3.0-3.5",
    duration_weeks: 10,
    base_price_hybrid: 4990000,
    price_ai_self_study: 2495000,
    description: "Phát triển phản xạ nghe hiểu, đọc quét thông tin và cấu trúc câu phức cơ bản.",
  },
  {
    id: "c0000003-0000-0000-0000-000000000003",
    slug: "ielts-intermediate-55",
    title: "IELTS Intermediate — Band 4.5 to 5.5",
    target_band: 5.5,
    entry_band_range: "4.0-4.5",
    duration_weeks: 12,
    base_price_hybrid: 6490000,
    price_ai_self_study: 3245000,
    description: "Hoàn thiện chiến thuật xử lý các dạng bài thi thực tế và phát triển lập luận Writing Task 1.",
  },
  {
    id: "caaaaaaa-5565-4444-8888-556555655565",
    slug: "ielts-upper-intermediate-65",
    title: "IELTS Upper-Intermediate — Band 5.5 to 6.5",
    target_band: 6.5,
    entry_band_range: "5.0-5.5",
    duration_weeks: 12,
    base_price_hybrid: 8490000,
    price_ai_self_study: 4245000,
    description: "Chương trình trọng tâm 12 tuần: Làm chủ 4 tiêu chí chấm điểm IELTS Writing & Speaking và bứt phá mục tiêu 6.5.",
  },
  {
    id: "c0000005-0000-0000-0000-000000000005",
    slug: "ielts-advanced-70",
    title: "IELTS Advanced — Band 6.5 to 7.0",
    target_band: 7.0,
    entry_band_range: "6.0-6.5",
    duration_weeks: 14,
    base_price_hybrid: 10990000,
    price_ai_self_study: 5495000,
    description: "Tối ưu hóa lập luận học thuật chuyên sâu, collocations tự nhiên và phản xạ Speaking Part 3.",
  },
  {
    id: "c0000006-0000-0000-0000-000000000006",
    slug: "ielts-master-75",
    title: "IELTS Master — Band 7.0 to 7.5+",
    target_band: 7.5,
    entry_band_range: "6.5-7.0",
    duration_weeks: 16,
    base_price_hybrid: 13490000,
    price_ai_self_study: 6745000,
    description: "Luyện tập chuyên biệt cấp độ C1–C2 giúp làm chủ hoàn toàn bài thi IELTS học thuật.",
  },
];

export default function CourseIntro() {
  const [courses, setCourses] = useState<CatalogCoursePreview[]>(CANONICAL_COURSES_INITIAL);
  const [selectedSlug, setSelectedSlug] = useState<string>("ielts-upper-intermediate-65");

  useEffect(() => {
    fetch("/api/v1/catalog/courses")
      .then((res) => (res.ok ? res.json() : null))
      .then((data) => {
        if (Array.isArray(data) && data.length > 0) {
          setCourses(data);
        }
      })
      .catch(() => {});
  }, []);

  const selectedCourse = courses.find((c) => c.slug === selectedSlug) || courses[3] || courses[0];
  const displayPrice = selectedCourse.base_price_hybrid;

  return (
    <section
      id="khoa-hoc"
      className="relative overflow-hidden py-16 lg:py-22 border-b border-blue-100/80 dark:border-slate-800 transition-colors motion-reduce:transition-none"
    >
      <SectionWaveBackdrop variant="courses" />
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-10">
        {/* Institutional Section Heading */}
        <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-6">
          <div className="max-w-2xl space-y-2.5">
            <div className="text-xs font-semibold text-teal">
              Danh mục Đào tạo Chính thức • <span className="zim-num">6</span> Cấp độ
            </div>
            <h2 className="text-2xl sm:text-3xl lg:text-[2.15rem] font-bold text-ink tracking-[-0.02em] leading-[1.2]">
              Lộ trình khóa học phân tầng theo điểm đầu vào thực tế
            </h2>
            <p className="text-sm sm:text-base text-ink-secondary leading-relaxed">
              Mỗi cấp độ công bố rõ điều kiện đầu vào khuyến nghị, thời lượng tuần học và mô hình đào tạo{" "}
              <strong className="text-ink font-semibold">Lớp Hybrid (Giảng viên trực tiếp tối đa 8 HV/lớp + Luyện tập AI 24/7)</strong>.
            </p>
          </div>

          <ActionButton href="/courses" variant="outline" size="sm" className="w-fit">
            <span>Xem đầy đủ chương trình & học phí</span>
            <ArrowRight className="w-3.5 h-3.5 zim-icon-shift" />
          </ActionButton>
        </div>

        {/* Academic Registrar Ledger (7 cols) + Active Course Specification (5 cols) */}
        <div className="grid lg:grid-cols-12 gap-8 items-start">
          {/* Course Ledger Table */}
          <div className="lg:col-span-7 bg-surface-elevated rounded-xl border border-edge-strong overflow-hidden divide-y divide-edge">
            <div className="hidden sm:grid sm:grid-cols-12 px-5 py-3 bg-surface-subtle text-xs font-semibold text-ink-secondary">
              <span className="col-span-6">Cấp độ khóa học</span>
              <span className="col-span-3">Đầu vào → Mục tiêu</span>
              <span className="col-span-3 text-right">Học phí</span>
            </div>

            {courses.map((course, idx) => {
              const isSelected = course.slug === selectedCourse.slug;
              const price = course.base_price_hybrid;
              return (
                <button
                  key={course.id}
                  type="button"
                  onClick={() => setSelectedSlug(course.slug)}
                  aria-pressed={isSelected}
                  className={`zim-action w-full text-left px-4 sm:px-5 py-4 grid grid-cols-1 sm:grid-cols-12 gap-2 sm:gap-3 items-center cursor-pointer border-l-4 focus-visible:outline-2 focus-visible:outline-offset-[-2px] focus-visible:outline-brand active:scale-[0.995] ${
                    isSelected
                      ? "bg-brand-soft border-l-brand"
                      : "bg-surface-elevated border-l-transparent hover:bg-surface"
                  }`}
                >
                  <div className="sm:col-span-6 min-w-0">
                    <div className="flex items-center gap-2">
                      <span className={`zim-num text-xs font-semibold ${isSelected ? "text-ink-secondary" : "text-ink-muted"}`}>
                        0{idx + 1}
                      </span>
                      <span className="text-sm font-bold text-ink truncate">
                        {course.title}
                      </span>
                    </div>
                    <div className={`text-xs mt-0.5 pl-6 flex items-center gap-1.5 ${isSelected ? "text-ink-secondary" : "text-ink-muted"}`}>
                      <Clock className="w-3.5 h-3.5 shrink-0" />
                      <span className="zim-num">{course.duration_weeks}</span>
                      <span>tuần đào tạo</span>
                    </div>
                  </div>

                  <div className="sm:col-span-3 pl-6 sm:pl-0 text-xs zim-num font-semibold text-ink-secondary">
                    {course.entry_band_range} → <span className="text-brand font-bold">{Number(course.target_band).toFixed(1)}</span>
                  </div>

                  <div className="sm:col-span-3 pl-6 sm:pl-0 sm:text-right text-sm zim-num font-bold text-ink">
                    {price.toLocaleString("vi-VN")} đ
                  </div>
                </button>
              );
            })}
          </div>

          {/* Selected Course Folio */}
          <div className="lg:col-span-5 bg-surface-elevated rounded-xl border border-edge-strong p-6 sm:p-7 space-y-6">
            {/* Unified Hybrid Mode Badge */}
            <div className="p-2.5 rounded-lg bg-brand-soft border border-edge-strong flex items-center justify-center gap-2 text-xs font-semibold text-brand">
              <Users className="w-3.5 h-3.5" />
              <span>Lớp Hybrid (Giảng viên + AI • Tối đa 8 HV/lớp)</span>
            </div>

            <div className="space-y-2.5">
              <div className="flex items-center justify-between text-xs text-ink-secondary">
                <span className="font-semibold text-teal">
                  Mục tiêu đầu ra Band <span className="zim-num">{Number(selectedCourse.target_band).toFixed(1)}</span>
                </span>
                <span className="zim-num font-semibold">{selectedCourse.duration_weeks} tuần</span>
              </div>
              <h3 className="text-xl sm:text-2xl font-bold text-ink tracking-[-0.015em] leading-snug">
                {selectedCourse.title}
              </h3>
              <p className="text-sm text-ink-secondary leading-relaxed">
                {selectedCourse.description}
              </p>
            </div>

            <div className="p-4 rounded-lg bg-surface border border-edge space-y-2.5">
              <div className="flex items-center justify-between text-xs text-ink-secondary">
                <span>Đầu vào khuyến nghị</span>
                <strong className="zim-num text-ink">
                  Band {selectedCourse.entry_band_range}
                </strong>
              </div>
              <div className="flex items-center justify-between text-xs text-ink-secondary">
                <span>Quy mô lớp trực tuyến</span>
                <strong className="text-ink">Tối đa 8 học viên / lớp</strong>
              </div>
              <div className="flex items-baseline justify-between pt-2.5 border-t border-edge">
                <span className="text-xs font-semibold text-ink">
                  Học phí niêm yết
                </span>
                <span className="text-2xl zim-num font-bold text-brand">
                  {displayPrice.toLocaleString("vi-VN")} đ
                </span>
              </div>
            </div>

            <div className="flex flex-col sm:flex-row gap-2.5">
              <ActionButton
                href={`/courses/${selectedCourse.slug}`}
                variant="primary"
                size="md"
                className="flex-1"
              >
                <span>Xem đề cương & đăng ký</span>
                <ArrowRight className="w-4 h-4 zim-icon-shift" />
              </ActionButton>
              <ActionButton href="/placement" variant="secondary" size="md">
                <span>Test đầu vào</span>
              </ActionButton>
            </div>

            <p className="text-xs text-ink-muted">
              Chưa rõ mình đang ở band nào?{" "}
              <Link
                href="/placement"
                className="zim-action font-semibold text-brand underline underline-offset-2 hover:text-brand-hover focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand"
              >
                Làm bài kiểm tra 30 phút miễn phí
              </Link>{" "}
              trước khi đăng ký.
            </p>
          </div>
        </div>
      </div>
    </section>
  );
}
