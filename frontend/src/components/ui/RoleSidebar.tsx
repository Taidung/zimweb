"use client";

import React from "react";
import Link from "next/link";
import { LucideIcon, ChevronLeft, ChevronRight } from "lucide-react";

const BADGE_VARIANT_CLASSES: Record<NonNullable<NavItem["badgeVariant"]>, string> = {
  blue: "bg-blue-100/90 dark:bg-blue-950/60 text-blue-700 dark:text-blue-300",
  emerald: "bg-emerald-100/90 dark:bg-emerald-950/60 text-emerald-700 dark:text-emerald-300",
  amber: "bg-amber-100/90 dark:bg-amber-950/60 text-amber-800 dark:text-amber-300",
  rose: "bg-rose-100/90 dark:bg-rose-950/60 text-rose-700 dark:text-rose-300",
  neutral: "bg-slate-200/80 dark:bg-slate-800 text-slate-600 dark:text-slate-300",
};

export interface NavItem {
  id: string;
  label: string;
  icon: LucideIcon;
  badge?: string | number;
  badgeVariant?: "blue" | "emerald" | "amber" | "rose" | "neutral";
}

export interface NavGroup {
  groupTitle?: string;
  items: NavItem[];
}

interface RoleSidebarProps {
  roleTitle: string;
  roleBadge: string;
  groups: NavGroup[];
  activeId: string;
  onSelect: (id: string) => void;
  collapsed?: boolean;
  onToggleCollapse?: () => void;
  className?: string;
}

export function RoleSidebar({
  roleTitle,
  roleBadge,
  groups,
  activeId,
  onSelect,
  collapsed = false,
  onToggleCollapse,
  className = "",
}: RoleSidebarProps) {
  return (
    <aside
      className={`bg-[#E4EAF1] dark:bg-[#12131A] text-slate-800 dark:text-slate-300 border-r border-slate-300/80 dark:border-slate-800 flex flex-col transition-all duration-200 select-none ${
        collapsed ? "w-20" : "w-64"
      } ${className}`}
    >
      {/* Brand Header */}
      <div className="h-16 px-4 flex items-center justify-between border-b border-slate-200/80 dark:border-slate-800/80 shrink-0">
        <Link href="/" className="flex items-center gap-2.5 overflow-hidden">
          <div className="w-9 h-9 rounded-lg bg-[#9E1428] dark:bg-blue-600 text-white flex items-center justify-center font-black text-sm shrink-0">
            Z
          </div>
          {!collapsed && (
            <div className="overflow-hidden">
              <span className="text-sm font-bold text-slate-900 dark:text-white tracking-tight flex items-center gap-1.5 truncate">
                ZIM WEB
                <span className="text-[9px] font-mono px-1.5 py-0.5 rounded bg-slate-200/80 dark:bg-blue-500/20 text-slate-700 dark:text-blue-300 border border-slate-300/70 dark:border-blue-500/30 font-semibold">
                  {roleBadge}
                </span>
              </span>
              <p className="text-[11px] text-slate-500 dark:text-slate-400 truncate">{roleTitle}</p>
            </div>
          )}
        </Link>

        {onToggleCollapse && (
          <button
            onClick={onToggleCollapse}
            className="hidden lg:flex p-1.5 rounded-lg text-slate-500 dark:text-slate-400 hover:text-slate-900 dark:hover:text-white hover:bg-slate-200/60 dark:hover:bg-slate-800 transition-colors"
            title={collapsed ? "Mở rộng thanh điều hướng" : "Thu gọn thanh điều hướng"}
          >
            {collapsed ? <ChevronRight className="w-4 h-4" /> : <ChevronLeft className="w-4 h-4" />}
          </button>
        )}
      </div>

      {/* Navigation Groups */}
      <nav aria-label="Điều hướng không gian làm việc" className="min-h-0 flex-1 overflow-y-auto px-3 py-4 pb-6 space-y-5 scrollbar-thin scrollbar-thumb-slate-300 dark:scrollbar-thumb-slate-800">
        {groups.map((grp, gIdx) => (
          <div key={gIdx} className="space-y-1">
            {grp.groupTitle && !collapsed && (
              <h4 className="px-3 text-[10px] font-bold text-slate-500 dark:text-slate-400 uppercase tracking-wider mb-1.5">
                {grp.groupTitle}
              </h4>
            )}

            <div className="space-y-0.5">
              {grp.items.map((item) => {
                const isActive = activeId === item.id;
                const Icon = item.icon;
                return (
                  <button
                    key={item.id}
                    type="button"
                    onClick={() => onSelect(item.id)}
                    title={item.label}
                    aria-current={isActive ? "page" : undefined}
                    className={`w-full flex items-center gap-3 px-3 py-2 rounded-lg text-xs font-semibold transition-colors group ${
                      isActive
                        ? "bg-[#9E1428] dark:bg-blue-600 text-white shadow-2xs"
                        : "text-slate-600 dark:text-slate-400 hover:text-slate-900 dark:hover:text-slate-100 hover:bg-slate-200/60 dark:hover:bg-slate-800/60"
                    } ${collapsed ? "justify-center px-0 py-2.5" : ""}`}
                  >
                    <Icon
                      className={`w-4 h-4 shrink-0 ${
                        isActive ? "text-white" : "text-slate-500 dark:text-slate-400 group-hover:text-slate-800 dark:group-hover:text-slate-200"
                      }`}
                    />

                    {!collapsed && (
                      <span className="flex-1 text-left leading-snug whitespace-normal break-words">{item.label}</span>
                    )}

                    {!collapsed && item.badge !== undefined && (
                      <span
                        className={`text-[10px] px-1.5 py-0.5 rounded-md font-mono font-semibold shrink-0 ${
                          isActive
                            ? "bg-white/20 text-white"
                            : BADGE_VARIANT_CLASSES[item.badgeVariant || "neutral"]
                        }`}
                      >
                        {item.badge}
                      </span>
                    )}
                  </button>
                );
              })}
            </div>
          </div>
        ))}
      </nav>

      {/* Role-scoped Footer */}
      {!collapsed && (
        <div className="p-3 border-t border-slate-200/80 dark:border-slate-800 bg-[#F0EFEA]/70 dark:bg-slate-950/40 text-[11px] text-slate-500 dark:text-slate-400 flex items-center justify-between gap-2 shrink-0">
          <span className="truncate font-semibold text-slate-700 dark:text-slate-300">{roleTitle}</span>
          <Link
            href="/"
            className="text-[11px] font-semibold text-[#9E1428] dark:text-blue-400 hover:underline shrink-0 transition-colors"
          >
            Trang chủ
          </Link>
        </div>
      )}
    </aside>
  );
}
