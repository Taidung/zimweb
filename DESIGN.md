---
name: ZIM Academic Institutional
colors:
  canvas: "#F0EFEA"
  surface: "#F7F6F2"
  surface-subtle: "#E7E5DE"
  surface-elevated: "#FBFAF7"
  primary: "#1D2733"
  secondary: "#445161"
  muted: "#566374"
  border: "#D8D5CC"
  border-strong: "#BEB9AD"
  accent-navy: "#17365A"
  accent-navy-hover: "#102742"
  accent-teal: "#1B5E5A"
  accent-warm: "#8A4B08"
  accent-danger: "#9E2A2B"
typography:
  h1:
    fontFamily: Be Vietnam Pro
    fontSize: 2.5rem
    fontWeight: 700
    lineHeight: 1.18
    letterSpacing: -0.02em
  h2:
    fontFamily: Be Vietnam Pro
    fontSize: 1.75rem
    fontWeight: 600
    lineHeight: 1.24
    letterSpacing: -0.015em
  h3:
    fontFamily: Be Vietnam Pro
    fontSize: 1.25rem
    fontWeight: 600
    lineHeight: 1.32
  body-md:
    fontFamily: Be Vietnam Pro
    fontSize: 1rem
    fontWeight: 400
    lineHeight: 1.65
  body-sm:
    fontFamily: Be Vietnam Pro
    fontSize: 0.875rem
    fontWeight: 400
    lineHeight: 1.6
  label:
    fontFamily: Be Vietnam Pro
    fontSize: 0.75rem
    fontWeight: 600
    lineHeight: 1.4
  data-mono:
    fontFamily: IBM Plex Mono
    fontSize: 0.875rem
    fontWeight: 500
    lineHeight: 1.4
rounded:
  sm: 6px
  md: 8px
  lg: 12px
spacing:
  xs: 4px
  sm: 8px
  md: 16px
  lg: 24px
  xl: 40px
  2xl: 64px
components:
  button-primary:
    backgroundColor: "#17365A"
    textColor: "#FBFAF7"
  button-secondary:
    backgroundColor: "#FBFAF7"
    textColor: "#1D2733"
  card-surface:
    backgroundColor: "#F7F6F2"
    textColor: "#1D2733"
---

# ZIM WEB — Institutional Design System (`DESIGN.md`)

## Overview

**Design Direction:** *Human-Centric Academic — Modern Educational Institution.*

ZIM WEB serves Vietnamese IELTS learners preparing over 8–16 week academic cohorts. Rather than mimicking AI-generated SaaS templates (oversized display serifs with italic blue phrases, pure `#FFFFFF` glare, neon dark mode, or repetitive `rounded-3xl` card grids), the interface reads like a calm, credible university registrar and academic study center designed for prolonged reading.

## Colors & Dual-Theme Architecture

Light and dark modes map 1:1 through shared CSS custom properties in [`frontend/src/app/globals.css`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/app/globals.css) and semantic Tailwind utilities in [`frontend/tailwind.config.ts`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/tailwind.config.ts).

### Light Theme (Low-Glare Warm Stone & Ivory)
Pure `#FFFFFF` is never used as the dominant page background. Tonal hierarchy relies on gentle paper steps and crisp architectural rules:
- **Canvas (`#F0EFEA` — `bg-canvas`):** Warm low-glare reading foundation for sustained study.
- **Surface (`#F7F6F2` — `bg-surface`):** Primary section and content container surface.
- **Subtle Band (`#E7E5DE` — `bg-surface-subtle`):** Table headers, filter bars, secondary bands.
- **Elevated Surface (`#FBFAF7` — `bg-surface-elevated`):** Modals, form inputs, active controls.
- **Primary Ink (`#1D2733` — `text-ink`):** Deep charcoal (`12.6:1` on canvas, `13.5:1` on surface).
- **Secondary Ink (`#445161` — `text-ink-secondary`):** Body copy (`6.9:1` on canvas).
- **Muted Ink (`#566374` — `text-ink-muted`):** Captions & metadata (`4.7:1–5.5:1`, WCAG AA compliant across all surfaces).
- **Borders (`#D8D5CC` / `#BEB9AD` — `border-edge` / `border-edge-strong`):** Quiet neutral stone hairlines.
- **Primary Brand (`#17365A` — `bg-brand-solid` / `text-brand`):** Restrained Academic Navy (`10.5:1` on surface).
- **Secondary Accent (`#1B5E5A` — `text-teal` / `bg-teal-soft`):** Muted Institutional Teal for verified outcomes, teacher authority, and self-study pricing (`6.8:1` on surface).

