# 09 — PAYMENT, VOUCHER & EMAIL ACCEPTANCE

**Trạng thái tổng thể:** `PARTIALLY_VERIFIED`

## 1. Pricing, Voucher & Order Snapshot

- **Single-Use Voucher & Integer VND:** `business_operations_service.py` dùng `VOUCHER_REDEMPTION_LOCK` chống double-spend, tính giá server-side (Hybrid vs AI Self-Study, `WELCOME10` giảm 10%), lưu đơn ở trạng thái ban đầu `PENDING` (`test_121_03` PASS trong `21/21` batch).
- **Order Reconciliation (`app.py:2241-2259`):** Khi Admin `APPROVE_PAID`, backend đọc `contact_email` (cũng như `student_email`/`email`) để tự cấp mã kích hoạt kèm `idempotency_key=f"reconcile-{o_code}"` và gửi email nếu SMTP cấu hình sẵn.
- **DB Fallback Protection:** `_check_existing_student_unlock` chỉ nhận đơn `PAID`/`COMPLETED`/`ACTIVATED` (bỏ qua `PENDING`, `CANCELLED`, `REFUNDED`, `PAYMENT_FAILED`, `EXPIRED`) và yêu cầu `email_verified=True` khi khớp theo `contact_email`.

## 2. Gmail SMTP & Giới hạn

- Logic gửi mail trong `EmailNotificationService` và `_auto_issue_and_send_activation_code` chỉ kích hoạt khi có `SMTP_USER`/`SMTP_PASS`; không lộ secret, không gửi mail hàng loạt khi test (`mode="recorded_for_demo"`).
- Thanh toán ngân hàng tự động (PayOS/SePay webhook live) chưa nối khóa thật của Product Owner (`BLOCKED` chờ credentials thương mại).
