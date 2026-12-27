"""Durable, hashed, atomic Student Activation & Course Unlock service.

Supports a single authoritative storage backend per runtime (no dual-write split-brain):
- `supabase`: Cloud PostgreSQL (`activation_codes`, `student_course_unlocks`, `activation_audit_logs`
  + atomic `redeem_student_activation_code` RPC).
- `sqlite`: Local durable SQLite (`data/activation_codes.sqlite3`) for local development / isolated tests.
"""

from __future__ import annotations

import hashlib
import os
import secrets
import sqlite3
import threading
import uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional


class ActivationService:
    """Single-authoritative activation code & student course unlock store."""

    def __init__(
        self,
        db_path: Optional[str | Path] = None,
        supabase_client: Optional[Any] = None,
        backend_mode: Optional[str] = None,
    ) -> None:
        self._supabase = supabase_client
        requested = (
            backend_mode or os.getenv("ACTIVATION_STORAGE_BACKEND", "auto")
        ).strip().lower()

        if db_path is not None or requested == "sqlite":
            self.storage_mode = "sqlite"
        elif requested == "supabase":
            if self._supabase is None:
                raise ValueError("Supabase client required when backend_mode='supabase'.")
            self.storage_mode = "supabase"
        elif self._supabase is not None and self._probe_supabase_tables():
            self.storage_mode = "supabase"
        else:
            self.storage_mode = "sqlite"

        if db_path is None:
            default_path = Path(__file__).resolve().parents[2] / "data" / "activation_codes.sqlite3"
            self._db_path = str(default_path)
        else:
            self._db_path = str(db_path)

        self._lock = threading.RLock()
        if self.storage_mode == "sqlite":
            Path(self._db_path).parent.mkdir(parents=True, exist_ok=True)
            self._init_schema()

    def _probe_supabase_tables(self) -> bool:
        try:
            self._supabase.table("activation_codes").select("id").limit(1).execute()
            return True
        except Exception:
            return False

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(
            self._db_path,
            timeout=15.0,
            isolation_level=None,
            check_same_thread=False,
        )
        conn.row_factory = sqlite3.Row
        return conn

    def _init_schema(self) -> None:
        with self._lock, self._connect() as conn:
            conn.execute("PRAGMA journal_mode=WAL;")
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS activation_codes (
                    id TEXT PRIMARY KEY,
                    code_hash TEXT NOT NULL UNIQUE,
                    code_hint TEXT NOT NULL,
                    order_code TEXT NOT NULL,
                    course_id TEXT NOT NULL,
                    student_email TEXT NOT NULL,
                    student_user_id TEXT,
                    issued_by TEXT NOT NULL,
                    issued_at TEXT NOT NULL,
                    expires_at TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'ISSUED',
                    used_by_user_id TEXT,
                    used_by_email TEXT,
                    used_at TEXT,
                    idempotency_key TEXT UNIQUE
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS student_course_unlocks (
                    user_id TEXT NOT NULL,
                    course_id TEXT NOT NULL,
                    activation_code_id TEXT NOT NULL,
                    order_code TEXT NOT NULL,
                    unlocked_at TEXT NOT NULL,
                    PRIMARY KEY (user_id, course_id)
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS activation_audit_logs (
                    id TEXT PRIMARY KEY,
                    event_type TEXT NOT NULL,
                    actor_user_id TEXT,
                    actor_email TEXT,
                    course_id TEXT,
                    order_code TEXT,
                    code_hint TEXT,
                    detail TEXT,
                    created_at TEXT NOT NULL
                )
                """
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_activation_codes_email ON activation_codes (student_email)"
            )
            conn.execute(
                "CREATE INDEX IF NOT EXISTS idx_student_unlocks_user ON student_course_unlocks (user_id)"
            )

    @staticmethod
    def normalize_email(email: Optional[str]) -> str:
        return (email or "").strip().lower()

    @staticmethod
    def hash_code(code: str) -> str:
        normalized = (code or "").strip().upper()
        return hashlib.sha256(normalized.encode("utf-8")).hexdigest()

    @staticmethod
    def mask_code(code: str) -> str:
        normalized = (code or "").strip().upper()
        if len(normalized) <= 4:
            return "****"
        return (
            f"ZIM-ACT-****{normalized[-2:]}"
            if normalized.startswith("ZIM-ACT-")
            else f"****{normalized[-2:]}"
        )

    @staticmethod
    def _now_iso() -> str:
        return datetime.now(timezone.utc).isoformat()

    def _write_audit(
        self,
        conn: sqlite3.Connection,
        event_type: str,
        actor_user_id: Optional[str],
        actor_email: Optional[str],
        course_id: Optional[str],
        order_code: Optional[str],
        code_hint: Optional[str],
        detail: str,
    ) -> None:
        conn.execute(
            """
            INSERT INTO activation_audit_logs
                (id, event_type, actor_user_id, actor_email, course_id, order_code, code_hint, detail, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                str(uuid.uuid4()),
                event_type,
                actor_user_id,
                self.normalize_email(actor_email),
                course_id,
                order_code,
                code_hint,
                detail,
                self._now_iso(),
            ),
        )

    def _issue_supabase(
        self,
        order_code: str,
        norm_email: str,
        course_id: str,
        issued_by: str,
        student_user_id: Optional[str],
        ttl_hours: int,
        idem: Optional[str],
    ) -> Dict[str, Any]:
        now = datetime.now(timezone.utc)
        now_iso = now.isoformat()
        expires_iso = (now + timedelta(hours=ttl_hours)).isoformat()

        if idem:
            existing_res = (
                self._supabase.table("activation_codes")
                .select("id,status,order_code,course_id,student_email,code_hint,issued_by,issued_at,expires_at")
                .eq("idempotency_key", idem)
                .limit(1)
                .execute()
            )
            if existing_res.data:
                row = existing_res.data[0]
                return {**row, "idempotent_replay": True}

        code = f"ZIM-ACT-{secrets.token_hex(4).upper()}"
        code_hash = self.hash_code(code)
        code_hint = self.mask_code(code)
        record_id = str(uuid.uuid4())

        payload = {
            "id": record_id,
            "code_hash": code_hash,
            "code_hint": code_hint,
            "order_code": order_code,
            "course_id": course_id,
            "student_email": norm_email,
            "student_user_id": student_user_id,
            "issued_by": issued_by,
            "issued_at": now_iso,
            "expires_at": expires_iso,
            "status": "ISSUED",
            "idempotency_key": idem,
        }
        self._supabase.table("activation_codes").insert(payload).execute()
        self._supabase.table("activation_audit_logs").insert(
            {
                "id": str(uuid.uuid4()),
                "event_type": "ISSUE",
                "actor_user_id": issued_by,
                "actor_email": norm_email,
                "course_id": course_id,
                "order_code": order_code,
                "code_hint": code_hint,
                "detail": f"Issued activation code for order {order_code}",
                "created_at": now_iso,
            }
        ).execute()

        return {
            "id": record_id,
            "status": "ISSUED",
            "order_code": order_code,
            "course_id": course_id,
            "student_email": norm_email,
            "student_user_id": student_user_id,
            "issued_by": issued_by,
            "issued_at": now_iso,
            "expires_at": expires_iso,
            "code_hint": code_hint,
            "activation_code": code,
            "idempotent_replay": False,
        }

    def _redeem_supabase(
        self,
        activation_code: str,
        user_id: str,
        norm_email: str,
        requested_course_id: Optional[str],
    ) -> Dict[str, Any]:
        code_hash = self.hash_code(activation_code)
        rpc_res = self._supabase.rpc(
            "redeem_student_activation_code",
            {
                "p_code_hash": code_hash,
                "p_user_id": user_id,
                "p_user_email": norm_email,
                "p_requested_course_id": requested_course_id,
            },
        ).execute()
        data = rpc_res.data
        if isinstance(data, list):
            data = data[0] if data else {}
        if not isinstance(data, dict):
            raise RuntimeError("Invalid RPC response from redeem_student_activation_code.")

        outcome = str(data.get("outcome") or "").upper()
        if outcome == "NOT_FOUND":
            raise LookupError("Mã kích hoạt không hợp lệ hoặc chưa được Admin cấp.")
        if outcome == "ALREADY_USED":
            raise FileExistsError("Mã kích hoạt này đã được sử dụng.")
        if outcome == "EXPIRED":
            raise TimeoutError("Mã kích hoạt đã hết hạn. Vui lòng liên hệ Admin để cấp lại.")
        if outcome == "EMAIL_MISMATCH":
            raise PermissionError("Mã kích hoạt này được cấp cho một tài khoản Email khác.")
        if outcome == "USER_MISMATCH":
            raise PermissionError("Mã kích hoạt này thuộc về một tài khoản học viên khác.")
        if outcome == "COURSE_MISMATCH":
            raise PermissionError("Mã kích hoạt không áp dụng cho khóa học này.")
        if outcome in ("REVOKED", "EMAIL_REQUIRED"):
            raise PermissionError("Không thể kích hoạt mã với tài khoản hiện tại.")
        if outcome != "SUCCESS":
            raise RuntimeError(f"Unexpected activation RPC outcome: {outcome}")

        return {
            "unlocked": True,
            "course_id": data.get("course_id"),
            "order_code": data.get("order_code"),
            "code_hint": data.get("code_hint"),
            "unlocked_at": data.get("unlocked_at"),
        }

    def issue_code(
        self,
        order_code: str,
        student_email: str,
        course_id: str,
        issued_by: str,
        student_user_id: Optional[str] = None,
        ttl_hours: int = 72,
        idempotency_key: Optional[str] = None,
    ) -> Dict[str, Any]:
        norm_email = self.normalize_email(student_email)
        if not norm_email or "@" not in norm_email:
            raise ValueError("Email học viên không hợp lệ.")
        if ttl_hours <= 0:
            raise ValueError("ttl_hours phải lớn hơn 0.")

        idem = (idempotency_key or "").strip() or None
        if self.storage_mode == "supabase":
            return self._issue_supabase(
                order_code=order_code,
                norm_email=norm_email,
                course_id=course_id,
                issued_by=issued_by,
                student_user_id=student_user_id,
                ttl_hours=ttl_hours,
                idem=idem,
            )

        now = datetime.now(timezone.utc)
        now_iso = now.isoformat()
        expires_iso = (now + timedelta(hours=ttl_hours)).isoformat()

        with self._lock, self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE;")
            try:
                if idem:
                    existing = conn.execute(
                        "SELECT * FROM activation_codes WHERE idempotency_key = ?",
                        (idem,),
                    ).fetchone()
                    if existing:
                        conn.execute("COMMIT;")
                        return {
                            "id": existing["id"],
                            "status": existing["status"],
                            "order_code": existing["order_code"],
                            "course_id": existing["course_id"],
                            "student_email": existing["student_email"],
                            "code_hint": existing["code_hint"],
                            "issued_by": existing["issued_by"],
                            "issued_at": existing["issued_at"],
                            "expires_at": existing["expires_at"],
                            "idempotent_replay": True,
                        }

                code = f"ZIM-ACT-{secrets.token_hex(4).upper()}"
                code_hash = self.hash_code(code)
                code_hint = self.mask_code(code)
                record_id = str(uuid.uuid4())

                conn.execute(
                    """
                    INSERT INTO activation_codes (
                        id, code_hash, code_hint, order_code, course_id,
                        student_email, student_user_id, issued_by, issued_at,
                        expires_at, status, idempotency_key
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'ISSUED', ?)
                    """,
                    (
                        record_id,
                        code_hash,
                        code_hint,
                        order_code,
                        course_id,
                        norm_email,
                        student_user_id,
                        issued_by,
                        now_iso,
                        expires_iso,
                        idem,
                    ),
                )
                self._write_audit(
                    conn,
                    event_type="ISSUE",
                    actor_user_id=issued_by,
                    actor_email=norm_email,
                    course_id=course_id,
                    order_code=order_code,
                    code_hint=code_hint,
                    detail=f"Issued activation code for order {order_code}",
                )
                conn.execute("COMMIT;")
                return {
                    "id": record_id,
                    "status": "ISSUED",
                    "order_code": order_code,
                    "course_id": course_id,
                    "student_email": norm_email,
                    "student_user_id": student_user_id,
                    "issued_by": issued_by,
                    "issued_at": now_iso,
                    "expires_at": expires_iso,
                    "code_hint": code_hint,
                    "activation_code": code,
                    "idempotent_replay": False,
                }
            except Exception:
                conn.execute("ROLLBACK;")
                raise

    def redeem_code(
        self,
        activation_code: str,
        user_id: str,
        user_email: Optional[str],
        email_verified: bool = True,
        requested_course_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        norm_email = self.normalize_email(user_email)
        if not norm_email:
            raise PermissionError("Tài khoản chưa có email xác thực hợp lệ.")
        if not email_verified:
            raise PermissionError("Email của tài khoản chưa được xác minh. Vui lòng xác thực email trước khi kích hoạt.")

        if self.storage_mode == "supabase":
            return self._redeem_supabase(
                activation_code=activation_code,
                user_id=user_id,
                norm_email=norm_email,
                requested_course_id=requested_course_id,
            )

        code_hash = self.hash_code(activation_code)
        hint = self.mask_code(activation_code)
        now = datetime.now(timezone.utc)
        now_iso = now.isoformat()

        with self._lock, self._connect() as conn:
            conn.execute("BEGIN IMMEDIATE;")
            try:
                row = conn.execute(
                    "SELECT * FROM activation_codes WHERE code_hash = ?",
                    (code_hash,),
                ).fetchone()
                if not row:
                    self._write_audit(
                        conn,
                        event_type="UNLOCK_REJECTED_NOT_FOUND",
                        actor_user_id=user_id,
                        actor_email=norm_email,
                        course_id=requested_course_id,
                        order_code=None,
                        code_hint=hint,
                        detail="Activation code hash not found",
                    )
                    conn.execute("COMMIT;")
                    raise LookupError("Mã kích hoạt không hợp lệ hoặc chưa được Admin cấp.")

                if row["status"] == "USED":
                    self._write_audit(
                        conn,
                        event_type="UNLOCK_REJECTED_ALREADY_USED",
                        actor_user_id=user_id,
                        actor_email=norm_email,
                        course_id=row["course_id"],
                        order_code=row["order_code"],
                        code_hint=row["code_hint"],
                        detail="Attempted reuse of already-used activation code",
                    )
                    conn.execute("COMMIT;")
                    raise FileExistsError("Mã kích hoạt này đã được sử dụng.")

                if row["status"] == "REVOKED":
                    self._write_audit(
                        conn,
                        event_type="UNLOCK_REJECTED_REVOKED",
                        actor_user_id=user_id,
                        actor_email=norm_email,
                        course_id=row["course_id"],
                        order_code=row["order_code"],
                        code_hint=row["code_hint"],
                        detail="Attempted use of revoked activation code",
                    )
                    conn.execute("COMMIT;")
                    raise PermissionError("Mã kích hoạt này đã bị thu hồi.")

                expires_at = datetime.fromisoformat(row["expires_at"])
                if expires_at.tzinfo is None:
                    expires_at = expires_at.replace(tzinfo=timezone.utc)
                if row["status"] == "EXPIRED" or expires_at <= now:
                    conn.execute(
                        "UPDATE activation_codes SET status = 'EXPIRED' WHERE id = ? AND status = 'ISSUED'",
                        (row["id"],),
                    )
                    self._write_audit(
                        conn,
                        event_type="UNLOCK_REJECTED_EXPIRED",
                        actor_user_id=user_id,
                        actor_email=norm_email,
                        course_id=row["course_id"],
                        order_code=row["order_code"],
                        code_hint=row["code_hint"],
                        detail="Activation code expired before redemption",
                    )
                    conn.execute("COMMIT;")
                    raise TimeoutError("Mã kích hoạt đã hết hạn. Vui lòng liên hệ Admin để cấp lại.")

                if row["student_email"] != norm_email:
                    self._write_audit(
                        conn,
                        event_type="UNLOCK_REJECTED_EMAIL_MISMATCH",
                        actor_user_id=user_id,
                        actor_email=norm_email,
                        course_id=row["course_id"],
                        order_code=row["order_code"],
                        code_hint=row["code_hint"],
                        detail="Email mismatch against issued target",
                    )
                    conn.execute("COMMIT;")
                    raise PermissionError("Mã kích hoạt này được cấp cho một tài khoản Email khác.")

                if row["student_user_id"] and row["student_user_id"] != user_id:
                    self._write_audit(
                        conn,
                        event_type="UNLOCK_REJECTED_USER_MISMATCH",
                        actor_user_id=user_id,
                        actor_email=norm_email,
                        course_id=row["course_id"],
                        order_code=row["order_code"],
                        code_hint=row["code_hint"],
                        detail="User ID mismatch against issued target user",
                    )
                    conn.execute("COMMIT;")
                    raise PermissionError("Mã kích hoạt này thuộc về một tài khoản học viên khác.")

                if requested_course_id and requested_course_id != row["course_id"]:
                    self._write_audit(
                        conn,
                        event_type="UNLOCK_REJECTED_COURSE_MISMATCH",
                        actor_user_id=user_id,
                        actor_email=norm_email,
                        course_id=requested_course_id,
                        order_code=row["order_code"],
                        code_hint=row["code_hint"],
                        detail=f"Requested course {requested_course_id} != issued course {row['course_id']}",
                    )
                    conn.execute("COMMIT;")
                    raise PermissionError("Mã kích hoạt không áp dụng cho khóa học này.")

                upd = conn.execute(
                    """
                    UPDATE activation_codes
                    SET status = 'USED',
                        used_by_user_id = ?,
                        used_by_email = ?,
                        used_at = ?
                    WHERE id = ? AND status = 'ISSUED'
                    """,
                    (user_id, norm_email, now_iso, row["id"]),
                )
                if upd.rowcount != 1:
                    conn.execute("ROLLBACK;")
                    raise FileExistsError("Mã kích hoạt này đã được sử dụng.")

                conn.execute(
                    """
                    INSERT OR IGNORE INTO student_course_unlocks
                        (user_id, course_id, activation_code_id, order_code, unlocked_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (user_id, row["course_id"], row["id"], row["order_code"], now_iso),
                )
                self._write_audit(
                    conn,
                    event_type="UNLOCK_SUCCESS",
                    actor_user_id=user_id,
                    actor_email=norm_email,
                    course_id=row["course_id"],
                    order_code=row["order_code"],
                    code_hint=row["code_hint"],
                    detail="Student successfully redeemed activation code",
                )
                conn.execute("COMMIT;")
                return {
                    "unlocked": True,
                    "course_id": row["course_id"],
                    "order_code": row["order_code"],
                    "code_hint": row["code_hint"],
                    "unlocked_at": now_iso,
                }
            except (LookupError, FileExistsError, TimeoutError, PermissionError):
                raise
            except Exception:
                conn.execute("ROLLBACK;")
                raise

    def get_student_unlocks(
        self, user_id: str, course_id: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        if self.storage_mode == "supabase":
            q = (
                self._supabase.table("student_course_unlocks")
                .select("user_id,course_id,order_code,unlocked_at")
                .eq("user_id", user_id)
            )
            if course_id:
                q = q.eq("course_id", course_id)
            res = q.order("unlocked_at", desc=True).execute()
            return list(res.data or [])

        with self._lock, self._connect() as conn:
            if course_id:
                rows = conn.execute(
                    """
                    SELECT u.user_id, u.course_id, u.order_code, u.unlocked_at, c.code_hint
                    FROM student_course_unlocks u
                    LEFT JOIN activation_codes c ON c.id = u.activation_code_id
                    WHERE u.user_id = ? AND u.course_id = ?
                    ORDER BY u.unlocked_at DESC
                    """,
                    (user_id, course_id),
                ).fetchall()
            else:
                rows = conn.execute(
                    """
                    SELECT u.user_id, u.course_id, u.order_code, u.unlocked_at, c.code_hint
                    FROM student_course_unlocks u
                    LEFT JOIN activation_codes c ON c.id = u.activation_code_id
                    WHERE u.user_id = ?
                    ORDER BY u.unlocked_at DESC
                    """,
                    (user_id,),
                ).fetchall()
            return [dict(r) for r in rows]

    def list_audit_logs(self, limit: int = 50) -> List[Dict[str, Any]]:
        if self.storage_mode == "supabase":
            res = (
                self._supabase.table("activation_audit_logs")
                .select("*")
                .order("created_at", desc=True)
                .limit(limit)
                .execute()
            )
            return list(res.data or [])

        with self._lock, self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM activation_audit_logs ORDER BY created_at DESC LIMIT ?",
                (limit,),
            ).fetchall()
            return [dict(r) for r in rows]
