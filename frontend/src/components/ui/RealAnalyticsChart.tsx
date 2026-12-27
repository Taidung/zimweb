"use client";

import React from "react";
import { AlertCircle, BarChart3, Clock, RefreshCw } from "lucide-react";

export interface AnalyticsBarItem {
  label: string;
  value: number | null;
  max?: number;
  provenance?: "TEACHER_GRADED" | "OBJECTIVE_KEY" | "AI_ESTIMATED" | "NOT_ASSESSED";
  unit?: string;
}

interface RealAnalyticsChartProps {
  title: string;
  subtitle?: string;
  dataScope?: "REAL_ONLY" | "REAL_AND_DEMO" | "DEMO";
  updatedAt?: string;
  loading?: boolean;
  error?: string | null;
  onRetry?: () => void;
  items: AnalyticsBarItem[];
}

export function RealAnalyticsChart({
  title,
  subtitle,
  dataScope = "REAL_ONLY",
  updatedAt,
  loading = false,
  error = null,
  onRetry,
  items,
}: RealAnalyticsChartProps) {
  const hasAnyData = items.some((i) => i.value !== null && i.provenance !== "NOT_ASSESSED");

  return (
    <div className="rounded-2xl bg-surface-elevated border border-edge-strong p-5 sm:p-6 shadow-sm space-y-4">
      <div className="flex flex-wrap items-start justify-between gap-3 border-b border-edge pb-3.5">
        <div className="space-y-0.5">
          <div className="flex items-center gap-2">
            <BarChart3 className="w-4 h-4 text-brand shrink-0" />
            <h3 className="text-base font-bold text-ink">{title}</h3>
          </div>
          {subtitle && <p className="text-xs text-ink-secondary">{subtitle}</p>}
        </div>

        <div className="flex items-center gap-2 flex-wrap">
          <span
            className={`text-[11px] font-semibold px-2.5 py-0.5 rounded-full border ${
              dataScope === "REAL_ONLY"
                ? "bg-emerald-50 dark:bg-emerald-950/50 text-emerald-700 dark:text-emerald-300 border-emerald-200 dark:border-emerald-800"
                : "bg-amber-50 dark:bg-amber-950/50 text-amber-700 dark:text-amber-300 border-amber-200 dark:border-amber-800"
            }`}
          >
            {dataScope === "REAL_ONLY" ? "Dữ liệu thật" : "Có dữ liệu DEMO"}
          </span>
          {updatedAt && (
            <span className="inline-flex items-center gap-1 text-[11px] text-ink-muted zim-num">
              <Clock className="w-3 h-3" />
              {updatedAt}
            </span>
          )}
        </div>
      </div>

      {loading ? (
        <div className="space-y-3 py-4 animate-pulse" aria-busy="true">
          {[1, 2, 3, 4].map((n) => (
            <div key={n} className="h-6 rounded-lg bg-surface-subtle" />
          ))}
        </div>
      ) : error ? (
        <div className="rounded-xl bg-danger-soft/40 border border-danger/30 p-4 flex items-center justify-between gap-3 text-xs text-danger">
          <span className="flex items-center gap-2">
            <AlertCircle className="w-4 h-4 shrink-0" />
            {error}
          </span>
          {onRetry && (
            <button
              type="button"
              onClick={onRetry}
              className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg bg-surface border border-edge text-ink font-semibold cursor-pointer"
            >
              <RefreshCw className="w-3 h-3" />
              Thử lại
            </button>
          )}
        </div>
      ) : !hasAnyData ? (
        <div className="rounded-xl bg-surface-subtle/70 border border-edge p-6 text-center space-y-1.5">
          <p className="text-sm font-semibold text-ink">Chưa đủ dữ liệu thống kê</p>
          <p className="text-xs text-ink-secondary">
            Biểu đồ chỉ hiển thị số liệu thực từ hệ thống sau khi có kết quả đánh giá hợp lệ.
          </p>
        </div>
      ) : (
        <div className="space-y-3.5">
          {items.map((item) => {
            const max = item.max || 9;
            const pct = item.value !== null ? Math.min(100, Math.max(0, (item.value / max) * 100)) : 0;
            return (
              <div key={item.label} className="space-y-1">
                <div className="flex items-center justify-between text-xs gap-2">
                  <div className="flex items-center gap-2 min-w-0">
                    <span className="font-bold text-ink truncate">{item.label}</span>
                    {item.provenance && (
                      <span className="text-[10px] font-semibold px-1.5 py-0.5 rounded bg-surface-subtle text-ink-muted border border-edge shrink-0">
                        {item.provenance}
                      </span>
                    )}
                  </div>
                  <span className="zim-num font-bold text-ink shrink-0">
                    {item.value !== null ? `${item.value}${item.unit ? ` ${item.unit}` : ""}` : "—"}
                  </span>
                </div>
                <div className="h-2.5 rounded-full bg-surface-subtle overflow-hidden border border-edge/60">
                  <div
                    className="h-full rounded-full bg-gradient-to-r from-[#2563EB] to-[#38BDF8] transition-all duration-500"
                    style={{ width: `${pct}%` }}
                  />
                </div>
              </div>
            );
          })}
        </div>
      )}
    </div>
  );
}
