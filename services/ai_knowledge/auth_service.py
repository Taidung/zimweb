"""Authentication and role-based access control service for ZIM WEB API."""

import os
import time
import hashlib
import threading
import httpx
from typing import Optional, List, Dict, Any
from fastapi import Request, HTTPException, Security, Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from starlette.concurrency import run_in_threadpool
try:
    from .models import UserProfile
except ImportError:
    from models import UserProfile

security_bearer = HTTPBearer(auto_error=False)

# Seed user registry for testing and development
SEED_USERS = {
    "usr_student_01": {
        "id": "usr_student_01",
        "email": "student1@zim.vn",
        "full_name": "Nguyen Van An",
        "roles": ["student"],
        "account_status": "ACTIVE",
    },
    "usr_student_02": {
        "id": "usr_student_02",
        "email": "student2@zim.vn",
        "full_name": "Tran Thi Binh",
        "roles": ["student"],
        "account_status": "ACTIVE",
    },
    "usr_teacher_01": {
        "id": "usr_teacher_01",
        "email": "teacher1@zim.vn",
        "full_name": "Teacher Michael Brown",
        "roles": ["teacher"],
        "account_status": "ACTIVE",
    },
    "usr_teacher_02": {
        "id": "usr_teacher_02",
        "email": "teacher2@zim.vn",
        "full_name": "Teacher Sarah Jenkins",
        "roles": ["teacher"],
        "account_status": "ACTIVE",
    },
    "usr_admin_01": {
        "id": "usr_admin_01",
        "email": "admin@zim.vn",
        "full_name": "ZIM Lead Admin",
        "roles": ["admin"],
        "account_status": "ACTIVE",
    },
}


_JWT_CACHE: Dict[str, tuple[float, dict]] = {}
_JWT_CACHE_LOCK = threading.Lock()
_JWT_CACHE_TTL_SECONDS = 10.0


def verify_supabase_jwt(token: str) -> Optional[dict]:
    """Attempts to verify JWT against remote Supabase Auth if URL is configured."""
    supabase_url = os.getenv("NEXT_PUBLIC_SUPABASE_URL")
    anon_key = os.getenv("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY")
    if not supabase_url or not anon_key:
        return None

    token_key = hashlib.sha256(token.encode("utf-8")).hexdigest()
    now = time.monotonic()
    with _JWT_CACHE_LOCK:
        cached = _JWT_CACHE.get(token_key)
        if cached and (now - cached[0]) < _JWT_CACHE_TTL_SECONDS:
            return cached[1]

    try:
        url = f"{supabase_url.rstrip('/')}/auth/v1/user"
        headers = {
            "apikey": anon_key,
            "Authorization": f"Bearer {token}",
        }
        with httpx.Client(timeout=6.0) as client:
            resp = client.get(url, headers=headers)
            if resp.status_code == 200:
                user_data = resp.json()
                uid = user_data.get("id")
                
                # Fetch actual assigned roles from public.user_roles catalog
                roles = []
                try:
                    roles_url = f"{supabase_url.rstrip('/')}/rest/v1/user_roles?user_id=eq.{uid}&select=role"
                    roles_resp = client.get(roles_url, headers=headers)
                    if roles_resp.status_code == 200:
                        roles = [r["role"] for r in roles_resp.json() if "role" in r]
                except Exception:
                    pass

                if not roles:
                    roles = user_data.get("app_metadata", {}).get("roles", ["student"])

                result = {
                    "id": uid,
                    "email": user_data.get("email"),
                    "email_verified": bool(
                        user_data.get("email_confirmed_at") or user_data.get("confirmed_at")
                    ),
                    "full_name": user_data.get("user_metadata", {}).get("full_name", "Supabase User"),
                    "roles": roles,
                }
                with _JWT_CACHE_LOCK:
                    if len(_JWT_CACHE) >= 256:
                        _JWT_CACHE.clear()
                    _JWT_CACHE[token_key] = (time.monotonic(), result)
                return result
    except Exception:
        pass
    return None


