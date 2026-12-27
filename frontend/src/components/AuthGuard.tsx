"use client";

import React from "react";
import { useAuth, UserRole } from "@/context/AuthContext";
import ActionButton from "@/components/ui/ActionButton";
import { ShieldAlert, Loader2, ArrowRight, LogIn } from "lucide-react";

interface AuthGuardProps {
  children: React.ReactNode;
  allowedRoles?: UserRole[];
}

export default function AuthGuard({ children, allowedRoles }: AuthGuardProps) {
  const { user, loading } = useAuth();

  if (loading) {
    return (
      <div className="min-h-screen bg-canvas flex flex-col items-center justify-center p-6 text-center transition-colors motion-reduce:transition-none">
        <Loader2 className="w-8 h-8 text-brand animate-spin mb-3" />
        <p className="text-sm font-semibold text-ink">Đang xác thực phiên làm việc...</p>
        <span className="text-xs text-ink-muted mt-1">Kiểm tra thông tin đăng nhập và quyền hạn</span>
      </div>
    );
  }

  // 1. Unauthenticated barrier
  if (!user) {
    return (
      <div className="min-h-screen bg-canvas flex flex-col items-center justify-center p-6 text-center transition-colors motion-reduce:transition-none">
        <div className="max-w-md w-full bg-surface-elevated p-8 rounded-xl border border-edge-strong shadow-sm space-y-5">
          <div className="w-12 h-12 bg-brand-soft rounded-xl border border-edge-strong flex items-center justify-center mx-auto text-brand">
            <LogIn className="w-6 h-6" />
          </div>
          <h1 className="text-xl font-bold text-ink">Yêu cầu đăng nhập</h1>
          <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">
            Bạn cần đăng nhập bằng tài khoản ZIM WEB để truy cập cổng làm việc này.
          </p>
          <div className="pt-2 flex flex-col gap-2.5">
            <ActionButton href="/auth/login" variant="primary" size="lg" className="w-full">
              <span>Đăng nhập ngay</span>
              <ArrowRight className="w-4 h-4 zim-icon-shift" />
            </ActionButton>
            <ActionButton href="/auth/register" variant="secondary" size="md" className="w-full">
              <span>Tạo tài khoản mới</span>
            </ActionButton>
          </div>
        </div>
      </div>
    );
  }

  // 2. Role-based privilege check
  if (allowedRoles && !allowedRoles.includes(user.role)) {
    const roleLabels: Record<UserRole, string> = {
      student: "Học viên",
      teacher: "Giảng viên",
      admin: "Quản trị viên",
    };

    const targetUrl =
      user.role === "admin"
        ? "/portal/admin"
        : user.role === "teacher"
        ? "/portal/teacher"
        : "/portal/student";

    return (
      <div className="min-h-screen bg-canvas flex flex-col items-center justify-center p-6 text-center transition-colors motion-reduce:transition-none">
        <div className="max-w-md w-full bg-surface-elevated p-8 rounded-xl border border-edge-strong shadow-sm space-y-5">
          <div className="w-12 h-12 bg-danger-soft rounded-xl border border-edge-strong flex items-center justify-center mx-auto text-danger">
            <ShieldAlert className="w-6 h-6" />
          </div>
          <h1 className="text-xl font-bold text-ink">Truy cập bị từ chối (403 Forbidden)</h1>
          <p className="text-xs sm:text-sm text-ink-secondary leading-relaxed">
            Tài khoản của bạn hiện mang vai trò <strong className="text-ink font-semibold">{roleLabels[user.role]}</strong>, không có thẩm quyền truy cập vào khu vực làm việc này.
          </p>
          <div className="pt-2">
            <ActionButton href={targetUrl} variant="primary" size="md">
              <span>Chuyển đến Cổng {roleLabels[user.role]} của bạn</span>
              <ArrowRight className="w-4 h-4 zim-icon-shift" />
            </ActionButton>
          </div>
        </div>
      </div>
    );
  }

  return <>{children}</>;
}
