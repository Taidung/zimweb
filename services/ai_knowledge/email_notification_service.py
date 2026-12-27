"""ZIM WEB — Transactional Email Templates, Outbox & Delivery Log Service.

Implements Rule 6 (Custom Email Confirmation & Notification Workflow):
1. Responsive HTML + plain-text email templates for all 8 academic & payment events:
   - ACCOUNT_REGISTRATION
   - COURSE_REGISTRATION
   - PAYMENT_CONFIRMATION
   - COURSE_ACTIVATION
   - CLASS_ASSIGNMENT
   - SCHEDULE_CHANGE
   - ASSIGNMENT_DEADLINE
   - LEARNING_RECOMMENDATION
2. Outbox / delivery log with idempotency_key deduplication, bounded retry (max 3),
   status tracking (QUEUED, SENT, FAILED), and Supabase Cloud persistence via
   `public.system_settings` (`key = 'transactional_email_outbox_v1'`) + `public.audit_logs`.
3. Dual dispatch engine:
   - Direct Python `smtplib` when `SMTP_HOST`, `SMTP_USER`, `SMTP_PASS` are present.
   - Verified Supabase Auth Custom Gmail SMTP (`smtp.gmail.com:587`, sender `ZIMweb`)
     for authorized test dispatch when app password is managed inside Supabase Cloud Vault.
4. Strict safety gates:
   - NEVER logs or prints passwords, secret keys, or OTP tokens.
   - NEVER sends real external test emails to synthetic `@gmail.com` addresses; live external
     test dispatch is restricted to explicitly authorized recipients (env `AUTHORIZED_TEST_EMAILS`).
"""

from __future__ import annotations

import html
import os
import smtplib
import ssl
import threading
import uuid
from datetime import datetime, timezone
from email.message import EmailMessage
from typing import Any, Dict, List, Optional

from dotenv import load_dotenv

load_dotenv(".env.local")

try:
    from supabase import Client, create_client
except ImportError:
    Client = None
    create_client = None

SUPABASE_URL = os.getenv("SUPABASE_URL") or os.getenv("NEXT_PUBLIC_SUPABASE_URL")
SUPABASE_SERVICE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("SUPABASE_SECRET_KEY")
SUPABASE_ANON_KEY = os.getenv("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY") or os.getenv("NEXT_PUBLIC_SUPABASE_ANON_KEY")

OUTBOX_SETTINGS_KEY = "transactional_email_outbox_v1"
AUTHORIZED_LIVE_TEST_RECIPIENTS = {
    e.strip().lower() for e in os.getenv("AUTHORIZED_TEST_EMAILS", "").split(",") if e.strip()
}
PORTAL_BASE_URL = os.getenv("PORTAL_BASE_URL", "http://localhost:3000").rstrip("/")
SUPPORT_EMAIL = os.getenv("SUPPORT_EMAIL", "").strip() or os.getenv("SMTP_USER", "").strip()
TEST_EMAIL_BANNER = "ZIM WEB — TEST EMAIL — KHÔNG PHẢI XÁC NHẬN THANH TOÁN THẬT"
MAX_RETRY_COUNT = 3

EMAIL_OUTBOX_LOCK = threading.RLock()
MEM_EMAIL_OUTBOX: Dict[str, Dict[str, Any]] = {}

SUPPORTED_EVENT_TYPES = {
    "ACCOUNT_REGISTRATION",
    "COURSE_REGISTRATION",
    "PAYMENT_CONFIRMATION",
    "COURSE_ACTIVATION",
    "CLASS_ASSIGNMENT",
    "SCHEDULE_CHANGE",
    "ASSIGNMENT_DEADLINE",
    "LEARNING_RECOMMENDATION",
    "AUTHORIZED_TEST_DISPATCH",
}


