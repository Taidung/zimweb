# 11 — PREVIEW DEPLOYMENT

- **Trạng thái:** **`BLOCKED`**
- **Lý do theo Preview Deployment Gate (Mục 12):**
  1. Render Free (`render.yaml` `plan: free`) không có persistent disk: cần apply `202612010001_student_activation_codes.sql` và `202611280001_agent_chat_persistence.sql` lên **QA Supabase project/branch độc lập** trước để Preview hoạt động với cloud durability thực sự.
  2. Chưa có QA Supabase project tách biệt khỏi `nyljdgkmmfuthfioyscx`, nên không deploy chỉ để lấy screenshot và không commit/push làm xáo trộn working tree chưa commit.
- **Chuẩn bị sẵn sàng:** `npm run build` (`21/21` routes) và `44/44` pytest đều PASS cục bộ; hướng dẫn cấu hình chi tiết nằm trong [`15_HANDOVER_UPDATE.md`](file:///D:/quang_nguyen_ptit/zimwweb/docs/missions/mission-13/15_HANDOVER_UPDATE.md).
