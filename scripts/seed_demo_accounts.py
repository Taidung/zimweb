"""
ZIM WEB — Mission ZIM-10 Fictional Demo Account Provisioning Script
===================================================================
Provisions and synchronizes 16 realistic Vietnamese fictional student identities,
2 fictional teacher identities, and preserves the existing platform Admin.

Authoritative Rules:
- Never run in production (`ENVIRONMENT == 'production'`).
- Purely fictional Vietnamese names. Zero real identities.
- Uses real Supabase Auth (`auth.admin.create_user` / `auth.admin.update_user_by_id`).
- Strictly idempotent: safe to run multiple times without duplicating data.
- Preserves all 12-week longitudinal learning history on the 16 pilot students.
- Preserves class memberships in Class A (Cohort A) and Class B (Cohort B).
- Marks accounts with `is_demo: True` in user metadata.
"""

import os
import sys
import uuid
from typing import Dict, Any, List
from dotenv import load_dotenv

# Load local environment variables
load_dotenv(".env.local")
load_dotenv(".env")

# 1. Production safety gate
ENV = os.getenv("ENVIRONMENT", "development").lower()
NODE_ENV = os.getenv("NODE_ENV", "development").lower()
if ENV == "production" or NODE_ENV == "production":
    print("CRITICAL: Demo account seeding is strictly forbidden in PRODUCTION!")
    sys.exit(1)

try:
    from supabase import create_client, Client
except ImportError:
    print("Error: 'supabase' package is required. Install via pip install supabase.")
    sys.exit(1)