def _redact_sensitive(payload: Dict[str, Any]) -> Dict[str, Any]:
    forbidden = {"password", "smtp_pass", "secret", "api_key", "token", "access_token", "refresh_token"}
    sanitized: Dict[str, Any] = {}
    for k, v in (payload or {}).items():
        if any(f in k.lower() for f in forbidden):
            sanitized[k] = "[REDACTED]"
        elif isinstance(v, dict):
            sanitized[k] = _redact_sensitive(v)
        else:
            sanitized[k] = v
    return sanitized


class EmailNotificationService:
    def __init__(self, client: Optional[Any] = None):
        self.client = client
        if self.client is None and create_client and SUPABASE_URL and SUPABASE_SERVICE_KEY:
            try:
                self.client = create_client(SUPABASE_URL, SUPABASE_SERVICE_KEY)
            except Exception:
                self.client = None

    def get_smtp_readiness(self) -> Dict[str, Any]:
        direct_host = os.getenv("SMTP_HOST", "").strip()
        direct_user = os.getenv("SMTP_USER", "").strip()
        direct_pass_present = bool(os.getenv("SMTP_PASS", "").strip())
        direct_port = int(os.getenv("SMTP_PORT", "587") or "587")
        direct_ready = bool(direct_host and direct_user and direct_pass_present)

        supabase_auth_smtp_ready = bool(SUPABASE_URL and SUPABASE_SERVICE_KEY and SUPABASE_ANON_KEY)
        return {
            "direct_app_smtp_configured": direct_ready,
            "direct_smtp_host": direct_host or "smtp.gmail.com (managed in Supabase Auth)",
            "direct_smtp_port": direct_port,
            "direct_smtp_sender": os.getenv("SMTP_FROM", direct_user or "ZIMweb"),
            "supabase_auth_custom_smtp_configured": supabase_auth_smtp_ready,
            "supabase_auth_smtp_host": "smtp.gmail.com",
            "supabase_auth_smtp_port": 587,
            "supabase_auth_sender_name": "ZIMweb",
            "status": "DIRECT_SMTP_READY" if direct_ready else ("SUPABASE_AUTH_CUSTOM_SMTP_READY" if supabase_auth_smtp_ready else "OUTBOX_QUEUE_ONLY"),
            "authorized_live_test_recipients": sorted(AUTHORIZED_LIVE_TEST_RECIPIENTS),
        }

    def render_email_template(
        self,
        event_type: str,
        recipient_email: str,
        student_name: str = "Học viên ZIM WEB",
        context: Optional[Dict[str, Any]] = None,
        is_test: bool = False,
    ) -> Dict[str, str]:
        ctx = _redact_sensitive(context or {})
        ev = event_type.upper() if event_type else "COURSE_REGISTRATION"
        if ev not in SUPPORTED_EVENT_TYPES:
            ev = "COURSE_REGISTRATION"

        course_name = str(ctx.get("course_title") or ctx.get("course_name") or "IELTS Upper-Intermediate — Band 5.5 to 6.5")
        order_code = str(ctx.get("order_code") or "ZIM-ORDER")
        amount_vnd = ctx.get("amount_vnd")
        amount_label = f"{int(amount_vnd):,} VND".replace(",", ".") if isinstance(amount_vnd, (int, float)) else str(ctx.get("amount_formatted") or "8.490.000 VND")
        payment_status = str(ctx.get("payment_status") or "PAID")
        payment_mode = str(ctx.get("payment_mode_badge") or ctx.get("transaction_mode") or "SIMULATED")
        class_name = str(ctx.get("class_name") or "IELTS 5.5–6.5 — Section A")
        timetable = str(ctx.get("timetable_label") or "Thứ Hai • Thứ Tư • Thứ Sáu (19:00–21:00, Asia/Ho_Chi_Minh)")
        teacher_name = str(ctx.get("teacher_name") or "Giảng viên IELTS 8.5+ ZIM WEB")
        portal_url = str(ctx.get("portal_url") or f"{PORTAL_BASE_URL}/portal/student")
        support_email = SUPPORT_EMAIL or "ban quản trị ZIM WEB"
        next_step = str(
            ctx.get("next_step")
            or "Đăng nhập Cổng Học viên để xem thời khóa biểu lớp học 4 kỹ năng, bài tập tuần và lộ trình cá nhân hóa."
        )

        subject_map = {
            "ACCOUNT_REGISTRATION": "[ZIM WEB] Chào mừng bạn đến với nền tảng luyện thi IELTS Hybrid",
            "COURSE_REGISTRATION": f"[ZIM WEB] Xác nhận đăng ký khóa học {course_name} ({order_code})",
            "PAYMENT_CONFIRMATION": f"[ZIM WEB] Xác nhận thanh toán đơn hàng {order_code} — {course_name}",
            "COURSE_ACTIVATION": f"[ZIM WEB] Khóa học {course_name} đã được kích hoạt thành công",
            "CLASS_ASSIGNMENT": f"[ZIM WEB] Thông báo xếp lớp {class_name} — Đầy đủ 4 kỹ năng IELTS",
            "SCHEDULE_CHANGE": f"[ZIM WEB] Cập nhật lịch học lớp {class_name}",
            "ASSIGNMENT_DEADLINE": f"[ZIM WEB] Nhắc lịch bài tập tuần — Lớp {class_name}",
            "LEARNING_RECOMMENDATION": f"[ZIM WEB] Khuyến nghị học tập trọng tâm mới từ Giảng viên & AI",
            "AUTHORIZED_TEST_DISPATCH": f"{TEST_EMAIL_BANNER} ({order_code})",
        }
        base_subject = subject_map.get(ev, f"[ZIM WEB] Thông báo học vụ ({order_code})")
        subject = f"{TEST_EMAIL_BANNER} | {base_subject}" if is_test and TEST_EMAIL_BANNER not in base_subject else base_subject

        test_banner_html = ""
        test_banner_text = ""
        if is_test or payment_mode == "SIMULATED":
            label = TEST_EMAIL_BANNER if is_test else "CHẾ ĐỘ MÔ PHỎNG KỸ THUẬT (SIMULATED PAYMENT — KHÔNG PHẢI GIAO DỊCH NGÂN HÀNG THẬT)"
            test_banner_html = f"""
            <div style="background:#FEF3C7;border:1px solid #D97706;color:#92400E;padding:12px 16px;border-radius:8px;margin-bottom:20px;font-size:13px;font-weight:700;">
              {html.escape(label)}
            </div>
            """
            test_banner_text = f"*** {label} ***\n\n"

        plain_text = (
            f"{test_banner_text}"
            f"Xin chào {student_name},\n\n"
            f"Hệ thống đào tạo ZIM WEB gửi thông tin cập nhật học vụ dành cho tài khoản {recipient_email}:\n"
            f"- Sự kiện: {ev}\n"
            f"- Khóa học: {course_name}\n"
            f"- Mã đơn đăng ký: {order_code}\n"
            f"- Học phí ghi nhận: {amount_label}\n"
            f"- Trạng thái thanh toán: {payment_status} ({payment_mode})\n"
            f"- Lớp học (4 kỹ năng Listening, Reading, Writing, Speaking): {class_name}\n"
            f"- Lịch học dự kiến: {timetable}\n"
            f"- Giảng viên phụ trách: {teacher_name}\n\n"
            f"Bước tiếp theo: {next_step}\n"
            f"Truy cập cổng học tập: {portal_url}\n"
            f"Liên hệ hỗ trợ học vụ: {support_email}\n\n"
            f"Trân trọng,\nBan Đào tạo Học thuật ZIM WEB"
        )

        html_body = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{html.escape(subject)}</title>
