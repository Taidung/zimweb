"use client";

import React from "react";
import { LucideIcon, TrendingUp, TrendingDown } from "lucide-react";

interface StatCardProps {
  title: string;
  value: string | number;
  subtitle?: string;
  icon?: LucideIcon;
  trend?: {
    value: string;
    isPositive?: boolean;
    label?: string;
  };
  accentColor?: "blue" | "emerald" | "purple" | "amber" | "rose" | "slate";
  className?: string;
}

export function StatCard({
  title,
  value,
  subtitle,
  icon: Icon,
  trend,
  accentColor = "blue",
  className = "",
}: StatCardProps) {
  const colorMap = {
    blue: {
      iconBg: "bg-blue-50 dark:bg-blue-950/60 text-blue-600 dark:text-blue-400 border-blue-100 dark:border-blue-800/70",
      valueColor: "text-slate-900 dark:text-slate-50",
      borderTop: "border-t-blue-500",
    },
    emerald: {
      iconBg: "bg-emerald-50 dark:bg-emerald-950/60 text-emerald-600 dark:text-emerald-400 border-emerald-100 dark:border-emerald-800/70",
      valueColor: "text-slate-900 dark:text-slate-50",
      borderTop: "border-t-emerald-500",
    },
    purple: {
      iconBg: "bg-purple-50 dark:bg-purple-950/60 text-purple-600 dark:text-purple-400 border-purple-100 dark:border-purple-800/70",
      valueColor: "text-slate-900 dark:text-slate-50",
      borderTop: "border-t-purple-500",
    },
    amber: {
      iconBg: "bg-amber-50 dark:bg-amber-950/60 text-amber-600 dark:text-amber-400 border-amber-100 dark:border-amber-800/70",
      valueColor: "text-slate-900 dark:text-slate-50",
      borderTop: "border-t-amber-500",
    },
    rose: {
      iconBg: "bg-rose-50 dark:bg-rose-950/60 text-rose-600 dark:text-rose-400 border-rose-100 dark:border-rose-800/70",
      valueColor: "text-slate-900 dark:text-slate-50",
      borderTop: "border-t-rose-500",
    },
    slate: {
      iconBg: "bg-slate-100 dark:bg-slate-800 text-slate-700 dark:text-slate-300 border-slate-200 dark:border-slate-700",
      valueColor: "text-slate-900 dark:text-slate-50",
      borderTop: "border-t-slate-500",
    },
  };

  const scheme = colorMap[accentColor];

  return (
    <div
      className={`bg-white dark:bg-[#131c2e] rounded-xl border border-slate-200 dark:border-slate-800 p-4 sm:p-5 shadow-xs hover:shadow-sm transition-all flex flex-col justify-between ${className}`}
    >
      <div className="flex items-start justify-between gap-3">
        <div className="space-y-1">
          <span className="text-[11px] font-semibold text-slate-500 dark:text-slate-400 uppercase tracking-wider block">
            {title}
          </span>
          <div
            className={`${
              String(value).length > 10 ? "text-lg sm:text-xl leading-snug" : "text-2xl sm:text-3xl"
            } font-extrabold ${scheme.valueColor} tracking-tight`}
          >
            {value}
          </div>
        </div>

        {Icon && (
          <div className={`w-10 h-10 rounded-xl border flex items-center justify-center shrink-0 ${scheme.iconBg}`}>
            <Icon className="w-5 h-5" />
          </div>
        )}
      </div>

      {(subtitle || trend) && (
        <div className="pt-3 mt-3 border-t border-slate-100 dark:border-slate-800 flex items-center justify-between gap-2 text-xs text-slate-500 dark:text-slate-400">
          {subtitle && <span className="leading-snug min-w-0">{subtitle}</span>}
          {trend && (
            <span
              className={`inline-flex items-center gap-1 font-semibold ${
                trend.isPositive ? "text-emerald-600 dark:text-emerald-400" : "text-rose-600 dark:text-rose-400"
              }`}
            >
              {trend.isPositive ? (
                <TrendingUp className="w-3.5 h-3.5" />
              ) : (
                <TrendingDown className="w-3.5 h-3.5" />
              )}
              {trend.value}
              {trend.label && <span className="text-slate-400 dark:text-slate-500 font-normal">({trend.label})</span>}
            </span>
          )}
        </div>
      )}
    </div>
  );
}
