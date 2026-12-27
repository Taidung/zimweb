# 15 — HANDOVER UPDATE

## Các bước Project Owner cần thực hiện để chuyển Verdict B → A

1. **Tạo Supabase QA/Staging Project (hoặc Branch) độc lập** khỏi `nyljdgkmmfuthfioyscx`.
2. **Apply 2 additive migrations:**
   - `supabase/migrations/202611280001_agent_chat_persistence.sql` (`GAP-02` cloud chat)
   - `supabase/migrations/202612010001_student_activation_codes.sql` (Activation cloud durability + `redeem_student_activation_code` RPC)
3. **Cấu hình biến môi trường Cloud Preview:**
   - `ENVIRONMENT=production`
   - `ALLOW_DEV_AUTH_HEADERS=false`
   - `ACTIVATION_STORAGE_BACKEND=supabase`
   - `CHAT_STORAGE_BACKEND=supabase`
4. **Commit, push và chạy Preview + Playwright E2E** trên môi trường QA mới tạo.
5. **Chạy `scripts/supabase_readonly_reconciliation.sql`** trên `nyljdgkmmfuthfioyscx` để chốt nguyên nhân `GAP-01` (Teacher A 1-vs-8 roster).
