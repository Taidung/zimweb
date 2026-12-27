"use client";

import React, { useState } from "react";
import ActionButton from "@/components/ui/ActionButton";
import { SectionWaveBackdrop } from "@/components/ui/SectionWaveBackdrop";
import {
  Headphones,
  BookOpen,
  PenTool,
  Mic,
  CheckCircle2,
  ArrowRight,
} from "lucide-react";

type SkillKey = "listening" | "reading" | "writing" | "speaking";

export default function FourSkillsCurriculum() {
  const [activeSkill, setActiveSkill] = useState<SkillKey>("writing");

  const skills: Record<
    SkillKey,
    {
      key: SkillKey;
      name: string;
      vnTitle: string;
      examFormat: string;
      icon: React.ComponentType<{ className?: string }>;
      focus: string;
      pillars: string[];
      practiceFlow: string;
    }
  > = {
    listening: {
      key: "listening",
      name: "Listening",
      vnTitle: "Nghe hiểu học thuật",
      examFormat: "4 Sections • 40 câu hỏi • ~30 phút",
      icon: Headphones,
      focus:
        "Phát triển khả năng theo dõi mạch thông tin trong hội thoại đời sống và bài giảng đại học, nhận diện cách diễn đạt tương đương (paraphrase) và tránh bẫy tự đính chính của người nói.",
      pillars: [
        "Dự đoán ngữ cảnh và từ loại cần điền trước khi nghe",
        "Xử lý chính xác số liệu, định hướng bản đồ (Map Labelling) và thảo luận nhóm",
        "Thống kê dạng câu hỏi hay sai để luyện tập bổ trợ đúng phần yếu",
      ],
      practiceFlow:
        "Giảng viên hướng dẫn chiến thuật phân tích bẫy đề thi trên lớp; học viên luyện tập chuyên đề theo cấp độ trên hệ thống.",
    },
    reading: {
      key: "reading",
      name: "Reading",
      vnTitle: "Đọc hiểu văn bản học thuật",
      examFormat: "3 Passages • 40 câu hỏi • 60 phút",
      icon: BookOpen,
      focus:
        "Xây dựng phương pháp đọc văn bản dài có kiểm soát thời gian, phân biệt rạch ròi giữa thông tin mâu thuẫn (False) và thông tin không đủ cơ sở kết luận (Not Given).",
      pillars: [
        "Skimming nắm cấu trúc lập luận đoạn văn & Scanning định vị bằng chứng",
        "Đối chiếu mệnh đề logic cho dạng True / False / Not Given & Matching Headings",
        "Tích lũy từ vựng học thuật (AWL) và collocations trực tiếp từ ngữ cảnh bài đọc",
      ],
      practiceFlow:
        "Hệ thống lưu trữ các dạng câu hỏi học viên thường mất điểm trong Sổ tay lỗi sai để ưu tiên ôn luyện lại.",
    },
    writing: {
      key: "writing",
      name: "Writing",
      vnTitle: "Tư duy lập luận & diễn đạt học thuật",
      examFormat: "Task 1 (20 phút) & Task 2 (40 phút) • 4 tiêu chí chấm",
      icon: PenTool,
      focus:
        "Tổ chức bài viết mạch lạc theo đúng 4 tiêu chí chấm IELTS chính thức: Task Achievement/Response, Coherence & Cohesion, Lexical Resource và Grammatical Range & Accuracy.",
      pillars: [
        "Lập dàn ý chặt chẽ và phát triển luận điểm có chiều sâu cho bài luận Task 2",
        "Chọn lọc xu hướng tổng quan (Overview) và đối chiếu số liệu trọng tâm ở Task 1",
        "Sử dụng cấu trúc câu phức tự nhiên, tránh lạm dụng từ nối máy móc",
      ],
      practiceFlow:
        "Giảng viên trực tiếp chấm chữa chi tiết từng bài nộp lớp học; công cụ tự luyện hỗ trợ rà soát ngữ pháp và bố cục bản nháp.",
    },
    speaking: {
      key: "speaking",
      name: "Speaking",
      vnTitle: "Phản xạ ngôn ngữ & lập luận trực tiếp",
      examFormat: "3 Parts • Phỏng vấn trực tiếp 11–14 phút",
      icon: Mic,
      focus:
        "Rèn luyện khả năng triển khai ý tưởng tự nhiên từ chủ đề cá nhân (Part 1), độc thoại 2 phút có bố cục (Part 2) đến thảo luận học thuật chiều sâu (Part 3).",
      pillars: [
        "Mở rộng câu trả lời có luận điểm và ví dụ thực tế thay vì học thuộc lòng",
        "Duy trì độ trôi chảy (Fluency), nhịp điệu câu và dùng từ chuẩn ngữ cảnh",
        "Ghi nhận minh bạch: chỉ đánh giá bài nói khi có dữ liệu âm thanh hợp lệ",
      ],
      practiceFlow:
        "Thực hành đối thoại 1-1 cùng giảng viên trong lớp trực tuyến kết hợp ghi âm tự luyện theo bộ chủ đề chuẩn.",
    },
  };

  const foundations = [
    {
      code: "Academic Grammar",
      title: "Ngữ pháp học thuật ứng dụng",
      desc: "Cấu trúc câu phức, mệnh đề quan hệ, câu điều kiện và thể bị động phục vụ trực tiếp bài thi Viết & Nói.",
    },
    {
      code: "Topic-based Vocabulary",
      title: "Từ vựng & Collocations theo chủ đề",
      desc: "Hệ thống từ vựng học thuật thuộc các chủ điểm Giáo dục, Môi trường, Công nghệ, Kinh tế và Xã hội.",
    },
    {
      code: "IELTS Question Strategies",
      title: "Chiến thuật xử lý từng dạng bài",
      desc: "Quy trình tiếp cận từng dạng đề giúp kiểm soát áp lực thời gian và giảm thiểu lỗi mất điểm đáng tiếc.",
    },
    {
      code: "Error Analysis & Personalized Practice",
      title: "Sổ tay lỗi sai & Luyện tập cá nhân hóa",
      desc: "Ghi nhận các mẫu lỗi lặp lại của học viên qua từng tuần để giảng viên và hệ thống định hướng ôn tập.",
    },
  ];

  const current = skills[activeSkill];
  const CurrentIcon = current.icon;

  return (
    <section
      id="bon-ky-nang"
      className="relative overflow-hidden py-16 lg:py-22 border-b border-blue-100/80 dark:border-slate-800 transition-colors motion-reduce:transition-none"
    >
      <SectionWaveBackdrop variant="faculty" />
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-12">
        {/* Section Header */}
        <div className="grid lg:grid-cols-12 gap-6 items-end">
          <div className="lg:col-span-7 space-y-2.5">
            <div className="inline-flex items-center px-3 py-1 rounded-full bg-blue-50 dark:bg-blue-950/60 border border-blue-200/70 dark:border-blue-800/70 text-xs font-semibold text-[#1D4ED8] dark:text-blue-300">
              Phương pháp học tập toàn diện • Học liệu IELTS tham chiếu
            </div>
            <h2 className="zim-heading-h2 text-ink">
              Bốn kỹ năng IELTS gắn kết cùng bốn nền tảng ngôn ngữ
            </h2>
          </div>
          <p className="lg:col-span-5 text-sm sm:text-base text-ink-secondary leading-relaxed">
            Thay vì học mẹo rời rạc, học viên rèn luyện đồng bộ Nghe, Đọc, Viết, Nói trên nền ngữ pháp học thuật, từ vựng theo ngữ cảnh và phân tích lỗi sai thực tế.
          </p>
        </div>

        {/* Skill Selector + Syllabus Panel */}
        <div className="grid lg:grid-cols-12 gap-8 items-stretch">
          {/* Left: Clean Academic Index (4 cols) */}
          <div
            role="tablist"
            aria-label="Chọn kỹ năng IELTS"
            className="lg:col-span-4 flex flex-col border border-edge-strong rounded-xl overflow-hidden divide-y divide-edge bg-surface"
          >
            {(["listening", "reading", "writing", "speaking"] as SkillKey[]).map((key, idx) => {
              const item = skills[key];
              const ItemIcon = item.icon;
              const isActive = activeSkill === key;
              return (
                <button
                  key={key}
                  type="button"
                  role="tab"
                  aria-selected={isActive}
                  onClick={() => setActiveSkill(key)}
                  className={`zim-action text-left px-5 py-4 flex items-center justify-between gap-3 cursor-pointer border-l-4 focus-visible:outline-2 focus-visible:outline-offset-[-2px] focus-visible:outline-brand active:scale-[0.995] ${
                    isActive
                      ? "bg-surface-elevated border-l-brand text-ink"
                      : "border-l-transparent text-ink-secondary hover:bg-surface-elevated/60 hover:text-ink"
                  }`}
                >
                  <div className="flex items-center gap-3.5 min-w-0">
                    <span className="zim-num text-xs font-semibold text-ink-muted">
                      0{idx + 1}
                    </span>
                    <ItemIcon className={`w-4 h-4 shrink-0 ${isActive ? "text-brand" : "text-ink-muted"}`} />
                    <div className="min-w-0">
                      <div className="text-sm font-bold truncate">IELTS {item.name}</div>
                      <div className="text-xs text-ink-muted truncate">{item.vnTitle}</div>
                    </div>
                  </div>
                  <ArrowRight className={`w-4 h-4 shrink-0 ${isActive ? "text-brand" : "text-ink-muted"}`} />
                </button>
              );
            })}
          </div>

          {/* Right: Syllabus Specification Panel (8 cols) */}
          <div
            role="tabpanel"
            className="lg:col-span-8 bg-surface-elevated rounded-xl border border-edge-strong p-6 sm:p-8 flex flex-col justify-between space-y-6"
          >
            <div className="space-y-5">
              <div className="flex flex-wrap items-baseline justify-between gap-3 pb-4 border-b border-edge">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-lg bg-surface border border-edge text-brand flex items-center justify-center shrink-0">
                    <CurrentIcon className="w-5 h-5" />
                  </div>
                  <div>
                    <h3 className="text-xl sm:text-2xl font-bold text-ink tracking-[-0.015em]">
                      IELTS {current.name} — {current.vnTitle}
                    </h3>
                  </div>
                </div>
                <span className="zim-num text-xs font-medium text-ink-secondary">
                  {current.examFormat}
                </span>
              </div>

              <p className="text-sm sm:text-base text-ink leading-relaxed">
                {current.focus}
              </p>

              <div className="space-y-2.5">
                <h4 className="text-xs font-semibold text-ink-muted">
                  Trọng tâm rèn luyện
                </h4>
                <ul className="space-y-2">
                  {current.pillars.map((pillar, i) => (
                    <li key={i} className="flex items-start gap-2.5 text-xs sm:text-sm text-ink-secondary">
                      <CheckCircle2 className="w-4 h-4 text-teal shrink-0 mt-0.5" />
                      <span>{pillar}</span>
                    </li>
                  ))}
                </ul>
              </div>
            </div>

            <div className="pt-4 border-t border-edge flex flex-col sm:flex-row sm:items-center justify-between gap-4">
              <p className="text-xs text-ink-secondary leading-relaxed max-w-lg">
                <strong className="text-ink font-semibold">Cách tổ chức học:</strong> {current.practiceFlow}
              </p>
              <ActionButton href={`/lessons/${current.key}`} variant="outline" size="sm" className="shrink-0">
                <span>Xem bài giảng {current.name}</span>
                <ArrowRight className="w-3.5 h-3.5 zim-icon-shift" />
              </ActionButton>
            </div>
          </div>
        </div>

        {/* 4 Supporting Foundations — Hairline Columns */}
        <div className="pt-8 border-t border-edge grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 lg:gap-0 lg:divide-x lg:divide-edge">
          {foundations.map((f, idx) => (
            <div
              key={f.code}
              className={`space-y-1.5 ${idx > 0 ? "lg:pl-6" : ""} ${idx < 3 ? "lg:pr-6" : ""}`}
            >
              <span className="zim-num text-xs font-semibold text-teal block">{f.code}</span>
              <h3 className="text-sm font-bold text-ink">{f.title}</h3>
              <p className="text-xs text-ink-secondary leading-relaxed">{f.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
