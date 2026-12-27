"use client";

import React, { useState } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { useGuestConversion } from "@/context/GuestConversionContext";
import { ThemeToggle } from "@/components/ThemeToggle";
import ActionButton from "@/components/ui/ActionButton";
import {
  Lock,
  Mail,
  User,
  Phone,
  ArrowRight,
  AlertCircle,
  CheckCircle2,
  Gift,
  Eye,
  EyeOff,
  FileCheck,
} from "lucide-react";

function RegisterPageContent() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const claimToken = searchParams.get("claim_token") || "";

  const { register, resendVerificationEmail } = useAuth();
  const { markRegistered } = useGuestConversion();

  const [fullName, setFullName] = useState("");
  const [email, setEmail] = useState("");
  const [phone, setPhone] = useState("");
  const [password, setPassword] = useState("");
  const [confirmPassword, setConfirmPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [showConfirmPassword, setShowConfirmPassword] = useState(false);
  const [agreeTerms, setAgreeTerms] = useState(false);

  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [voucherIssued, setVoucherIssued] = useState<any>(null);
  const [placementClaimed, setPlacementClaimed] = useState<any>(null);
  const [emailVerificationRequired, setEmailVerificationRequired] = useState(false);
  const [resendCooldown, setResendCooldown] = useState(0);
  const [resendMessage, setResendMessage] = useState("");
  const [success, setSuccess] = useState(false);
  const [legalDoc, setLegalDoc] = useState<"terms" | "privacy" | null>(null);

  React.useEffect(() => {
    if (resendCooldown <= 0) return;
    const t = setTimeout(() => setResendCooldown((c) => c - 1), 1000);
    return () => clearTimeout(t);
  }, [resendCooldown]);

  const handleResend = async () => {
    if (resendCooldown > 0 || !email.trim()) return;
    setResendMessage("");
    try {
      await resendVerificationEmail(email);
      setResendCooldown(60);
      setResendMessage("Đã gửi lại email xác minh. Vui lòng kiểm tra hộp thư đến hoặc thư mục Spam.");
    } catch (err: any) {
      setResendMessage(err.message || "Không thể gửi lại email xác minh.");
    }
  };

  const handleRegister = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrorMsg("");

    if (!fullName.trim() || !email.trim() || !password) {
      setErrorMsg("Vui lòng điền đầy đủ họ và tên, địa chỉ email và mật khẩu.");
      return;
    }

    if (password.length < 6) {
      setErrorMsg("Mật khẩu phải có độ dài tối thiểu từ 6 ký tự.");
      return;
    }

    if (password !== confirmPassword) {
      setErrorMsg("Mật khẩu xác nhận không trùng khớp.");
      return;
    }

    if (!agreeTerms) {
      setErrorMsg("Vui lòng đồng ý với Điều khoản dịch vụ và Chính sách bảo mật để tiếp tục.");
      return;
    }

    setLoading(true);

    try {
      const res = await register(email, password, fullName, phone, claimToken);
      markRegistered();
      setVoucherIssued(res.voucher);
      setPlacementClaimed(res.claimedPlacement);
      setEmailVerificationRequired(res.emailVerificationRequired);
      setSuccess(true);
      setLoading(false);

      if (!res.emailVerificationRequired) {
        setTimeout(() => {
          router.push("/portal/student");
        }, 2500);
      } else {
        setResendCooldown(60);
      }
    } catch (err: any) {
      setErrorMsg(err.message || "Đăng ký không thành công. Vui lòng kiểm tra lại thông tin.");
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col justify-center py-12 px-4 sm:px-6 lg:px-8 relative transition-colors motion-reduce:transition-none">
      <div className="absolute top-4 right-4 sm:top-6 sm:right-6">
        <ThemeToggle />
      </div>

      {/* Brand Header */}
      <div className="sm:mx-auto sm:w-full sm:max-w-md text-center">
        <Link
          href="/"
          className="zim-action inline-flex items-center space-x-2.5 rounded-lg focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985]"
        >
          <div className="w-10 h-10 rounded-lg bg-brand-solid flex items-center justify-center text-brand-fg font-bold text-lg tracking-tight">
            Z
          </div>
          <span className="font-bold text-xl text-ink tracking-tight">
            ZIM <span className="text-sm font-semibold tracking-[0.06em] text-brand">ACADEMIC</span>
          </span>
        </Link>
        <h1 className="mt-5 text-2xl sm:text-3xl font-bold text-ink tracking-[-0.02em]">
          Đăng ký tài khoản học tập
        </h1>
        <p className="mt-2 text-xs sm:text-sm text-ink-secondary">
          Bắt đầu lộ trình IELTS cá nhân hóa kết hợp AI và giảng viên chuyên môn
        </p>
      </div>

      <div className="mt-8 sm:mx-auto sm:w-full sm:max-w-md">
        <div className="bg-surface-elevated py-8 px-6 rounded-xl border border-edge-strong sm:px-10">
          {/* Diagnostic Placement Link Banner */}
          {claimToken && (
            <div className="mb-5 p-3.5 rounded-lg bg-brand-soft border border-edge-strong text-ink flex items-start gap-2.5">
              <FileCheck className="w-5 h-5 text-brand shrink-0 mt-0.5" />
              <div>
                <span className="text-xs font-bold text-brand block">
                  Liên kết kết quả kiểm tra
                </span>
                <p className="text-xs text-ink-secondary mt-0.5">
                  Kết quả bài kiểm tra chẩn đoán <span className="zim-num">30</span> phút sẽ được tự động lưu vào học bạ ngay khi bạn đăng ký.
                </p>
              </div>
            </div>
          )}

          {/* Welcome Voucher Promotion Banner */}
          <div className="mb-6 p-4 rounded-lg bg-surface border border-edge text-ink flex items-start gap-3">
            <Gift className="w-5 h-5 text-teal shrink-0 mt-0.5" />
            <div>
              <span className="text-xs font-bold text-teal block">
                Ưu đãi Thành viên Mới
              </span>
              <p className="text-xs text-ink-secondary mt-0.5 leading-relaxed">
                Kích hoạt <strong>Voucher giảm <span className="zim-num">10%</span></strong> học phí (hiệu lực <span className="zim-num">7</span> ngày, một lần sử dụng sau khi đăng ký thành công).
              </p>
            </div>
          </div>

          {/* Success Banner */}
          {success && (
            <div className="mb-6 p-4 rounded-lg bg-teal-soft border border-edge-strong text-ink space-y-2">
              <div className="flex items-center gap-2 text-teal">
                <CheckCircle2 className="w-5 h-5" />
                <span className="text-sm font-bold">Đăng ký tài khoản thành công!</span>
              </div>
              {voucherIssued && (
                <div className="text-xs bg-surface-elevated p-2.5 rounded-lg border border-edge zim-num text-ink">
                  Mã Voucher: <strong>{voucherIssued.code}</strong> (Giảm {voucherIssued.discount_percent}%)
                </div>
              )}
              {placementClaimed && (
                <div className="text-xs bg-brand-soft p-2.5 rounded-lg border border-edge-strong text-brand flex items-center gap-1.5">
                  <FileCheck className="w-3.5 h-3.5" />
                  <span>Đã liên kết bài kiểm tra chẩn đoán vào học bạ học viên!</span>
                </div>
              )}
              {emailVerificationRequired ? (
                <div className="space-y-2.5 pt-1">
                  <p className="text-xs text-ink-secondary leading-relaxed">
                    Vui lòng kiểm tra hộp thư <strong className="text-ink">{email}</strong> và bấm liên kết xác minh để kích hoạt đăng nhập.
                  </p>
                  <div className="flex flex-wrap items-center gap-2">
                    <ActionButton
                      variant="primary"
                      size="sm"
                      onClick={handleResend}
                      disabled={resendCooldown > 0}
                    >
                      {resendCooldown > 0 ? `Gửi lại sau ${resendCooldown}s` : "Gửi lại email xác minh"}
                    </ActionButton>
                    <ActionButton href="/auth/login" variant="secondary" size="sm">
                      Đến trang Đăng nhập
                    </ActionButton>
                  </div>
                  {resendMessage && (
                    <p className="text-xs text-teal font-medium">{resendMessage}</p>
                  )}
                </div>
              ) : (
                <p className="text-xs text-ink-secondary">
                  Đang chuyển hướng đến Không gian Học viên...
                </p>
              )}
            </div>
          )}

          {/* Error Banner */}
          {errorMsg && (
            <div className="mb-6 p-4 rounded-lg bg-danger-soft border border-edge-strong text-danger flex items-start gap-3">
              <AlertCircle className="w-5 h-5 shrink-0 mt-0.5" />
              <p className="text-xs sm:text-sm font-medium leading-relaxed">{errorMsg}</p>
            </div>
          )}

          {!success && (
            <form onSubmit={handleRegister} className="space-y-4">
              {/* Full Name */}
              <div>
                <label htmlFor="reg-fullname" className="block text-xs font-semibold text-ink mb-1.5">
                  Họ và tên học viên
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none">
                    <User className="w-4 h-4 text-ink-muted" />
                  </div>
                  <input
                    id="reg-fullname"
                    type="text"
                    required
                    value={fullName}
                    onChange={(e) => setFullName(e.target.value)}
                    placeholder="Nguyễn Văn A"
                    className="block w-full pl-10 pr-3.5 py-2.5 bg-surface border border-edge-strong rounded-lg text-sm focus:border-brand outline-none transition-colors placeholder:text-ink-muted text-ink"
                  />
                </div>
              </div>

              {/* Email */}
              <div>
                <label htmlFor="reg-email" className="block text-xs font-semibold text-ink mb-1.5">
                  Địa chỉ Email
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none">
                    <Mail className="w-4 h-4 text-ink-muted" />
                  </div>
                  <input
                    id="reg-email"
                    type="email"
                    required
                    autoComplete="email"
                    value={email}
                    onChange={(e) => setEmail(e.target.value)}
                    placeholder="name@gmail.com"
                    className="block w-full pl-10 pr-3.5 py-2.5 bg-surface border border-edge-strong rounded-lg text-sm focus:border-brand outline-none transition-colors placeholder:text-ink-muted text-ink"
                  />
                </div>
              </div>

              {/* Phone */}
              <div>
                <label htmlFor="reg-phone" className="block text-xs font-semibold text-ink mb-1.5">
                  Số điện thoại liên hệ (Tùy chọn)
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none">
                    <Phone className="w-4 h-4 text-ink-muted" />
                  </div>
                  <input
                    id="reg-phone"
                    type="tel"
                    value={phone}
                    onChange={(e) => setPhone(e.target.value)}
                    placeholder="0912 345 678"
                    className="block w-full pl-10 pr-3.5 py-2.5 bg-surface border border-edge-strong rounded-lg text-sm focus:border-brand outline-none transition-colors placeholder:text-ink-muted text-ink"
                  />
                </div>
              </div>

              {/* Password */}
              <div>
                <label htmlFor="reg-password" className="block text-xs font-semibold text-ink mb-1.5">
                  Mật khẩu (Tối thiểu 6 ký tự)
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none">
                    <Lock className="w-4 h-4 text-ink-muted" />
                  </div>
                  <input
                    id="reg-password"
                    type={showPassword ? "text" : "password"}
                    required
                    autoComplete="new-password"
                    value={password}
                    onChange={(e) => setPassword(e.target.value)}
                    placeholder="••••••••"
                    className="block w-full pl-10 pr-10 py-2.5 bg-surface border border-edge-strong rounded-lg text-sm focus:border-brand outline-none transition-colors placeholder:text-ink-muted text-ink"
                  />
                  <button
                    type="button"
                    onClick={() => setShowPassword(!showPassword)}
                    className="zim-action absolute inset-y-0 right-0 pr-3 flex items-center text-ink-muted hover:text-ink cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-[-2px] focus-visible:outline-brand"
                    aria-label={showPassword ? "Ẩn mật khẩu" : "Hiện mật khẩu"}
                  >
                    {showPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
              </div>

              {/* Confirm Password */}
              <div>
                <label htmlFor="reg-confirm-password" className="block text-xs font-semibold text-ink mb-1.5">
                  Xác nhận lại mật khẩu
                </label>
                <div className="relative">
                  <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none">
                    <Lock className="w-4 h-4 text-ink-muted" />
                  </div>
                  <input
                    id="reg-confirm-password"
                    type={showConfirmPassword ? "text" : "password"}
                    required
                    autoComplete="new-password"
                    value={confirmPassword}
                    onChange={(e) => setConfirmPassword(e.target.value)}
                    placeholder="••••••••"
                    className="block w-full pl-10 pr-10 py-2.5 bg-surface border border-edge-strong rounded-lg text-sm focus:border-brand outline-none transition-colors placeholder:text-ink-muted text-ink"
                  />
                  <button
                    type="button"
                    onClick={() => setShowConfirmPassword(!showConfirmPassword)}
                    className="zim-action absolute inset-y-0 right-0 pr-3 flex items-center text-ink-muted hover:text-ink cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-[-2px] focus-visible:outline-brand"
                    aria-label={showConfirmPassword ? "Ẩn mật khẩu" : "Hiện mật khẩu"}
                  >
                    {showConfirmPassword ? <EyeOff className="w-4 h-4" /> : <Eye className="w-4 h-4" />}
                  </button>
                </div>
              </div>

              {/* Terms Agreement Checkbox */}
              <div className="pt-1">
                <label className="flex items-start text-xs text-ink-secondary cursor-pointer select-none">
                  <input
                    type="checkbox"
                    required
                    checked={agreeTerms}
                    onChange={(e) => setAgreeTerms(e.target.checked)}
                    className="w-4 h-4 rounded text-brand border-edge-strong focus:ring-brand mr-2 mt-0.5 shrink-0"
                  />
                  <span>
                    Tôi đồng ý với{" "}
                    <button
                      type="button"
                      onClick={(e) => {
                        e.preventDefault();
                        setLegalDoc("terms");
                      }}
                      className="zim-action text-brand hover:underline font-semibold cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand rounded"
                    >
                      Điều khoản dịch vụ
                    </button>{" "}
                    và{" "}
                    <button
                      type="button"
                      onClick={(e) => {
                        e.preventDefault();
                        setLegalDoc("privacy");
                      }}
                      className="zim-action text-brand hover:underline font-semibold cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand rounded"
                    >
                      Chính sách bảo mật
                    </button>{" "}
                    của ZIM WEB.
                  </span>
                </label>
              </div>

              {/* Submit Button */}
              <div className="pt-2">
                <ActionButton
                  type="submit"
                  variant="primary"
                  size="lg"
                  loading={loading}
                  loadingLabel="Đang khởi tạo tài khoản & liên kết học bạ..."
                  className="w-full"
                >
                  <span>Tạo tài khoản & Nhận Voucher 10%</span>
                  <ArrowRight className="w-4 h-4 zim-icon-shift" />
                </ActionButton>
              </div>
            </form>
          )}

          {/* Login Link */}
          <div className="mt-6 text-center pt-4 border-t border-edge">
            <p className="text-xs text-ink-secondary">
              Đã có tài khoản học tập?{" "}
              <Link
                href="/auth/login"
                className="zim-action font-bold text-brand hover:text-brand-hover focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand rounded"
              >
                Đăng nhập ngay
              </Link>
            </p>
          </div>
        </div>
      </div>

      {legalDoc && (
        <div
          role="dialog"
          aria-modal="true"
          aria-label={legalDoc === "terms" ? "Điều khoản dịch vụ ZIM WEB" : "Chính sách bảo mật ZIM WEB"}
          className="zim-modal-backdrop fixed inset-0 z-50 flex items-center justify-center p-4 bg-footer/65 backdrop-blur-xs"
        >
          <div className="zim-modal-panel max-w-lg w-full bg-surface-elevated rounded-xl border border-edge-strong shadow-2xl p-6 space-y-4">
            <h3 className="text-base font-bold text-ink">
              {legalDoc === "terms" ? "Điều khoản dịch vụ ZIM WEB" : "Chính sách bảo mật ZIM WEB"}
            </h3>
            <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">
              {legalDoc === "terms"
                ? "Tài khoản học viên ZIM WEB được sử dụng cho mục đích học tập, làm bài kiểm tra đầu vào, theo dõi lộ trình 4 kỹ năng IELTS và tương tác cùng Giảng viên / Trợ lý AI. Mọi kết quả đánh giá AI mang tính tham khảo hỗ trợ trước khi Giảng viên phê duyệt chính thức."
                : "ZIM WEB bảo vệ thông tin cá nhân, bài làm IELTS và dữ liệu ghi âm Speaking theo nguyên tắc phân quyền RLS (Row Level Security). Bản ghi âm Speaking chỉ được thu thập khi bạn chủ động cấp quyền Microphone và có thể thu hồi bất kỳ lúc nào."}
            </p>
            <div className="flex justify-end">
              <ActionButton variant="primary" size="sm" onClick={() => setLegalDoc(null)}>
                Đã hiểu
              </ActionButton>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}

export default function RegisterPage() {
  return (
    <React.Suspense
      fallback={
        <div className="min-h-screen bg-canvas flex items-center justify-center p-6 text-center">
          <div className="space-y-4">
            <div className="w-10 h-10 border-3 border-brand border-t-transparent rounded-full animate-spin mx-auto" />
            <p className="text-sm font-bold text-ink">Đang chuẩn bị trang đăng ký...</p>
          </div>
        </div>
      }
    >
      <RegisterPageContent />
    </React.Suspense>
  );
}
