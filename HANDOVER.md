# ZIM WEB — TÀI LIỆU BÀN GIAO KỸ THUẬT (HANDOVER.md)

**Dự án:** ZIM WEB — Nền tảng Đào tạo IELTS Cá nhân hóa (AI Đa Tác tử + Giảng viên)  
**Workspace:** `D:\quang_nguyen_ptit\zimwweb`  
**Ngày cập nhật bàn giao:** 2026-11-26 (Sau `Mission 114 / TSK-113`: Phát hành GitHub `origin/main`, Triển khai Vercel Preview `dpl_3GynBQ6T5Ltm1TUdgCrz3Aafmaev` & Nghiệm thu 5 Vai trò Thực tế)  
**Ngân sách vận hành hiện tại:** 0 VND (Free-tier / Hobby / Local)  
**Tài liệu kiến trúc & bằng chứng chi tiết:**
- Bàn giao Triển khai Vercel Preview & Bộ Tài khoản Kiểm thử 5 Vai trò (Mission 114 — không lưu mật khẩu): [`reports/MISSION_114_DEPLOYMENT_AND_TEST_ACCOUNT_HANDOVER.md`](file:///D:/quang_nguyen_ptit/zimwweb/reports/MISSION_114_DEPLOYMENT_AND_TEST_ACCOUNT_HANDOVER.md)
- Rà soát Pre-Commit, Phân tách `62` tệp thay đổi & Kế hoạch `8` Commit nguyên tử (Mission 113): [`reports/MISSION_113_PRE_COMMIT_REVIEW.md`](file:///D:/quang_nguyen_ptit/zimwweb/reports/MISSION_113_PRE_COMMIT_REVIEW.md)
- Báo cáo Nghiệm thu Độc lập Multi-Agent, RBAC & Toàn vẹn Dữ liệu (Mission 112.1): [`reports/MISSION_112_1_INDEPENDENT_ACCEPTANCE_REPORT.md`](file:///D:/quang_nguyen_ptit/zimwweb/reports/MISSION_112_1_INDEPENDENT_ACCEPTANCE_REPORT.md) & thư mục bằng chứng [`reports/mission-112-1/`](file:///D:/quang_nguyen_ptit/zimwweb/reports/mission-112-1)
- Kiến trúc Đa Tác tử, Skill Registry & Phân quyền (Mission 112): [`docs/architecture/MULTI_AGENT_ARCHITECTURE.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/architecture/MULTI_AGENT_ARCHITECTURE.md) & [`reports/MISSION_112_MULTI_AGENT_FINAL_REPORT.md`](file:///D:/quang_nguyen_ptit/zimwweb/reports/MISSION_112_MULTI_AGENT_FINAL_REPORT.md)
- Danh mục Nguồn Tri thức có kiểm soát (`knowledge/`): [`knowledge/manifests/knowledge_source_inventory.json`](file:///D:/quang_nguyen_ptit/zimwweb/knowledge/manifests/knowledge_source_inventory.json)
- Đặc tả hệ thống thiết kế gốc (Mission 111): [`DESIGN.md`](file:///D:/quang_nguyen_ptit/zimwweb/DESIGN.md), [`docs/DESIGN_SYSTEM.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/DESIGN_SYSTEM.md) & [`reports/MISSION_111_VISUAL_IDENTITY_FINAL_REPORT.md`](file:///D:/quang_nguyen_ptit/zimwweb/reports/MISSION_111_VISUAL_IDENTITY_FINAL_REPORT.md)
- Hồ sơ kỹ thuật nền tảng: [`reports/ZIMWEB_TECHNICAL_HANDOVER_EVIDENCE.md`](file:///D:/quang_nguyen_ptit/zimwweb/reports/ZIMWEB_TECHNICAL_HANDOVER_EVIDENCE.md)

---

## 1. Trạng thái tổng quan & Baseline hiện tại

| Hạng mục | Giá trị thực tế | Trạng thái |
| :--- | :--- | :---: |
| **Git Branch / HEAD** | `main` (đã commit đủ 8 nhóm chuẩn Mission 113 `dbd361ed..cac1c726` + bản vá cô lập Preview `a02c9f0e..e7fc0858`, đồng bộ `100%` với `origin/main`) | **`VERIFIED`** |
| **Working Tree hiện tại** | Sạch (`0` tệp sửa đổi chưa commit; bảo toàn `.env*` và `supabase/.temp/` cục bộ ngoài Git) | **`VERIFIED`** |
| **GitHub Remote** | [`https://github.com/nguyenxuanquang230504-design/zimweb`](https://github.com/nguyenxuanquang230504-design/zimweb) (`private`, `HEAD == origin/main`) | **`VERIFIED`** |
| **Vercel Preview đang hoạt động** | [`https://zimweb-lbi1py70l-nguyenxuanquang230504-2304.vercel.app`](https://zimweb-lbi1py70l-nguyenxuanquang230504-2304.vercel.app) (`dpl_3GynBQ6T5Ltm1TUdgCrz3Aafmaev`, `READY`, `target: preview`, đã nghiệm thu trình duyệt thực tế cho cả 5 vai trò `Guest`, `demo.student.a@zimweb.vn`, `demo.student.b@zimweb.vn`, `demo.teacher@zimweb.vn`, `demo.admin@zimweb.vn`) | **`VERIFIED`** |
| **Vercel Production** | Chưa triển khai (bị cấm khi chưa có phê duyệt của Product Owner) | **`NOT VERIFIED`** |
| **Supabase Cloud** | Project `nyljdgkmmfuthfioyscx` (`ap-southeast-1`, PostgreSQL `17.12.0.000` GA, `ACTIVE_HEALTHY`, `61/61` bảng bật RLS) | **`VERIFIED`** |

---

## 2. Nền tảng Đa Tác tử, Skill Registry & Quản trị Tri thức (Mission 112 — `TSK-110`)

1. **Khắc phục triệt để lỗi `"tham khảo giá"` & tư vấn học phí/voucher:**
   - Sửa đồng bộ cả FastAPI ([`agent_core.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/agent_core.py), [`consultation_service.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/consultation_service.py), [`business_operations_service.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/business_operations_service.py)) và Next.js Edge Gateway ([`route.ts`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/app/api/v1/%5B...path%5D/route.ts)) để câu hỏi `"tham khảo giá"`, `"học phí"`, `"voucher"` truy xuất trực tiếp 6 khóa chính thức (`CANONICAL_COURSE_IDS`), hiển thị giá niêm yết **Hybrid**, giá **AI Self-Study (-50%)**, mã ưu đãi thành viên mới **`WELCOME10` (-10%, hiệu lực 7 ngày, dùng 01 lần, không cộng dồn)** kèm dấu thời gian và nguồn đối soát.
2. **Shared Multi-Agent Core (`6` Tác tử phiên bản `1.0.0`) & `30` Kỹ năng thực thi (`skill_registry.py`):**
   - `admission_agent` (`Tư vấn Tuyển sinh` — 8 skills), `ielts_tutor_agent` (`Gia sư IELTS` — 7 skills), `learning_coach_agent` (`Cố vấn Học tập` — 4 skills), `teacher_assistant_agent` (`Trợ lý Giảng viên` — 4 skills, gắn cờ `requires_human_approval=True`), `assessment_agent` (`Chuyên viên Khảo thí` — 4 skills, bảo mật tuyệt đối `answer_key`), và `admin_assistant_agent` (`Trợ lý Quản trị` — 3 skills chỉ đọc).
   - Giới hạn an toàn: tối đa `1` tác tử và `3` kỹ năng mỗi lượt, không đệ quy giữa các tác tử, cô lập ngữ cảnh hội thoại theo `(conversation_id, user_id_or_guest)`.
3. **Kiểm soát Phân quyền Máy chủ (`permission_policy.py`) & 5 Miền Tri thức (`knowledge/`):**
   - Xác thực vai trò từ JWT phía máy chủ (`Guest`, `Student`, `Teacher`, `Admin`), chặn giả mạo `role` trong body request, chặn học viên A xem dữ liệu học viên B, chặn giảng viên truy cập lớp không phụ trách, và ghi nhận nhật ký kiểm toán bảo mật.
   - Nâng cấp [`AIConsultationModal.tsx`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/components/AIConsultationModal.tsx) hiển thị nhãn vai trò trợ lý đang phản hồi, tách bạch khối **"Dữ liệu hệ thống đối soát"** với **"Khuyến nghị học tập tham khảo"** và **"Học liệu tham chiếu"**.

---

## 3. Nhận diện Học thuật & Thiết kế Giao diện (Mission 111 — `TSK-109`)

- Thiết lập [`DESIGN.md`](file:///D:/quang_nguyen_ptit/zimwweb/DESIGN.md) (`npx @google/design.md lint DESIGN.md` Exit `0`), sử dụng 2 họ font tự host (`Be Vietnam Pro` + `IBM Plex Mono` `tabular-nums`), bảng màu chống chói Light (`#F0EFEA`/`#F7F6F2`) và cân bằng tương phản Dark (`#131922`/`#1A222E`) trên toàn bộ 9 trang học thuật công khai.

---

## 4. Khởi chạy & kiểm thử nhanh

```powershell
# 1. Backend FastAPI (tại root D:\quang_nguyen_ptit\zimwweb)
python -m uvicorn services.ai_knowledge.app:app --host 127.0.0.1 --port 8000

# 2. Frontend Next.js (tại D:\quang_nguyen_ptit\zimwweb\frontend)
cd D:\quang_nguyen_ptit\zimwweb\frontend
npm run build ; npm run start -- --port 3000

# 3. Bộ đánh giá Multi-Agent & cổng kiểm thử toàn hệ thống
cd D:\quang_nguyen_ptit\zimwweb
python -m pytest tests/test_mission_112_multi_agent_platform.py -q
python -m pytest tests/ -q
```

---

## 5. Kết quả kiểm thử thực tế mới nhất (Mission 112.1 — 2026-11-26)

- **30-Skill Execution & 12-Case Adversarial RBAC Audit (`tests/test_mission_112_1_independent_audit.py`):** **30/30 skills `VERIFIED_EXECUTABLE`**, **12/12 adversarial RBAC & anti-injection cases passed**, **10-thread concurrent voucher test (`1` winner / `9` rejected)**, **0 invented prices on missing/corrupted catalog rows**, **6/6 Next.js Edge vs FastAPI parity** (**`VERIFIED`**)
- **Multi-Agent Quantitative Benchmark (`reports/mission-112/eval-results.json`):** **19/19 cases passed (`100%`)** — Intent accuracy `100%`, Agent routing `100%`, Tool success `100%`, Evidence coverage `100%`, Unsupported claims `0%`, Permission violations `0`, Latency `p50 = 85.65ms–94.75ms`, `p95 = 364.78ms–396.58ms` (**`VERIFIED`**)
- **Full Backend Regression (`pytest tests/`):** **237/237 passed** (`0` failed, `159.72s`) (**`VERIFIED`**)
- **Frontend Gates (`frontend/`):** `npm run typecheck` Exit `0`, `npm run lint` Exit `0` (`0` errors, `38` warnings), `vitest run` **22/22 passed**, `npm run build` Exit `0` (**20/20 routes**) (**`VERIFIED`**)
- **Playwright Real Browser E2E + 9 Role Journeys + `axe-core` (`localhost:3000` + `127.0.0.1:8000`):** **48 passed, 20 viewport-skipped, 0 failed** trong `46.9s` (bao gồm 9 ảnh chụp hành trình thực tế `01-guest-pricing.png`..`09-admin-operational-metrics.png` trong [`reports/mission-112-1/`](file:///D:/quang_nguyen_ptit/zimwweb/reports/mission-112-1)) (**`VERIFIED`**)
- **Secret Scan (`gitleaks`):** **0 leaks** trên toàn bộ 30 Git commits và tất cả thư mục mã nguồn/tri thức/báo cáo (`services/`, `knowledge/`, `frontend/src/`, `frontend/e2e/`, `tests/`, `docs/`, `reports/`) (**`VERIFIED`**)

---

## 6. Điểm tiếp nối an toàn tiếp theo

1. **Phê duyệt Commit, Push & Cập nhật Vercel Preview (`TSK-109` + `TSK-110`):** Khi Product Owner phê duyệt, stage các thay đổi của Mission 111 & Mission 112 (tuyệt đối không stage `.env*` và `supabase/.temp/`), commit lên `main` và triển khai Vercel Preview.
2. **Triển khai Cloud Host cho FastAPI (`ISSUE-013`):** Khi triển khai container FastAPI (`Dockerfile` / `render.yaml` / `fly.toml`) và cấu hình `BACKEND_API_URL` trên Vercel Preview, giao diện Preview sẽ kết nối trực tiếp tới toàn bộ 30 skills Python + ChromaDB/pgvector thay vì tầng dự phòng Edge `route.ts`.
