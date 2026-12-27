"use client";

import React, { useState } from "react";
import Link from "next/link";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import AIConsultationModal from "@/components/AIConsultationModal";
import ActionButton from "@/components/ui/ActionButton";
import {
  Headphones,
  BookOpen,
  PenTool,
  Mic,
  ArrowRight,
  Clock,
} from "lucide-react";

const SKILLS = [
  {
    id: "listening",
    code: "01",
    slug: "listening",
    label: "Listening",
    labelVn: "Nghe hiểu Học thuật",
    examSpec: "4 Sections • 40 câu • ~30 phút",
    icon: Headphones,
    description:
      "Phát triển kỹ năng nghe hiểu từ hội thoại đời sống (Section 1–2) đến thảo luận nghiên cứu và bài giảng đại học (Section 3–4).",
    topics: [
      "Section 1: Social conversation",
      "Section 2: Monologue & Map labelling",
      "Section 3: Academic discussion",
      "Section 4: Academic lecture",
      "Note completion & Distractors",
    ],
    lessonCount: 24,
    estimatedHours: 36,
  },
  {
    id: "reading",
    code: "02",
    slug: "reading",
    label: "Reading",
    labelVn: "Đọc hiểu Văn bản Dài",
    examSpec: "3 Passages • 40 câu • 60 phút",
    icon: BookOpen,
    description:
      "Nắm vững chiến thuật đọc lướt cấu trúc đoạn văn và đối chiếu bằng chứng cho True/False/Not Given, Matching Headings và Summary Completion.",
    topics: [
      "True / False / Not Given",
      "Matching Headings",
      "Matching Information",
      "Summary & Note Completion",
      "Skimming & Scanning",
    ],
    lessonCount: 28,
    estimatedHours: 42,
  },
  {
    id: "writing",
    code: "03",
    slug: "writing",
    label: "Writing",
    labelVn: "Viết Học thuật Task 1 & 2",
    examSpec: "2 Tasks • 60 phút • 4 tiêu chí chấm",
    icon: PenTool,
    description:
      "Tổ chức lập luận chặt chẽ theo 4 tiêu chí chấm IELTS chính thức: Task Achievement/Response, Coherence & Cohesion, Lexical Resource và Grammatical Range & Accuracy.",
    topics: [
      "Task 1: Line, Bar, Pie, Table & Process",
      "Task 2: Argumentative & Discussion Essays",
      "Thesis statement & Topic sentences",
      "Cohesive devices & Academic collocations",
    ],
    lessonCount: 32,
    estimatedHours: 48,
  },
  {
    id: "speaking",
    code: "04",
    slug: "speaking",
    label: "Speaking",
    labelVn: "Phản xạ & Lập luận Vấn đáp",
    examSpec: "3 Parts • 11–14 phút trực tiếp",
    icon: Mic,
    description:
      "Xây dựng phản xạ diễn đạt tự nhiên từ chủ đề cá nhân (Part 1), bài nói độc thoại 2 phút (Part 2) đến thảo luận học thuật chiều sâu (Part 3).",
    topics: [
      "Part 1: Personal & familiar topics",
      "Part 2: Cue card — 2-minute monologue",
      "Part 3: Abstract analytical discussion",
      "Fluency, Lexical Resource & Pronunciation",
    ],
    lessonCount: 20,
    estimatedHours: 30,
  },
];

const STAGES = [
  { band: "0–4.5", title: "Giai đoạn Foundation", desc: "Xây dựng ngữ pháp cốt lõi, từ vựng nền tảng và làm quen cấu trúc đề thi chuẩn." },
  { band: "4.5–6.5", title: "Giai đoạn Intermediate", desc: "Làm chủ chiến thuật từng dạng câu hỏi, viết luận 4 tiêu chí và mở rộng phản xạ nói." },
  { band: "6.5–7.5+", title: "Giai đoạn Advanced", desc: "Tinh chỉnh lập luận học thuật chiều sâu, collocations tự nhiên và kiểm soát điểm tối đa." },
];

