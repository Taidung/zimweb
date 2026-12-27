# CHAT RESPONSIVE & HORIZONTAL OVERFLOW REPORT (MISSION 12)

**Component Audited:** [`frontend/src/components/AIConsultationModal.tsx`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/components/AIConsultationModal.tsx)  
**Verified Preview:** `https://zimweb-pdipmf880-nguyenxuanquang230504-2304.vercel.app`  

---

## 1. CSS & Layout Repairs Applied

- **Message Stream Container:** Added `min-w-0 overflow-x-hidden` alongside `overflow-y-auto`.
- **Message Row & Bubble:** Added `min-w-0` on flex row and `max-w-[85%] min-w-0 break-words [overflow-wrap:anywhere]` on bubble and `<p>`.
- **Cited Sources Container:** Added `min-w-0` and `break-words [overflow-wrap:anywhere]` on source cards.
- **Suggested Chips:** Changed from `overflow-x-auto` + `whitespace-nowrap` to `flex-wrap` so chips wrap cleanly across rows without a horizontal scrollbar.
- **Input Form Row (`320px` critical fix):** Added `min-w-0` to `<form>` and `flex-1 min-w-0` to `<input>` so flex input shrinks cleanly below `320px`.

---

## 2. 6-Viewport Verification Matrix (`scrollWidth <= clientWidth`)

Tested with long unbroken URL (`https://zim.vn/courses/very-long-unbroken-url-path-for-testing-overflow-behavior-at-320px-viewport`):

| Viewport | Page Overflow | Chat Stream Overflow | Input Usable | Evidence |
| :--- | :---: | :---: | :---: | :--- |
| `1440x900` | `false` | `false` | `true` | Playwright `e2e/ai-assistant-and-hero.spec.ts` (`task-3454`) |
| `1024x768` | `false` | `false` | `true` | Playwright (`task-3454`) |
| `768x900` | `false` | `false` | `true` | Playwright (`task-3454`) |
| `390x844` | `false` | `false` | `true` (`301.6px`) | Playwright + Live Browser (`743da508`) |
| `375x812` | `false` | `false` | `true` (`286.4px`) | Playwright + Live Browser (`743da508`) |
| `320x640` | `false` | `false` | `true` (`231.2px`) | Playwright + Live Browser (`743da508`) |
