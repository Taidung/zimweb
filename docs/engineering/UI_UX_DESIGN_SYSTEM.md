# ZIM WEB — UI/UX DESIGN SYSTEM SPECIFICATION

**Project:** ZIM WEB  
**Last Updated:** 2026-11-25  
**Framework:** Next.js 15+ App Router, React 19, Tailwind CSS, Lucide Icons

---

## 1. BRAND & VISUAL DIRECTION
- **Positioning:** Academic, trustworthy, human-centered IELTS Education Platform combining Teacher-Led Classroom instruction with AI Learning Center practice.
- **Avoided Anti-Patterns:** Excessive neon gradients, glowing AI-brain/robot clichés, unverified marketing claims.

## 2. TYPOGRAPHY & VIETNAMESE RENDERING
- **Primary Sans:** `Be Vietnam Pro` (Google Fonts via `next/font/google` in `frontend/src/app/layout.tsx`) — full Vietnamese diacritic support.
- **Editorial Serif:** `Source Serif 4` — used for hero and editorial academic headings.
- **Monospace:** System/Tailwind `font-mono` — order codes (`ZIM-*`), timestamps, IDs, token counts.

## 3. COLOR TOKENS & THEMES (LIGHT / DARK / SYSTEM)
- Defined in [`frontend/src/app/globals.css`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/app/globals.css) and managed by [`frontend/src/context/ThemeContext.tsx`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/context/ThemeContext.tsx) with zero-flash `<script>` initialization:
  - **Light Canvas:** `#faf9f6` (`bg-canvas`), Cards: `#ffffff`, Primary Ink: `#0f172a` / `slate-900`.
  - **Dark Canvas:** `#0b1120`, Elevated Surfaces: `#0d1526` / `#131c2e`, Borders: `slate-800`, Primary Ink: `slate-50` / `slate-100`.
  - **Brand Accent:** `brand-navy` / `blue-600` (primary CTAs), `emerald-600` (Teacher/Verified), `amber-600` (Pending/Review), `rose-600` (Errors/Danger).

## 4. REUSABLE UI PRIMITIVES (`frontend/src/components/ui/`)
- `AppShell`, `RoleSidebar`, `Topbar`, `PageHeader`, `StatCard`, `StatusBadge`, `FilterToolbar`, `DataTable`, `ModalDialog`.
- All primitives support Light & Dark modes, keyboard focus rings (`focus:ring-2 focus:ring-blue-500`), and responsive breakpoints (`390px` mobile drawer → `lg` desktop sidebar).