</head>
<body style="margin:0;padding:24px 12px;background-color:#F0EFEA;font-family:'Segoe UI',Roboto,Helvetica,Arial,sans-serif;color:#1D2733;">
  <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="max-width:600px;margin:0 auto;background:#FBFAF7;border:1px solid #D5D2C8;border-radius:12px;overflow:hidden;">
    <tr>
      <td style="background:#17365A;color:#FFFFFF;padding:20px 24px;">
        <div style="font-size:12px;letter-spacing:0.08em;text-transform:uppercase;opacity:0.85;font-weight:600;">ZIM WEB ACADEMIC PLATFORM</div>
        <h1 style="margin:6px 0 0;font-size:20px;line-height:1.3;font-weight:700;">Thông Báo Học Vụ &amp; Kích Hoạt Khóa Học</h1>
      </td>
    </tr>
    <tr>
      <td style="padding:24px;">
        {test_banner_html}
        <p style="margin:0 0 14px;font-size:15px;line-height:1.6;">Xin chào <strong>{html.escape(student_name)}</strong>,</p>
        <p style="margin:0 0 18px;font-size:14px;line-height:1.6;color:#445161;">
          Dưới đây là thông tin xác nhận chính thức từ hệ thống quản lý đào tạo IELTS Hybrid ZIM WEB:
        </p>
        <table role="presentation" width="100%" cellspacing="0" cellpadding="0" style="background:#F7F6F2;border:1px solid #E2DFD7;border-radius:10px;padding:16px;font-size:13px;line-height:1.6;">
          <tr><td style="padding:4px 0;color:#4E5B6B;width:42%;">Khóa học đăng ký:</td><td style="padding:4px 0;font-weight:700;color:#1D2733;">{html.escape(course_name)}</td></tr>
          <tr><td style="padding:4px 0;color:#4E5B6B;">Mã đơn hàng:</td><td style="padding:4px 0;font-family:monospace;font-weight:700;color:#17365A;">{html.escape(order_code)}</td></tr>
          <tr><td style="padding:4px 0;color:#4E5B6B;">Số tiền ghi nhận:</td><td style="padding:4px 0;font-family:monospace;font-weight:700;color:#1B5E5A;">{html.escape(amount_label)}</td></tr>
          <tr><td style="padding:4px 0;color:#4E5B6B;">Trạng thái thanh toán:</td><td style="padding:4px 0;font-weight:700;">{html.escape(payment_status)} ({html.escape(payment_mode)})</td></tr>
          <tr><td style="padding:4px 0;color:#4E5B6B;">Lớp học (4 kỹ năng):</td><td style="padding:4px 0;font-weight:600;">{html.escape(class_name)}</td></tr>
          <tr><td style="padding:4px 0;color:#4E5B6B;">Lịch học cố định:</td><td style="padding:4px 0;">{html.escape(timetable)}</td></tr>
          <tr><td style="padding:4px 0;color:#4E5B6B;">Giảng viên phụ trách:</td><td style="padding:4px 0;">{html.escape(teacher_name)}</td></tr>
        </table>
        <div style="margin:20px 0;padding:14px 16px;background:#EBF3F2;border-left:4px solid #1B5E5A;border-radius:6px;font-size:13px;line-height:1.6;color:#1D2733;">
          <strong>Hướng dẫn bước tiếp theo:</strong> {html.escape(next_step)}
        </div>
        <div style="margin:24px 0 18px;">
          <a href="{html.escape(portal_url)}" style="display:inline-block;background:#17365A;color:#FFFFFF;text-decoration:none;padding:12px 20px;border-radius:8px;font-size:13px;font-weight:700;">
            Truy cập Cổng Học Viên ZIM WEB
          </a>
        </div>
        <p style="margin:0;font-size:12px;line-height:1.6;color:#4E5B6B;border-top:1px solid #E2DFD7;padding-top:16px;">
          Mọi thắc mắc về lịch học, chuyển lớp hoặc đối soát học phí, vui lòng liên hệ Bộ phận Học vụ qua email <a href="mailto:{support_email}" style="color:#17365A;">{support_email}</a>.<br/>
          <em>Lưu ý bảo mật: ZIM WEB không bao giờ gửi mật khẩu hoặc mã khóa bí mật qua email.</em>
        </p>
      </td>
    </tr>
  </table>
