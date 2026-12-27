"use client";

import React, { useState } from "react";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import AIConsultationModal from "@/components/AIConsultationModal";
import ActionButton from "@/components/ui/ActionButton";
import {
  GraduationCap,
  Users,
  BookOpen,
  CheckCircle2,
  ArrowRight,
  ShieldCheck,
  MessageSquare,
} from "lucide-react";

const TEACHER_AUTHORITIES = [
  "Biên soạn giáo án tuần và xác định trọng tâm buổi học cho lớp phụ trách",
  "Giảng dạy trực tiếp qua phòng học trực tuyến (tối đa 8 học viên / lớp)",
  "Giao bài tập định kỳ, quy định hạn nộp và đính kèm tài liệu lớp học",
  "Chấm chữa bài nộp Writing & Speaking theo 4 tiêu chí IELTS chính thức",
  "Ghi nhận chuyên cần thực tế của từng buổi (120 phút / 90 phút / vắng)",
  "Yêu cầu học viên viết lại bài nộp kèm nhận xét sửa lỗi chi tiết",
  "Thẩm định và điều chỉnh (override) mọi kết quả tham khảo từ hệ thống kèm lý do lưu vết",
];

const AI_PRACTICE_ROLES = [
  "Mở kho luyện tập 4 kỹ năng 24/7 dựa trên câu hỏi đã được kiểm duyệt",
  "Đối chiếu câu hỏi học thuật với bộ học liệu IELTS tham chiếu có dẫn nguồn",
  "Cung cấp nhận xét tham khảo về bố cục, từ vựng và ngữ pháp cho bản nháp Writing",
  "Gợi ý khóa học phù hợp từ kết quả chẩn đoán đầu vào và điểm thành phần",
  "Tổng hợp Sổ tay lỗi sai (Mistake Vault) để nhắc ôn tập phần kiến thức hay nhầm",
  "Tuyệt đối không tự động thay đổi điểm chính thức hay hồ sơ chuyên cần của lớp học",
];

const WORKFLOW_STAGES = [
  {
    step: "01",
    role: "Chẩn đoán học thuật",
    title: "Đánh giá đầu vào 30 phút",
    description:
      "Học viên thực hiện bài kiểm tra Listening, Reading, Writing, Speaking để xác định mặt bằng hiện tại và kỹ năng nghẽn trước khi chọn lớp.",
  },
  {
    step: "02",
    role: "Học vụ & Giảng viên",
    title: "Xếp lớp đúng cấp độ (tối đa 8 học viên)",
    description:
      "Học viên vào lớp tương ứng điều kiện đầu vào (ví dụ Band 5.0–5.5 vào Upper-Intermediate 6.5). Giảng viên nắm hồ sơ đầu vào của từng học viên.",
  },
  {
    step: "03",
    role: "Giảng viên điều hành",
    title: "Học trực tuyến & nhận bài tập tuần",
    description:
      "Giảng viên giảng giải chiến thuật học thuật, sửa bài mẫu trên lớp và giao nhiệm vụ bắt buộc theo tiến độ từng tuần.",
  },
  {
    step: "04",
    role: "Tự luyện cá nhân",
    title: "Rèn luyện bổ trợ ngoài giờ học",
    description:
      "Giữa các buổi lên lớp, học viên tự luyện thêm các dạng bài còn yếu tại Trung tâm Tự luyện AI và tra cứu giải thích có nguồn.",
  },
  {
    step: "05",
    role: "Giảng viên thẩm định",
    title: "Chấm chữa 4 tiêu chí & ghi nhận tiến bộ",
    description:
      "Bài tập lớp do giảng viên trực tiếp chấm điểm hoặc yêu cầu sửa lại. Kết quả tuần được lưu vào biểu đồ tiến độ 12 tuần.",
  },
  {
    step: "06",
    role: "Phối hợp có kiểm soát",
    title: "Cảnh báo sớm & điều chỉnh lộ trình",
    description:
      "Khi học viên vắng học hoặc lặp lại cùng một nhóm lỗi ngữ pháp, giảng viên nắm thông tin để kèm cặp sát hơn ở tuần kế tiếp.",
  },
];

