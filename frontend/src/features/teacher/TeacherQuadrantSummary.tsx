"use client";

import React from "react";

export interface TeacherQuadrantItem {
  label: string;
  count: number;
  highlightStudent: string;
  note: string;
  tone: "emerald" | "amber" | "rose" | "blue";
}

export function TeacherQuadrantSummary({ items }: { items: TeacherQuadrantItem[] }) {
  const toneClasses: Record<TeacherQuadrantItem["tone"], string> = {
    emerald: "border-emerald-200 dark:border-emerald-900 bg-emerald-50/50 dark:bg-emerald-950/30 text-emerald-800 dark:text-emerald-300",
    amber: "border-amber-200 dark:border-amber-900 bg-amber-50/50 dark:bg-amber-950/30 text-amber-800 dark:text-amber-300",
    rose: "border-rose-200 dark:border-rose-900 bg-rose-50/50 dark:bg-rose-950/30 text-rose-800 dark:text-rose-300",
    blue: "border-blue-200 dark:border-blue-900 bg-blue-50/50 dark:bg-blue-950/30 text-blue-800 dark:text-blue-300",
  };

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-3">
      {items.map((item) => (
        <div
          key={item.label}
          className={`rounded-xl border p-4 space-y-1.5 ${toneClasses[item.tone]}`}
        >
          <p className="text-[11px] font-bold uppercase tracking-wider">
            {item.label} ({item.count})
          </p>
          <p className="text-sm font-bold text-slate-900 dark:text-slate-100">{item.highlightStudent}</p>
          <p className="text-xs text-slate-600 dark:text-slate-400 leading-snug">{item.note}</p>
        </div>
      ))}
    </div>
  );
}
