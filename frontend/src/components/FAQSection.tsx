"use client";

import React, { useState } from "react";
import ActionButton from "@/components/ui/ActionButton";
import { SectionWaveBackdrop } from "@/components/ui/SectionWaveBackdrop";
import { ChevronDown, MessageSquareText } from "lucide-react";

interface FAQSectionProps {
  onOpenChatbot?: () => void;
}

export default function FAQSection({ onOpenChatbot }: FAQSectionProps) {
  const [openIdx, setOpenIdx] = useState<number | null>(0);
  const [activeCategory, setActiveCategory] = useState<string>("all");

  const faqs = [
    {
      category: "course",
      categoryName: "Khóa học",
      q: "Khóa học tại ZIM WEB gồm những cấp độ nào và khác nhau ra sao?",
      a: "Danh mục chính thức gồm 6 cấp độ nối tiếp từ IELTS Foundation (0–3.5), Pre-Intermediate (3.5–4.5), Intermediate (4.5–5.5), Upper-Intermediate (5.5–6.5), Advanced (6.5–7.0) đến Master (7.0–7.5+). Mỗi khóa đều được đào tạo theo mô hình Lớp Hybrid (Giảng viên trực tiếp tối đa 8 học viên/lớp kết hợp luyện tập AI 24/7).",
    },
    {
      category: "placement",
      categoryName: "Test đầu vào",
      q: "Bài kiểm tra trình độ IELTS miễn phí kéo dài bao lâu và đánh giá gì?",
      a: "Bài kiểm tra diễn ra trong 30 phút (Listening 6p, Reading 7p, Writing 9p, Speaking 8p), không yêu cầu đăng nhập trước. Kết quả là ước lượng chẩn đoán học thuật giúp xác định điểm nghẽn và gợi ý đúng cấp độ khóa học phù hợp.",
    },
    {
      category: "ai",
      categoryName: "AI + Giảng viên",
      q: "Giảng viên và hệ thống AI phân chia vai trò như thế nào?",
      a: "Lớp học trực tuyến do Giảng viên toàn quyền phụ trách giáo án, bài tập tuần, điểm danh và chấm chữa chính thức. Trung tâm Tự luyện AI hoạt động độc lập dựa trên học liệu IELTS tham chiếu, tuyệt đối không tự động sửa điểm của giảng viên.",
    },
    {
      category: "teacher",
      categoryName: "Giảng viên",
      q: "Sĩ số lớp trực tuyến là bao nhiêu và giảng viên theo dõi tiến độ ra sao?",
      a: "Mỗi lớp giới hạn tối đa 8 học viên để đảm bảo tương tác trực tiếp. Giảng viên nắm được lịch sử bài nộp và nhóm lỗi sai lặp lại được cấp quyền để hỗ trợ sát thực tế trong từng buổi học.",
    },
    {
      category: "voucher",
      categoryName: "Đăng ký & Ưu đãi",
      q: "Mã ưu đãi WELCOME10 dành cho học viên mới được áp dụng thế nào?",
      a: "Học viên đăng ký khóa học đủ điều kiện có thể áp dụng mã WELCOME10 để giảm 10% học phí niêm yết (không cộng dồn nhiều mã, tính chính xác theo đơn vị VNĐ trên đơn hàng).",
    },
  ];

  const categories = [
    { id: "all", label: "Tất cả" },
    { id: "course", label: "Khóa học" },
    { id: "placement", label: "Test đầu vào" },
    { id: "ai", label: "AI + Giảng viên" },
    { id: "teacher", label: "Giảng viên" },
    { id: "voucher", label: "Học phí & Ưu đãi" },
  ];

  const filteredFaqs =
    activeCategory === "all"
      ? faqs
      : faqs.filter((f) => f.category === activeCategory);

  return (
    <section
      id="faq"
      className="relative overflow-hidden py-16 lg:py-22 border-b border-blue-100/80 dark:border-slate-800 transition-colors motion-reduce:transition-none"
    >
      <SectionWaveBackdrop variant="faq" />
      <div className="relative max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 space-y-8">
        <div className="flex flex-col md:flex-row md:items-end justify-between gap-4">
          <div className="space-y-2">
            <div className="text-xs font-semibold text-teal">
              Thông tin Học vụ Minh bạch
            </div>
            <h2 className="zim-heading-h2 text-ink">
              Câu hỏi thường gặp
            </h2>
          </div>

          {/* Filter Pills */}
          <div className="flex flex-wrap gap-1.5">
            {categories.map((c) => (
              <button
                key={c.id}
                type="button"
                onClick={() => {
                  setActiveCategory(c.id);
                  setOpenIdx(0);
                }}
                aria-pressed={activeCategory === c.id}
                className={`zim-action px-3 py-1.5 rounded-lg text-xs font-semibold cursor-pointer border focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985] ${
                  activeCategory === c.id
                    ? "bg-brand-solid text-brand-fg border-brand-solid"
                    : "bg-surface-elevated text-ink-secondary border-edge-strong hover:bg-surface-subtle hover:text-ink"
                }`}
              >
                {c.label}
              </button>
            ))}
          </div>
        </div>

        {/* Clean Institutional Accordion */}
        <div className="bg-surface-elevated rounded-xl border border-edge-strong divide-y divide-edge overflow-hidden">
          {filteredFaqs.map((faq, idx) => {
            const isOpen = openIdx === idx;
            return (
              <div key={faq.q}>
                <button
                  type="button"
                  onClick={() => setOpenIdx(isOpen ? null : idx)}
                  className="zim-action w-full flex items-center justify-between p-5 text-left text-sm font-bold text-ink hover:bg-surface cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-[-2px] focus-visible:outline-brand active:scale-[0.998]"
                  aria-expanded={isOpen}
                >
                  <div className="flex items-center gap-3 pr-4">
                    <span className="text-xs font-semibold px-2 py-0.5 rounded bg-surface-subtle border border-edge text-ink-secondary shrink-0">
                      {faq.categoryName}
                    </span>
                    <span>{faq.q}</span>
                  </div>
                  <ChevronDown
                    className={`w-4 h-4 text-ink-muted shrink-0 transition-transform duration-200 ${
                      isOpen ? "rotate-180 text-brand" : ""
                    }`}
                  />
                </button>
                {isOpen && (
                  <div className="px-5 pb-5 pt-1 text-xs sm:text-sm text-ink-secondary leading-relaxed">
                    {faq.a}
                  </div>
                )}
              </div>
            );
          })}
        </div>

        {/* Consultation Callout */}
        {onOpenChatbot && (
          <div className="bg-surface-elevated rounded-xl p-6 border border-edge-strong flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
            <div className="space-y-1">
              <h3 className="font-bold text-base sm:text-lg text-ink">
                Bạn cần đối chiếu điểm thành phần để chọn đúng khóa học?
              </h3>
              <p className="text-xs sm:text-sm text-ink-secondary">
                Trợ lý cố vấn học vụ đối chiếu trực tiếp điều kiện đầu vào từng khóa và học liệu tham chiếu.
              </p>
            </div>
            <ActionButton variant="primary" size="md" onClick={onOpenChatbot} className="shrink-0">
              <MessageSquareText className="w-4 h-4" />
              <span>Hỏi đáp tư vấn lộ trình</span>
            </ActionButton>
          </div>
        )}
      </div>
    </section>
  );
}
