# 03 — STATIC PILOT DATA AUDIT

- **Đã xử lý trong Mission 14:** `list_teachers()` (`business_operations_service.py:637-646`) chuyển từ gán cứng `"IELTS 8.5 Verified · ZIM Senior Faculty"` sang ưu tiên `p.get("bio") or "ZIM IELTS Faculty"` và `p.get("ielts_overall") if p.get("ielts_overall") is not None else 8.5`.
- **Còn tồn tại có kiểm soát (`OPEN` P2):** `fetchTeacherClassesData` và `fetchAdminPilotStats` trong `data-service.ts` vẫn giữ fallback demo khi backend/DB không khả dụng để tránh crash UI; không xóa test fixtures trong `tests/`.
