"use client";

import React, { useState } from "react";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import AIConsultationModal from "@/components/AIConsultationModal";
import ActionButton from "@/components/ui/ActionButton";
import {
  Search,
  Filter,
  BookOpen,
  Headphones,
  PenTool,
  Mic,
  GraduationCap,
  FileText,
  Layers,
  ArrowRight,
  Info,
  Compass,
} from "lucide-react";

type ResourceCategory =
  | "ALL"
  | "LISTENING"
  | "READING"
  | "WRITING"
  | "SPEAKING"
  | "GRAMMAR"
  | "VOCABULARY"
  | "STRATEGY";

type ResourceLevel = "ALL" | "FOUNDATION" | "INTERMEDIATE" | "ADVANCED";

interface Resource {
  id: string;
  title: string;
  category: Exclude<ResourceCategory, "ALL">;
  level: Exclude<ResourceLevel, "ALL">;
  type: "GUIDE" | "PRACTICE" | "REFERENCE" | "AI_EXERCISE";
  description: string;
  topicTags: string[];
  aiTutorEnabled: boolean;
}

const RESOURCES: Resource[] = [
  {
    id: "l-001",
    title: "Chiến thuật nghe Section 1 & 2 — Điền từ & Trắc nghiệm",
    category: "LISTENING",
    level: "FOUNDATION",
    type: "GUIDE",
    description:
      "Hướng dẫn chiến thuật xử lý câu hỏi điền từ và trắc nghiệm trong Section 1 & 2 — phần thi hội thoại và monologue ngữ cảnh hàng ngày.",
    topicTags: ["Section 1", "Section 2", "Note completion", "Multiple choice"],
    aiTutorEnabled: true,
  },
  {
    id: "l-002",
    title: "IELTS Listening Section 3 & 4 — Bài giảng học thuật",
    category: "LISTENING",
    level: "INTERMEDIATE",
    type: "GUIDE",
    description:
      "Phân tích cấu trúc bài nghe học thuật. Luyện kỹ năng nhận diện main idea, supporting details và cách xử lý tốc độ nói cao.",
    topicTags: ["Section 3", "Section 4", "Academic lecture", "Speaker intent"],
    aiTutorEnabled: true,
  },
  {
    id: "l-003",
    title: "Matching & Labelling — Dạng câu hỏi nâng cao",
    category: "LISTENING",
    level: "ADVANCED",
    type: "PRACTICE",
    description:
      "Bộ bài tập luyện dạng câu hỏi Matching Information và Labelling bản đồ, sơ đồ — thường xuất hiện ở Section 2.",
    topicTags: ["Matching", "Map labelling", "Diagram labelling"],
    aiTutorEnabled: true,
  },
  {
    id: "r-001",
    title: "True / False / Not Given — Bẫy thường gặp và cách xử lý",
    category: "READING",
    level: "FOUNDATION",
    type: "GUIDE",
    description:
      "Phân tích logic phân biệt TRUE, FALSE và NOT GIVEN. 10 ví dụ điển hình từ văn bản học thuật thực tế với giải thích chi tiết từng bước.",
    topicTags: ["True/False/Not Given", "Yes/No/Not Given", "Logic reasoning"],
    aiTutorEnabled: true,
  },
  {
    id: "r-002",
    title: "Matching Headings — Phân tích cấu trúc đoạn văn",
    category: "READING",
    level: "INTERMEDIATE",
    type: "GUIDE",
    description:
      "Hướng dẫn chiến lược xác định main idea của từng đoạn và khớp với heading phù hợp. Phân tích 15 đoạn văn học thuật từ nguồn IELTS.",
    topicTags: ["Matching Headings", "Paragraph structure", "Topic sentence"],
    aiTutorEnabled: true,
  },
  {
    id: "r-003",
    title: "Skimming & Scanning — Kỹ năng đọc tốc độ",
    category: "READING",
    level: "FOUNDATION",
    type: "GUIDE",
    description:
      "Luyện kỹ năng đọc lướt (skimming) để nắm main idea và đọc quét (scanning) để tìm thông tin cụ thể — thiết yếu cho bài thi 60 phút.",
    topicTags: ["Skimming", "Scanning", "Reading strategies", "Time management"],
    aiTutorEnabled: false,
  },
  {
    id: "r-004",
    title: "Summary Completion — Điền từ và chọn từ danh sách",
    category: "READING",
    level: "ADVANCED",
    type: "PRACTICE",
    description:
      "Bộ bài tập Summary và Note Completion — dạng câu hỏi kết hợp nhiều kỹ năng: hiểu ý chính, paraphrase và điền từ chính xác.",
    topicTags: ["Summary completion", "Note completion", "Paraphrase"],
    aiTutorEnabled: true,
  },
  {
    id: "w-001",
    title: "Task 1 — Mô tả biểu đồ Line, Bar, Pie và Table",
    category: "WRITING",
    level: "FOUNDATION",
    type: "GUIDE",
    description:
      "Cấu trúc bài Task 1 chuẩn: Overview, Body paragraph 1 & 2. Hướng dẫn chọn key features và viết câu mô tả xu hướng học thuật.",
    topicTags: ["Task 1", "Line graph", "Bar chart", "Overview", "Data description"],
    aiTutorEnabled: true,
  },
  {
    id: "w-002",
    title: "Task 2 — Lập luận Opinion Essay",
    category: "WRITING",
    level: "INTERMEDIATE",
    type: "GUIDE",
    description:
      "Cấu trúc 5 đoạn chuẩn cho Opinion Essay. Phân tích thesis statement, topic sentence, supporting evidence và concluding paragraph.",
    topicTags: ["Task 2", "Opinion essay", "Thesis statement", "Argument structure"],
    aiTutorEnabled: true,
  },
  {
    id: "w-003",
    title: "Cohesive Devices — Từ nối học thuật đúng ngữ cảnh",
    category: "WRITING",
    level: "INTERMEDIATE",
    type: "REFERENCE",
    description:
      "Danh sách từ nối học thuật phân loại theo chức năng: contrast, addition, cause-effect, exemplification. Tránh lạm dụng từ nối sáo rỗng.",
    topicTags: ["Cohesive devices", "Transition words", "Coherence", "CC criterion"],
    aiTutorEnabled: false,
  },
  {
    id: "w-004",
    title: "Task 2 Band 7+ — Phân tích bài mẫu và nâng cấp từ vựng",
    category: "WRITING",
    level: "ADVANCED",
    type: "AI_EXERCISE",
    description:
      "Phân tích 5 bài Writing Task 2 band 7+ theo 4 tiêu chí chấm điểm. Thực hành nâng cấp vocabulary và grammar range với phản hồi tham khảo.",
    topicTags: ["Band 7+", "Sample essays", "LR", "GRA"],
    aiTutorEnabled: true,
  },
  {
    id: "s-001",
    title: "Part 1 — Trả lời câu hỏi cá nhân lưu loát",
    category: "SPEAKING",
    level: "FOUNDATION",
    type: "GUIDE",
    description:
      "Chiến thuật trả lời Part 1: cấu trúc IDEA-REASON-EXAMPLE. Danh sách 50 câu hỏi phổ biến theo chủ đề gia đình, nghề nghiệp, sở thích.",
    topicTags: ["Part 1", "IDEA-REASON-EXAMPLE", "Common topics", "Fluency"],
    aiTutorEnabled: true,
  },
  {
    id: "s-002",
    title: "Part 2 Cue Card — Cấu trúc monologue 2 phút",
    category: "SPEAKING",
    level: "INTERMEDIATE",
    type: "GUIDE",
    description:
      "Hướng dẫn ghi chú nhanh và tổ chức ý trong 1 phút. Cấu trúc monologue 4 phần đủ 2 phút với ngôn ngữ học thuật tự nhiên.",
    topicTags: ["Part 2", "Cue card", "Monologue", "Note-taking"],
    aiTutorEnabled: true,
  },
  {
    id: "s-003",
    title: "Pronunciation — Trọng âm, nhịp điệu và linking sounds",
    category: "SPEAKING",
    level: "FOUNDATION",
    type: "REFERENCE",
    description:
      "Hướng dẫn phát âm học thuật: word stress, sentence stress, weak forms và connected speech. Tiêu chí Pronunciation trong IELTS Speaking.",
    topicTags: ["Pronunciation", "Word stress", "Linking sounds"],
    aiTutorEnabled: false,
  },
  {
    id: "g-001",
    title: "Conditional Sentences trong Writing & Speaking",
    category: "GRAMMAR",
    level: "INTERMEDIATE",
    type: "REFERENCE",
    description:
      "Phân tích 4 loại câu điều kiện với ngữ cảnh học thuật IELTS. Lỗi thường gặp và cách sửa trong bài Writing Task 2.",
    topicTags: ["Conditionals", "GRA criterion", "Academic grammar", "Task 2"],
    aiTutorEnabled: true,
  },
  {
    id: "g-002",
    title: "Passive Voice — Văn phong học thuật khách quan",
    category: "GRAMMAR",
    level: "FOUNDATION",
    type: "REFERENCE",
    description:
      "Cách dùng passive voice đúng trong văn phong học thuật. Phân tích khi nào nên dùng passive để tăng tính khách quan trong Task 1.",
    topicTags: ["Passive voice", "Academic writing", "Task 1", "Objectivity"],
    aiTutorEnabled: false,
  },
  {
    id: "v-001",
    title: "Academic Word List (AWL) — 570 từ thiết yếu",
    category: "VOCABULARY",
    level: "INTERMEDIATE",
    type: "REFERENCE",
    description:
      "Hệ thống 570 từ AWL phân loại theo nhóm và tần suất xuất hiện trong văn bản học thuật IELTS. Ví dụ theo ngữ cảnh Reading và Writing.",
    topicTags: ["AWL", "Academic vocabulary", "LR criterion", "Collocation"],
    aiTutorEnabled: true,
  },
  {
    id: "v-002",
    title: "Collocations nâng band Writing — Nhóm từ kết hợp học thuật",
    category: "VOCABULARY",
    level: "ADVANCED",
    type: "REFERENCE",
    description:
      "200 collocations học thuật thường xuất hiện trong đề thi IELTS Writing. Phân loại theo chủ đề: education, environment, technology, society.",
    topicTags: ["Collocations", "Advanced vocabulary", "LR", "Task 2 topics"],
    aiTutorEnabled: false,
  },
  {
    id: "st-001",
    title: "Quản lý thời gian thi — 4 kỹ năng trong 2h45m",
    category: "STRATEGY",
    level: "FOUNDATION",
    type: "GUIDE",
    description:
      "Phân bổ thời gian thi IELTS tối ưu: Listening 30m, Reading 60m, Writing 60m, Speaking (phụ thuộc lịch thi). Checklist trước ngày thi.",
    topicTags: ["Time management", "Test day", "Strategy", "All skills"],
    aiTutorEnabled: false,
  },
  {
    id: "st-002",
    title: "Paraphrasing — Kỹ năng diễn đạt lại trong Reading & Writing",
    category: "STRATEGY",
    level: "INTERMEDIATE",
    type: "GUIDE",
    description:
      "Kỹ thuật paraphrase câu hỏi và đáp án trong Reading. Áp dụng paraphrase trong Topic Sentence của Writing Task 2.",
    topicTags: ["Paraphrase", "Synonyms", "Reading strategy", "Writing strategy"],
    aiTutorEnabled: true,
  },
];