SUPABASE_URL = os.getenv("SUPABASE_URL") or os.getenv("NEXT_PUBLIC_SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("SUPABASE_SECRET_KEY")

if not SUPABASE_URL or not SUPABASE_KEY:
    print("Error: Missing SUPABASE_URL or SUPABASE_SERVICE_ROLE_KEY in environment.")
    sys.exit(1)

client: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Class IDs
CLASS_A_ID = "aaaaaaaa-5565-4444-8888-aaaaaaaaaaaa"
CLASS_B_ID = "bbbbbbbb-5565-4444-8888-bbbbbbbbbbbb"

# Standard development passwords
STUDENT_DEV_PASSWORD = os.environ["DEMO_STUDENT_PASSWORD"]
TEACHER_DEV_PASSWORD = os.environ["DEMO_TEACHER_PASSWORD"]
ADMIN_DEV_PASSWORD = os.environ["DEMO_ADMIN_PASSWORD"]

# -----------------------------------------------------------------------------
# 2. Account Specifications
# -----------------------------------------------------------------------------

ADMIN_SPEC: Dict[str, Any] = {
    "id": "33333333-cccc-4444-8888-333333333333",
    "email": "admin@zimweb.vn",
    "legacy_email": "test_admin@zim.vn",
    "full_name": "Ban Quản trị ZIM WEB",
    "display_name": "Quản trị viên",
    "role": "admin",
    "display_role": "Quản trị",
    "password": ADMIN_DEV_PASSWORD,
    "phone": "0901000001",
}

TEACHERS_SPEC: List[Dict[str, Any]] = [
    {
        "id": "11111111-aaaa-4444-8888-111111111111",
        "email": "teacher_a@zimweb.vn",
        "legacy_email": "test_teacher_a@zim.vn",
        "full_name": "Trần Gia Huy",
        "display_name": "Thầy Gia Huy",
        "role": "teacher",
        "display_role": "Giảng viên",
        "class_id": CLASS_A_ID,
        "class_name": "Class A (Cohort A)",
        "password": TEACHER_DEV_PASSWORD,
        "phone": "0902000001",
    },
    {
        "id": "22222222-bbbb-4444-8888-222222222222",
        "email": "teacher_b@zimweb.vn",
        "legacy_email": "test_teacher_b@zim.vn",
        "full_name": "Nguyễn Thu Trang",
        "display_name": "Cô Thu Trang",
        "role": "teacher",
        "display_role": "Giảng viên",
        "class_id": CLASS_B_ID,
        "class_name": "Class B (Cohort B)",
        "password": TEACHER_DEV_PASSWORD,
        "phone": "0902000002",
    },
]

STUDENTS_SPEC: List[Dict[str, Any]] = [
    # Cohort A (8 students)
    {
        "id": "6e97795a-488c-45e8-8dc2-c7252a4bc7fa",
        "email": "student_a1@zimweb.vn",
        "legacy_email": "pilot_student_01@zimweb.test",
        "full_name": "Nguyễn Minh Anh",
        "display_name": "Minh Anh",
        "role": "student",
        "display_role": "Học viên",
        "class_id": CLASS_A_ID,
        "class_name": "Class A",
        "curr_band": 5.0,
        "target_band": 6.5,
        "password": STUDENT_DEV_PASSWORD,
        "phone": "0903000001",
    },
    {
        "id": "5d6837da-52da-4b33-a000-a4b69745b85e",
        "email": "student_a2@zimweb.vn",
        "legacy_email": "pilot_student_02@zimweb.test",
        "full_name": "Trần Đức Minh",
        "display_name": "Đức Minh",
        "role": "student",
        "display_role": "Học viên",
        "class_id": CLASS_A_ID,
        "class_name": "Class A",
        "curr_band": 5.5,
        "target_band": 6.5,
        "password": STUDENT_DEV_PASSWORD,
        "phone": "0903000002",
    },
    {
        "id": "f7cda817-58d4-4e81-8e2d-a1141fc9bf13",
        "email": "student_a3@zimweb.vn",
        "legacy_email": "pilot_student_03@zimweb.test",
        "full_name": "Lê Khánh Linh",
        "display_name": "Khánh Linh",
        "role": "student",
        "display_role": "Học viên",
        "class_id": CLASS_A_ID,
        "class_name": "Class A",
        "curr_band": 5.0,
        "target_band": 6.5,
        "password": STUDENT_DEV_PASSWORD,
        "phone": "0903000003",
    },
    {
        "id": "b2388043-a4e9-4c13-9de2-f67806d2bcc1",
        "email": "student_a4@zimweb.vn",
        "legacy_email": "pilot_student_04@zimweb.test",
        "full_name": "Phạm Gia Bảo",
        "display_name": "Gia Bảo",
        "role": "student",
        "display_role": "Học viên",
        "class_id": CLASS_A_ID,
        "class_name": "Class A",
        "curr_band": 5.5,
        "target_band": 6.5,
        "password": STUDENT_DEV_PASSWORD,
        "phone": "0903000004",
    },
    {
        "id": "a6c13304-c18d-4bc9-a2f5-75e46d8bd04d",
        "email": "student_a5@zimweb.vn",
        "legacy_email": "pilot_student_05@zimweb.test",
        "full_name": "Đặng Quốc Tuấn",
        "display_name": "Quốc Tuấn",
        "role": "student",
        "display_role": "Học viên",
        "class_id": CLASS_A_ID,
        "class_name": "Class A",
        "curr_band": 5.5,
        "target_band": 6.5,
        "password": STUDENT_DEV_PASSWORD,
        "phone": "0903000005",
    },
    {
        "id": "669d26dc-d6d7-476c-8304-73c08a163ab6",
        "email": "student_a6@zimweb.vn",
        "legacy_email": "pilot_student_06@zimweb.test",
        "full_name": "Vũ Mai Phương",
        "display_name": "Mai Phương",
        "role": "student",
        "display_role": "Học viên",
        "class_id": CLASS_A_ID,
        "class_name": "Class A",
        "curr_band": 5.0,
        "target_band": 6.5,
        "password": STUDENT_DEV_PASSWORD,
        "phone": "0903000006",
    },
    {
        "id": "cc934cf7-d971-46d9-b816-3824093ae636",
        "email": "student_a7@zimweb.vn",
        "legacy_email": "pilot_student_07@zimweb.test",
        "full_name": "Bùi Minh Khôi",
        "display_name": "Minh Khôi",
        "role": "student",
        "display_role": "Học viên",
        "class_id": CLASS_A_ID,
        "class_name": "Class A",
        "curr_band": 5.5,
        "target_band": 6.5,
        "password": STUDENT_DEV_PASSWORD,
        "phone": "0903000007",
    },
    {
        "id": "2111fd84-fe65-495f-a057-635483a7e02b",
        "email": "student_a8@zimweb.vn",
        "legacy_email": "pilot_student_08@zimweb.test",
        "full_name": "Đỗ Hoàng Yến",
        "display_name": "Hoàng Yến",
        "role": "student",
        "display_role": "Học viên",
        "class_id": CLASS_A_ID,
        "class_name": "Class A",
        "curr_band": 5.0,
        "target_band": 6.5,
        "password": STUDENT_DEV_PASSWORD,
        "phone": "0903000008",
    },

    # Cohort B (8 students)
    {
        "id": "be61d091-da89-4b4a-aeda-af9ec291cfa0",
        "email": "student_b1@zimweb.vn",
        "legacy_email": "pilot_student_09@zimweb.test",
        "full_name": "Hoàng Ngọc Hà",
        "display_name": "Ngọc Hà",
        "role": "student",
        "display_role": "Học viên",
        "class_id": CLASS_B_ID,
        "class_name": "Class B",
        "curr_band": 5.5,
        "target_band": 6.5,
        "password": STUDENT_DEV_PASSWORD,
        "phone": "0903000009",
    },
    {
        "id": "db7fd800-9a94-44ce-8635-2086108686cd",
        "email": "student_b2@zimweb.vn",
        "legacy_email": "pilot_student_10@zimweb.test",
        "full_name": "Vũ Quang Huy",
        "display_name": "Quang Huy",
        "role": "student",
        "display_role": "Học viên",
        "class_id": CLASS_B_ID,
        "class_name": "Class B",
        "curr_band": 5.0,
        "target_band": 6.5,
        "password": STUDENT_DEV_PASSWORD,
        "phone": "0903000010",
    },
    {
        "id": "c194c4c4-ee42-49bd-b07e-10b821a35306",
        "email": "student_b3@zimweb.vn",
        "legacy_email": "pilot_student_11@zimweb.test",
        "full_name": "Đỗ Phương Thảo",
        "display_name": "Phương Thảo",
        "role": "student",
        "display_role": "Học viên",
        "class_id": CLASS_B_ID,
        "class_name": "Class B",
        "curr_band": 5.5,
        "target_band": 6.5,
        "password": STUDENT_DEV_PASSWORD,
        "phone": "0903000011",
    },
    {
        "id": "e9fef3ea-cc8d-428e-8dd3-c92668988e38",
        "email": "student_b4@zimweb.vn",
        "legacy_email": "pilot_student_12@zimweb.test",
        "full_name": "Bùi Thành Nam",
        "display_name": "Thành Nam",
        "role": "student",
        "display_role": "Học viên",
        "class_id": CLASS_B_ID,
        "class_name": "Class B",
        "curr_band": 5.0,
        "target_band": 6.5,
        "password": STUDENT_DEV_PASSWORD,
        "phone": "0903000012",
    },
    {
        "id": "5b11ba8a-6e34-4ad8-b11e-0f9ac62fa37d",
        "email": "student_b5@zimweb.vn",
        "legacy_email": "pilot_student_13@zimweb.test",
        "full_name": "Phan Nhật Minh",
        "display_name": "Nhật Minh",
        "role": "student",
        "display_role": "Học viên",
        "class_id": CLASS_B_ID,
        "class_name": "Class B",
        "curr_band": 5.5,
        "target_band": 6.5,
        "password": STUDENT_DEV_PASSWORD,
        "phone": "0903000013",
    },
    {
        "id": "be565c75-9ce7-45a3-9574-2216a3eef9ee",
        "email": "student_b6@zimweb.vn",
        "legacy_email": "pilot_student_14@zimweb.test",
        "full_name": "Cao Thùy Dương",
        "display_name": "Thùy Dương",
        "role": "student",
        "display_role": "Học viên",
        "class_id": CLASS_B_ID,
        "class_name": "Class B",
        "curr_band": 5.0,
        "target_band": 6.5,
        "password": STUDENT_DEV_PASSWORD,
        "phone": "0903000014",
    },
    {
        "id": "91adb0d3-d626-465c-9425-689c27628506",
        "email": "student_b7@zimweb.vn",
        "legacy_email": "pilot_student_15@zimweb.test",
        "full_name": "Trịnh Bảo Ngọc",
        "display_name": "Bảo Ngọc",
        "role": "student",
        "display_role": "Học viên",
        "class_id": CLASS_B_ID,
        "class_name": "Class B",
        "curr_band": 5.5,
        "target_band": 6.5,
        "password": STUDENT_DEV_PASSWORD,
        "phone": "0903000015",
    },
    {
        "id": "af46f95a-fc14-4a4a-8b18-5be336c0db4b",
        "email": "student_b8@zimweb.vn",
        "legacy_email": "pilot_student_16@zimweb.test",
        "full_name": "Dương Tuấn Kiệt",
        "display_name": "Tuấn Kiệt",
        "role": "student",
        "display_role": "Học viên",
        "class_id": CLASS_B_ID,
        "class_name": "Class B",
        "curr_band": 5.5,
        "target_band": 6.5,
        "password": STUDENT_DEV_PASSWORD,
        "phone": "0903000016",
    },
]

def sync_account(spec: Dict[str, Any]):
    """Syncs a single account to Supabase Auth, profiles, user_roles, and class_members."""
    uid = spec["id"]
    email = spec["email"]
    legacy_email = spec.get("legacy_email")
    password = spec["password"]
    full_name = spec["full_name"]
    display_name = spec["display_name"]
    role = spec["role"]
    phone = spec.get("phone", "")
    class_id = spec.get("class_id")

    # 1. Look up user in auth
    all_users = client.auth.admin.list_users()
    existing_user = None
    for u in all_users:
        if u.id == uid or u.email == email or (legacy_email and u.email == legacy_email):
            existing_user = u
            break

    user_meta = {
        "full_name": full_name,
        "display_name": display_name,
        "role": role,
        "is_demo": True,
        "sub": uid
    }

    if existing_user:
        # Update existing user credentials & metadata
        try:
            client.auth.admin.update_user_by_id(existing_user.id, {
                "email": email,
                "password": password,
                "email_confirm": True,
                "user_metadata": user_meta
            })
            print(f"  [AUTH] Updated Auth user: {email} (ID: {existing_user.id})")
        except Exception as e:
            print(f"  [AUTH WARN] Could not update email/password for {email}: {e}")
    else:
        # Create user
        try:
            client.auth.admin.create_user({
                "id": uid,
                "email": email,
                "password": password,
                "email_confirm": True,
                "user_metadata": user_meta
            })
            print(f"  [AUTH] Created Auth user: {email} (ID: {uid})")
        except Exception as e:
            print(f"  [AUTH WARN] Could not create user {email}: {e}")

    # Also update legacy email account password if it's different and exists (for test backward-compatibility)
    if legacy_email and legacy_email != email:
        for u in all_users:
            if u.email == legacy_email and u.id != uid:
                try:
                    client.auth.admin.update_user_by_id(u.id, {"password": password})
                    print(f"  [AUTH] Synchronized password on legacy account: {legacy_email}")
                except Exception:
                    pass

    # 2. Sync profile
    profile_data = {
        "id": uid,
        "full_name": full_name,
        "display_name": display_name,
        "phone_number": phone,
        "account_status": "ACTIVE",
        "locale": "vi",
        "preferred_language": "vi"
    }
    client.table("profiles").upsert(profile_data, on_conflict="id").execute()
    print(f"  [DB] Synced profile: {full_name}")

    # 3. Sync user_roles
    role_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, f"role-{uid}-{role}"))
    client.table("user_roles").upsert({
        "id": role_id,
        "user_id": uid,
        "role": role
    }, on_conflict="user_id,role").execute()
    print(f"  [DB] Synced role: {role} for {full_name}")

    # 4. Sync class_members if class_id is specified
    if class_id and role == "student":
        existing_cm = client.table("class_members").select("id").eq("class_id", class_id).eq("student_id", uid).execute()
        if not existing_cm.data:
            client.table("class_members").insert({
                "id": str(uuid.uuid4()),
                "class_id": class_id,
                "student_id": uid,
                "enrollment_status": "ENROLLED"
            }).execute()
            print(f"  [DB] Enrolled in class {class_id}")
        else:
            print(f"  [DB] Verified enrollment in class {class_id}")


