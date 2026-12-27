# 06 — SIX PRODUCT AI AGENTS ACCEPTANCE

**Trạng thái tổng thể:** `PARTIALLY_VERIFIED`

## 1. Bảng trạng thái 6 Product AI Agents

| Agent ID | Roles (`AGENT_ROLE_MATRIX`) | Số Skills (`agent_core.py`) | Kết quả kiểm chứng | Tồn đọng |
| :--- | :--- | :---: | :--- | :--- |
| `admission_agent` | `guest, student, teacher, admin` | 8 | Tách biệt quyền, không tự xác nhận thanh toán | `/execute` vẫn nhận `catalog_courses` từ payload nếu truyền |
| `ielts_tutor_agent` | `guest, student, teacher, admin` | 7 | **Đã vá P0:** `has_audio` chỉ True khi có `audio_url`/`audio_storage_path` (giữ guard `NOT_ASSESSED`) | `/execute` vẫn nhận `student_ctx`/`retrieved_chunks` nếu truyền |
| `learning_coach_agent` | `student, teacher, admin` | 4 | Chặn student xem học viên khác (`CROSS_USER_ACCESS_DENIED`) | `teacher` cần thêm kiểm tra sở hữu lớp trên `/execute`; `skill_records` từ payload |
| `teacher_assistant_agent` | `teacher, admin` | 4 | **Đã vá P0:** bỏ qua `assigned_class_ids` từ client cho teacher; `auto_sync_to_ai_center=False`, `requires_teacher_approval=True` (`PASS` ZIM-12) | Cần tách hẳn sang `MultiAgentCore`/`SkillRegistry` |
| `assessment_agent` | `guest, student, teacher, admin` | 5 | **Đã vá P0:** chặn `release_answer_key=True` cho `guest` và `student` (`test_mission_12_security_hardening.py` PASS) | `linear_chatbot.py` vẫn loại `guest` khỏi `assessment_agent` (trái với `AGENT_ROLE_MATRIX`) |
| `admin_assistant_agent` | `admin` | 3 | Chặn non-admin (`403`), `/invoke` validate schema nghiêm ngặt | `/execute` vẫn nhận `ops_snapshot` cho caller `admin` |

## 2. Kết luận tách biệt 2 kênh Runtime

- `POST /api/v1/agents/invoke` (`app.py:630-692`): **PASS** (`SkillRegistry` validate schema, `CallerIdentity` server-side, `SENSITIVE_SKILLS` audit).
- `POST /api/v1/agents/execute` (`app.py:695-881`): **PARTIALLY_VERIFIED** — đã đóng 3 lỗ hổng P0 (`answer_key` leak, `assigned_class_ids` bypass, `has_audio` spoof), nhưng về dài hạn cần hợp nhất qua `MultiAgentCore` + server-side hydration đầy đủ (`GAP-05`).