const CATEGORIES: { id: ResourceCategory; label: string; icon: React.ElementType }[] = [
  { id: "ALL", label: "Tất cả", icon: Layers },
  { id: "LISTENING", label: "Listening", icon: Headphones },
  { id: "READING", label: "Reading", icon: BookOpen },
  { id: "WRITING", label: "Writing", icon: PenTool },
  { id: "SPEAKING", label: "Speaking", icon: Mic },
  { id: "GRAMMAR", label: "Ngữ pháp", icon: GraduationCap },
  { id: "VOCABULARY", label: "Từ vựng", icon: FileText },
  { id: "STRATEGY", label: "Chiến thuật", icon: Compass },
];

const LEVELS_FILTER: { id: ResourceLevel; label: string; band: string }[] = [
  { id: "ALL", label: "Mọi cấp độ", band: "" },
  { id: "FOUNDATION", label: "Foundation", band: "0–4.5" },
  { id: "INTERMEDIATE", label: "Intermediate", band: "4.5–6.0" },
  { id: "ADVANCED", label: "Advanced", band: "6.0–7.5+" },
];

const TYPE_LABELS: Record<Resource["type"], { label: string; cls: string }> = {
  GUIDE: {
    label: "Chuyên đề hướng dẫn",
    cls: "bg-brand-soft text-brand border-edge-strong",
  },
  PRACTICE: {
    label: "Bài luyện tập",
    cls: "bg-teal-soft text-teal border-edge-strong",
  },
  REFERENCE: {
    label: "Tra cứu học thuật",
    cls: "bg-warm-soft text-warm border-edge-strong",
  },
  AI_EXERCISE: {
    label: "Bài thực hành có phản hồi",
    cls: "bg-surface-subtle text-ink-secondary border-edge",
  },
};

