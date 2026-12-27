"use client";

import React from "react";
import { formatStatusLabel } from "@/lib/status-labels";

export type StatusVariant =
  | "success"
  | "warning"
  | "danger"
  | "info"
  | "neutral"
  | "purple";

interface StatusBadgeProps {
  status: string;
  variant?: StatusVariant;
  size?: "sm" | "md";
  dot?: boolean;
  className?: string;
}

export function StatusBadge({
  status,
  variant,
  size = "md",
  dot = true,
  className = "",
}: StatusBadgeProps) {
  // Infer variant if not explicitly provided
  const resolvedVariant: StatusVariant =
    variant ||
    (() => {
      const s = status.toUpperCase();
      if (
        s.includes("ACTIVE") ||
        s.includes("APPROV") ||
        s.includes("SUCCESS") ||
        s.includes("PRESENT") ||
        s.includes("GRADED") ||
        s.includes("REVIEWED") ||
        s.includes("COMPLETED") ||
        s.includes("VERIFIED")
      ) {
        return "success";
      }
      if (
        s.includes("PENDING") ||
        s.includes("PROPOSED") ||
        s.includes("LATE") ||
        s.includes("HOLD") ||
        s.includes("PROGRESS")
      ) {
        return "warning";
      }
      if (
        s.includes("REJECT") ||
        s.includes("DEACT") ||
        s.includes("ABSENT") ||
        s.includes("FAIL") ||
        s.includes("CRITICAL")
      ) {
        return "danger";
      }
      if (s.includes("SUBMITTED") || s.includes("STUDENT") || s.includes("NEW")) {
        return "info";
      }
      if (s.includes("TEACHER") || s.includes("AI") || s.includes("MODEL")) {
        return "purple";
      }
      return "neutral";
    })();

  const variantStyles: Record<StatusVariant, { bg: string; text: string; dot: string; border: string }> = {
    success: {
      bg: "bg-emerald-50 dark:bg-emerald-950/60",
      text: "text-emerald-700 dark:text-emerald-300",
      dot: "bg-emerald-500 dark:bg-emerald-400",
      border: "border-emerald-200 dark:border-emerald-800/80",
    },
    warning: {
      bg: "bg-amber-50 dark:bg-amber-950/60",
      text: "text-amber-800 dark:text-amber-300",
      dot: "bg-amber-500 dark:bg-amber-400",
      border: "border-amber-200 dark:border-amber-800/80",
    },
    danger: {
      bg: "bg-rose-50 dark:bg-rose-950/60",
      text: "text-rose-700 dark:text-rose-300",
      dot: "bg-rose-500 dark:bg-rose-400",
      border: "border-rose-200 dark:border-rose-800/80",
    },
    info: {
      bg: "bg-blue-50 dark:bg-blue-950/60",
      text: "text-blue-700 dark:text-blue-300",
      dot: "bg-blue-500 dark:bg-blue-400",
      border: "border-blue-200 dark:border-blue-800/80",
    },
    purple: {
      bg: "bg-purple-50 dark:bg-purple-950/60",
      text: "text-purple-700 dark:text-purple-300",
      dot: "bg-purple-500 dark:bg-purple-400",
      border: "border-purple-200 dark:border-purple-800/80",
    },
    neutral: {
      bg: "bg-slate-100 dark:bg-slate-800",
      text: "text-slate-700 dark:text-slate-300",
      dot: "bg-slate-400 dark:bg-slate-500",
      border: "border-slate-200 dark:border-slate-700",
    },
  };

  const current = variantStyles[resolvedVariant];
  const displayLabel = formatStatusLabel(status);
  const sizeStyles =
    size === "sm"
      ? "text-[11px] px-2 py-0.5 font-medium"
      : "text-xs px-2.5 py-0.5 font-medium";

  return (
    <span
      title={status}
      className={`inline-flex items-center gap-1.5 rounded-md border ${current.bg} ${current.text} ${current.border} ${sizeStyles} ${className} whitespace-nowrap`}
    >
      {dot && <span className={`w-1.5 h-1.5 rounded-full ${current.dot} shrink-0`} />}
      <span>{displayLabel}</span>
    </span>
  );
}
