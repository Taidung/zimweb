"use client";

import React from "react";
import { StatusBadge } from "@/components/ui/StatusBadge";
import type { PortalClassSummary } from "@/features/portals/types";

interface AdminClassCapacityCardProps {
  cls: PortalClassSummary;
  onViewRoster?: (classId: string) => void;
}

export function AdminClassCapacityCard({ cls, onViewRoster }: AdminClassCapacityCardProps) {
  const pct = Math.min(100, Math.round((cls.enrolled_count / Math.max(cls.max_students, 1)) * 100));
  const isFull = cls.enrolled_count >= cls.max_students;

  return (
    <div className="rounded-xl border border-slate-200 dark:border-slate-800 bg-white dark:bg-[#131922] p-5 space-y-3">
      <div className="flex items-start justify-between gap-3">
        <div>
          <h3 className="text-sm font-bold text-slate-900 dark:text-slate-100">{cls.name}</h3>
          <p className="text-xs text-slate-500 dark:text-slate-400">Mã lớp: {cls.code}</p>
        </div>
        <StatusBadge
          status={isFull ? `FULL (${cls.enrolled_count}/${cls.max_students})` : "ACTIVE"}
          variant={isFull ? "warning" : "success"}
          size="sm"
        />
      </div>

      <div className="space-y-1.5">
        <div className="flex items-center justify-between text-xs text-slate-600 dark:text-slate-300">
          <span>Sĩ số thực tế:</span>
          <span className="font-semibold">
            {cls.enrolled_count} / {cls.max_students} học viên ({pct}%)
          </span>
        </div>
        <div className="h-2 w-full rounded-full bg-slate-100 dark:bg-slate-800 overflow-hidden">
          <div
            className={`h-full rounded-full ${isFull ? "bg-amber-500" : "bg-emerald-500"}`}
            style={{ width: `${pct}%` }}
          />
        </div>
      </div>

      <div className="text-xs text-slate-600 dark:text-slate-300 flex items-center justify-between gap-2">
        <span>Kỹ năng giảng dạy:</span>
        <span className="font-semibold text-[#1E3A8A] dark:text-blue-400">
          {cls.skills_taught.join(" • ")}
        </span>
      </div>

      {onViewRoster && (
        <div className="pt-2 border-t border-slate-100 dark:border-slate-800 flex justify-end">
          <button
            type="button"
            onClick={() => onViewRoster(cls.id)}
            className="rounded-lg border border-slate-200 dark:border-slate-700 px-3 py-1.5 text-xs font-semibold text-slate-700 dark:text-slate-200 hover:bg-slate-50 dark:hover:bg-slate-800 transition-colors"
          >
            Xem danh sách lớp
          </button>
        </div>
      )}
    </div>
  );
}
