"use client";

import React, { useState, useEffect } from "react";
import Link from "next/link";
import { useParams } from "next/navigation";
import Header from "@/components/Header";
import Footer from "@/components/Footer";
import AIConsultationModal from "@/components/AIConsultationModal";
import ActionButton from "@/components/ui/ActionButton";
import {
  BookOpen,
  Clock,
  ArrowRight,
  CheckCircle2,
  ShieldCheck,
  Users,
  ChevronLeft,
  Headphones,
  Edit3,
  Mic,
  CreditCard,
  AlertCircle,
} from "lucide-react";

export default function CourseDetailPage() {
  const params = useParams();
  const slug = params?.slug as string;

  const [course, setCourse] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [errorMsg, setErrorMsg] = useState<string | null>(null);
  const [chatbotOpen, setChatbotOpen] = useState(false);

  // Pricing & Checkout State
  const [learningMode] = useState<"HYBRID">("HYBRID");
  const [voucherCode, setVoucherCode] = useState("WELCOME10");
  const [pricing, setPricing] = useState<any>(null);
  const [isCalculating, setIsCalculating] = useState(false);
  const [voucherFeedback, setVoucherFeedback] = useState<string | null>(null);

  // Order Placement State
  const [contactEmail, setContactEmail] = useState("");
  const [contactPhone, setContactPhone] = useState("");
  const [orderNotes, setOrderNotes] = useState("");
  const [isPlacingOrder, setIsPlacingOrder] = useState(false);
  const [orderError, setOrderError] = useState<string | null>(null);
  const [placedOrder, setPlacedOrder] = useState<any>(null);
  const pricingAbortRef = React.useRef<AbortController | null>(null);
  const pricingSeqRef = React.useRef(0);

  const calculatePrice = React.useCallback(async (courseId: string, mode: "HYBRID" | "AI_SELF_STUDY", code: string) => {
    pricingAbortRef.current?.abort();
    const controller = new AbortController();
    pricingAbortRef.current = controller;
    const seq = ++pricingSeqRef.current;

    setIsCalculating(true);
    setVoucherFeedback(null);
    try {
      const res = await fetch("/api/v1/catalog/pricing/calculate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        signal: controller.signal,
        body: JSON.stringify({
          course_id: courseId,
          learning_mode: mode,
          voucher_code: code.trim() || undefined,
        }),
      });
      if (seq !== pricingSeqRef.current) return;
      if (res.ok) {
        const p = await res.json();
        if (seq !== pricingSeqRef.current) return;
        setPricing(p);
        if (code.trim()) {
          setVoucherFeedback(p.voucher_message || (p.voucher_valid ? "Áp dụng thành công" : "Mã không hợp lệ"));
        }
      }
    } catch (e: any) {
      if (e?.name === "AbortError") return;
    } finally {
      if (seq === pricingSeqRef.current) {
        setIsCalculating(false);
      }
    }
  }, []);

  useEffect(() => {
    if (!slug) return;
    fetch(`/api/v1/catalog/courses/${encodeURIComponent(slug)}`)
      .then((res) => {
        if (!res.ok) throw new Error("Không tìm thấy khóa học.");
        return res.json();
      })
      .then((data) => {
        setCourse(data);
        setLoading(false);
        calculatePrice(data.id, "HYBRID", "WELCOME10");
      })
      .catch((err) => {
        setErrorMsg(err.message || "Lỗi tải thông tin khóa học.");
        setLoading(false);
      });
  }, [slug, calculatePrice]);

  const handleApplyVoucher = (e: React.FormEvent) => {
    e.preventDefault();
    if (course) {
      calculatePrice(course.id, learningMode, voucherCode);
    }
  };

  const handleCreateOrder = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!course || !pricing) return;
    setOrderError(null);
    if (!contactEmail.trim() || !contactPhone.trim()) {
      setOrderError("Vui lòng điền đầy đủ email và số điện thoại liên hệ để nhận mã đơn hàng.");
      return;
    }

    setIsPlacingOrder(true);
    try {
      const res = await fetch("/api/v1/catalog/orders", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          course_id: course.id,
          learning_mode: learningMode,
          voucher_code: pricing.voucher_applied || undefined,
          contact_email: contactEmail.trim(),
          contact_phone: contactPhone.trim(),
          notes: orderNotes.trim() || undefined,
        }),
      });

      if (!res.ok) {
        const err = await res.json().catch(() => ({}));
        throw new Error(err.message || "Không thể tạo đơn đăng ký khóa học.");
      }

      const orderData = await res.json();
      setPlacedOrder(orderData);
    } catch (err: any) {
      setOrderError(err.message || "Lỗi tạo đơn hàng. Vui lòng thử lại.");
    } finally {
      setIsPlacingOrder(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-canvas flex flex-col">
        <Header />
        <div className="flex-1 flex items-center justify-center p-6 text-center">
          <div className="space-y-3">
            <div className="w-9 h-9 border-3 border-brand border-t-transparent rounded-full animate-spin mx-auto" />
            <p className="text-xs text-ink-secondary font-semibold">
              Đang tải đề cương khóa học...
            </p>
          </div>
        </div>
        <Footer />
      </div>
    );
  }

  if (errorMsg || !course) {
    return (
      <div className="min-h-screen bg-canvas flex flex-col">
        <Header />
        <div className="flex-1 flex items-center justify-center p-6 text-center">
          <div className="max-w-md bg-surface-elevated p-8 rounded-xl border border-edge-strong space-y-4">
            <AlertCircle className="w-10 h-10 text-danger mx-auto" />
            <h1 className="text-xl font-bold text-ink">
              Không tìm thấy khóa học
            </h1>
            <p className="text-xs text-ink-secondary">
              {errorMsg || "Khóa học không tồn tại hoặc đã ngưng tuyển sinh."}
            </p>
            <ActionButton href="/courses" variant="primary" size="sm">
              Về danh mục khóa học
            </ActionButton>
          </div>
        </div>
        <Footer />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col transition-colors motion-reduce:transition-none">
      <Header onOpenConsultation={() => setChatbotOpen(true)} />

      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-8 lg:py-10 space-y-6">
        <nav aria-label="Breadcrumb">
          <ActionButton href="/courses" variant="ghost" size="sm" className="!px-2">
            <ChevronLeft className="w-4 h-4 zim-icon-shift-left" />
            <span>Quay lại danh mục khóa học</span>
          </ActionButton>
        </nav>

        <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-start">
          {/* Left Column (8 cols): Academic Syllabus & Course Structure */}
          <div className="lg:col-span-8 space-y-6">
            {/* 1. Course Masthead & Overview */}
            <section className="bg-surface-elevated rounded-xl p-6 sm:p-8 border border-edge-strong space-y-5">
              <div className="flex flex-wrap items-center gap-2">
                <span className="zim-num px-3 py-1 rounded-md bg-brand-soft border border-edge-strong text-brand text-xs font-semibold">
                  Target Band {Number(course.target_band).toFixed(1)}
                </span>
                <span className="zim-num px-3 py-1 rounded-md bg-surface-subtle border border-edge text-ink-secondary text-xs font-semibold inline-flex items-center gap-1.5">
                  <Clock className="w-3.5 h-3.5" />
                  <span>{course.duration_weeks} tuần đào tạo</span>
                </span>
                <span className="px-3 py-1 rounded-md bg-teal-soft text-teal border border-edge-strong text-xs font-semibold">
                  Đang mở tuyển sinh
                </span>
              </div>

              <h1 className="text-2xl sm:text-3xl lg:text-4xl font-bold text-ink tracking-[-0.02em] leading-[1.18]">
                {course.title}
              </h1>

              <p className="text-sm sm:text-base text-ink-secondary leading-relaxed">
                {course.description}
              </p>

              {/* Entry & Target Band Specification */}
              <div className="grid sm:grid-cols-3 gap-4 p-4 rounded-lg bg-surface border border-edge text-xs">
                <div>
                  <span className="text-ink-muted block">Đầu vào khuyến nghị</span>
                  <strong className="zim-num text-sm text-ink mt-0.5 block">
                    Band {course.entry_band_range}
                  </strong>
                </div>
                <div>
                  <span className="text-ink-muted block">Mục tiêu đầu ra</span>
                  <strong className="zim-num text-sm text-brand mt-0.5 block">
                    Band {Number(course.target_band).toFixed(1)}
                  </strong>
                </div>
                <div>
                  <span className="text-ink-muted block">Chưa rõ trình độ?</span>
                  <Link
                    href="/placement"
                    className="zim-action font-semibold text-brand underline underline-offset-2 mt-0.5 inline-block hover:text-brand-hover focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand"
                  >
                    Làm bài test 30 phút →
                  </Link>
                </div>
              </div>
            </section>

            {/* 2. Learning Outcomes */}
            {course.learning_objectives && course.learning_objectives.length > 0 && (
              <section className="bg-surface-elevated rounded-xl p-6 sm:p-8 border border-edge-strong space-y-4">
                <div className="space-y-1">
                  <span className="text-xs font-semibold text-teal block">
                    Chuẩn đầu ra học thuật
                  </span>
                  <h2 className="text-xl sm:text-2xl font-bold text-ink tracking-[-0.015em]">
                    Mục tiêu năng lực sau khóa học
                  </h2>
                </div>
                <ul className="divide-y divide-edge border-t border-edge">
                  {course.learning_objectives.map((obj: string, i: number) => (
                    <li
                      key={i}
                      className="py-3.5 flex items-start gap-3 text-xs sm:text-sm text-ink-secondary"
                    >
                      <CheckCircle2 className="w-4 h-4 text-teal shrink-0 mt-0.5" />
                      <span>{obj}</span>
                    </li>
                  ))}
                </ul>
              </section>
            )}

            {/* 3. Four-Skill Syllabus Coverage */}
            {course.curriculum_summary && (
              <section className="bg-surface-elevated rounded-xl p-6 sm:p-8 border border-edge-strong space-y-5">
                <div className="space-y-1">
                  <span className="text-xs font-semibold text-teal block">
                    Đề cương 4 Kỹ năng
                  </span>
                  <h2 className="text-xl sm:text-2xl font-bold text-ink tracking-[-0.015em]">
                    Nội dung trọng tâm theo từng phần thi IELTS
                  </h2>
                </div>

                <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                  {[
                    { key: "listening", label: "Listening", icon: Headphones, content: course.curriculum_summary.listening },
                    { key: "reading", label: "Reading", icon: BookOpen, content: course.curriculum_summary.reading },
                    { key: "writing", label: "Writing", icon: Edit3, content: course.curriculum_summary.writing },
                    { key: "speaking", label: "Speaking", icon: Mic, content: course.curriculum_summary.speaking },
                  ].map((sk) => {
                    const Icon = sk.icon;
                    return (
                      <div
                        key={sk.key}
                        className="p-4 rounded-lg bg-surface border border-edge space-y-2"
                      >
                        <div className="flex items-center gap-2 text-xs font-bold text-ink">
                          <Icon className="w-4 h-4 text-brand" />
                          <span>IELTS {sk.label}</span>
                        </div>
                        <p className="text-xs text-ink-secondary leading-relaxed">{sk.content}</p>
                      </div>
                    );
                  })}
                </div>
              </section>
            )}

            {/* 4. Teacher Support vs. AI Learning Center Role */}
            <section className="bg-surface-elevated rounded-xl p-6 sm:p-8 border border-edge-strong space-y-4">
              <div className="space-y-1">
                <span className="text-xs font-semibold text-teal block">
                  Cơ chế Đồng hành Học tập
                </span>
                <h2 className="text-xl sm:text-2xl font-bold text-ink tracking-[-0.015em]">
                  Sự hỗ trợ của Giảng viên & Hệ thống tự luyện
                </h2>
              </div>

              <div className="grid sm:grid-cols-2 gap-4 pt-1">
                <div className="p-4 rounded-lg bg-surface border border-edge space-y-2">
                  <div className="flex items-center gap-2 text-xs font-bold text-teal">
                    <Users className="w-4 h-4" />
                    <span>Giảng viên trực tiếp (Lớp Hybrid)</span>
                  </div>
                  <p className="text-xs text-ink-secondary leading-relaxed">
                    Học trực tuyến cùng giảng viên (tối đa <span className="zim-num">8</span> học viên/lớp), được giao bài tập tuần, chấm chữa Writing & Speaking trực tiếp theo <span className="zim-num">4</span> tiêu chí và theo dõi chuyên cần.
                  </p>
                </div>

                <div className="p-4 rounded-lg bg-surface border border-edge space-y-2">
                  <div className="flex items-center gap-2 text-xs font-bold text-brand">
                    <ShieldCheck className="w-4 h-4" />
                    <span>Trợ lý Luyện tập AI 24/7</span>
                  </div>
                  <p className="text-xs text-ink-secondary leading-relaxed">
                    Truy cập kho câu hỏi kiểm định và học liệu IELTS tham chiếu <span className="zim-num">24/7</span> ngay trong khóa học, nhận gợi ý ôn tập theo Sổ tay lỗi sai cá nhân (phản hồi AI mang tính tham khảo học thuật).
                  </p>
                </div>
              </div>
            </section>
          </div>

          {/* Right Column (4 cols): Authoritative Dual Pricing & Order Ledger */}
          <aside className="lg:col-span-4">
            <div className="bg-surface-elevated rounded-xl p-6 border border-edge-strong shadow-xs space-y-5 sticky top-22">
              <h2 className="text-xl font-bold text-ink flex items-center gap-2">
                <CreditCard className="w-5 h-5 text-brand" />
                <span>Học phí & Đăng ký</span>
              </h2>

              {/* Unified Hybrid Mode */}
              <div className="space-y-2">
                <span className="block text-xs font-semibold text-ink-secondary">
                  Hình thức đào tạo
                </span>
                <div className="p-3 rounded-lg border border-brand bg-brand-soft text-ink">
                  <span className="block text-xs font-bold">Lớp Hybrid (Giảng viên + AI)</span>
                  <span className="text-xs text-ink-secondary">
                    Học trực tuyến tối đa <span className="zim-num">8</span> HV/lớp kết hợp luyện tập AI 24/7
                  </span>
                </div>
              </div>

              {/* Price Breakdown */}
              {(() => {
                const modeBasePrice = course?.base_price_hybrid;
                const syncedPricing = pricing && pricing.learning_mode === "HYBRID" ? pricing : null;
                const displayListed = syncedPricing?.original_base_price || syncedPricing?.original_price || modeBasePrice;
                const displayFinal = syncedPricing?.final_price ?? modeBasePrice;
                return (
                  <div className="p-4 rounded-lg bg-surface border border-edge space-y-2">
                    <div className="flex items-center justify-between text-xs text-ink-secondary">
                      <span>Học phí niêm yết:</span>
                      <span className="zim-num font-semibold text-ink line-through">
                        {displayListed ? `${displayListed.toLocaleString("vi-VN")} đ` : "Đang cập nhật"}
                      </span>
                    </div>

                    {syncedPricing?.discount_amount > 0 && (
                      <div className="flex items-center justify-between text-xs text-teal font-semibold">
                        <span>Ưu đãi ({syncedPricing.voucher_applied}):</span>
                        <span className="zim-num">-{syncedPricing.discount_amount.toLocaleString("vi-VN")} đ</span>
                      </div>
                    )}

                    <div className="pt-2 border-t border-edge flex items-baseline justify-between">
                      <span className="text-xs font-bold text-ink">
                        Tổng thanh toán{isCalculating ? " (đang tính...)" : ":"}
                      </span>
                      <span className="text-2xl zim-num font-bold text-brand">
                        {displayFinal ? `${displayFinal.toLocaleString("vi-VN")} đ` : "Đang tính..."}
                      </span>
                    </div>
                  </div>
                );
              })()}

              {/* Voucher Code Form */}
              <form onSubmit={handleApplyVoucher} className="space-y-1.5">
                <label
                  htmlFor="voucher-code-input"
                  className="block text-xs font-semibold text-ink-secondary"
                >
                  Mã ưu đãi học phí (Voucher)
                </label>
                <div className="flex gap-2">
                  <input
                    id="voucher-code-input"
                    type="text"
                    value={voucherCode}
                    onChange={(e) => setVoucherCode(e.target.value.toUpperCase())}
                    placeholder="VD: WELCOME10"
                    className="flex-1 min-w-0 px-3 py-2 rounded-lg bg-surface border border-edge-strong text-xs text-ink uppercase zim-num tracking-wider focus:outline-none focus:border-brand"
                  />
                  <ActionButton
                    type="submit"
                    variant="secondary"
                    size="sm"
                    loading={isCalculating}
                    loadingLabel="Đang tính"
                  >
                    Áp dụng
                  </ActionButton>
                </div>
                {voucherFeedback && (
                  <p
                    className={`text-xs font-semibold ${
                      pricing?.voucher_valid ? "text-teal" : "text-danger"
                    }`}
                  >
                    {voucherFeedback}
                  </p>
                )}
              </form>

              {/* Order Submission Form */}
              {!placedOrder ? (
                <form onSubmit={handleCreateOrder} className="pt-4 border-t border-edge space-y-3">
                  {orderError && (
                    <div
                      role="alert"
                      className="p-3 rounded-lg bg-danger-soft border border-edge-strong text-xs text-danger font-medium"
                    >
                      {orderError}
                    </div>
                  )}

                  <div>
                    <label
                      htmlFor="order-email"
                      className="block text-xs font-semibold text-ink mb-1"
                    >
                      Email nhận hướng dẫn học tập *
                    </label>
                    <input
                      id="order-email"
                      type="email"
                      required
                      value={contactEmail}
                      onChange={(e) => setContactEmail(e.target.value)}
                      placeholder="ban@email.com"
                      className="w-full px-3 py-2.5 rounded-lg bg-surface border border-edge-strong text-xs text-ink placeholder:text-ink-muted focus:outline-none focus:border-brand"
                    />
                  </div>

                  <div>
                    <label
                      htmlFor="order-phone"
                      className="block text-xs font-semibold text-ink mb-1"
                    >
                      Số điện thoại liên hệ *
                    </label>
                    <input
                      id="order-phone"
                      type="tel"
                      required
                      value={contactPhone}
                      onChange={(e) => setContactPhone(e.target.value)}
                      placeholder="0912345678"
                      className="w-full px-3 py-2.5 rounded-lg bg-surface border border-edge-strong text-xs text-ink placeholder:text-ink-muted focus:outline-none focus:border-brand"
                    />
                  </div>

                  <div>
                    <label
                      htmlFor="order-notes"
                      className="block text-xs font-semibold text-ink mb-1"
                    >
                      Ghi chú khung giờ mong muốn (Tùy chọn)
                    </label>
                    <input
                      id="order-notes"
                      type="text"
                      value={orderNotes}
                      onChange={(e) => setOrderNotes(e.target.value)}
                      placeholder="VD: Mong muốn học lớp tối 2-4-6..."
                      className="w-full px-3 py-2.5 rounded-lg bg-surface border border-edge-strong text-xs text-ink placeholder:text-ink-muted focus:outline-none focus:border-brand"
                    />
                  </div>

                  <ActionButton
                    type="submit"
                    variant="primary"
                    size="lg"
                    loading={isPlacingOrder}
                    loadingLabel="Đang tạo mã đơn hàng..."
                    className="w-full"
                  >
                    <span>Xác nhận đăng ký khóa học</span>
                    <ArrowRight className="w-4 h-4 zim-icon-shift" />
                  </ActionButton>
                </form>
              ) : (
                <div className="p-4 rounded-lg bg-teal-soft border border-edge-strong text-ink space-y-3">
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-2 text-teal font-bold text-xs">
                      <CheckCircle2 className="w-4 h-4" />
                      <span>ĐƠN HÀNG ĐÃ ĐƯỢC KHỞI TẠO</span>
                    </div>
                    <span className="px-2 py-0.5 rounded text-xs zim-num font-semibold bg-warm-soft text-warm border border-edge-strong">
                      {placedOrder.payment_status || "PENDING"}
                    </span>
                  </div>

                  <div className="text-xs space-y-1">
                    <p>
                      Mã đơn hàng:{" "}
                      <strong className="zim-num text-ink">{placedOrder.order_code}</strong>
                    </p>
                    <p>
                      Số tiền cần chuyển:{" "}
                      <strong className="zim-num text-brand">
                        {(placedOrder.amount_due || placedOrder.net_amount || placedOrder.final_price)?.toLocaleString(
                          "vi-VN"
                        )}{" "}
                        đ
                      </strong>
                    </p>
                  </div>

                  {placedOrder.payment_instructions && (
                    <div className="p-3 rounded-lg bg-surface-elevated border border-edge text-xs text-ink-secondary space-y-1.5">
                      <p className="font-bold text-ink">
                        Hướng dẫn chuyển khoản VietQR — Techcombank:
                      </p>
                      {placedOrder.payment_instructions.qr_url && (
                        <div className="flex justify-center py-2">
                          <img
                            src={placedOrder.payment_instructions.qr_url}
                            alt={`QR thanh toán ${placedOrder.order_code}`}
                            className="w-44 h-44 rounded-lg border border-edge bg-white object-contain p-1"
                          />
                        </div>
                      )}
                      <p>
                        Ngân hàng: <strong className="text-ink">{placedOrder.payment_instructions.bank_name || "Techcombank"}</strong>
                      </p>
                      <p>
                        Số TK: <strong className="zim-num text-ink">{placedOrder.payment_instructions.account_number}</strong>
                      </p>
                      <p>
                        Chủ TK: <strong className="text-ink">{placedOrder.payment_instructions.account_holder}</strong>
                      </p>
                      <p>
                        Nội dung:{" "}
                        <strong className="text-brand zim-num">
                          {placedOrder.payment_instructions.transfer_content}
                        </strong>
                      </p>
                      <div className="mt-2 p-2.5 rounded-md bg-warm-soft border border-edge text-xs text-warm">
                        Lưu ý minh bạch: Đơn hàng ở trạng thái <strong>PENDING (Đối soát thủ công / Sandbox)</strong> cho đến khi giao dịch được xác minh bởi bộ phận học vụ.
                      </div>
                    </div>
                  )}
                </div>
              )}
            </div>
          </aside>
        </div>
      </main>

      <Footer />
      <AIConsultationModal isOpen={chatbotOpen} onClose={() => setChatbotOpen(false)} />
    </div>
  );
}
