"use client";

import React, { useState, useEffect, Suspense } from "react";
import Link from "next/link";
import { useRouter, useSearchParams } from "next/navigation";
import { useAuth } from "@/context/AuthContext";
import { getSupabase } from "@/lib/supabase";
import { ThemeToggle } from "@/components/ThemeToggle";
import ActionButton from "@/components/ui/ActionButton";
import {
  Lock,
  Mail,
  ArrowRight,
  AlertCircle,
  CheckCircle2,
  Loader2,
  Eye,
  EyeOff,
  ShieldCheck,
  GraduationCap,
  Users,
} from "lucide-react";

function LoginForm() {
  const router = useRouter();
  const searchParams = useSearchParams();
  const redirectPath = searchParams.get("redirect") || "";
  const verifiedParam = searchParams.get("verified") === "1";
  const codeParam = searchParams.get("code") || "";
  const queryError = searchParams.get("error_description") || searchParams.get("error") || "";

  const { user, login } = useAuth();
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [rememberMe, setRememberMe] = useState(true);
  const [loading, setLoading] = useState(false);
  const [errorMsg, setErrorMsg] = useState("");
  const [infoMsg, setInfoMsg] = useState("");

  const isDev = process.env.NODE_ENV !== "production";

  useEffect(() => {
    let rawErr = queryError;
    if (!rawErr && typeof window !== "undefined" && window.location.hash) {
      const hashParams = new URLSearchParams(window.location.hash.replace(/^#/, ""));
      rawErr = hashParams.get("error_description") || hashParams.get("error") || "";
    }
    if (rawErr) {
      const lower = rawErr.toLowerCase();
      if (lower.includes("expired") || lower.includes("invalid")) {
        setErrorMsg(
          "Liên kết xác nhận email đã hết hạn hoặc đã được sử dụng. Nếu bạn đã bấm xác nhận trước đó, hãy đăng nhập ngay bên dưới."
        );
      } else {
        setErrorMsg(rawErr);
      }
      return;
    }

    if (codeParam) {
      let active = true;
      (async () => {
        try {
          const sb = getSupabase();
          const { error } = await sb.auth.exchangeCodeForSession(codeParam);
          if (!active) return;
          if (error) {
            setErrorMsg(
              "Liên kết xác nhận email đã hết hạn hoặc đã được sử dụng. Nếu bạn đã bấm xác nhận trước đó, hãy đăng nhập ngay bên dưới."
            );
          } else {
            setInfoMsg("Xác nhận email thành công! Đang chuyển vào Cổng Học viên...");
            router.push(redirectPath || "/portal/student");
          }
        } catch {
          if (active) {
            setInfoMsg("Email của bạn đã được xác nhận thành công! Bạn có thể đăng nhập ngay bên dưới.");
          }
        }
      })();
      return () => {
        active = false;
      };
    }

    if (verifiedParam) {
      setInfoMsg("Email của bạn đã được xác nhận thành công! Bạn có thể đăng nhập ngay bên dưới.");
    }
  }, [codeParam, queryError, verifiedParam, redirectPath, router]);

  useEffect(() => {
    if (!user) return;
    if (redirectPath) {
      router.push(redirectPath);
    } else if (user.role === "admin") {
      router.push("/portal/admin");
    } else if (user.role === "teacher") {
      router.push("/portal/teacher");
    } else {
      router.push("/portal/student");
    }
  }, [user, redirectPath, router]);

  const demoAccounts = [
    {
      category: "Quản trị",
      role: "admin",
      label: "Quản trị — Ban Quản trị ZIM WEB",
      email: "admin@zimweb.vn",
      pass: process.env.NEXT_PUBLIC_DEMO_ADMIN_PASSWORD || "",
      desc: "Quản lý lớp học, lịch giảng dạy và phân bổ học viên",
      icon: ShieldCheck,
    },
    {
      category: "Giảng viên",
      role: "teacher",
      label: "Giảng viên — Thầy Trần Gia Huy (Class A)",
      email: "teacher_a@zimweb.vn",
      pass: process.env.NEXT_PUBLIC_DEMO_TEACHER_PASSWORD || "",
      desc: "Phụ trách Lớp IELTS 5.5–6.5 Cohort A (T2-4-6)",
      icon: Users,
    },
    {
      category: "Giảng viên",
      role: "teacher",
      label: "Giảng viên — Cô Nguyễn Thu Trang (Class B)",
      email: "teacher_b@zimweb.vn",
      pass: process.env.NEXT_PUBLIC_DEMO_TEACHER_PASSWORD || "",
      desc: "Phụ trách Lớp IELTS 5.5–6.5 Cohort B (T3-5-CN)",
      icon: Users,
    },
    {
      category: "Học viên",
      role: "student",
      label: "Học viên — Nguyễn Minh Anh (Class A)",
      email: "student_a1@zimweb.vn",
      pass: process.env.NEXT_PUBLIC_DEMO_STUDENT_PASSWORD || "",
      desc: "Học viên Cohort A • Mục tiêu Band 6.5",
      icon: GraduationCap,
    },
    {
      category: "Học viên",
      role: "student",
      label: "Học viên — Trần Đức Minh (Class A)",
      email: "student_a2@zimweb.vn",
      pass: process.env.NEXT_PUBLIC_DEMO_STUDENT_PASSWORD || "",
      desc: "Học viên Cohort A • Mục tiêu Band 6.5",
      icon: GraduationCap,
    },
    {
      category: "Học viên",
      role: "student",
      label: "Học viên — Hoàng Ngọc Hà (Class B)",
      email: "student_b1@zimweb.vn",
      pass: process.env.NEXT_PUBLIC_DEMO_STUDENT_PASSWORD || "",
      desc: "Học viên Cohort B • Mục tiêu Band 6.5",
      icon: GraduationCap,
    },
  ];

  const handleSelectDemo = (demo: (typeof demoAccounts)[0]) => {
    setErrorMsg("");
    setEmail(demo.email);
    setPassword(demo.pass);
  };

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!email.trim() || !password) {
      setErrorMsg("Vui lòng nhập đầy đủ địa chỉ email và mật khẩu.");
      return;
    }

    setLoading(true);
    setErrorMsg("");

    try {
      const authenticatedUser = await login(email, password);

      if (redirectPath) {
        router.push(redirectPath);
      } else if (authenticatedUser.role === "admin") {
        router.push("/portal/admin");
      } else if (authenticatedUser.role === "teacher") {
        router.push("/portal/teacher");
      } else {
        router.push("/portal/student");
      }
    } catch (err: any) {
      setErrorMsg(err.message || "Đăng nhập thất bại. Vui lòng kiểm tra lại thông tin.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-canvas text-ink flex flex-col justify-center py-12 px-4 sm:px-6 lg:px-8 transition-colors motion-reduce:transition-none">
      <div className="fixed top-4 right-4 z-30">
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
          Đăng nhập hệ thống học tập
        </h1>
        <p className="mt-2 text-xs sm:text-sm text-ink-secondary">
          Truy cập Cổng Học viên, Giảng viên hoặc Quản trị vận hành
        </p>
      </div>

      <div className="mt-8 sm:mx-auto sm:w-full sm:max-w-md">
        <div className="bg-surface-elevated py-8 px-6 rounded-xl border border-edge-strong sm:px-10">
          {/* Email Verified Success Banner */}
          {infoMsg && (
            <div className="mb-6 p-4 rounded-lg bg-emerald-50 dark:bg-emerald-950/50 border border-emerald-200 dark:border-emerald-800 text-emerald-800 dark:text-emerald-200 flex items-start gap-3">
              <CheckCircle2 className="w-5 h-5 shrink-0 mt-0.5 text-emerald-600 dark:text-emerald-400" />
              <p className="text-xs sm:text-sm font-medium leading-relaxed">{infoMsg}</p>
            </div>
          )}

          {/* Error Banner */}
          {errorMsg && (
            <div className="mb-6 p-4 rounded-lg bg-danger-soft border border-edge-strong text-danger flex items-start gap-3">
              <AlertCircle className="w-5 h-5 shrink-0 mt-0.5" />
              <p className="text-xs sm:text-sm font-medium leading-relaxed">{errorMsg}</p>
            </div>
          )}

          <form onSubmit={handleLogin} className="space-y-4">
            {/* Email Field */}
            <div>
              <label
                htmlFor="login-email"
                className="block text-xs font-semibold text-ink mb-1.5"
              >
                Địa chỉ Email
              </label>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none">
                  <Mail className="w-4 h-4 text-ink-muted" />
                </div>
                <input
                  id="login-email"
                  type="email"
                  required
                  autoComplete="email"
                  value={email}
                  onChange={(e) => setEmail(e.target.value)}
                  placeholder="name@zimweb.vn"
                  className="block w-full pl-10 pr-3.5 py-2.5 bg-surface border border-edge-strong rounded-lg text-sm focus:border-brand outline-none transition-colors placeholder:text-ink-muted text-ink"
                />
              </div>
            </div>

            {/* Password Field */}
            <div>
              <div className="flex items-center justify-between mb-1.5">
                <label
                  htmlFor="login-password"
                  className="block text-xs font-semibold text-ink"
                >
                  Mật khẩu
                </label>
                <Link
                  href="/auth/reset-password"
                  className="zim-action text-xs font-semibold text-brand hover:text-brand-hover focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand rounded"
                >
                  Quên mật khẩu?
                </Link>
              </div>
              <div className="relative">
                <div className="absolute inset-y-0 left-0 pl-3.5 flex items-center pointer-events-none">
                  <Lock className="w-4 h-4 text-ink-muted" />
                </div>
                <input
                  id="login-password"
                  type={showPassword ? "text" : "password"}
                  required
                  autoComplete="current-password"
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

            {/* Remember Me */}
            <div className="flex items-center justify-between pt-1">
              <label className="flex items-center text-xs text-ink-secondary cursor-pointer select-none">
                <input
                  type="checkbox"
                  checked={rememberMe}
                  onChange={(e) => setRememberMe(e.target.checked)}
                  className="w-4 h-4 rounded text-brand border-edge-strong focus:ring-brand mr-2"
                />
                Ghi nhớ phiên đăng nhập
              </label>
            </div>

            {/* Submit Button */}
            <div className="pt-2">
              <ActionButton
                type="submit"
                variant="primary"
                size="lg"
                loading={loading}
                loadingLabel="Đang xác thực thông tin..."
                className="w-full"
              >
                <span>Đăng nhập ngay</span>
                <ArrowRight className="w-4 h-4 zim-icon-shift" />
              </ActionButton>
            </div>
          </form>

          {/* Development Demo Account Selector (Hidden in Production) */}
          {isDev && (
            <div className="mt-6 pt-5 border-t border-edge">
              <div className="flex items-center justify-between mb-2.5">
                <span className="text-xs font-semibold text-ink-secondary">
                  Tài khoản mẫu thử nghiệm (Chọn để điền)
                </span>
                <span className="text-xs text-teal font-semibold bg-teal-soft px-2 py-0.5 rounded border border-edge-strong">
                  Dev Only
                </span>
              </div>
              <p className="text-xs text-ink-muted mb-3 leading-relaxed">
                Chọn tài khoản bên dưới để điền sẵn thông tin xác thực qua Supabase Auth:
              </p>
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-2">
                {demoAccounts.map((d, idx) => {
                  const Icon = d.icon;
                  const isSelected = email === d.email;
                  return (
                    <button
                      key={idx}
                      type="button"
                      onClick={() => handleSelectDemo(d)}
                      className={`zim-action text-left p-2.5 rounded-lg border text-xs group flex items-start gap-2.5 cursor-pointer focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985] ${
                        isSelected
                          ? "border-brand bg-brand-soft"
                          : "border-edge bg-surface hover:border-edge-strong hover:bg-surface-subtle"
                      }`}
                    >
                      <div className="w-7 h-7 rounded-md bg-surface-elevated flex items-center justify-center shrink-0 border border-edge mt-0.5">
                        <Icon className="w-3.5 h-3.5 text-ink-secondary" />
                      </div>
                      <div className="min-w-0 flex-1">
                        <div className="font-bold text-ink truncate text-xs">
                          {d.label}
                        </div>
                        <div className="text-xs text-ink-muted truncate zim-num">
                          {d.email}
                        </div>
                      </div>
                    </button>
                  );
                })}
              </div>
            </div>
          )}

          {/* Registration link */}
          <div className="mt-6 text-center pt-4 border-t border-edge">
            <p className="text-xs text-ink-secondary">
              Chưa có tài khoản học tập?{" "}
              <Link
                href="/auth/register"
                className="zim-action font-bold text-brand hover:text-brand-hover focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand rounded"
              >
                Đăng ký thành viên mới (Tặng Voucher 10%)
              </Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function LoginPage() {
  return (
    <Suspense
      fallback={
        <div className="min-h-screen bg-canvas flex flex-col items-center justify-center p-6 text-center">
          <Loader2 className="w-8 h-8 text-brand animate-spin mb-3" />
          <p className="text-sm font-semibold text-ink">Đang tải biểu mẫu đăng nhập...</p>
        </div>
      }
    >
      <LoginForm />
    </Suspense>
  );
}
