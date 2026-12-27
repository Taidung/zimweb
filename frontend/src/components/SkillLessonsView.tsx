"use client";

import React, { useState } from "react";
import Link from "next/link";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import ActionButton from "@/components/ui/ActionButton";
import {
  Headphones,
  BookOpen,
  PenTool,
  Mic,
  ArrowRight,
  Clock,
  ChevronRight,
  Search,
  Filter,
  CheckCircle2,
  Target,
} from "lucide-react";

export type SkillSlug = "listening" | "reading" | "writing" | "speaking";
export type LessonLevel = "FOUNDATION" | "INTERMEDIATE" | "ADVANCED";

export interface SkillLessonItem {
  id: string;
  title: string;
  level: LessonLevel;
  estimatedMinutes: number;
  summary: string;
  focusPoints: string[];
}

interface SkillMeta {
  slug: SkillSlug;
  label: string;
  labelVn: string;
  formatSummary: string;
  description: string;
  accentBadge: string;
  iconName: "headphones" | "book" | "pen" | "mic";
  lessons: SkillLessonItem[];
}

const SKILL_DATA: Record<SkillSlug, SkillMeta> = {
  listening: {
    slug: "listening",
    label: "Listening",
    labelVn: "Kỹ năng Nghe",
    formatSummary: "4 Sections • 40 Câu hỏi • ~30 phút nghe + chuyển đáp án",
    description:
      "Rèn luyện khả năng nắm bắt thông tin chi tiết, theo dõi mạch hội thoại và bài giảng học thuật theo đúng cấu trúc IELTS Listening.",
    accentBadge: "bg-brand-soft text-brand border-edge-strong",
    iconName: "headphones",
    lessons: [
      {
        id: "lis-f1",
        title: "Section 1: Xử lý thông tin cá nhân, số liệu & đánh vần",
        level: "FOUNDATION",
        estimatedMinutes: 35,
        summary: "Nhận diện bẫy sửa thông tin (self-correction), ngày tháng, mã bưu điện và tên riêng thường gặp trong hội thoại đời sống.",
        focusPoints: ["Form Completion", "Spelling & Numbers", "Distractors"],
      },
      {
        id: "lis-f2",
        title: "Section 2: Nghe độc thoại & định hướng bản đồ (Map Labelling)",
        level: "FOUNDATION",
        estimatedMinutes: 40,
        summary: "Nắm vững từ vựng chỉ phương hướng, vị trí không gian và cách theo dõi lộ trình người nói trên sơ đồ.",
        focusPoints: ["Map Labelling", "Prepositions of Place", "Signposting"],
      },
      {
        id: "lis-i1",
        title: "Section 3: Thảo luận học thuật & phân biệt quan điểm người nói",
        level: "INTERMEDIATE",
        estimatedMinutes: 45,
        summary: "Theo dõi cuộc trao đổi giữa sinh viên và giảng viên; phân biệt sự đồng tình, phản đối và thái độ ẩn ý.",
        focusPoints: ["Multiple Choice", "Speaker Attitude", "Academic Discussion"],
      },
      {
        id: "lis-a1",
        title: "Section 4: Bài giảng học thuật & Note Completion tốc độ cao",
        level: "ADVANCED",
        estimatedMinutes: 50,
        summary: "Dự đoán từ loại cần điền, bắt từ khóa paraphrase và ghi chú mạch lập luận trong bài giảng chuyên ngành.",
        focusPoints: ["Note Completion", "Paraphrase Recognition", "Academic Lecture"],
      },
    ],
  },
  reading: {
    slug: "reading",
    label: "Reading",
    labelVn: "Kỹ năng Đọc",
    formatSummary: "3 Passages • 40 Câu hỏi • 60 phút",
    description:
      "Phát triển tốc độ đọc hiểu học thuật, phân tích cấu trúc lập luận và xử lý chính xác các dạng câu hỏi trọng tâm trong IELTS Reading.",
    accentBadge: "bg-teal-soft text-teal border-edge-strong",
    iconName: "book",
    lessons: [
      {
        id: "rea-f1",
        title: "Skimming & Scanning: Đọc lướt nắm ý chính & định vị từ khóa",
        level: "FOUNDATION",
        estimatedMinutes: 40,
        summary: "Xây dựng thói quen đọc chủ động theo đoạn văn, xác định topic sentence và từ khóa không biến đổi.",
        focusPoints: ["Skimming", "Scanning", "Time Management"],
      },
      {
        id: "rea-f2",
        title: "True / False / Not Given: Phân tích logic đối chiếu mệnh đề",
        level: "FOUNDATION",
        estimatedMinutes: 45,
        summary: "Phân biệt ranh giới giữa False (mâu thuẫn trực tiếp) và Not Given (không đủ cơ sở kết luận trong văn bản).",
        focusPoints: ["TFNG", "Qualifiers", "Logical Comparison"],
      },
      {
        id: "rea-i1",
        title: "Matching Headings: Xác định ý chủ đạo từng đoạn văn",
        level: "INTERMEDIATE",
        estimatedMinutes: 50,
        summary: "Tổng hợp luận điểm chính của đoạn thay vì chỉ dựa vào từ khóa lặp lại ở câu đầu.",
        focusPoints: ["Matching Headings", "Paragraph Synthesis", "Cohesion"],
      },
      {
        id: "rea-a1",
        title: "Summary Completion & Yes/No/Not Given cho văn bản lập luận phức tạp",
        level: "ADVANCED",
        estimatedMinutes: 55,
        summary: "Xử lý các bài đọc chứa nhiều quan điểm trái chiều của học giả và hoàn thành tóm tắt bằng từ đồng nghĩa học thuật.",
        focusPoints: ["Summary Completion", "YNNG", "Academic Paraphrase"],
      },
    ],
  },
  writing: {
    slug: "writing",
    label: "Writing",
    labelVn: "Kỹ năng Viết",
    formatSummary: "Task 1 (150+ từ) & Task 2 (250+ từ) • 60 phút",
    description:
      "Xây dựng tư duy lập luận mạch lạc, sử dụng từ vựng học thuật chính xác và đáp ứng đầy đủ 4 tiêu chí chấm điểm IELTS Writing.",
    accentBadge: "bg-warm-soft text-warm border-edge-strong",
    iconName: "pen",
    lessons: [
      {
        id: "wri-f1",
        title: "Task 1: Cấu trúc Overview & mô tả xu hướng biểu đồ cơ bản",
        level: "FOUNDATION",
        estimatedMinutes: 45,
        summary: "Cách chọn lọc số liệu nổi bật, viết đoạn Overview súc tích và dùng động từ/danh từ miêu tả biến động.",
        focusPoints: ["Task 1 Overview", "Line & Bar Charts", "Trend Language"],
      },
      {
        id: "wri-i1",
        title: "Task 2: Xây dựng Thesis Statement & phát triển đoạn thân bài PEEL",
        level: "INTERMEDIATE",
        estimatedMinutes: 55,
        summary: "Triển khai lập luận rõ ràng cho các dạng Opinion, Discussion và Problem-Solution theo tiêu chí Task Response.",
        focusPoints: ["Task 2 Structure", "Thesis Statement", "Paragraph Coherence"],
      },
      {
        id: "wri-i2",
        title: "Coherence & Cohesion: Liên kết ý tự nhiên không lạm dụng từ nối",
        level: "INTERMEDIATE",
        estimatedMinutes: 40,
        summary: "Sử dụng phép quy chiếu (referencing), thay thế từ và cấu trúc chuyển ý mạch lạc giữa các câu.",
        focusPoints: ["Cohesive Devices", "Referencing", "Logical Flow"],
      },
      {
        id: "wri-a1",
        title: "Lexical Resource & Grammatical Range Band 7.0+",
        level: "ADVANCED",
        estimatedMinutes: 60,
        summary: "Nâng cấp collocation học thuật, câu phức, mệnh đề quan hệ rút gọn và đảo ngữ đúng ngữ cảnh.",
        focusPoints: ["Academic Collocations", "Complex Structures", "Band 7+ Criteria"],
      },
    ],
  },
  speaking: {
    slug: "speaking",
    label: "Speaking",
    labelVn: "Kỹ năng Nói",
    formatSummary: "3 Parts • 11–14 phút • Tương tác trực tiếp",
    description:
      "Phát triển độ trôi chảy, vốn từ vựng tự nhiên và khả năng lập luận trực tiếp qua 3 phần thi IELTS Speaking.",
    accentBadge: "bg-brand-soft text-brand border-edge-strong",
    iconName: "mic",
    lessons: [
      {
        id: "spe-f1",
        title: "Part 1: Mở rộng câu trả lời tự nhiên theo mô hình IDEA – REASON – EXAMPLE",
        level: "FOUNDATION",
        estimatedMinutes: 30,
        summary: "Tránh trả lời quá ngắn hoặc học thuộc lòng máy móc; duy trì độ dài 2–4 câu tự nhiên cho các chủ đề quen thuộc.",
        focusPoints: ["Part 1 Fluency", "Natural Extensions", "Everyday Topics"],
      },
      {
        id: "spe-i1",
        title: "Part 2: Ghi chú nhanh trong 1 phút & triển khai Cue Card đủ 2 phút",
        level: "INTERMEDIATE",
        estimatedMinutes: 45,
        summary: "Tổ chức câu chuyện có mở đầu, diễn biến, cảm nhận cá nhân và liên hệ mở rộng để không bị hụt ý.",
        focusPoints: ["Cue Card", "1-Minute Prep", "Storytelling"],
      },
      {
        id: "spe-i2",
        title: "Pronunciation: Trọng âm từ, ngữ điệu và nối âm rõ ràng",
        level: "INTERMEDIATE",
        estimatedMinutes: 35,
        summary: "Cải thiện độ rõ ràng khi phát âm âm cuối, nhấn trọng âm đúng câu để truyền đạt thái độ chính xác.",
        focusPoints: ["Word Stress", "Sentence Intonation", "Clarity"],
      },
      {
        id: "spe-a1",
        title: "Part 3: Thảo luận trừu tượng, so sánh & dự đoán xu hướng xã hội",
        level: "ADVANCED",
        estimatedMinutes: 50,
        summary: "Lập luận đa chiều, nêu giả định và sử dụng ngôn ngữ học thuật tự nhiên khi trả lời câu hỏi chuyên sâu.",
        focusPoints: ["Abstract Discussion", "Speculation", "Balanced Arguments"],
      },
    ],
  },
};

