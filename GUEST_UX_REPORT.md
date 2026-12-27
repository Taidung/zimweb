# GUEST & UX REPORT (PERSONAS A & F — MISSION 11)

**Verified Preview:** `https://zimweb-r59bpou3h-nguyenxuanquang230504-2304.vercel.app`  

---

## 1. Tested User Flows

1. **Homepage & Navigation (Desktop `1440x900` & Mobile `390x844`):** `VERIFIED`
   - Light & Dark modes render with clear contrast and zero horizontal overflow.
   - Public header contains `Trang chủ`, `Khóa học`, `Bài giảng`, `Học liệu`, `AI + Teacher`, `Đăng nhập`, `Đăng ký` (zero `/portal/*` links).
   - Fixed mobile `"Tư vấn lộ trình"` overlap with footer `"Về đầu trang ↑"` (`DEF-09` fixed and re-verified on `dpl_E5FLVisJLvus827TNkW8oHw9SpTj`: `overlaps: false`).
2. **Course Discovery & Detail Pricing (`/courses`, `/courses/ielts-upper-intermediate-65`):** `VERIFIED`
   - 6 canonical courses load cleanly with category/band filters.
   - Fixed `0 đ` initial flash and Hybrid <-> AI Self-Study toggle race condition (`DEF-04` fixed via `AbortController` + sequence guard and re-verified: Hybrid+`WELCOME10` = `7.641.000 đ`, AI Self-Study+`WELCOME10` = `3.820.500 đ`).
3. **Learning Method & AI Consultation Modal (`/learning-method`, `/`):** `VERIFIED`
   - Fixed chip horizontal scrollbar clipping (`flex-wrap`) and long unbroken message horizontal overflow (`maxLength={1000}` + `break-words [overflow-wrap:anywhere]`).
4. **Registration Form & Legal Modals (`/auth/register`):** `VERIFIED`
   - Empty/invalid/mismatched validation prevents invalid submits; replaced dead `#terms` and `#privacy` links with interactive modal dialogs (`Điều khoản dịch vụ ZIM WEB`, `Chính sách bảo mật ZIM WEB`).
5. **Branded 404 Page (`/non-existent-page-xyz`):** `VERIFIED`
   - Added [`frontend/src/app/not-found.tsx`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/app/not-found.tsx) returning HTTP 404 with Header, Footer, `Về Trang chủ`, and `Xem Khóa học IELTS`.
