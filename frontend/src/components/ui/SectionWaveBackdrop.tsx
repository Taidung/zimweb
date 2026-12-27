"use client";

import React from "react";

export type WaveVariant = "courses" | "hybrid" | "roadmap" | "faculty" | "faq" | "sky" | "mist";

interface SectionWaveBackdropProps {
  variant?: WaveVariant;
  flip?: boolean;
}

/**
 * Refined ZIM Crimson-Red (#DA1E39) & Rose-Pink (#FF2E6D) decorative wave & aurora backdrops.
 * Every variant uses a smooth top/bottom vertical fade mask so decorative ribbons
 * elevate each focal section with zero hard horizontal seams in Light & Obsidian Dark Mode.
 */
const SEAMLESS_MASK =
  "pointer-events-none absolute inset-0 overflow-hidden [mask-image:linear-gradient(to_bottom,transparent_0%,black_20%,black_80%,transparent_100%)]";

export function SectionWaveBackdrop({ variant = "courses" }: SectionWaveBackdropProps) {
  if (variant === "courses" || variant === "sky") {
    return (
      <div aria-hidden="true" className={SEAMLESS_MASK}>
        <div className="absolute -top-24 right-1/4 w-[460px] h-[460px] rounded-full bg-[#DA1E39]/[0.07] dark:bg-[#DA1E39]/[0.13] blur-3xl" />
        <div className="absolute bottom-8 -left-20 w-[340px] h-[340px] rounded-full bg-[#FF2E6D]/[0.06] dark:bg-[#FF2E6D]/[0.10] blur-3xl" />
        <svg viewBox="0 0 1440 200" preserveAspectRatio="none" className="absolute bottom-6 left-0 w-full h-24 sm:h-32 opacity-80">
          <path
            d="M0,90 C320,165 680,15 1060,105 C1240,145 1360,115 1440,85 L1440,200 L0,200 Z"
            className="fill-[#FFE0E7]/55 dark:fill-[#DA1E39]/[0.09]"
          />
          <path
            d="M0,130 C400,65 820,175 1220,95 C1340,70 1400,90 1440,110 L1440,200 L0,200 Z"
            className="fill-[#FDA4B8]/35 dark:fill-[#FF2E6D]/[0.08]"
          />
        </svg>
      </div>
    );
  }

  if (variant === "hybrid" || variant === "mist") {
    return (
      <div aria-hidden="true" className={SEAMLESS_MASK}>
        <div className="absolute top-1/4 -right-20 w-[400px] h-[400px] rounded-full bg-[#FF2E6D]/[0.06] dark:bg-[#FF2E6D]/[0.11] blur-3xl" />
        <svg viewBox="0 0 1440 160" preserveAspectRatio="none" className="absolute top-1/2 -translate-y-1/2 left-0 w-full h-28 opacity-75">
          <path
            d="M0,80 C360,10 720,150 1080,75 C1260,38 1370,60 1440,80"
            fill="none"
            strokeWidth="2"
            className="stroke-[#DA1E39]/20 dark:stroke-[#FF2E6D]/25"
          />
          <path
            d="M0,105 C380,45 760,155 1140,85 C1300,55 1390,72 1440,95"
            fill="none"
            strokeWidth="1.5"
            className="stroke-[#FF2E6D]/15 dark:stroke-[#DA1E39]/20"
          />
        </svg>
      </div>
    );
  }

  if (variant === "roadmap") {
    return (
      <div aria-hidden="true" className={SEAMLESS_MASK}>
        <div className="absolute top-1/3 -left-24 w-[420px] h-[420px] rounded-full bg-[#DA1E39]/[0.07] dark:bg-[#DA1E39]/[0.12] blur-3xl" />
        <div className="absolute bottom-10 right-1/4 w-[360px] h-[360px] rounded-full bg-[#FF2E6D]/[0.05] dark:bg-[#FF2E6D]/[0.10] blur-3xl" />
        <svg viewBox="0 0 1440 180" preserveAspectRatio="none" className="absolute bottom-8 left-0 w-full h-24 opacity-75">
          <path
            d="M0,120 C280,40 640,155 1020,70 C1220,25 1360,65 1440,95 L1440,180 L0,180 Z"
            className="fill-[#FFE0E7]/45 dark:fill-[#FF2E6D]/[0.08]"
          />
        </svg>
      </div>
    );
  }

  if (variant === "faculty") {
    return (
      <div aria-hidden="true" className={SEAMLESS_MASK}>
        <div className="absolute top-10 right-1/3 w-[380px] h-[380px] rounded-full bg-[#DA1E39]/[0.06] dark:bg-[#DA1E39]/[0.11] blur-3xl" />
        <svg viewBox="0 0 1440 160" preserveAspectRatio="none" className="absolute top-12 left-0 w-full h-24 opacity-70">
          <path
            d="M0,45 C360,125 760,15 1120,95 C1280,130 1380,95 1440,70"
            fill="none"
            strokeWidth="1.75"
            className="stroke-[#DA1E39]/20 dark:stroke-[#FF2E6D]/25"
          />
        </svg>
      </div>
    );
  }

  return (
    <div aria-hidden="true" className={SEAMLESS_MASK}>
      <div className="absolute bottom-0 left-1/3 w-[380px] h-[260px] rounded-full bg-[#FF2E6D]/[0.05] dark:bg-[#DA1E39]/[0.09] blur-3xl" />
    </div>
  );
}