const GOVERNANCE_PRINCIPLES = [
  {
    code: "NGUYÊN TẮC 01",
    title: "Giảng viên giữ quyền quyết định học thuật cuối cùng",
    description:
      "Mọi điểm số chính thức, nhận xét bài tập lớp và quyết định qua môn đều thuộc thẩm quyền của giảng viên. Công cụ AI không có quyền tự động ghi đè.",
  },
  {
    code: "NGUYÊN TẮC 02",
    title: "Hai không gian học tập tách biệt rõ ràng",
    description:
      "Giáo án riêng và nhận xét nội bộ của giảng viên không bị tự động đồng bộ sang mô hình AI; bài tự luyện AI không mạo danh bài tập lớp.",
  },
  {
    code: "NGUYÊN TẮC 03",
    title: "Tri thức có nguồn, từ chối suy đoán ngoài phạm vi",
    description:
      "Khi câu hỏi nằm ngoài phạm vi IELTS học thuật hoặc thiếu dữ liệu âm thanh (như Speaking chưa ghi âm), hệ thống minh bạch từ chối phán đoán.",
  },
  {
    code: "NGUYÊN TẮC 04",
    title: "Theo dõi tiến bộ bằng dữ liệu dọc 12 tuần",
    description:
      "Đánh giá sự tiến bộ qua chuỗi bài nộp hàng tuần, tỷ lệ chuyên cần và xu hướng giảm lỗi sai thay vì dựa trên một bài kiểm tra đơn lẻ.",
  },
];

