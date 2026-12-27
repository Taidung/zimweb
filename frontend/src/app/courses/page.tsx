"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import AIConsultationModal from "@/components/AIConsultationModal";
import ActionButton from "@/components/ui/ActionButton";
import {
  Clock,
  ArrowRight,
  Search,
  CheckCircle2,
  Users,
  BookOpen,
  MessageSquareText,
  Filter,
} from "lucide-react";

interface CourseItem {
  id: string;
  slug: string;
  title: string;
  target_band: number;
  entry_band_range: string;
  duration_weeks: number;
  base_price_hybrid: number;
  price_ai_self_study: number;
  description: string;
  prerequisites?: string[];
  delivery_format?: string;
  enrollment_status?: string;
  curriculum_summary?: Record<string, string>;
  learning_objectives?: string[];
}

export default function CourseCatalogPage() {
  const [courses, setCourses] = useState<CourseItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [loadError, setLoadError] = useState<string | null>(null);
  const [bandFilter, setBandFilter] = useState<string>("ALL");
  const [searchQuery, setSearchQuery] = useState("");
  const [chatbotOpen, setChatbotOpen] = useState(false);

  const loadCatalog = () => {
    setLoading(true);
    setLoadError(null);
    fetch("/api/v1/catalog/courses")
      .then((res) => {
        if (!res.ok) throw new Error("Không thể tải danh mục khóa học lúc này.");
        return res.json();
      })
      .then((data) => {
        setCourses(Array.isArray(data) ? data : []);
        setLoading(false);
      })
      .catch((err) => {
        setLoadError(err.message || "Lỗi kết nối danh mục khóa học.");
        setLoading(false);
      });
  };

  useEffect(() => {
    loadCatalog();
  }, []);

  const filteredCourses = courses.filter((c) => {
    if (bandFilter === "FOUNDATION" && c.target_band > 4.5) return false;
    if (bandFilter === "INTERMEDIATE" && (c.target_band < 4.5 || c.target_band > 6.5)) return false;
    if (bandFilter === "ADVANCED" && c.target_band < 6.5) return false;

    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      return (
        c.title.toLowerCase().includes(q) ||
        c.description.toLowerCase().includes(q) ||
        (c.entry_band_range && c.entry_band_range.toLowerCase().includes(q))
      );
    }
    return true;
  });

  const filterTabs = [
    { id: "ALL", label: `Tất cả (${courses.length || 6} khóa)` },
    { id: "FOUNDATION", label: "Khởi động (0–4.5)" },
    { id: "INTERMEDIATE", label: "Trung cấp (4.5–6.5)" },
    { id: "ADVANCED", label: "Nâng cao (6.5–7.5+)" },
  ];

  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col transition-colors motion-reduce:transition-none">
      <Header onOpenConsultation={() => setChatbotOpen(true)} />

      {/* Institutional Academic Masthead */}
      <section className="bg-surface border-b border-edge py-12 lg:py-16 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto grid lg:grid-cols-12 gap-8 items-end">
          <div className="lg:col-span-8 space-y-4">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-md bg-surface-elevated border border-edge">
              <span className="w-2 h-2 rounded-full bg-teal shrink-0" aria-hidden="true" />
              <span className="text-xs font-semibold text-ink-secondary">
                Danh mục Đào tạo Chính thức • <span className="zim-num font-semibold text-ink">6</span> Cấp độ IELTS Học thuật
              </span>
            </div>
            <h1 className="text-3xl sm:text-4xl lg:text-[2.5rem] font-bold text-ink tracking-[-0.02em] leading-[1.18]">
              Hệ thống Khóa học IELTS theo Trình độ Đầu vào
            </h1>
            <p className="text-ink-secondary max-w-2xl text-sm sm:text-base leading-relaxed">
              Mỗi khóa học công bố minh bạch yêu cầu đầu vào khuyến nghị, mục tiêu đầu ra, thời lượng đào tạo theo mô hình chuẩn:{" "}
              <strong className="text-ink font-semibold">Lớp Hybrid (Giảng viên + AI hỗ trợ)</strong>.
            </p>
          </div>

          {/* Eligibility Guidance Box */}
          <div className="lg:col-span-4 bg-surface-elevated rounded-xl border border-edge-strong p-5 space-y-3">
            <div className="text-xs sm:text-sm font-bold text-ink">
              Chưa chắc chắn mình thuộc cấp độ nào?
            </div>
            <p className="text-xs text-ink-secondary leading-relaxed">
              Làm bài đánh giá 4 kỹ năng miễn phí (<span className="zim-num">30</span> phút) hoặc hỏi cố vấn học vụ để đối chiếu điểm thành phần.
            </p>
            <div className="flex flex-wrap gap-2 pt-1">
              <ActionButton href="/placement" variant="primary" size="sm">
                <span>Test đầu vào miễn phí</span>
                <ArrowRight className="w-3.5 h-3.5 zim-icon-shift" />
              </ActionButton>
              <ActionButton variant="secondary" size="sm" onClick={() => setChatbotOpen(true)}>
                <MessageSquareText className="w-3.5 h-3.5" />
                <span>Tư vấn chọn khóa</span>
              </ActionButton>
            </div>
          </div>
        </div>
      </section>

      {/* Filter Toolbar & Course Registrar Entries */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-8">
        <div className="bg-surface-elevated rounded-xl border border-edge-strong p-4 flex flex-col lg:flex-row lg:items-center lg:justify-between gap-4">
          {/* Band Category Tabs */}
          <div role="group" aria-label="Lọc theo cấp độ band" className="flex flex-wrap gap-1.5">
            {filterTabs.map((tab) => {
              const active = bandFilter === tab.id;
              return (
                <button
                  key={tab.id}
                  type="button"
                  aria-pressed={active}
                  onClick={() => setBandFilter(tab.id)}
                  className={`zim-action px-3.5 py-2 rounded-lg text-xs font-semibold cursor-pointer border focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985] ${
                    active
                      ? "bg-brand-solid text-brand-fg border-brand-solid"
                      : "bg-surface border-edge text-ink-secondary hover:bg-surface-subtle hover:text-ink"
                  }`}
                >
                  {tab.label}
                </button>
              );
            })}
          </div>

          {/* Search Box */}
          <div className="relative w-full lg:w-72">
            <Search className="w-4 h-4 text-ink-muted absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder="Tìm theo tên khóa, band đầu vào..."
              aria-label="Tìm kiếm khóa học"
              className="w-full pl-9 pr-3.5 py-2 min-h-[40px] rounded-lg border border-edge-strong text-xs text-ink placeholder:text-ink-muted focus:outline-none focus:border-brand bg-surface"
            />
          </div>
        </div>

        {/* Loading State */}
        {loading && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6" aria-busy="true">
            {[1, 2, 3, 4].map((n) => (
              <div
                key={n}
                className="bg-surface-elevated rounded-xl border border-edge p-6 space-y-4 animate-pulse"
              >
                <div className="h-4 w-32 bg-surface-subtle rounded" />
                <div className="h-6 w-3/4 bg-surface-subtle rounded" />
                <div className="h-12 w-full bg-surface rounded" />
                <div className="h-10 w-full bg-surface rounded" />
              </div>
            ))}
          </div>
        )}

        {/* Error State */}
        {!loading && loadError && (
          <div className="bg-surface-elevated rounded-xl border border-edge-strong p-8 text-center space-y-3">
            <p className="text-sm font-bold text-danger">{loadError}</p>
            <ActionButton variant="secondary" size="sm" onClick={loadCatalog}>
              Thử tải lại danh mục
            </ActionButton>
          </div>
        )}

        {/* Empty Filter State */}
        {!loading && !loadError && filteredCourses.length === 0 && (
          <div className="bg-surface-elevated rounded-xl border border-edge p-12 text-center space-y-3">
            <Filter className="w-8 h-8 text-ink-muted mx-auto" />
            <p className="text-sm font-bold text-ink">
              Không có khóa học nào khớp bộ lọc hiện tại
            </p>
            <p className="text-xs text-ink-secondary">
              Bạn có thể xóa từ khóa tìm kiếm hoặc xem lại toàn bộ 6 cấp độ.
            </p>
            <ActionButton
              variant="outline"
              size="sm"
              onClick={() => {
                setBandFilter("ALL");
                setSearchQuery("");
              }}
            >
              Đặt lại bộ lọc
            </ActionButton>
          </div>
        )}

        {/* Structured Course Registrar Grid */}
        {!loading && !loadError && filteredCourses.length > 0 && (
          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            {filteredCourses.map((course, idx) => {
              const hybridPrice = course.base_price_hybrid;
              const objectives = Array.isArray(course.learning_objectives)
                ? course.learning_objectives.slice(0, 2)
                : [];

              return (
                <article
                  key={course.id}
                  className="zim-card-interactive bg-surface-elevated rounded-xl border border-edge-strong hover:border-brand flex flex-col justify-between overflow-hidden"
                >
                  <div className="p-6 sm:p-7 space-y-5">
                    {/* Top Metadata Strip */}
                    <div className="flex flex-wrap items-center justify-between gap-2 pb-3.5 border-b border-edge">
                      <div className="flex items-center gap-2">
                        <span className="zim-num text-xs font-semibold text-ink-muted">
                          CẤP 0{idx + 1}
                        </span>
                        <span className="zim-num text-xs font-semibold px-2.5 py-0.5 rounded-md bg-brand-soft border border-edge-strong text-brand">
                          Target Band {Number(course.target_band).toFixed(1)}
                        </span>
                      </div>
                      <span className="zim-num text-xs text-ink-secondary flex items-center gap-1.5 font-medium">
                        <Clock className="w-3.5 h-3.5 text-ink-muted" />
                        <span>{course.duration_weeks} tuần</span>
                      </span>
                    </div>

                    {/* Title & Academic Description */}
                    <div className="space-y-2">
                      <h2 className="text-xl sm:text-2xl font-bold text-ink tracking-[-0.015em] leading-snug">
                        <Link
                          href={`/courses/${course.slug}`}
                          className="zim-action hover:text-brand focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand rounded"
                        >
                          {course.title}
                        </Link>
                      </h2>
                      <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">
                        {course.description}
                      </p>
                    </div>

                    {/* Entry Requirement & Format */}
                    <div className="grid grid-cols-2 gap-3 p-3.5 rounded-lg bg-surface border border-edge text-xs">
                      <div>
                        <span className="text-ink-muted block">Đầu vào khuyến nghị</span>
                        <strong className="zim-num text-ink mt-0.5 block">
                          Band {course.entry_band_range}
                        </strong>
                      </div>
                      <div>
                        <span className="text-ink-muted block">Hình thức đào tạo</span>
                        <strong className="text-ink mt-0.5 block">
                          Lớp Hybrid (GV + AI)
                        </strong>
                      </div>
                    </div>

                    {/* Learning Outcomes Preview */}
                    {objectives.length > 0 && (
                      <ul className="space-y-1.5 pt-0.5">
                        {objectives.map((obj, oIdx) => (
                          <li
                            key={oIdx}
                            className="flex items-start gap-2 text-xs text-ink-secondary"
                          >
                            <CheckCircle2 className="w-3.5 h-3.5 text-teal shrink-0 mt-0.5" />
                            <span>{obj}</span>
                          </li>
                        ))}
                      </ul>
                    )}

                    {/* Authoritative Dual Tuition Ledger */}
                    <div className="pt-3 border-t border-edge space-y-2">
                      <div className="flex items-baseline justify-between gap-2">
                        <span className="text-xs text-ink-secondary font-semibold flex items-center gap-1.5">
                          <Users className="w-3.5 h-3.5 text-brand shrink-0" />
                          <span>Lớp Hybrid (Giảng viên + AI):</span>
                        </span>
                        <span className="text-base zim-num font-bold text-ink">
                          {typeof hybridPrice === "number" ? `${hybridPrice.toLocaleString("vi-VN")} đ` : "Liên hệ"}
                        </span>
                      </div>
                    </div>
                  </div>

                  {/* Footer Actions */}
                  <div className="px-6 py-4 bg-surface-subtle border-t border-edge flex flex-wrap items-center justify-between gap-3">
                    <ActionButton
                      href={`/placement?target=${course.target_band}`}
                      variant="ghost"
                      size="sm"
                    >
                      <span>Kiểm tra đầu vào</span>
                    </ActionButton>
                    <ActionButton
                      href={`/courses/${course.slug}`}
                      variant="primary"
                      size="sm"
                    >
                      <span>Xem chi tiết & đăng ký</span>
                      <ArrowRight className="w-3.5 h-3.5 zim-icon-shift" />
                    </ActionButton>
                  </div>
                </article>
              );
            })}
          </div>
        )}
      </main>

      <Footer />
      <AIConsultationModal isOpen={chatbotOpen} onClose={() => setChatbotOpen(false)} />
    </div>
  );
}
