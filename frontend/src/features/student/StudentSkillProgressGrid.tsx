"use client";

import React from "react";

export interface SkillProgressItem {
  skill: "Listening" | "Reading" | "Writing" | "Speaking";
  currentBand: number | null;
  entryBand: number | null;
  provenanceNote?: string;
}

export function StudentSkillProgressGrid({ skills }: { skills: SkillProgressItem[] }) {
  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {skills.map((s) => {
        const delta =
          s.currentBand !== null && s.entryBand !== null
            ? Number((s.currentBand - s.entryBand).toFixed(1))
            : null;
        return (
          <div
            key={s.skill}
            className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#131922] p-4 space-y-2"
          >
            <span className="text-[11px] font-bold uppercase tracking-wider text-slate-500 dark:text-slate-400">
              {s.skill}
            </span>
            <div className="text-2xl font-extrabold text-slate-900 dark:text-slate-100">
              {s.currentBand !== null ? `Band ${s.currentBand.toFixed(1)}` : "Chưa đánh giá"}
            </div>
            <div className="flex items-center justify-between text-xs text-slate-500 dark:text-slate-400 pt-2 border-t border-slate-100 dark:border-slate-800">
              <span>{s.entryBand !== null ? `Đầu vào: ${s.entryBand.toFixed(1)}` : s.provenanceNote || "Cần thêm dữ liệu"}</span>
              {delta !== null && (
                <span className={delta >= 0 ? "text-emerald-600 font-semibold" : "text-rose-600 font-semibold"}>
                  {delta >= 0 ? `+${delta.toFixed(1)}` : delta.toFixed(1)}
                </span>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}