export default function LearningMethodPage() {
  const [chatbotOpen, setChatbotOpen] = useState(false);

  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col transition-colors motion-reduce:transition-none">
      <Header onOpenConsultation={() => setChatbotOpen(true)} />

      {/* Institutional Masthead */}
      <section className="bg-surface border-b border-edge py-12 lg:py-16 px-4 sm:px-6 lg:px-8">
        <div className="max-w-5xl mx-auto space-y-4">
          <div className="inline-flex items-center gap-2 px-3 py-1 rounded-md bg-surface-elevated border border-edge">
            <span className="w-2 h-2 rounded-full bg-teal shrink-0" aria-hidden="true" />
            <span className="text-xs font-semibold text-ink-secondary">
              Hiến chương Sư phạm • Mô hình Đào tạo AI + Giảng viên
            </span>
          </div>
          <h1 className="text-3xl sm:text-4xl lg:text-[2.65rem] font-bold text-ink tracking-[-0.02em] leading-[1.16]">
            Giảng viên dẫn dắt chuyên môn, hệ thống hỗ trợ rèn luyện mỗi ngày
          </h1>
          <p className="text-ink-secondary max-w-3xl text-sm sm:text-base leading-relaxed">
            Tại ZIM WEB, lớp học trực tuyến do giảng viên điều hành và Trung tâm Tự luyện AI được thiết kế thành hai môi trường độc lập nhưng bổ trợ chặt chẽ: rõ thẩm quyền chấm điểm, rõ nguồn học liệu và minh bạch dữ liệu tiến bộ.
          </p>
        </div>
      </section>

      {/* 1. Role & Authority Charter */}
      <section className="max-w-6xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-14 lg:py-18 space-y-8">
        <div className="max-w-2xl space-y-2">
          <span className="text-xs font-semibold text-teal block">
            Phân định Thẩm quyền
          </span>
          <h2 className="text-2xl sm:text-3xl font-bold text-ink tracking-[-0.02em]">
            Hai môi trường học tập với phạm vi trách nhiệm rạch ròi
          </h2>
        </div>

        <div className="bg-surface-elevated rounded-xl border border-edge-strong overflow-hidden grid md:grid-cols-2 divide-y md:divide-y-0 md:divide-x divide-edge">
          {/* Teacher Environment */}
          <div className="p-6 sm:p-8 space-y-5">
            <div className="flex items-center gap-3 pb-4 border-b border-edge">
              <div className="w-10 h-10 rounded-lg bg-teal-soft border border-edge-strong text-teal flex items-center justify-center shrink-0">
                <GraduationCap className="w-5 h-5" />
              </div>
              <div>
                <span className="text-xs font-semibold text-teal block">
                  Môi trường Chính thức
                </span>
                <h3 className="text-lg sm:text-xl font-bold text-ink">
                  Lớp học Trực tuyến do Giảng viên Kiểm soát
                </h3>
              </div>
            </div>

            <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">
              Không gian giảng dạy chính khóa. Điểm đánh giá và nhận xét tại đây là hồ sơ học thuật chính thức của học viên.
            </p>

            <ul className="space-y-2.5">
              {TEACHER_AUTHORITIES.map((item) => (
                <li key={item} className="flex items-start gap-2.5 text-xs sm:text-sm text-ink">
                  <ShieldCheck className="w-4 h-4 text-teal shrink-0 mt-0.5" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </div>

          {/* AI Practice Environment */}
          <div className="p-6 sm:p-8 space-y-5">
            <div className="flex items-center gap-3 pb-4 border-b border-edge">
              <div className="w-10 h-10 rounded-lg bg-brand-soft border border-edge-strong text-brand flex items-center justify-center shrink-0">
                <BookOpen className="w-5 h-5" />
              </div>
              <div>
                <span className="text-xs font-semibold text-brand block">
                  Môi trường Bổ trợ Cá nhân
                </span>
                <h3 className="text-lg sm:text-xl font-bold text-ink">
                  Trung tâm Tự luyện AI Có dẫn nguồn
                </h3>
              </div>
            </div>

            <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">
              Không gian tự rèn luyện ngoài giờ học. Mọi điểm ước lượng và gợi ý sửa bài mang tính chất tham khảo học thuật.
            </p>

            <ul className="space-y-2.5">
              {AI_PRACTICE_ROLES.map((item) => (
                <li key={item} className="flex items-start gap-2.5 text-xs sm:text-sm text-ink">
                  <CheckCircle2 className="w-4 h-4 text-brand shrink-0 mt-0.5" />
                  <span>{item}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      {/* 2. Six-Stage Pedagogical Cycle */}
      <section className="bg-surface py-14 lg:py-18 px-4 sm:px-6 lg:px-8 border-y border-edge">
        <div className="max-w-6xl mx-auto space-y-10">
          <div className="max-w-2xl space-y-2">
            <span className="text-xs font-semibold text-teal block">
              Quy trình Phối hợp Học tập
            </span>
            <h2 className="text-2xl sm:text-3xl font-bold text-ink tracking-[-0.02em] tabular-nums">
              Chu trình 6 bước từ chẩn đoán đầu vào đến đánh giá hàng tuần
            </h2>
          </div>

          <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-x-8 gap-y-8">
            {WORKFLOW_STAGES.map((stage) => (
              <div key={stage.step} className="border-t-2 border-edge-strong pt-4 space-y-2">
                <div className="flex items-center justify-between gap-2">
                  <span className="zim-num text-xs font-semibold text-teal">
                    BƯỚC {stage.step}
                  </span>
                  <span className="text-xs font-semibold px-2 py-0.5 rounded bg-surface-subtle border border-edge text-ink-secondary">
                    {stage.role}
                  </span>
                </div>
                <h3 className="text-base sm:text-lg font-bold text-ink">{stage.title}</h3>
                <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">
                  {stage.description}
                </p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* 3. Academic Governance Principles */}
      <section className="max-w-6xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-14 lg:py-18 space-y-8">
        <div className="max-w-2xl space-y-2">
          <span className="text-xs font-semibold text-teal block">
            Bảo chứng Minh bạch
          </span>
          <h2 className="text-2xl sm:text-3xl font-bold text-ink tracking-[-0.02em]">
            Bốn nguyên tắc vận hành cốt lõi
          </h2>
        </div>

        <div className="bg-surface-elevated rounded-xl border border-edge-strong divide-y divide-edge">
          {GOVERNANCE_PRINCIPLES.map((p) => (
            <div key={p.code} className="p-6 grid md:grid-cols-12 gap-3 md:gap-6 items-baseline">
              <div className="md:col-span-4 space-y-1">
                <span className="zim-num text-xs font-semibold text-teal block">
                  {p.code}
                </span>
                <h3 className="font-bold text-sm sm:text-base text-ink">{p.title}</h3>
              </div>
              <p className="md:col-span-8 text-xs sm:text-sm text-ink-secondary leading-relaxed">
                {p.description}
              </p>
            </div>
          ))}
        </div>
      </section>

      {/* 4. Closing Action Strip */}
      <section className="bg-footer py-14 px-4 sm:px-6 lg:px-8 text-white border-b border-footer-edge">
        <div className="max-w-4xl mx-auto text-center space-y-5">
          <h2 className="text-2xl sm:text-3xl font-bold tracking-[-0.02em] text-white">
            Xác định lộ trình phù hợp từ năng lực thực tế của bạn
          </h2>
          <p className="text-white/80 text-sm sm:text-base max-w-2xl mx-auto">
            Thực hiện bài kiểm tra chẩn đoán <span className="zim-num">30</span> phút miễn phí hoặc trao đổi trực tiếp với Trợ lý Cố vấn Học vụ để đối chiếu điều kiện đầu vào từng khóa học.
          </p>
          <div className="flex flex-col sm:flex-row gap-3 justify-center pt-1">
            <ActionButton href="/placement" variant="primary" size="lg" onDark>
              <span>Kiểm tra trình độ miễn phí</span>
              <ArrowRight className="w-4 h-4 zim-icon-shift" />
            </ActionButton>
            <ActionButton href="/courses" variant="secondary" size="lg" onDark>
              <Users className="w-4 h-4" />
              <span>Xem khóa học</span>
            </ActionButton>
            <ActionButton
              variant="outline"
              size="lg"
              onDark
              onClick={() => setChatbotOpen(true)}
            >
              <MessageSquare className="w-4 h-4" />
              <span>Hỏi Trợ lý AI</span>
            </ActionButton>
          </div>
        </div>
      </section>

      <Footer />
      <AIConsultationModal isOpen={chatbotOpen} onClose={() => setChatbotOpen(false)} />
    </div>
  );
}
