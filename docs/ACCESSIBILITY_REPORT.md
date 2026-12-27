# ZIM WEB — ACCESSIBILITY & PERFORMANCE REPORT (ZIM-UI-001)

**Verified Preview:** `https://zimweb-d9n5et4ls-nguyenxuanquang230504-2304.vercel.app` (`dpl_FBAPNAazkzpzPa7gVNh57EHkx7oE`)  

## 1. Automated `axe-core` Audit
- **Playwright + `axe-core` (`task-3798`):** **46 passed, 18 viewport-skipped, 0 failed** in `37.3s` (Exit `0`).
- **0 `critical` & 0 `serious` violations** across `/`, `/courses`, `/lessons`, `/resources`, `/learning-method`, `/placement`, `/auth/login`, `/auth/register`.

## 2. Lighthouse CI Scores (`@lhci/cli v0.15.1`, `task-3804`)
| Route | Performance | Accessibility | Best Practices | SEO | Note |
| :--- | :---: | :---: | :---: | :---: | :--- |
| `/` (Homepage) | **76** | **94** | **96** | **63** | SEO 63 is due to Vercel Preview `X-Robots-Tag: noindex` |
| `/courses` (Catalog) | **79** | **98** | **96** | **60** | SEO 60 is due to Vercel Preview `X-Robots-Tag: noindex` |
