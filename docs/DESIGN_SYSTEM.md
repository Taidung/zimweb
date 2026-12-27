# ZIM WEB — DESIGN SYSTEM SPECIFICATION (`docs/DESIGN_SYSTEM.md`)

> **Canonical Source of Truth:** [`DESIGN.md`](file:///D:/quang_nguyen_ptit/zimwweb/DESIGN.md) (Google Labs `design.md` specification at repository root, validated via `npx @google/design.md lint DESIGN.md` Exit `0`).

**Design Direction:** Human-Centric Academic — Modern Educational Institution  
**Stack:** Next.js 15 (`App Router`), React 19, TypeScript 5.7, Tailwind CSS 3.4  
**Budget:** 0 VND (Self-hosted `next/font/google` open-source weights + Lucide icons + semantic CSS variables)

---

## 1. Semantic Color Tokens (`frontend/src/app/globals.css` & `frontend/tailwind.config.ts`)

| CSS Variable | Tailwind Token | Light Mode | Dark Mode | Purpose |
| :--- | :--- | :--- | :--- | :--- |
| `--bg-canvas` | `bg-canvas` | `#F0EFEA` | `#131922` | Warm low-glare reading canvas / calm deep slate canvas |
| `--bg-surface` | `bg-surface` | `#F7F6F2` | `#1A222E` | Primary section & dialog surface |
| `--bg-surface-subtle` | `bg-surface-subtle` | `#E7E5DE` | `#202A38` | Inset bands, table headers & segmented controls |
| `--bg-surface-elevated` | `bg-surface-elevated` | `#FBFAF7` | `#253142` | Elevated panels, syllabus rows & active pills |
| `--text-primary` | `text-ink` | `#1D2733` | `#E6ECF2` | Headings & primary copy (`>= 10.7:1` contrast) |
| `--text-secondary` | `text-ink-secondary` | `#445161` | `#B0BCCB` | Sustained reading body copy (`>= 6.5:1` contrast) |
| `--text-muted` | `text-ink-muted` | `#4E5B6B` | `#A1AFC2` | Metadata, timestamps & captions (`>= 4.8:1` WCAG AA) |
| `--border-subtle` | `border-edge` | `#D8D5CC` | `#2A3647` | Hairline structural dividers |
| `--border-strong` | `border-edge-strong` | `#BEB9AD` | `#3B4B61` | Interactive control & form input borders |
| `--accent-brand-solid` | `bg-brand-solid` | `#17365A` | `#2B5486` | Institutional Navy primary button fill (`>= 7.0:1` with `text-brand-fg`) |
| `--accent-brand` | `text-brand` | `#17365A` | `#88B0E4` | Text links, focus-visible ring & active indicators |
| `--accent-teal` | `text-teal` | `#1B5E5A` | `#6BC2BC` | Secondary academic status, teacher authority & verified outcomes |
| `--accent-warm` | `text-warm` | `#8A4B08` | `#E0A458` | Diagnostic notices & Speaking `NOT ASSESSED` advisories |
| `--accent-danger` | `text-danger` | `#9E2A2B` | `#E57373` | Destructive actions & validation errors |

---

## 2. Two-Family Self-Hosted Typography (`frontend/src/app/layout.tsx`)

- **Primary Sans (`--font-sans`):** `Be Vietnam Pro` (`400`, `500`, `600`, `700`, `vietnamese` + `latin`) — Used upright (`font-style: normal`) across all headings, Vietnamese academic prose, navigation, buttons, and forms. Oversized serif + colored italic headline patterns are strictly prohibited.
- **Data & Code Mono (`--font-mono` / `.zim-num`):** `IBM Plex Mono` (`400`, `500`, `600`, `vietnamese` + `latin`) with `font-variant-numeric: tabular-nums` — Used for IELTS band ranges (`0–3.5`, `6.5`, `7.5+`), VND tuition figures, countdown timers, order codes (`ZIM-*`), and syllabus codes.

---

## 3. Geometry, Accessibility & Motion Standards

- **Border Radii:** `rounded-md` (`6px`) for badges/chips, `rounded-lg` (`8px`) for buttons/inputs, `rounded-xl` (`12px`) maximum for major syllabus panels and modals (`rounded-2xl`/`3xl` card soup avoided).
- **Focus & Motion:** Global `:focus-visible` `2px` `--accent-brand` outline (`2px` offset), tactile `.zim-action` active press, and `@media (prefers-reduced-motion: reduce)` safeguard.
- **Verified Responsive & Contrast Gate:** `0/108` horizontal overflow failures across `1440px`, `1024px`, `768px`, `390px`, `375px`, `320px` in Light & Dark; `0/18` `axe-core` WCAG 2A/2AA violations across all 9 public routes in both Light & Dark themes.
