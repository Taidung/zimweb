"use client";

import React from "react";
import { AlertTriangle } from "lucide-react";

interface DegradedPersistenceBannerProps {
  visible: boolean;
  message?: string;
  onRetry?: () => void;
}

export function DegradedPersistenceBanner({
  visible,
  message = "Kết nối cơ sở dữ liệu đang gián đoạn (503). Dữ liệu thay đổi chưa được lưu — vui lòng thử lại sau.",
  onRetry,
}: DegradedPersistenceBannerProps) {
  if (!visible) return null;

  return (
    <div
      role="alert"
      className="flex items-start justify-between gap-3 rounded-lg border border-amber-300 dark:border-amber-800 bg-amber-50 dark:bg-amber-950/50 px-4 py-3 text-xs text-amber-900 dark:text-amber-200"
    >
      <div className="flex items-start gap-2.5">
        <AlertTriangle className="w-4 h-4 shrink-0 mt-0.5 text-amber-600 dark:text-amber-400" />
        <p className="leading-relaxed font-medium">{message}</p>
      </div>
      {onRetry && (
        <button
          type="button"
          onClick={onRetry}
          className="shrink-0 rounded-md border border-amber-400/70 dark:border-amber-700 bg-white dark:bg-amber-900/40 px-2.5 py-1 text-[11px] font-semibold text-amber-900 dark:text-amber-100 hover:bg-amber-100 dark:hover:bg-amber-900/70 transition-colors"
        >
          Thử lại
        </button>
      )}
    </div>
  );
}
