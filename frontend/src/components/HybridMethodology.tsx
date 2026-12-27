"use client";

import React from "react";
import ActionButton from "@/components/ui/ActionButton";
import { SectionWaveBackdrop } from "@/components/ui/SectionWaveBackdrop";
import { Users, BookOpen, CheckCircle2, ShieldCheck, ArrowRight } from "lucide-react";

export default function HybridMethodology() {
  const workflowStages = [
    {
      num: "01",
      title: "Chẩn đoán đầu vào",
      desc: "Bài kiểm tra 30 phút xác định mặt bằng 4 kỹ năng và điểm nghẽn ưu tiên.",
    },
    {
      num: "02",
      title: "Học trực tiếp cùng Giảng viên",
      desc: "Lớp trực tuyến tối đa 8 học viên; giảng viên biên soạn giáo án và giao bài tập tuần.",
    },
    {
      num: "03",
      title: "Tự luyện cá nhân có dẫn nguồn",
      desc: "Ôn tập hằng ngày trên kho câu hỏi kiểm định và học liệu IELTS Cambridge tham chiếu.",
    },
    {
      num: "04",
      title: "Thẩm định & Theo dõi 12 tuần",
      desc: "Giảng viên trực tiếp chấm chữa, ghi nhận chuyên cần và điều chỉnh trọng tâm học tập.",
    },
  ];

  return (
    <section
      id="ai-teacher"
      className="relative overflow-hidden py-16 lg:py-22 border-b border-blue-100/80 dark:border-slate-800 transition-colors motion-reduce:transition-none"
    >
      <SectionWaveBackdrop variant="hybrid" />
      <div className="relative max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 space-y-12">
        {/* Section Header */}
        <div className="flex flex-col lg:flex-row lg:items-end justify-between gap-6">
          <div className="max-w-2xl space-y-2.5">
            <div className="text-xs font-semibold text-teal">
              Mô hình Đào tạo Kết hợp (AI + Giảng viên)
            </div>
            <h2 className="zim-heading-h2 text-ink">
              Phân định minh bạch giữa Giảng viên và Hệ thống tự luyện
            </h2>
            <p className="text-sm sm:text-base text-ink-secondary leading-relaxed">
              Công nghệ hỗ trợ tăng cường thời lượng luyện tập cá nhân ngoài giờ học, nhưng không bao giờ thay thế hay tự động ghi đè quyết định chuyên môn của giảng viên.
            </p>
          </div>

          <ActionButton href="/learning-method" variant="outline" size="sm" className="w-fit">
            <span>Tìm hiểu phương pháp đào tạo</span>
            <ArrowRight className="w-3.5 h-3.5 zim-icon-shift" />
          </ActionButton>
        </div>

        {/* Two-Column Academic Responsibility Cards */}
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          {/* Card 1: Teacher-Led Classroom */}
          <div className="rounded-2xl bg-surface-elevated border border-edge-strong shadow-sm hover:shadow-md transition-shadow p-6 sm:p-8 flex flex-col justify-between space-y-6">
            <div className="space-y-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-teal-soft border border-edge-strong text-teal flex items-center justify-center shrink-0">
                  <Users className="w-5 h-5" />
                </div>
                <div>
                  <span className="text-xs font-semibold text-teal block">
                    Thẩm quyền Sư phạm Chính thức
                  </span>
                  <h3 className="text-lg sm:text-xl font-bold text-ink tracking-[-0.015em]">
                    Lớp học Trực tuyến cùng Giảng viên
                  </h3>
                </div>
              </div>

              <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">
                Giảng viên trực tiếp điều hành lớp học, biên soạn giáo án riêng, giao bài tập định kỳ và chịu trách nhiệm đánh giá kết quả học tập chính thức của học viên.
              </p>

              <ul className="space-y-2.5 text-xs sm:text-sm text-ink pt-1">
                <li className="flex items-start gap-2.5">
                  <ShieldCheck className="w-4 h-4 text-teal shrink-0 mt-0.5" />
                  <span>
                    <strong className="font-semibold">Chấm chữa chuyên sâu:</strong> Nhận xét chi tiết bài Writing và Speaking theo <span className="zim-num">4</span> tiêu chí IELTS.
                  </span>
                </li>
                <li className="flex items-start gap-2.5">
                  <ShieldCheck className="w-4 h-4 text-teal shrink-0 mt-0.5" />
                  <span>
                    <strong className="font-semibold">Quản lý lớp học thực:</strong> Điểm danh buổi học (<span className="zim-num">120p / 90p</span> / vắng) và yêu cầu học viên viết lại bài khi cần.
                  </span>
                </li>
                <li className="flex items-start gap-2.5">
                  <ShieldCheck className="w-4 h-4 text-teal shrink-0 mt-0.5" />
                  <span>
                    <strong className="font-semibold">Bảo toàn điểm số:</strong> Điểm của giảng viên là quyết định cuối cùng, không bị hệ thống tự động chỉnh sửa.
                  </span>
                </li>
              </ul>
            </div>

            <div className="pt-4 border-t border-edge text-xs text-teal font-semibold">
              Phù hợp cho người học cần giảng viên kèm cặp trực tiếp, sửa bài sâu và giữ kỷ luật hàng tuần.
            </div>
          </div>

          {/* Card 2: Reference-Grounded Self-Study */}
          <div className="rounded-2xl bg-surface-elevated border border-edge-strong shadow-sm hover:shadow-md transition-shadow p-6 sm:p-8 flex flex-col justify-between space-y-6">
            <div className="space-y-4">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-lg bg-brand-soft border border-edge-strong text-brand flex items-center justify-center shrink-0">
                  <BookOpen className="w-5 h-5" />
                </div>
                <div>
                  <span className="text-xs font-semibold text-brand block">
                    Môi trường Bổ trợ Cá nhân <span className="zim-num">24/7</span>
                  </span>
                  <h3 className="text-lg sm:text-xl font-bold text-ink tracking-[-0.015em]">
                    Trung tâm Tự luyện AI Có dẫn nguồn
                  </h3>
                </div>
              </div>

              <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">
                Hoạt động độc lập ngoài giờ lên lớp dựa trên bộ học liệu IELTS tham chiếu và ngân hàng câu hỏi đã phê duyệt, giúp học viên rèn luyện ngay khi có thời gian.
              </p>

              <ul className="space-y-2.5 text-xs sm:text-sm text-ink pt-1">
                <li className="flex items-start gap-2.5">
                  <CheckCircle2 className="w-4 h-4 text-brand shrink-0 mt-0.5" />
                  <span>
                    <strong className="font-semibold">Ôn tập đúng lỗ hổng:</strong> Đề xuất bài luyện theo kỹ năng yếu và lịch sử lỗi sai cá nhân.
                  </span>
                </li>
                <li className="flex items-start gap-2.5">
                  <CheckCircle2 className="w-4 h-4 text-brand shrink-0 mt-0.5" />
                  <span>
                    <strong className="font-semibold">Phản hồi tham khảo tức thì:</strong> Gợi ý cải thiện ngữ pháp, từ vựng và cấu trúc đoạn văn cho bản nháp.
                  </span>
                </li>
                <li className="flex items-start gap-2.5">
                  <CheckCircle2 className="w-4 h-4 text-brand shrink-0 mt-0.5" />
                  <span>
                    <strong className="font-semibold">Tách biệt rõ nguồn bài tập:</strong> Không tự động trộn lẫn hay mạo danh bài tập do giảng viên giao.
                  </span>
                </li>
              </ul>
            </div>

            <div className="pt-4 border-t border-edge text-xs text-ink-secondary font-semibold">
              Mọi điểm đánh giá tự luyện đều mang tính tham khảo học thuật, hỗ trợ học viên tự rà soát trước khi nộp bài.
            </div>
          </div>
        </div>

        {/* 4-Stage Learning Rhythm */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-6 pt-2">
          {workflowStages.map((s) => (
            <div key={s.num} className="border-t-2 border-edge-strong pt-4 space-y-1.5">
              <span className="zim-num text-xs font-semibold text-teal block">
                Giai đoạn {s.num}
              </span>
              <h4 className="font-bold text-sm text-ink">{s.title}</h4>
              <p className="text-xs text-ink-secondary leading-relaxed">{s.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}
