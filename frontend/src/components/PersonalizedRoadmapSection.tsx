"use client";

import React from "react";
import ActionButton from "@/components/ui/ActionButton";
import { SectionWaveBackdrop } from "@/components/ui/SectionWaveBackdrop";
import { useAuth } from "@/context/AuthContext";
import { ArrowRight, Users, BookOpen } from "lucide-react";

export default function PersonalizedRoadmapSection() {
  const { user } = useAuth();

  const trackingCriteria = [
    {
      num: "01",
      label: "Mặt bằng đầu vào & mục tiêu",
      desc: "Đối chiếu điểm chẩn đoán ban đầu với band mục tiêu và quỹ thời gian học mỗi tuần.",
    },
    {
      num: "02",
      label: "Biểu đồ 12 tuần đánh giá",
      desc: "Ghi nhận kết quả bài tập định kỳ trên cả 4 kỹ năng thay vì đánh giá cảm tính.",
    },
    {
      num: "03",
      label: "Sổ tay lỗi sai lặp lại",
      desc: "Nhóm lỗi ngữ pháp, từ vựng và dạng câu hỏi đọc/nghe hay mất điểm để ưu tiên xử lý.",
    },
    {
      num: "04",
      label: "Chuyên cần & kỷ luật nộp bài",
      desc: "Theo dõi tỷ lệ tham gia lớp trực tuyến cùng giảng viên và tiến độ hoàn thành bài tuần.",
    },
  ];

  const skillTracks = [
    { label: "Listening", detail: "4 Sections • Nghe hiểu học thuật", iconColor: "text-brand" },
    { label: "Reading", detail: "3 Passages • Đọc hiểu & chiến thuật", iconColor: "text-teal" },
    { label: "Writing", detail: "Task 1 & Task 2 • 4 tiêu chí chấm", iconColor: "text-warm" },
    { label: "Speaking", detail: "Part 1–3 • Phản xạ & phát âm", iconColor: "text-brand" },
  ];

  return (
    <section
      id="lo-trinh"
      className="relative overflow-hidden py-16 lg:py-22 border-b border-blue-100/80 dark:border-slate-800 transition-colors motion-reduce:transition-none"
    >
      <SectionWaveBackdrop variant="roadmap" />
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="grid lg:grid-cols-12 gap-10 lg:gap-12 items-center">
          {/* Left: Institutional Explanation */}
          <div className="lg:col-span-6 space-y-6">
            <div className="space-y-2.5">
              <div className="text-xs font-semibold text-teal">
                Đo lường Tiến độ Học tập
              </div>
              <h2 className="zim-heading-h2 text-ink tabular-nums">
                Nhìn rõ sự tiến bộ của từng kỹ năng qua 12 tuần
              </h2>
              <p className="text-sm sm:text-base text-ink-secondary leading-relaxed">
                Hồ sơ học tập giúp học viên và giảng viên nắm rõ kỹ năng nào đang đạt tiến độ, kỹ năng nào đang chững lại để điều chỉnh bài luyện kịp thời.
              </p>
            </div>

            <div className="divide-y divide-edge border-y border-edge">
              {trackingCriteria.map((item) => (
                <div key={item.num} className="py-3.5 space-y-1">
                  <h3 className="text-xs sm:text-sm font-bold text-ink flex items-baseline gap-2">
                    <span className="zim-num text-xs text-teal">{item.num}.</span>
                    <span>{item.label}</span>
                  </h3>
                  <p className="text-xs text-ink-secondary leading-relaxed pl-6">{item.desc}</p>
                </div>
              ))}
            </div>

            <div className="flex flex-wrap gap-3">
              {user?.role === "student" ? (
                <ActionButton href="/portal/student" variant="primary" size="md">
                  <span>Mở Không gian học viên</span>
                  <ArrowRight className="w-4 h-4 zim-icon-shift" />
                </ActionButton>
              ) : (
                <>
                  <ActionButton href="/placement" variant="primary" size="md">
                    <span>Đánh giá mặt bằng hiện tại</span>
                    <ArrowRight className="w-4 h-4 zim-icon-shift" />
                  </ActionButton>
                  <ActionButton href="/lessons" variant="secondary" size="md">
                    <span>Xem cấu trúc bài giảng</span>
                  </ActionButton>
                </>
              )}
            </div>
          </div>

          {/* Right: Honest Empty-State 4-Skill Progress Card (No Fake Demo Scores) */}
          <div className="lg:col-span-6">
            <div className="bg-surface-elevated rounded-2xl border border-edge-strong shadow-sm p-6 sm:p-8 space-y-6">
              <div className="flex items-center justify-between gap-3 pb-4 border-b border-edge">
                <div>
                  <span className="text-xs font-semibold text-teal block">
                    Hồ sơ Tiến độ 4 Kỹ năng
                  </span>
                  <h3 className="text-lg sm:text-xl font-bold text-ink tracking-[-0.015em]">
                    Bảng Cân bằng Bốn Kỹ năng
                  </h3>
                </div>
                <span className="zim-num text-xs font-semibold px-2.5 py-1 rounded-full bg-brand-soft border border-edge-strong text-brand">
                  Chưa có dữ liệu
                </span>
              </div>

              {/* Honest Empty-State Skill Tracks */}
              <div className="space-y-3.5">
                {skillTracks.map((m) => (
                  <div key={m.label} className="space-y-1.5">
                    <div className="flex items-center justify-between text-xs">
                      <div>
                        <span className="font-bold text-ink">{m.label}</span>
                        <span className="text-ink-muted ml-2">{m.detail}</span>
                      </div>
                      <span className="zim-num font-semibold text-ink-muted">— / 9.0</span>
                    </div>
                    <div className="h-2 rounded-full bg-surface-subtle overflow-hidden border border-edge/60">
                      <div className="h-full w-0 rounded-full bg-brand" />
                    </div>
                  </div>
                ))}
              </div>

              <div className="rounded-xl bg-surface border border-edge p-4 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
                <p className="text-xs text-ink-secondary leading-relaxed">
                  Hoàn thành bài đánh giá đầu vào <strong className="text-ink zim-num">30 phút</strong> để kích hoạt biểu đồ tiến độ thực tế và xác định kỹ năng cần ưu tiên.
                </p>
                <ActionButton href="/placement" variant="primary" size="sm" className="shrink-0 rounded-full">
                  <span>Đo ngay</span>
                  <ArrowRight className="w-3.5 h-3.5 zim-icon-shift" />
                </ActionButton>
              </div>

              {/* Separated Learning Streams */}
              <div className="grid sm:grid-cols-2 gap-3 pt-2 border-t border-edge">
                <div className="p-4 rounded-xl bg-surface border border-edge space-y-1.5">
                  <div className="flex items-center gap-1.5 text-xs font-semibold text-teal">
                    <Users className="w-3.5 h-3.5" />
                    <span>Nhiệm vụ Lớp Giảng viên</span>
                  </div>
                  <p className="text-xs text-ink-secondary leading-relaxed">
                    Bài luận Writing Task 2 tuần hiện tại • Giảng viên chấm theo <span className="zim-num">4</span> tiêu chí và phản hồi trực tiếp.
                  </p>
                </div>

                <div className="p-4 rounded-xl bg-surface border border-edge space-y-1.5">
                  <div className="flex items-center gap-1.5 text-xs font-semibold text-brand">
                    <BookOpen className="w-3.5 h-3.5" />
                    <span>Gợi ý Tự luyện Bổ trợ</span>
                  </div>
                  <p className="text-xs text-ink-secondary leading-relaxed">
                    Ôn tập liên kết đoạn văn (Cohesion) và câu phức dựa trên các lỗi ghi nhận trong tuần trước.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}
