# 09 — CROSS-PORTAL E2E

- **Trạng thái:** **`BLOCKED`** cho Live Browser E2E trên dữ liệu thật / QA cloud.
- **Lý do:** Không có QA Supabase project/branch độc lập khỏi `nyljdgkmmfuthfioyscx` (nơi lưu cohort `IELTS-5565-A/B` và dữ liệu thật). Tuân thủ nguyên tắc: không tạo dữ liệu test lên Production và không giả vờ Browser E2E đã chạy.
- **Kiểm thử an toàn đã thực hiện (`VERIFIED`):**
  - Frontend build & unit/UI tests: `tsc --noEmit` (exit `0`), **8/8 files, 36/36 Vitest PASS** (`9.41s`), `npm run build` (**21/21 routes**, exit `0`).
  - Backend integration/unit tests: **44/44 pytest PASS** (`48.80s`).