async def get_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_bearer)
) -> UserProfile:
    """Extracts, validates and returns the authenticated user context.
    
    Order of precedence:
    1. Supabase Bearer token verified against Auth API
    2. Trusted development / test headers (X-User-Id, X-User-Role)
    3. If neither is valid, raises HTTP 401 Unauthorized
    """
    # 1. Bearer Token (Authoritative — never falls through to dev headers if invalid!)
    raw_auth_header = request.headers.get("Authorization") or request.headers.get("authorization")
    if (credentials and credentials.credentials) or raw_auth_header:
        token = credentials.credentials if (credentials and credentials.credentials) else ""
        if not token and raw_auth_header and raw_auth_header.lower().startswith("bearer "):
            token = raw_auth_header[7:].strip()
        if token:
            # Check against remote Supabase Auth JWT verification + public.user_roles
            cloud_user = await run_in_threadpool(verify_supabase_jwt, token)
            if cloud_user:
                return UserProfile(
                    id=cloud_user["id"],
                    email=cloud_user.get("email"),
                    email_verified=bool(cloud_user.get("email_verified", False)),
                    full_name=cloud_user.get("full_name", "Student"),
                    roles=cloud_user.get("roles", ["student"]),
                    auth_token=token,
                )
            # Check against deterministic test seed tokens (only in non-production)
            if os.getenv("ENVIRONMENT", "development").lower() != "production":
                for uid, udata in SEED_USERS.items():
                    if token == f"token_{uid}":
                        return UserProfile(
                            id=udata["id"],
                            email=udata["email"],
                            full_name=udata["full_name"],
                            roles=list(udata["roles"]),
                            account_status=udata["account_status"],
                        )
        raise HTTPException(
            status_code=401,
            detail="Invalid, forged, or expired Bearer token.",
        )

    # 2. In-process TestClient Headers ONLY (Strictly blocked on external/TCP HTTP requests unless ALLOW_DEV_AUTH_HEADERS=true)
    client_host = request.client.host if getattr(request, "client", None) else ""
    allow_dev_headers = (
        client_host == "testclient"
        or os.getenv("ALLOW_DEV_AUTH_HEADERS", "false").strip().lower() == "true"
    ) and os.getenv("ENVIRONMENT", "development").lower() != "production"

    dev_user_id = request.headers.get("X-User-Id")
    if allow_dev_headers and dev_user_id:
        if dev_user_id in SEED_USERS:
            base = SEED_USERS[dev_user_id]
            # Never allow X-User-Role to escalate a known SEED_USER's canonical role!
            return UserProfile(
                id=base["id"],
                email=base["email"],
                full_name=base["full_name"],
                roles=list(base["roles"]),
                account_status=base["account_status"],
            )
        dev_role = (request.headers.get("X-User-Role") or "student").strip().lower()
        if dev_role not in ("student", "teacher", "admin"):
            dev_role = "student"
        return UserProfile(
            id=dev_user_id,
            email=f"{dev_user_id}@test.zim.vn",
            full_name=request.headers.get("X-User-Name", f"Test User {dev_user_id}"),
            roles=[dev_role],
        )

    raise HTTPException(
        status_code=401,
        detail="Authentication required. Please provide a valid Bearer token or authorization context."
    )


async def get_optional_current_user(
    request: Request,
    credentials: Optional[HTTPAuthorizationCredentials] = Depends(security_bearer)
) -> Optional[UserProfile]:
    """Extracts authenticated user if provided, otherwise returns None without raising 401."""
    try:
        return await get_current_user(request, credentials)
    except HTTPException:
        return None


def require_role(required_role: str):
    """Enforces that the authenticated user possesses the specified role."""
    def role_checker(user: UserProfile = Depends(get_current_user)) -> UserProfile:
        if required_role not in user.roles and "admin" not in user.roles:
            raise HTTPException(
                status_code=403,
                detail=f"Access forbidden: User does not possess the required '{required_role}' role."
            )
        return user
    return role_checker


require_student = require_role("student")
require_teacher = require_role("teacher")
require_admin = require_role("admin")
