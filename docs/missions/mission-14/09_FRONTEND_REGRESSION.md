# 09 — FRONTEND REGRESSION

| Kiểm tra | Lệnh | Kết quả | Trạng thái |
| :--- | :--- | :--- | :---: |
| **TypeScript** | `npx tsc --noEmit` (trong `frontend/`) | Exit `0` | `VERIFIED` |
| **Vitest** | `npm run test` (trong `frontend/`) | **8/8 files, 36/36 tests passed** (`10.37s`) | `VERIFIED` |
| **Next.js Production Build** | `npm run build` (trong `frontend/`) | **21/21 routes** compiled cleanly, exit `0` | `VERIFIED` |
| **Live Browser E2E** | `frontend/e2e/portals.spec.ts` | Không chạy lên `nyljdgkmmfuthfioyscx` do thiếu QA branch cô lập | `BLOCKED` |
