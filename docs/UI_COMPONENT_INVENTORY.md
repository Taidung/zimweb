# ZIM WEB — UI COMPONENT INVENTORY

**Framework:** Next.js 15 App Router + React 19 + Tailwind CSS 3.4 + `lucide-react`  
**`components.json`:** Not present (bespoke lightweight Tailwind primitives retained over wholesale shadcn/ui migration to avoid breaking existing portal & theme contracts).

## 1. Core Design Primitives (`frontend/src/components/ui/`)

| Component | Purpose | Used In |
| :--- | :--- | :--- |
| `AppShell.tsx` | Responsive portal shell with sidebar, topbar & content canvas | `/portal/student`, `/portal/teacher`, `/portal/admin` |
| `RoleSidebar.tsx` | Grouped navigation sidebar + mobile drawer | All 3 portals |
| `Topbar.tsx` | Search bar, theme toggle & account actions | All 3 portals |
| `PageHeader.tsx` | Title, breadcrumbs, badge & primary actions | All 3 portals |
| `StatCard.tsx` | KPI metric card with non-truncating wrapping subtitle | Student, Teacher, Admin |
| `DataTable.tsx` | Sortable, paginated responsive table with empty/loading states | Teacher, Admin |
| `FilterToolbar.tsx` | Search + filter controls | Teacher, Admin |
| `ModalDialog.tsx` | Accessible overlay modal for workflows | Teacher, Admin, Student |
| `StatusBadge.tsx` | Semantic status pills | All portals |

## 2. Public & Feature Components (`frontend/src/components/`)

- `Header.tsx`, `Footer.tsx`, `ThemeToggle.tsx`, `AuthGuard.tsx`, `AIConsultationModal.tsx`, `Hero.tsx`, `CourseIntro.tsx`, `FourSkillsCurriculum.tsx`, `HybridMethodology.tsx`, `PersonalizedRoadmapSection.tsx`, `TeacherSection.tsx`, `FAQSection.tsx`, `GuestVoucherPopup.tsx`.