def main():
    print("===================================================================")
    print("ZIM WEB — SEEDING FICTIONAL DEMO ACCOUNTS (MISSION ZIM-10)")
    print("===================================================================")

    # 1. Admin Account
    print("\n--- 1. Syncing Admin (Quản trị) ---")
    sync_account(ADMIN_SPEC)

    # 2. Teacher Accounts
    print("\n--- 2. Syncing Fictional Teachers ---")
    for t in TEACHERS_SPEC:
        sync_account(t)

    # 3. 16 Fictional Students
    print("\n--- 3. Syncing 16 Fictional Students ---")
    for s in STUDENTS_SPEC:
        sync_account(s)

    print("\n===================================================================")
    print("DEMO ACCOUNT SEEDING COMPLETE!")
    print(f"Admin:    {ADMIN_SPEC['email']} (Password: {ADMIN_DEV_PASSWORD})")
    print(f"Teachers: {len(TEACHERS_SPEC)} accounts (Password: {TEACHER_DEV_PASSWORD})")
    print(f"Students: {len(STUDENTS_SPEC)} accounts (Password: {STUDENT_DEV_PASSWORD})")
    print("All demo accounts are real Supabase Auth accounts with server-side roles.")
    print("===================================================================")

if __name__ == "__main__":
    main()