export default function LessonsHubPage() {
  const [chatbotOpen, setChatbotOpen] = useState(false);

  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col transition-colors motion-reduce:transition-none">
      <Header onOpenConsultation={() => setChatbotOpen(true)} />

      {/* Institutional Masthead */}
      <section className="bg-surface border-b border-edge py-12 lg:py-16 px-4 sm:px-6 lg:px-8">
        <div className="max-w-7xl mx-auto space-y-8">
          <div className="max-w-3xl space-y-4">
            <div className="inline-flex items-center gap-2 px-3 py-1 rounded-md bg-surface-elevated border border-edge">
              <span className="w-2 h-2 rounded-full bg-teal shrink-0" aria-hidden="true" />
              <span className="text-xs font-semibold text-ink-secondary">
                Lộ trình IELTS 4 Kỹ năng • <span className="zim-num font-semibold text-ink">104</span> Bài giảng Chuyên đề
              </span>
            </div>
            <h1 className="text-3xl sm:text-4xl lg:text-[2.5rem] font-bold text-ink tracking-[-0.02em] leading-[1.18]">
              Cấu trúc Lộ trình & Bài giảng IELTS Học thuật
            </h1>
            <p className="text-ink-secondary text-sm sm:text-base leading-relaxed">
              Toàn bộ chương trình học được tổ chức mạch lạc theo 3 chặng năng lực và 4 kỹ năng thi chính thức, giúp học viên biết rõ cần học gì ở từng band điểm.
            </p>
          </div>

          {/* 3-Stage Band Progression Strip */}
          <div className="grid grid-cols-1 md:grid-cols-3 border border-edge-strong rounded-xl overflow-hidden divide-y md:divide-y-0 md:divide-x divide-edge bg-surface-elevated">
            {STAGES.map((st) => (
              <div key={st.band} className="p-5 space-y-1.5">
                <span className="zim-num text-xs font-semibold text-teal block">
                  BAND {st.band}
                </span>
                <h2 className="text-lg font-bold text-ink">{st.title}</h2>
                <p className="text-xs text-ink-secondary leading-relaxed">{st.desc}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Four Skills Syllabus Grid */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-12 space-y-12">
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          {SKILLS.map((skill) => {
            const Icon = skill.icon;
            return (
              <article
                key={skill.id}
                className="zim-card-interactive bg-surface-elevated border border-edge-strong hover:border-brand rounded-xl p-6 sm:p-7 flex flex-col justify-between gap-6"
              >
                <div className="space-y-4">
                  <div className="flex items-start justify-between gap-3 pb-4 border-b border-edge">
                    <div className="flex items-center gap-3.5">
                      <div className="w-11 h-11 rounded-lg bg-surface border border-edge flex items-center justify-center text-brand shrink-0">
                        <Icon className="w-5 h-5" />
                      </div>
                      <div>
                        <span className="zim-num text-xs font-semibold text-ink-muted block">
                          PHẦN {skill.code} • {skill.examSpec}
                        </span>
                        <h2 className="text-xl sm:text-2xl font-bold text-ink tracking-[-0.015em]">
                          <Link
                            href={`/lessons/${skill.slug}`}
                            className="zim-action hover:text-brand focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand rounded"
                          >
                            IELTS {skill.label} — {skill.labelVn}
                          </Link>
                        </h2>
                      </div>
                    </div>
                  </div>

                  <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">
                    {skill.description}
                  </p>

                  <div className="flex flex-wrap gap-1.5">
                    {skill.topics.map((topic) => (
                      <span
                        key={topic}
                        className="text-xs font-medium px-2.5 py-0.5 rounded bg-surface-subtle text-ink-secondary border border-edge"
                      >
                        {topic}
                      </span>
                    ))}
                  </div>
                </div>

                <div className="pt-4 border-t border-edge flex items-center justify-between gap-3">
                  <div className="flex items-center gap-4 text-xs zim-num text-ink-secondary">
                    <span>{skill.lessonCount} bài giảng</span>
                    <span className="flex items-center gap-1">
                      <Clock className="w-3.5 h-3.5" />~{skill.estimatedHours} giờ
                    </span>
                  </div>

                  <ActionButton href={`/lessons/${skill.slug}`} variant="outline" size="sm">
                    <span>Xem đề cương</span>
                    <ArrowRight className="w-3.5 h-3.5 zim-icon-shift" />
                  </ActionButton>
                </div>
              </article>
            );
          })}
        </div>

        {/* Bottom Diagnostic Guidance */}
        <section className="p-6 sm:p-8 rounded-xl bg-surface-elevated border border-edge-strong flex flex-col md:flex-row md:items-center justify-between gap-5">
          <div className="space-y-1 max-w-xl">
            <h2 className="text-lg sm:text-xl font-bold text-ink">
              Bắt đầu từ đúng chặng năng lực hiện tại của bạn
            </h2>
            <p className="text-xs sm:text-sm text-ink-secondary">
              Làm bài đánh giá <span className="zim-num">30</span> phút miễn phí để biết bạn nên bắt đầu từ Foundation, Intermediate hay Advanced.
            </p>
          </div>
          <div className="flex flex-wrap gap-2.5 shrink-0">
            <ActionButton href="/placement" variant="primary" size="md">
              <span>Test đầu vào miễn phí</span>
              <ArrowRight className="w-4 h-4 zim-icon-shift" />
            </ActionButton>
            <ActionButton href="/courses" variant="secondary" size="md">
              <span>Xem danh mục khóa học</span>
            </ActionButton>
          </div>
        </section>
      </main>

      <Footer />
      <AIConsultationModal isOpen={chatbotOpen} onClose={() => setChatbotOpen(false)} />
    </div>
  );
}