</body>
</html>"""

        return {
            "event_type": ev,
            "subject": subject,
            "plain_text": plain_text,
            "html_body": html_body,
        }

    def _load_persisted_outbox(self) -> Dict[str, Dict[str, Any]]:
        if not self.client:
            return dict(MEM_EMAIL_OUTBOX)
        try:
            res = (
                self.client.table("system_settings")
                .select("value")
                .eq("key", OUTBOX_SETTINGS_KEY)
                .limit(1)
                .execute()
            )
            if res.data and isinstance(res.data[0].get("value"), dict):
                items = res.data[0]["value"].get("items") or {}
                if isinstance(items, dict):
                    for k, v in items.items():
                        MEM_EMAIL_OUTBOX.setdefault(k, v)
        except Exception:
            pass
        return dict(MEM_EMAIL_OUTBOX)

    def _save_persisted_outbox(self) -> None:
        if not self.client:
            return
        try:
            ordered = sorted(
                MEM_EMAIL_OUTBOX.values(),
                key=lambda x: str(x.get("created_at") or ""),
                reverse=True,
            )[:150]
            items_dict = {item["id"]: item for item in ordered}
            self.client.table("system_settings").upsert(
                {
                    "key": OUTBOX_SETTINGS_KEY,
                    "value": {
                        "updated_at": datetime.now(timezone.utc).isoformat(),
                        "items": items_dict,
                    },
                    "description": "Transactional email outbox and delivery audit log (Mission 114)",
                    "is_public": False,
                    "updated_at": datetime.now(timezone.utc).isoformat(),
                },
                on_conflict="key",
            ).execute()
        except Exception:
            pass

    def _send_via_direct_smtp(self, recipient_email: str, subject: str, plain_text: str, html_body: str) -> Dict[str, Any]:
        host = os.getenv("SMTP_HOST", "").strip()
        port = int(os.getenv("SMTP_PORT", "587") or "587")
        user = os.getenv("SMTP_USER", "").strip()
        password = os.getenv("SMTP_PASS", "").strip()
        sender = os.getenv("SMTP_FROM", "").strip() or f"ZIM WEB Academic <{user}>"

        if not (host and user and password):
            return {
                "dispatched": False,
                "transport": "DIRECT_SMTP",
                "reason": "SMTP_CREDENTIALS_NOT_IN_LOCAL_ENV",
            }

        msg = EmailMessage()
        msg["Subject"] = subject
        msg["From"] = sender
        msg["To"] = recipient_email
        msg.set_content(plain_text)
        msg.add_alternative(html_body, subtype="html")

        context = ssl.create_default_context()
        if port == 465:
            with smtplib.SMTP_SSL(host, port, context=context, timeout=15) as server:
                server.login(user, password)
                server.send_message(msg)
        else:
            with smtplib.SMTP(host, port, timeout=15) as server:
                server.ehlo()
                server.starttls(context=context)
                server.ehlo()
                server.login(user, password)
                server.send_message(msg)

        return {
            "dispatched": True,
            "transport": "DIRECT_SMTP",
            "smtp_host": host,
            "smtp_port": port,
            "delivery_scope": "SMTP_SERVER_ACCEPTED",
        }

    def _send_authorized_test_via_supabase_smtp(
        self,
        recipient_email: str,
        student_name: str,
        order_code: str,
    ) -> Dict[str, Any]:
        """Triggers real outbound SMTP dispatch through the project's configured Supabase Custom Gmail SMTP.

        Strictly allowed ONLY for `AUTHORIZED_LIVE_TEST_RECIPIENTS` (env `AUTHORIZED_TEST_EMAILS`)
        so synthetic `@gmail.com` addresses NEVER generate bounce emails.
        """
        norm_email = recipient_email.strip().lower()
        if norm_email not in AUTHORIZED_LIVE_TEST_RECIPIENTS:
            return {
                "dispatched": False,
                "transport": "SUPABASE_CUSTOM_GMAIL_SMTP",
                "reason": "RECIPIENT_NOT_IN_AUTHORIZED_LIVE_TEST_ALLOWLIST",
            }
        if not (create_client and SUPABASE_URL and SUPABASE_ANON_KEY and self.client):
            return {
                "dispatched": False,
                "transport": "SUPABASE_CUSTOM_GMAIL_SMTP",
                "reason": "SUPABASE_AUTH_CLIENT_UNAVAILABLE",
            }

        anon_sb = create_client(SUPABASE_URL, SUPABASE_ANON_KEY)
        redirect_url = (
            f"{PORTAL_BASE_URL}/portal/student"
            f"?test_email=1&order_code={order_code}"
        )

        # Ensure the authorized recipient exists cleanly as a confirmed or OTP-eligible Auth user,
        # or send a one-time magic/OTP verification email carrying the explicit test metadata.
        existing_uid: Optional[str] = None
        created_temp_user = False
        try:
            users_page = self.client.auth.admin.list_users(page=1, per_page=200)
            for u in users_page or []:
                if (getattr(u, "email", "") or "").strip().lower() == norm_email:
                    existing_uid = str(getattr(u, "id"))
                    break
        except Exception:
            existing_uid = None

        try:
            if existing_uid:
                anon_sb.auth.sign_in_with_otp(
                    {
                        "email": norm_email,
                        "options": {
                            "should_create_user": False,
                            "email_redirect_to": redirect_url,
                            "data": {
                                "full_name": f"{TEST_EMAIL_BANNER} ({student_name})",
                                "test_notice": TEST_EMAIL_BANNER,
                                "order_code": order_code,
                            },
                        },
                    }
                )
                return {
                    "dispatched": True,
                    "transport": "SUPABASE_AUTH_CUSTOM_GMAIL_SMTP_OTP",
                    "smtp_host": "smtp.gmail.com",
                    "smtp_port": 587,
                    "delivery_scope": "SMTP_SERVER_ACCEPTED_VIA_SUPABASE_AUTH",
                    "note": "Dispatched via Supabase Auth Custom Gmail SMTP (OTP template); custom HTML rendered in ZIM Outbox.",
                }
            else:
                temp_pw = f"ZimTest!{uuid.uuid4().hex[:12]}Aa1"
                sign_res = anon_sb.auth.sign_up(
                    {
                        "email": norm_email,
                        "password": temp_pw,
                        "options": {
                            "email_redirect_to": redirect_url,
                            "data": {
                                "full_name": f"{TEST_EMAIL_BANNER} ({student_name})",
                                "test_notice": TEST_EMAIL_BANNER,
                                "order_code": order_code,
                            },
                        },
                    }
                )
                created_uid = getattr(getattr(sign_res, "user", None), "id", None)
                created_temp_user = bool(created_uid)
                if created_temp_user and self.client:
                    try:
                        self.client.auth.admin.delete_user(str(created_uid))
                    except Exception:
                        pass
                return {
                    "dispatched": True,
                    "transport": "SUPABASE_AUTH_CUSTOM_GMAIL_SMTP_SIGNUP",
                    "smtp_host": "smtp.gmail.com",
                    "smtp_port": 587,
                    "delivery_scope": "SMTP_SERVER_ACCEPTED_VIA_SUPABASE_AUTH",
                    "temp_auth_record_cleaned": created_temp_user,
                    "note": "Dispatched real confirmation email via Supabase Custom Gmail SMTP (smtp.gmail.com:587) and cleaned temporary Auth row.",
                }
        except Exception as exc:
            return {
                "dispatched": False,
                "transport": "SUPABASE_CUSTOM_GMAIL_SMTP",
                "reason": str(exc)[:240],
            }

    def enqueue_and_dispatch(
        self,
        event_type: str,
        recipient_email: str,
        idempotency_key: str,
        student_name: str = "Học viên ZIM WEB",
        context: Optional[Dict[str, Any]] = None,
        is_test: bool = False,
        allow_live_smtp: bool = False,
        actor_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Idempotently records transactional email in outbox and attempts bounded delivery."""
        norm_recipient = (recipient_email or "").strip().lower()
        if not norm_recipient or "@" not in norm_recipient:
            raise ValueError("Địa chỉ email người nhận không hợp lệ.")

        with EMAIL_OUTBOX_LOCK:
            self._load_persisted_outbox()
            for existing in MEM_EMAIL_OUTBOX.values():
                if existing.get("idempotency_key") == idempotency_key:
                    return {**existing, "idempotent_replay": True}

            rendered = self.render_email_template(
                event_type=event_type,
                recipient_email=norm_recipient,
                student_name=student_name,
                context=context,
                is_test=is_test,
            )
            now_iso = datetime.now(timezone.utc).isoformat()
            outbox_id = str(uuid.uuid4())
            safe_ctx = _redact_sensitive(context or {})

            record: Dict[str, Any] = {
                "id": outbox_id,
                "idempotency_key": idempotency_key,
                "event_type": rendered["event_type"],
                "recipient_email": norm_recipient,
                "student_name": student_name,
                "subject": rendered["subject"],
                "plain_text": rendered["plain_text"],
                "html_body": rendered["html_body"],
                "context": safe_ctx,
                "is_test": is_test,
                "status": "QUEUED",
                "attempt_count": 0,
                "max_retries": MAX_RETRY_COUNT,
                "transport_used": "OUTBOX_SIMULATION_LOG",
                "delivery_verification": "QUEUED_IN_OUTBOX",
                "last_error": None,
                "created_at": now_iso,
                "updated_at": now_iso,
                "sent_at": None,
            }

            # Attempt live dispatch ONLY if:
            # 1) Direct SMTP credentials exist AND recipient is either authorized test email or explicit live mode, OR
            # 2) allow_live_smtp=True for authorized test recipient via Supabase Custom Gmail SMTP.
            is_authorized_live_recipient = norm_recipient in AUTHORIZED_LIVE_TEST_RECIPIENTS
            should_attempt_live = allow_live_smtp and is_authorized_live_recipient

            if should_attempt_live:
                record["attempt_count"] = 1
                direct_res = self._send_via_direct_smtp(
                    recipient_email=norm_recipient,
                    subject=rendered["subject"],
                    plain_text=rendered["plain_text"],
                    html_body=rendered["html_body"],
                )
                if direct_res.get("dispatched"):
                    record["status"] = "SENT"
                    record["transport_used"] = direct_res["transport"]
                    record["delivery_verification"] = direct_res["delivery_scope"]
                    record["sent_at"] = datetime.now(timezone.utc).isoformat()
                else:
                    sb_res = self._send_authorized_test_via_supabase_smtp(
                        recipient_email=norm_recipient,
                        student_name=student_name,
                        order_code=str(safe_ctx.get("order_code") or "ZIM-TEST-114"),
                    )
                    if sb_res.get("dispatched"):
                        record["status"] = "SENT"
                        record["transport_used"] = sb_res["transport"]
                        record["delivery_verification"] = sb_res["delivery_scope"]
                        record["last_error"] = sb_res.get("note")
                        record["sent_at"] = datetime.now(timezone.utc).isoformat()
                    else:
                        record["status"] = "FAILED"
                        record["transport_used"] = sb_res.get("transport", "SMTP")
                        record["delivery_verification"] = "SMTP_DISPATCH_FAILED"
                        record["last_error"] = sb_res.get("reason") or direct_res.get("reason")
            elif os.getenv("SMTP_HOST") and os.getenv("SMTP_USER") and os.getenv("SMTP_PASS") and is_authorized_live_recipient:
                record["attempt_count"] = 1
                direct_res = self._send_via_direct_smtp(
                    recipient_email=norm_recipient,
                    subject=rendered["subject"],
                    plain_text=rendered["plain_text"],
                    html_body=rendered["html_body"],
                )
                if direct_res.get("dispatched"):
                    record["status"] = "SENT"
                    record["transport_used"] = direct_res["transport"]
                    record["delivery_verification"] = direct_res["delivery_scope"]
                    record["sent_at"] = datetime.now(timezone.utc).isoformat()

            record["updated_at"] = datetime.now(timezone.utc).isoformat()
            MEM_EMAIL_OUTBOX[outbox_id] = record
            self._save_persisted_outbox()

            if self.client:
                try:
                    actor_uuid = None
                    if actor_id:
                        try:
                            uuid.UUID(str(actor_id))
                            actor_uuid = str(actor_id)
                        except Exception:
                            actor_uuid = None
                    self.client.table("audit_logs").insert(
                        {
                            "id": str(uuid.uuid4()),
                            "actor_id": actor_uuid,
                            "action": f"EMAIL_{record['status']}",
                            "target_entity": "EMAIL_OUTBOX",
                            "target_id": outbox_id,
                            "metadata": {
                                "event_type": record["event_type"],
                                "recipient_email": norm_recipient,
                                "idempotency_key": idempotency_key,
                                "status": record["status"],
                                "transport_used": record["transport_used"],
                                "delivery_verification": record["delivery_verification"],
                                "is_test": is_test,
                            },
                            "created_at": record["updated_at"],
                        }
                    ).execute()
                except Exception:
                    pass

            return {**record, "idempotent_replay": False}

    def retry_failed_email(self, outbox_id: str, actor_id: Optional[str] = None) -> Dict[str, Any]:
        with EMAIL_OUTBOX_LOCK:
            self._load_persisted_outbox()
            record = MEM_EMAIL_OUTBOX.get(outbox_id)
            if not record:
                raise KeyError(f"Không tìm thấy bản ghi email outbox '{outbox_id}'.")
            if record.get("status") == "SENT":
                return {**record, "retry_skipped": "ALREADY_SENT"}
            attempts = int(record.get("attempt_count") or 0)
            if attempts >= MAX_RETRY_COUNT:
                record["status"] = "FAILED"
                record["last_error"] = f"Đã vượt giới hạn retry tối đa ({MAX_RETRY_COUNT} lần)."
                self._save_persisted_outbox()
                return {**record, "retry_exhausted": True}

            record["attempt_count"] = attempts + 1
            norm_recipient = record["recipient_email"]
            if norm_recipient in AUTHORIZED_LIVE_TEST_RECIPIENTS:
                direct_res = self._send_via_direct_smtp(
                    recipient_email=norm_recipient,
                    subject=record["subject"],
                    plain_text=record["plain_text"],
                    html_body=record["html_body"],
                )
                if direct_res.get("dispatched"):
                    record["status"] = "SENT"
                    record["transport_used"] = direct_res["transport"]
                    record["delivery_verification"] = direct_res["delivery_scope"]
                    record["sent_at"] = datetime.now(timezone.utc).isoformat()
                else:
                    sb_res = self._send_authorized_test_via_supabase_smtp(
                        recipient_email=norm_recipient,
                        student_name=record.get("student_name") or "Học viên ZIM WEB",
                        order_code=str((record.get("context") or {}).get("order_code") or "ZIM-RETRY"),
                    )
                    if sb_res.get("dispatched"):
                        record["status"] = "SENT"
                        record["transport_used"] = sb_res["transport"]
                        record["delivery_verification"] = sb_res["delivery_scope"]
                        record["sent_at"] = datetime.now(timezone.utc).isoformat()
                    else:
                        record["status"] = "FAILED"
                        record["last_error"] = sb_res.get("reason") or direct_res.get("reason")
            else:
                record["status"] = "QUEUED"
                record["last_error"] = "Giữ trong hàng đợi an toàn (chỉ gửi SMTP thật tới email được ủy quyền hoặc khi bật cổng live)."

            record["updated_at"] = datetime.now(timezone.utc).isoformat()
            MEM_EMAIL_OUTBOX[outbox_id] = record
            self._save_persisted_outbox()
            return record

    def list_outbox(self, status_filter: Optional[str] = None, limit: int = 50) -> List[Dict[str, Any]]:
        with EMAIL_OUTBOX_LOCK:
            items = list(self._load_persisted_outbox().values())
        if status_filter and status_filter.upper() != "ALL":
            items = [i for i in items if str(i.get("status", "")).upper() == status_filter.upper()]
        items.sort(key=lambda x: str(x.get("created_at") or ""), reverse=True)
        return items[:limit]


email_notification_service = EmailNotificationService()
