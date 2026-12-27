"use client";

import React from "react";
import Link from "next/link";
import { ChevronRight, Home } from "lucide-react";

export interface BreadcrumbItem {
  label: string;
  href?: string;
}

interface PageHeaderProps {
  title: string;
  subtitle?: string;
  breadcrumbs?: BreadcrumbItem[];
  actions?: React.ReactNode;
  badge?: React.ReactNode;
  className?: string;
}

export function PageHeader({
  title,
  subtitle,
  breadcrumbs,
  actions,
  badge,
  className = "",
}: PageHeaderProps) {
  return (
    <div
      className={`relative overflow-hidden rounded-2xl border border-blue-100/90 dark:border-slate-700/80 bg-gradient-to-r from-[#F4F9FF] via-[#EBF4FF] to-[#F8FBFF] dark:from-[#0F172A] dark:via-[#152036] dark:to-[#18253E] p-5 sm:p-6 shadow-2xs transition-colors motion-reduce:transition-none ${className}`}
    >
      {/* Subtle ZIM Academic Wave Decoration (Light & Deep Navy Dark Mode) */}
      <svg
        aria-hidden="true"
        viewBox="0 0 600 90"
        preserveAspectRatio="none"
        className="pointer-events-none absolute right-0 bottom-0 w-72 sm:w-96 h-16 opacity-60 dark:opacity-35"
      >
        <path
          d="M0,75 C160,25 320,95 600,20 L600,90 L0,90 Z"
          className="fill-[#BFDBFE]/60 dark:fill-blue-500/20"
        />
        <path
          d="M80,90 C240,45 420,88 600,48 L600,90 L80,90 Z"
          className="fill-[#93C5FD]/45 dark:fill-cyan-400/15"
        />
      </svg>

      <div className="relative space-y-2.5">
        {breadcrumbs && breadcrumbs.length > 0 && (
          <nav
            aria-label="Breadcrumb"
            className="flex items-center gap-1.5 text-xs text-slate-500 dark:text-slate-400 overflow-x-auto pb-0.5"
          >
            <Link
              href="/"
              className="hover:text-[#1D4ED8] dark:hover:text-blue-300 transition-colors flex items-center gap-1 shrink-0"
            >
              <Home className="w-3.5 h-3.5 text-[#1D4ED8]/80 dark:text-blue-400" />
              <span>ZIM ACADEMIC</span>
            </Link>
            {breadcrumbs.map((item, idx) => (
              <React.Fragment key={idx}>
                <ChevronRight className="w-3 h-3 text-slate-300 dark:text-slate-600 shrink-0" />
                {item.href ? (
                  <Link
                    href={item.href}
                    className="hover:text-[#1D4ED8] dark:hover:text-blue-300 transition-colors shrink-0"
                  >
                    {item.label}
                  </Link>
                ) : (
                  <span className="font-semibold text-slate-800 dark:text-slate-100 shrink-0">
                    {item.label}
                  </span>
                )}
              </React.Fragment>
            ))}
          </nav>
        )}

        <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
          <div className="space-y-1">
            <div className="flex items-center gap-2.5 flex-wrap">
              <h1 className="zim-heading-h2 !text-xl sm:!text-2xl text-[#0F172A] dark:text-white tracking-tight">
                {title}
              </h1>
              {badge && <div>{badge}</div>}
            </div>
            {subtitle && (
              <p className="text-xs sm:text-sm text-slate-600 dark:text-slate-300 max-w-3xl leading-relaxed">
                {subtitle}
              </p>
            )}
          </div>

          {actions && (
            <div className="flex items-center gap-2.5 shrink-0 flex-wrap">
              {actions}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
