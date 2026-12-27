# 05 — SUPABASE DATABASE & RLS AUDIT

**Target Project:** `nyljdgkmmfuthfioyscx` (PostgreSQL 17.12 GA)  
**Trạng thái:** `PARTIALLY_VERIFIED` (Static DDL & Migration Review hoàn tất; Live QA Migration `BLOCKED`)

## 1. Phân tích Migration & RLS

1. **Migration mới (`202612010001_student_activation_codes.sql`) [`PLANNED`]:**
   - Bật RLS deny-by-default trên `public.activation_codes`, `public.student_course_unlocks`, `public.activation_audit_logs`.
   - Chỉ có policy `SELECT` (`Students read own course unlocks`, `Admins read activation codes`, `Admins read activation audit logs`). Không cho phép client `INSERT`/`UPDATE`/`DELETE`.
   - Hàm `public.redeem_student_activation_code(...)` chạy `SECURITY DEFINER`, khóa dòng `FOR UPDATE`, `REVOKE ALL FROM PUBLIC`, chỉ cấp `EXECUTE` cho `service_role`.
2. **Migration Chat (`202611280001_agent_chat_persistence.sql`) [`IMPLEMENTED_NOT_VERIFIED`]:**
   - Schema và RLS `auth.uid() = owner_user_id` đã viết đúng chuẩn, nhưng `BoundedConversationManager` chưa đọc/ghi vào các bảng này (`GAP-02`).
3. **Phát hiện RLS yếu ở migration cũ (`202611240007_zim_course_catalog_and_pricing.sql:88-107`):**
   - Review độc lập phát hiện `guest_assessment_sessions` có policy `FOR SELECT USING (true)` / `FOR UPDATE USING (true)` công khai, và `course_orders` có `FOR INSERT WITH CHECK (true)`. Cần rà soát và siết chặt bằng RPC hoặc `service_role` ở đợt hardening migration tiếp theo.

## 2. Bảo vệ dữ liệu thật

- Không chạy `apply_migration`, `DROP`, `TRUNCATE` hay ghi dữ liệu test vào `nyljdgkmmfuthfioyscx` trong suốt Master Mission 12.