const LEVEL_LABELS: Record<Exclude<ResourceLevel, "ALL">, string> = {
  FOUNDATION: "Foundation (0–4.5)",
  INTERMEDIATE: "Intermediate (4.5–6.0)",
  ADVANCED: "Advanced (6.0–7.5+)",
};

export default function ResourcesPage() {
  const [category, setCategory] = useState<ResourceCategory>("ALL");
  const [level, setLevel] = useState<ResourceLevel>("ALL");
  const [search, setSearch] = useState("");
  const [chatbotOpen, setChatbotOpen] = useState(false);

  const filtered = RESOURCES.filter((r) => {
    if (category !== "ALL" && r.category !== category) return false;
    if (level !== "ALL" && r.level !== level) return false;
    if (search.trim()) {
      const q = search.toLowerCase();
      return (
        r.title.toLowerCase().includes(q) ||
        r.description.toLowerCase().includes(q) ||
        r.topicTags.some((t) => t.toLowerCase().includes(q))
      );
    }
    return true;
  });

  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col transition-colors motion-reduce:transition-none">
      <Header onOpenConsultation={() => setChatbotOpen(true)} />

      {/* Institutional Masthead */}
      <section className="bg-surface border-b border-edge py-12 lg:py-16 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto space-y-4">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-md bg-surface-elevated border border-edge">
            <span className="w-2 h-2 rounded-full bg-teal shrink-0" aria-hidden="true" />
            <span className="text-xs font-semibold text-ink-secondary">
              Thư viện Học liệu Tham chiếu • <span className="zim-num font-semibold text-ink">20</span> Chuyên đề Cốt lõi
            </span>
          </div>
          <h1 className="text-3xl sm:text-4xl lg:text-[2.5rem] font-bold text-ink tracking-[-0.02em] leading-[1.18]">
            Học liệu & Tài nguyên Luyện thi IELTS
          </h1>
          <p className="text-ink-secondary max-w-2xl text-sm sm:text-base leading-relaxed">
            Hệ thống chuyên đề hướng dẫn, bảng tra cứu học thuật và bài luyện tập được phân loại theo 4 kỹ năng, ngữ pháp, từ vựng và chiến thuật phòng thi.
          </p>

          <div className="pt-1 flex items-start gap-2 text-xs text-ink-secondary">
            <Info className="w-4 h-4 text-teal shrink-0 mt-0.5" />
            <span>
              Nội dung biên tập dựa trên học liệu IELTS Cambridge kiểm định. Các chuyên đề có gắn nhãn luyện tập tương tác khả dụng trong Không gian học viên sau khi đăng ký tài khoản.
            </span>
          </div>
        </div>
      </section>

      {/* Filter Toolbar */}
      <div className="bg-surface-subtle border-b border-edge px-4 sm:px-6 lg:px-8 py-4">
        <div className="max-w-7xl mx-auto space-y-3">
          {/* Category Pills */}
          <div role="group" aria-label="Lọc chuyên mục học liệu" className="flex flex-wrap gap-1.5">
            {CATEGORIES.map((cat) => {
              const Icon = cat.icon;
              const isActive = category === cat.id;
              const count = RESOURCES.filter((r) => cat.id === "ALL" || r.category === cat.id).length;
              return (
                <button
                  key={cat.id}
                  type="button"
                  aria-pressed={isActive}
                  onClick={() => setCategory(cat.id)}
                  className={`zim-action inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg text-xs font-semibold border cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985] ${
                    isActive
                      ? "bg-brand-solid text-brand-fg border-brand-solid"
                      : "bg-surface-elevated border-edge text-ink-secondary hover:bg-surface hover:text-ink"
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  <span>{cat.label}</span>
                  <span className={`zim-num text-xs ${isActive ? "text-brand-fg/85" : "text-ink-muted"}`}>
                    ({count})
                  </span>
                </button>
              );
            })}
          </div>

          {/* Level + Search Row */}
          <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
            <div role="group" aria-label="Lọc cấp độ học liệu" className="flex flex-wrap gap-1.5">
              {LEVELS_FILTER.map((lv) => {
                const active = level === lv.id;
                return (
                  <button
                    key={lv.id}
                    type="button"
                    aria-pressed={active}
                    onClick={() => setLevel(lv.id)}
                    className={`zim-action px-2.5 py-1.5 rounded-lg text-xs font-semibold border cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985] ${
                      active
                        ? "bg-ink text-canvas border-ink"
                        : "bg-surface-elevated border-edge text-ink-secondary hover:bg-surface hover:text-ink"
                    }`}
                  >
                    {lv.label}
                    {lv.band && <span className="ml-1 zim-num opacity-85">({lv.band})</span>}
                  </button>
                );
              })}
            </div>

            <div className="flex items-center gap-3">
              <div className="relative flex-1 sm:w-64">
                <Search className="w-4 h-4 text-ink-muted absolute left-3 top-1/2 -translate-y-1/2" />
                <input
                  type="text"
                  value={search}
                  onChange={(e) => setSearch(e.target.value)}
                  placeholder="Tìm kiếm chủ đề, kỹ năng..."
                  aria-label="Tìm kiếm học liệu"
                  className="w-full pl-9 pr-3 py-2 rounded-lg border border-edge-strong text-xs text-ink bg-surface-elevated focus:outline-none focus:border-brand placeholder:text-ink-muted"
                />
              </div>
              <span className="text-xs zim-num text-ink-secondary shrink-0">
                {filtered.length}/{RESOURCES.length} mục
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Resource Directory */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-10 space-y-10">
        {filtered.length === 0 ? (
          <div className="bg-surface-elevated rounded-xl border border-edge-strong text-center py-14 px-6 space-y-3">
            <Filter className="w-8 h-8 mx-auto text-ink-muted" />
            <p className="text-sm font-bold text-ink">
              Không tìm thấy học liệu phù hợp với bộ lọc hiện tại
            </p>
            <ActionButton
              variant="outline"
              size="sm"
              onClick={() => {
                setCategory("ALL");
                setLevel("ALL");
                setSearch("");
              }}
            >
              Đặt lại bộ lọc
            </ActionButton>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-5">
            {filtered.map((resource) => {
              const typeInfo = TYPE_LABELS[resource.type];
              return (
                <article
                  key={resource.id}
                  className="zim-card-interactive bg-surface-elevated border border-edge-strong hover:border-brand rounded-xl p-6 flex flex-col justify-between gap-4"
                >
                  <div className="space-y-3">
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex flex-wrap gap-1.5">
                        <span className={`text-xs font-semibold px-2 py-0.5 rounded border ${typeInfo.cls}`}>
                          {typeInfo.label}
                        </span>
                        <span className="text-xs zim-num font-semibold px-2 py-0.5 rounded bg-surface text-ink-secondary border border-edge">
                          {LEVEL_LABELS[resource.level]}
                        </span>
                      </div>
                      <span className="text-xs zim-num text-ink-muted uppercase">
                        {resource.id}
                      </span>
                    </div>

                    <div className="space-y-1.5">
                      <h2 className="text-lg font-bold text-ink tracking-[-0.015em] leading-snug">
                        {resource.title}
                      </h2>
                      <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">
                        {resource.description}
                      </p>
                    </div>

                    <div className="flex flex-wrap gap-1.5 pt-1">
                      {resource.topicTags.map((tag) => (
                        <span
                          key={tag}
                          className="text-xs font-medium px-2 py-0.5 rounded bg-surface-subtle text-ink-secondary border border-edge"
                        >
                          {tag}
                        </span>
                      ))}
                    </div>
                  </div>

                  <div className="border-t border-edge pt-3.5 flex flex-wrap items-center justify-between gap-2">
                    {resource.aiTutorEnabled ? (
                      <ActionButton href="/auth/register" variant="text" size="sm">
                        <span>Thực hành trong Không gian học viên</span>
                        <ArrowRight className="w-3.5 h-3.5 zim-icon-shift shrink-0" />
                      </ActionButton>
                    ) : (
                      <span className="text-xs text-ink-muted font-medium">
                        Tài liệu đọc & tra cứu nền tảng
                      </span>
                    )}
                    <ActionButton
                      href={`/lessons/${
                        resource.category === "LISTENING"
                          ? "listening"
                          : resource.category === "READING"
                          ? "reading"
                          : resource.category === "SPEAKING"
                          ? "speaking"
                          : "writing"
                      }`}
                      variant="ghost"
                      size="sm"
                    >
                      Bài giảng liên quan
                    </ActionButton>
                  </div>
                </article>
              );
            })}
          </div>
        )}

        {/* Restrained Closing Guidance */}
        <section className="p-6 sm:p-8 rounded-xl bg-surface-elevated border border-edge-strong flex flex-col md:flex-row md:items-center justify-between gap-5">
          <div className="space-y-1 max-w-xl">
            <h2 className="text-lg sm:text-xl font-bold text-ink">
              Chưa rõ nên ưu tiên nhóm học liệu nào trước?
            </h2>
            <p className="text-xs sm:text-sm text-ink-secondary">
              Làm bài đánh giá <span className="zim-num">30</span> phút miễn phí để biết kỹ năng nào đang kéo điểm tổng của bạn xuống thấp nhất.
            </p>
          </div>
          <div className="flex flex-wrap gap-2.5 shrink-0">
            <ActionButton href="/placement" variant="primary" size="md">
              <span>Test đầu vào miễn phí</span>
              <ArrowRight className="w-4 h-4 zim-icon-shift" />
            </ActionButton>
            <ActionButton href="/courses" variant="secondary" size="md">
              <span>Xem các khóa học</span>
            </ActionButton>
          </div>
        </section>
      </main>

      <Footer />
      <AIConsultationModal isOpen={chatbotOpen} onClose={() => setChatbotOpen(false)} />
    </div>
  );
}
