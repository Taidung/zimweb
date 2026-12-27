"use client";

import React from "react";
import Link from "next/link";
import { LoaderCircle } from "lucide-react";

export type ActionButtonVariant =
  | "primary"
  | "secondary"
  | "outline"
  | "ghost"
  | "text"
  | "icon"
  | "destructive";

export type ActionButtonSize = "sm" | "md" | "lg" | "icon";

export interface ActionButtonProps extends React.ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: ActionButtonVariant;
  size?: ActionButtonSize;
  loading?: boolean;
  loadingLabel?: string;
  href?: string;
  onDark?: boolean;
}

const variantClasses: Record<ActionButtonVariant, string> = {
  primary:
    "bg-brand-solid text-brand-fg border border-brand-solid shadow-xs hover:bg-brand-solid-hover hover:border-brand-solid-hover",
  secondary:
    "bg-surface-elevated text-ink border border-edge-strong hover:bg-surface-subtle hover:border-brand",
  outline:
    "bg-transparent text-brand border border-edge-strong hover:bg-brand-soft hover:border-brand",
  ghost:
    "bg-transparent text-ink-secondary border border-transparent hover:bg-surface-subtle hover:text-ink",
  text:
    "bg-transparent text-brand border border-transparent shadow-none hover:text-brand-hover underline-offset-4 hover:underline !px-1 !min-h-0 !whitespace-normal text-left",
  icon:
    "bg-surface-elevated text-ink-secondary border border-edge hover:bg-surface-subtle hover:border-edge-strong hover:text-ink",
  destructive:
    "bg-danger text-brand-fg border border-danger shadow-xs hover:opacity-90",
};

const onDarkVariantClasses: Partial<Record<ActionButtonVariant, string>> = {
  primary:
    "bg-surface-elevated text-ink border border-surface-elevated shadow-xs hover:bg-surface",
  secondary:
    "bg-white/10 text-white border border-white/25 hover:bg-white/18 hover:border-white/45",
  outline:
    "bg-transparent text-white border border-white/30 hover:bg-white/12 hover:border-white/55",
  ghost:
    "bg-transparent text-white/85 border border-transparent hover:bg-white/12 hover:text-white",
  icon:
    "bg-white/10 text-white border border-white/20 hover:bg-white/20 hover:border-white/35",
};

const sizeClasses: Record<ActionButtonSize, string> = {
  sm: "min-h-[38px] px-3.5 py-2 text-xs rounded-lg gap-1.5",
  md: "min-h-[42px] px-4 py-2.5 text-xs sm:text-sm rounded-lg gap-2",
  lg: "min-h-[48px] px-5 sm:px-6 py-3 text-sm rounded-lg gap-2.5",
  icon: "h-10 w-10 min-h-[40px] min-w-[40px] p-0 rounded-lg justify-center",
};

export default function ActionButton({
  variant = "primary",
  size = "md",
  loading = false,
  loadingLabel,
  disabled,
  href,
  onDark = false,
  className = "",
  children,
  type = "button",
  onClick,
  title,
  "aria-label": ariaLabel,
  ...props
}: ActionButtonProps) {
  const isDisabled = Boolean(disabled || loading);
  const resolvedSize = variant === "icon" && size === "md" ? "icon" : size;
  const resolvedVariantClass =
    (onDark && onDarkVariantClasses[variant]) || variantClasses[variant];

  const baseClass = `zim-action group inline-flex items-center justify-center font-semibold tracking-tight whitespace-nowrap select-none cursor-pointer motion-reduce:transition-none focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand active:scale-[0.985] disabled:pointer-events-none disabled:cursor-not-allowed disabled:opacity-50 aria-disabled:pointer-events-none aria-disabled:opacity-50 ${sizeClasses[resolvedSize]} ${resolvedVariantClass} ${className}`;

  const content = (
    <>
      {loading && (
        <LoaderCircle className="h-4 w-4 animate-spin shrink-0" aria-hidden="true" />
      )}
      {loading ? (
        <span>{loadingLabel || "Đang xử lý..."}</span>
      ) : (
        children
      )}
    </>
  );

  if (href) {
    if (isDisabled) {
      return (
        <span
          role="link"
          aria-disabled="true"
          aria-label={ariaLabel}
          title={title}
          className={baseClass}
        >
          {content}
        </span>
      );
    }

    return (
      <Link
        href={href}
        aria-label={ariaLabel}
        title={title}
        onClick={onClick as unknown as React.MouseEventHandler<HTMLAnchorElement>}
        className={baseClass}
      >
        {content}
      </Link>
    );
  }

  return (
    <button
      type={type}
      disabled={isDisabled}
      aria-busy={loading || undefined}
      aria-label={ariaLabel}
      title={title}
      onClick={onClick}
      className={baseClass}
      {...props}
    >
      {content}
    </button>
  );
}
