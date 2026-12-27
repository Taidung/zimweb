"use client";

import React, { useState, useEffect } from "react";
import { Sun, Moon, Monitor } from "lucide-react";
import { useTheme, ThemeMode } from "@/context/ThemeContext";

interface ThemeToggleProps {
  showLabels?: boolean;
  className?: string;
}

const OPTIONS: Array<{ value: ThemeMode; label: string; ariaLabel: string; icon: typeof Sun }> = [
  { value: "light", label: "Sáng", ariaLabel: "Chế độ Sáng (Light)", icon: Sun },
  { value: "dark", label: "Tối", ariaLabel: "Chế độ Tối (Dark)", icon: Moon },
  { value: "system", label: "Hệ thống", ariaLabel: "Theo hệ thống (System)", icon: Monitor },
];

export function ThemeToggle({ showLabels = false, className = "" }: ThemeToggleProps) {
  const { mode, setMode } = useTheme();
  const [mounted, setMounted] = useState(false);

  useEffect(() => {
    setMounted(true);
  }, []);

  return (
    <div
      role="group"
      aria-label="Chọn giao diện Sáng / Tối / Hệ thống"
      className={`inline-flex items-center p-0.5 rounded-lg bg-surface-subtle border border-edge ${className}`}
    >
      {OPTIONS.map((opt) => {
        const Icon = opt.icon;
        const active = mounted ? mode === opt.value : opt.value === "system";
        return (
          <button
            key={opt.value}
            type="button"
            onClick={() => setMode(opt.value)}
            aria-label={opt.ariaLabel}
            aria-pressed={active}
            title={opt.ariaLabel}
            data-testid={`theme-toggle-${opt.value}`}
            className={`zim-action inline-flex items-center justify-center gap-1.5 rounded-md cursor-pointer font-semibold text-xs min-h-[36px] min-w-[36px] sm:min-h-0 sm:min-w-0 motion-reduce:transition-none focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.98] ${
              showLabels ? "px-2.5 py-1.5 flex-1" : "px-2 py-1.5"
            } ${
              active
                ? "bg-surface-elevated text-ink shadow-2xs border border-edge-strong"
                : "text-ink-secondary hover:text-ink border border-transparent"
            }`}
          >
            <Icon className="w-3.5 h-3.5 shrink-0" />
            {showLabels && <span className="whitespace-nowrap">{opt.label}</span>}
          </button>
        );
      })}
    </div>
  );
}