const LEVEL_META: Record<LessonLevel, { label: string; badge: string }> = {
  FOUNDATION: {
    label: "Foundation (0–4.5)",
    badge: "bg-surface-subtle text-ink-secondary border-edge",
  },
  INTERMEDIATE: {
    label: "Intermediate (4.5–6.0)",
    badge: "bg-brand-soft text-brand border-edge-strong",
  },
  ADVANCED: {
    label: "Advanced (6.0–7.5+)",
    badge: "bg-teal-soft text-teal border-edge-strong",
  },
};

function SkillIcon({ name, className }: { name: SkillMeta["iconName"]; className?: string }) {
  if (name === "headphones") return <Headphones className={className} />;
  if (name === "book") return <BookOpen className={className} />;
  if (name === "pen") return <PenTool className={className} />;
  return <Mic className={className} />;
}

export default function SkillLessonsView({ skill }: { skill: SkillSlug }) {
  const meta = SKILL_DATA[skill];
  const [levelFilter, setLevelFilter] = useState<"ALL" | LessonLevel>("ALL");
  const [searchQuery, setSearchQuery] = useState("");

  const filteredLessons = meta.lessons.filter((lesson) => {
    if (levelFilter !== "ALL" && lesson.level !== levelFilter) return false;
    if (searchQuery.trim()) {
      const q = searchQuery.toLowerCase();
      return (
        lesson.title.toLowerCase().includes(q) ||
        lesson.summary.toLowerCase().includes(q) ||
        lesson.focusPoints.some((fp) => fp.toLowerCase().includes(q))
      );
    }
    return true;
  });

  const otherSkills = (Object.keys(SKILL_DATA) as SkillSlug[]).filter((s) => s !== skill);

  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col transition-colors motion-reduce:transition-none">
      <Header />

      {/* Breadcrumb & Skill Masthead */}
      <section className="bg-surface border-b border-edge py-12 px-4 sm:px-6">
        <div className="max-w-6xl mx-auto">
          <nav aria-label="Breadcrumb" className="flex items-center gap-1.5 text-xs text-ink-muted mb-5">
            <Link href="/" className="zim-action hover:text-ink focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand rounded">
              Trang chủ
            </Link>
            <ChevronRight className="w-3.5 h-3.5" />
            <Link href="/lessons" className="zim-action hover:text-ink focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand rounded">
              Lộ trình IELTS
            </Link>
            <ChevronRight className="w-3.5 h-3.5" />
            <span className="text-ink font-semibold">IELTS {meta.label}</span>
          </nav>

          <div className="flex items-start gap-4">
            <div className="w-12 h-12 rounded-xl bg-surface-elevated border border-edge-strong flex items-center justify-center shrink-0 text-brand">
              <SkillIcon name={meta.iconName} className="w-6 h-6" />
            </div>
            <div>
              <div className="text-xs zim-num font-semibold text-teal mb-1">
                {meta.formatSummary}
              </div>
              <h1 className="text-2xl sm:text-3xl lg:text-4xl font-bold text-ink tracking-[-0.02em] mb-2">
                IELTS {meta.label} — {meta.labelVn}
              </h1>
              <p className="text-sm sm:text-base text-ink-secondary max-w-2xl leading-relaxed">
                {meta.description}
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Filter Bar */}
      <div className="bg-surface-subtle border-b border-edge sticky top-16 z-30 px-4 sm:px-6 py-4">
        <div className="max-w-6xl mx-auto flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
          <div className="flex flex-wrap gap-2">
            {(["ALL", "FOUNDATION", "INTERMEDIATE", "ADVANCED"] as const).map((lv) => (
              <button
                key={lv}
                type="button"
                aria-pressed={levelFilter === lv}
                onClick={() => setLevelFilter(lv)}
                className={`zim-action px-3 py-1.5 rounded-lg text-xs font-semibold border cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985] ${
                  levelFilter === lv
                    ? "bg-brand-solid text-brand-fg border-brand-solid"
                    : "bg-surface-elevated border-edge text-ink-secondary hover:bg-surface hover:text-ink"
                }`}
              >
                {lv === "ALL" ? "Tất cả cấp độ" : LEVEL_META[lv].label}
              </button>
            ))}
          </div>

          <div className="relative w-full sm:w-64">
            <Search className="w-4 h-4 text-ink-muted absolute left-3 top-1/2 -translate-y-1/2" />
            <input
              type="text"
              value={searchQuery}
              onChange={(e) => setSearchQuery(e.target.value)}
              placeholder={`Tìm bài giảng ${meta.label}...`}
              className="w-full pl-9 pr-3 py-2 rounded-lg border border-edge-strong text-xs text-ink bg-surface-elevated focus:outline-none focus:border-brand"
            />
          </div>
        </div>
      </div>

      {/* Main Lesson Cards */}
      <main className="flex-1 max-w-6xl w-full mx-auto px-4 sm:px-6 py-10 space-y-10">
        {filteredLessons.length === 0 ? (
          <div className="bg-surface-elevated border border-edge-strong rounded-xl p-12 text-center space-y-2">
            <Filter className="w-9 h-9 mx-auto text-ink-muted" />
            <p className="text-sm font-bold text-ink">
              Chưa có bài giảng phù hợp với bộ lọc hiện tại
            </p>
            <p className="text-xs text-ink-secondary">
              Hãy thử chọn cấp độ khác hoặc xóa từ khóa tìm kiếm.
            </p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
            {filteredLessons.map((lesson, idx) => (
              <article
                key={lesson.id}
                className="zim-card-interactive bg-surface-elevated border border-edge-strong hover:border-brand rounded-xl p-6 flex flex-col justify-between gap-4"
              >
                <div className="space-y-3">
                  <div className="flex items-center justify-between gap-2">
                    <span className={`text-xs zim-num font-semibold px-2.5 py-0.5 rounded border ${LEVEL_META[lesson.level].badge}`}>
                      {LEVEL_META[lesson.level].label}
                    </span>
                    <span className="inline-flex items-center gap-1 text-xs zim-num text-ink-muted font-medium">
                      <Clock className="w-3.5 h-3.5" />
                      {lesson.estimatedMinutes} phút
                    </span>
                  </div>

                  <h2 className="text-base sm:text-lg font-bold text-ink leading-snug">
                    Bài <span className="zim-num">{idx + 1}</span>: {lesson.title}
                  </h2>

                  <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">
                    {lesson.summary}
                  </p>

                  <div className="flex flex-wrap gap-1.5 pt-1">
                    {lesson.focusPoints.map((fp) => (
                      <span
                        key={fp}
                        className={`text-xs font-medium px-2 py-0.5 rounded border ${meta.accentBadge}`}
                      >
                        {fp}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="pt-4 border-t border-edge flex items-center justify-between">
                  <span className="inline-flex items-center gap-1.5 text-xs text-ink-muted">
                    <CheckCircle2 className="w-3.5 h-3.5 text-teal" />
                    Khả dụng trong lộ trình học viên
                  </span>
                  <ActionButton href="/placement" variant="text" size="sm">
                    <span>Đánh giá trình độ</span>
                    <ArrowRight className="w-3.5 h-3.5 zim-icon-shift" />
                  </ActionButton>
                </div>
              </article>
            ))}
          </div>
        )}

        {/* Other Skills Switcher */}
        <section className="pt-4">
          <h3 className="text-base font-bold text-ink mb-4 flex items-center gap-2">
            <Target className="w-4 h-4 text-teal" />
            <span>Khám phá 3 kỹ năng còn lại</span>
          </h3>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            {otherSkills.map((slug) => {
              const s = SKILL_DATA[slug];
              return (
                <Link
                  key={slug}
                  href={`/lessons/${slug}`}
                  className="zim-action bg-surface-elevated border border-edge-strong rounded-xl p-4 hover:border-brand flex items-center justify-between group focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.99]"
                >
                  <div className="flex items-center gap-3">
                    <div className={`p-2 rounded-lg border ${s.accentBadge}`}>
                      <SkillIcon name={s.iconName} className="w-4 h-4" />
                    </div>
                    <div>
                      <div className="text-sm font-bold text-ink">
                        IELTS {s.label}
                      </div>
                      <div className="text-xs text-ink-muted">{s.labelVn}</div>
                    </div>
                  </div>
                  <ChevronRight className="w-4 h-4 text-ink-muted group-hover:translate-x-1 transition-transform" />
                </Link>
              );
            })}
          </div>
        </section>

        {/* Bottom CTA */}
        <div className="p-6 sm:p-8 rounded-xl bg-footer border border-footer-edge text-white flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
          <div>
            <div className="text-xs font-semibold text-white/75 mb-1">
              Lộ trình cá nhân hóa AI + Giảng viên
            </div>
            <h3 className="text-lg sm:text-xl font-bold text-white">Kiểm tra năng lực hiện tại của bạn</h3>
            <p className="text-xs sm:text-sm text-white/80 mt-1">
              Hoàn thành bài kiểm tra <span className="zim-num">30</span> phút miễn phí để nhận gợi ý khóa học và bài luyện {meta.label} phù hợp.
            </p>
          </div>
          <div className="flex flex-wrap gap-3 shrink-0">
            <ActionButton href="/placement" variant="primary" size="md" onDark>
              <span>Kiểm tra miễn phí</span>
              <ArrowRight className="w-3.5 h-3.5 zim-icon-shift" />
            </ActionButton>
            <ActionButton href="/courses" variant="secondary" size="md" onDark>
              <span>Xem khóa học</span>
            </ActionButton>
          </div>
        </div>
      </main>

      <Footer />
    </div>
  );
}