### Dark Theme (Balanced Slate-Navy — Zero Glare)
Avoids pitch-black `#000000` halation and electric `#2563EB` buttons:
- **Canvas (`#131922`):** Deep muted slate-navy foundation.
- **Surface (`#1A222E`):** Primary reading surface (`+7` L* step above canvas).
- **Subtle Band (`#202A38`) & Elevated (`#253142`):** Layered dialogs, headers, and inputs (`#161E29`).
- **Ink (`#E6ECF2` / `#B0BCCB` / `#8C9BB0`):** Soft off-white and balanced slate copy (`12.8:1` / `7.8:1` / `5.0:1`).
- **Borders (`#2A3647` / `#3B4B61`):** Quiet structural hairlines.
- **Brand Fill (`#2B5486` hover `#35649D`) & Text Accent (`#7BA4DB`):** Calm institutional navy controls (`7.1:1` with `#F7F6F2` text) and readable steel-blue text links (`6.2:1`).
- **Teal Accent (`#6BC2BC`):** Readable secondary accent (`7.5:1`).

## Typography (Strictly Two Self-Hosted Font Families)

Self-hosted via `next/font/google` at build time (zero external runtime font requests):
1. **`Be Vietnam Pro` (`--font-sans`, weights `400`, `500`, `600`, `700`):** Engineered specifically for Vietnamese diacritics (`ẫ`, `ệ`, `ử`, `ố`) with clean Neo-Grotesque proportions. Used for **all** headings, body copy, navigation, buttons, and form controls.
2. **`IBM Plex Mono` (`--font-mono`, weights `400`, `500`, `600`):** Used with `tabular-nums` for IELTS band ranges (`4.0–4.5 → 5.5`), VND tuition (`8.490.000 đ`), timers (`30:00`), and order/voucher codes (`WELCOME10`).

### Typography Scale & Rules
- **H1 (`text-3xl sm:text-4xl lg:text-[2.5rem]`, `font-bold`, `tracking-[-0.02em]`, `leading-[1.18]`):** Confident, upright, **never italic**, max line length `22–28` words.
- **H2 (`text-2xl sm:text-[1.75rem]`, `font-semibold`, `tracking-[-0.015em]`, `leading-[1.24]`):** Section titles.
- **H3 (`text-lg sm:text-xl`, `font-semibold`, `leading-[1.32]`):** Course titles and syllabus headings.
- **Body (`text-sm sm:text-base`, `font-normal`, `leading-[1.65]`):** Comfortable long-form reading width (`60–72ch`).
- **Navigation & Buttons (`text-[13px]`–`text-sm`, `font-medium` / `font-semibold`):** Compact, upright, clear hit targets (`>= 38–44px`).
- **Metadata & Labels (`text-xs` `12px` minimum for functional labels):** Avoid `< 11px` micro-text and avoid arbitrary wide-tracked uppercase slogans.

## Layout, Borders, Radius & Shadows

- **Radius Discipline:** `rounded-md` (`6px`) for tags and compact pills; `rounded-lg` (`8px`) for buttons, inputs, and standard panels; `rounded-xl` (`12px`) maximum for modals and primary folios. Avoid `rounded-2xl` / `rounded-3xl` bubble cards.
- **Hierarchy by Structure, Not Card Soup:** Prefer horizontal hairlines (`divide-y divide-edge`), tabular ledgers, 2-column split schedules, and tonal bands (`bg-canvas` vs `bg-surface`) over repeating 3-column boxed card grids.
- **Shadows:** Flat or `shadow-2xs` on surfaces; reserve `shadow-lg` strictly for modal dialogs and floating drawers.

## Interactive States & Accessibility

- **Buttons ([`ActionButton.tsx`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/components/ui/ActionButton.tsx)):** Unified `primary`, `secondary`, `outline`, `ghost`, `text`, `icon`, `destructive` variants with `140ms–200ms` transitions, subtle hover luminance shift, `scale(0.985) translateY(1px)` active press, `2px` `:focus-visible` outline (`offset: 2px`), `aria-busy` loading lock, and `motion-reduce:transition-none`.
- **WCAG 2.1 AA:** Normal text `>= 4.5:1`, large text `>= 3.0:1`, keyboard operable navigation/modals (`Escape` close, focus restoration), zero horizontal overflow across `1440px`, `1024px`, `768px`, `390px`, `375px`, and `320px`.

## Explicit Anti-Patterns (Never Introduce)

1. Oversized serif headlines paired with italic blue highlight words.
2. Pure `#FFFFFF` page backgrounds in Light Mode or `#000000` / electric-blue glare in Dark Mode.
3. Purple/cyan/rose SaaS gradients, glassmorphism, glowing borders, or floating decorative icons (`Sparkles`, `Zap`).
4. Wrapping every paragraph or list item inside its own `rounded-3xl` shadowed card.
5. More than two font families or mixing 5–6 font weights in a single section.
6. Unverified marketing claims, fake audio controls (`ISSUE-015`), or uncalibrated IELTS score guarantees.
