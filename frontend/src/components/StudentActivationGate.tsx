"use client";

import React, { useCallback, useEffect, useState } from "react";
import Link from "next/link";
import { KeyRound, Lock, CheckCircle2, Sparkles, Users, RefreshCw, X, LogOut, Home } from "lucide-react";
import { apiRequest, ApiError } from "@/lib/api-client";
import { useAuth } from "@/context/AuthContext";

interface OpenClassOption {
  id?: string;
  code?: string;
  name?: string;
  remaining_seats?: number;
  max_students?: number;
  student_count?: number;
}

interface StudentActivationGateProps {
  children: React.ReactNode;
}

export default function StudentActivationGate({
  children,
}: StudentActivationGateProps) {
  const { user, logout } = useAuth();
  const [loading, setLoading] = useState(true);
  const [unlocked, setUnlocked] = useState(false);
  const [code, setCode] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [statusError, setStatusError] = useState<string | null>(null);
  const [submitting, setSubmitting] = useState(false);
  const [openClasses, setOpenClasses] = useState<OpenClassOption[]>([]);
  const [unlockedCourseId, setUnlockedCourseId] = useState<string | null>(null);
  const [showOpenClassesBanner, setShowOpenClassesBanner] = useState(true);

  const checkStatus = useCallback(async () => {
    setLoading(true);
    setStatusError(null);
    try {
      const data = await apiRequest<{
        unlocked?: boolean;
        course_id?: string | null;
      }>("/api/v1/student/activation/status", { method: "GET", timeoutMs: 25000 });
      setUnlocked(Boolean(data?.unlocked));
      setUnlockedCourseId(data?.course_id || null);
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        setStatusError(
          "Phiên đăng nhập chưa được xác thực hoặc đã hết hạn. Vui lòng đăng nhập lại hoặc thử kiểm tra lại."
        );
      } else if (err instanceof ApiError) {
        setStatusError(
          err.message || "Không thể kiểm tra trạng thái kích hoạt khóa học. Vui lòng thử lại."
        );
      } else {
        setStatusError("Không thể kết nối máy chủ để kiểm tra trạng thái kích hoạt.");
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    checkStatus();
  }, [checkStatus]);

  async function handleUnlock(e: React.FormEvent) {
    e.preventDefault();
    if (!code.trim()) return;
    setSubmitting(true);
    setError(null);
    try {
      const data = await apiRequest<{
        course_id?: string | null;
        open_classes?: OpenClassOption[];
      }>("/api/v1/student/activation/unlock", {
        method: "POST",
        body: JSON.stringify({ activation_code: code.trim() }),
      });
      setUnlocked(true);
      setUnlockedCourseId(data?.course_id || null);
      setOpenClasses(Array.isArray(data?.open_classes) ? data.open_classes : []);
      setShowOpenClassesBanner(true);
    } catch (err) {
      if (err instanceof ApiError) {
        setError(err.message || "Mã kích hoạt không hợp lệ.");
      } else {
        setError("Không thể kết nối máy chủ xác thực.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  if (loading) {
    return (
      <div className="p-8 text-center text-sm text-ink-secondary">
        Đang kiểm tra trạng thái kích hoạt khóa học...
      </div>
    );
  }

  if (!unlocked) {
    return (
      <div className="min-h-screen bg-canvas">
        <div className="border-b border-edge bg-surface px-4 sm:px-6 h-14 flex items-center justify-between">
          <Link href="/" className="flex items-center gap-2 text-sm font-extrabold text-ink">
            <span className="w-7 h-7 rounded-lg bg-[#9E1428] text-white flex items-center justify-center text-xs">Z</span>
            <span>ZIM ACADEMIC</span>
          </Link>
          <div className="flex items-center gap-3 text-xs">
            {user?.fullName && <span className="hidden sm:inline font-semibold text-ink">{user.fullName}</span>}
            <Link href="/" className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg border border-edge hover:bg-surface-elevated font-semibold text-ink-secondary">
              <Home className="w-3.5 h-3.5" /> Trang chủ
            </Link>
            <button
              type="button"
              onClick={() => logout()}
              className="inline-flex items-center gap-1 px-2.5 py-1.5 rounded-lg border border-edge hover:text-rose-600 font-semibold text-ink-secondary cursor-pointer"
            >
              <LogOut className="w-3.5 h-3.5" /> Đăng xuất
            </button>
          </div>
        </div>

        <div className="max-w-xl mx-auto my-10 bg-surface-elevated border border-edge-strong rounded-2xl p-6 sm:p-8 space-y-5 shadow-sm">
        <div className="flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-teal/15 text-teal flex items-center justify-center">
            <Lock className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-lg font-bold text-ink">
              Chào mừng đến Không gian Học viên ZIM
            </h2>
            <p className="text-xs text-ink-secondary">
              Nhập mã kích hoạt được Admin gửi qua Email sau khi thanh toán để mở khóa khóa học.
            </p>
          </div>
        </div>

        {statusError ? (
          <div className="rounded-xl border border-amber-500/40 bg-amber-500/10 p-4 space-y-3">
            <p className="text-xs font-medium text-ink">{statusError}</p>
            <div className="flex flex-wrap items-center gap-2">
              <button
                type="button"
                onClick={checkStatus}
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg border border-edge bg-surface text-xs font-semibold text-ink hover:bg-surface-elevated shrink-0 cursor-pointer"
              >
                <RefreshCw className="w-3.5 h-3.5" />
                Thử kiểm tra lại
              </button>
              <Link
                href="/auth/login"
                className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-brand-solid text-white text-xs font-semibold"
              >
                Đăng nhập lại
              </Link>
            </div>
          </div>
        ) : null}

        <form onSubmit={handleUnlock} className="space-y-3">
          <label className="block text-xs font-semibold text-ink">
            Mã kích hoạt khóa học (Email Activation Code)
          </label>
          <div className="flex gap-2">
            <div className="relative flex-1">
              <KeyRound className="w-4 h-4 text-ink-secondary absolute left-3 top-1/2 -translate-y-1/2" />
              <input
                type="text"
                value={code}
                onChange={(e) => setCode(e.target.value)}
                placeholder="Ví dụ: ZIM-ACT-8F2A1C"
                className="w-full pl-9 pr-3 py-2.5 text-sm rounded-xl border border-edge bg-surface text-ink focus:outline-none focus:ring-2 focus:ring-teal"
              />
            </div>
            <button
              type="submit"
              disabled={submitting || !code.trim()}
              className="px-4 py-2.5 rounded-xl bg-teal text-white text-sm font-semibold hover:opacity-90 disabled:opacity-50"
            >
              {submitting ? "Đang mở..." : "Mở khóa"}
            </button>
          </div>
          {error && <p className="text-xs text-red-500 font-medium">{error}</p>}
        </form>

        <div className="text-xs text-ink-secondary bg-surface rounded-xl p-3.5 border border-edge space-y-2">
          <div className="flex items-center gap-2 font-semibold text-ink">
            <Sparkles className="w-4 h-4 text-teal shrink-0" />
            <span>Quy trình 3 bước mở khóa Lớp học & Gia sư AI 1-1</span>
          </div>
          <ol className="list-decimal list-inside space-y-1 text-[11px] leading-relaxed">
            <li>
              <strong>Bước 1:</strong> Làm bài <strong>Placement Test 30 phút</strong> miễn phí nếu bạn chưa có điểm đầu vào.
            </li>
            <li>
              <strong>Bước 2:</strong> Chọn khóa học IELTS Hybrid phù hợp và hoàn tất đăng ký thanh toán.
            </li>
            <li>
              <strong>Bước 3:</strong> Nhập <strong>Mã kích hoạt</strong> được gửi qua Email vào ô phía trên để mở toàn bộ lớp học, giáo trình & Gia sư AI.
            </li>
          </ol>
        </div>

        <div className="pt-1 flex flex-wrap items-center gap-3 text-xs">
          <Link
            href="/courses"
            className="px-3.5 py-2 rounded-xl border border-edge bg-surface font-semibold text-ink hover:border-teal/50 transition-colors"
          >
            Khám phá khóa học
          </Link>
          <Link
            href="/placement"
            className="px-3.5 py-2 rounded-xl border border-edge bg-surface font-semibold text-ink hover:border-teal/50 transition-colors"
          >
            Làm bài test đầu vào
          </Link>
        </div>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      {openClasses.length > 0 && showOpenClassesBanner && (
        <div className="bg-surface-elevated border border-teal/40 rounded-xl p-4 space-y-2">
          <div className="flex items-center justify-between gap-2">
            <div className="flex items-center gap-2 text-sm font-bold text-ink">
              <CheckCircle2 className="w-4 h-4 text-teal" />
              <span>Đã mở khóa khóa học IELTS thành công — Các lớp trống đang chờ xếp chỗ:</span>
            </div>
            <button
              type="button"
              onClick={() => setShowOpenClassesBanner(false)}
              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium text-ink-secondary hover:text-ink hover:bg-surface"
              aria-label="Đóng thông báo lớp trống"
            >
              <X className="w-3.5 h-3.5" />
              Đóng
            </button>
          </div>
          <div className="grid sm:grid-cols-2 gap-2 pt-1">
            {openClasses.map((cls, idx) => (
              <div
                key={cls.id || cls.code || idx}
                className="text-xs p-2.5 rounded-lg bg-surface border border-edge flex items-center justify-between"
              >
                <span className="font-semibold text-ink">{cls.code || cls.name}</span>
                <span className="text-teal font-medium flex items-center gap-1">
                  <Users className="w-3.5 h-3.5" />
                  Còn {cls.remaining_seats ?? (cls.max_students ?? 8) - (cls.student_count ?? 0)} chỗ
                </span>
              </div>
            ))}
          </div>
        </div>
      )}
      {children}
    </div>
  );
}
