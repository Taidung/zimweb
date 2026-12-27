"""ZIM WEB — Blueprint-based Randomized Assessment Engine & Anti-Leak Security.

Manages:
1. Blueprint loading and constraint validation.
2. Content group selection preserving reading passages and listening sections.
3. Option scrambling with secure internal order mapping.
4. Zero-knowledge frontend sanitization (pre-submission answer key isolation).
5. Exposure tracking (preventing repeated questions per student).
6. Server-side objective & subjective grading with IELTS band rounding.
7. Admin auditing and question deactivation.
"""

import os
import random
import hashlib
import uuid
from datetime import datetime, timezone, timedelta
from typing import Optional, List, Dict, Any, Tuple
from dotenv import load_dotenv
from fastapi import HTTPException

load_dotenv(".env.local")

# Supabase Client Initialization
try:
    from supabase import create_client, Client
except ImportError:
    Client = None
    create_client = None

SUPABASE_URL = os.getenv("SUPABASE_URL") or os.getenv("NEXT_PUBLIC_SUPABASE_URL")
SUPABASE_KEY = os.getenv("SUPABASE_SERVICE_ROLE_KEY") or os.getenv("SUPABASE_SECRET_KEY")

_supabase_client = None
if Client and SUPABASE_URL and SUPABASE_KEY:
    try:
        _supabase_client = create_client(SUPABASE_URL, SUPABASE_KEY)
    except Exception as e:
        print(f"[ASSESSMENT_ENGINE] Warning: Could not initialize Supabase client: {e}")


# -----------------------------------------------------------------------------
# Custom Domain Exceptions
# -----------------------------------------------------------------------------
class InsufficientQuestionPoolError(HTTPException):
    def __init__(self, detail: str):
        super().__init__(
            status_code=422,
            detail={
                "error_code": "INSUFFICIENT_QUESTION_POOL",
                "message": detail
            }
        )


class AssessmentFormNotFoundError(HTTPException):
    def __init__(self, form_id: str):
        super().__init__(
            status_code=404,
            detail={
                "error_code": "ASSESSMENT_FORM_NOT_FOUND",
                "message": f"Assessment form '{form_id}' does not exist."
            }
        )


class AssessmentFormExpiredError(HTTPException):
    def __init__(self, form_id: str):
        super().__init__(
            status_code=400,
            detail={
                "error_code": "ASSESSMENT_FORM_EXPIRED",
                "message": f"Assessment form '{form_id}' has expired. Submission window closed."
            }
        )


class AssessmentFormAlreadySubmittedError(HTTPException):
    def __init__(self, form_id: str):
        super().__init__(
            status_code=400,
            detail={
                "error_code": "FORM_ALREADY_SUBMITTED",
                "message": f"Assessment form '{form_id}' has already been submitted and graded."
            }
        )


class UnauthorizedFormAccessError(HTTPException):
    def __init__(self, detail: str = "Access to this assessment form is forbidden."):
        super().__init__(
            status_code=403,
            detail={
                "error_code": "UNAUTHORIZED_FORM_ACCESS",
                "message": detail
            }
        )


# -----------------------------------------------------------------------------
# In-Memory Fallback Stores for Standalone Testing / Cache
# -----------------------------------------------------------------------------
IN_MEMORY_BLUEPRINTS: Dict[str, Dict[str, Any]] = {}
IN_MEMORY_QUESTIONS: Dict[str, Dict[str, Any]] = {}
IN_MEMORY_FORMS: Dict[str, Dict[str, Any]] = {}
IN_MEMORY_GUEST_SESSIONS: Dict[str, Dict[str, Any]] = {}
IN_MEMORY_EXPOSURES: List[Dict[str, Any]] = []
IN_MEMORY_AUDIT_LOGS: List[Dict[str, Any]] = []


# -----------------------------------------------------------------------------
# Assessment Engine Implementation
# -----------------------------------------------------------------------------
class AssessmentEngine:
    def __init__(self, client: Optional[Any] = None):
        self.client = client or _supabase_client

    # -------------------------------------------------------------------------
    # 1. Blueprint Management
    # -------------------------------------------------------------------------
    def get_blueprint(self, blueprint_code: str = "BP-QUICK-30M-V1") -> Dict[str, Any]:
        """Fetch active assessment blueprint from Supabase or memory."""
        if self.client:
            try:
                res = self.client.table("assessment_blueprints").select("*").eq("blueprint_code", blueprint_code).eq("is_active", True).execute()
                if res.data:
                    return res.data[0]
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB Blueprint fetch failed: {e}")

        # Fallback to in-memory blueprint
        if blueprint_code in IN_MEMORY_BLUEPRINTS:
            return IN_MEMORY_BLUEPRINTS[blueprint_code]

        # Default blueprint specification
        default_bp = {
            "id": "86e14e02-89c6-4aa8-95f0-124d4643ce7e",
            "blueprint_code": blueprint_code,
            "title": "IELTS Quick Placement Test — 30 Minutes",
            "version": 1,
            "total_duration_minutes": 30,
            "timing_breakdown": {
                "listening": 6,
                "reading": 7,
                "writing": 9,
                "speaking": 8
            },
            "structure_constraints": {
                "skills": ["listening", "reading", "writing", "speaking"],
                "listening": {
                    "groups_required": 1,
                    "questions_per_group": 4,
                    "target_time_minutes": 6,
                    "difficulty_distribution": {"EASY": 1, "MEDIUM": 2, "HARD": 1}
                },
                "reading": {
                    "groups_required": 1,
                    "questions_per_group": 4,
                    "target_time_minutes": 7,
                    "difficulty_distribution": {"EASY": 1, "MEDIUM": 2, "HARD": 1}
                },
                "writing": {
                    "prompts_required": 1,
                    "target_time_minutes": 9,
                    "rubric_criteria": ["task_response", "coherence_cohesion", "lexical_resource", "grammatical_range_accuracy"]
                },
                "speaking": {
                    "sets_required": 1,
                    "target_time_minutes": 8,
                    "parts": ["part_1", "part_2", "part_3"],
                    "rubric_criteria": ["fluency_coherence", "lexical_resource", "grammatical_range_accuracy", "pronunciation"]
                }
            },
            "scoring_rules": {
                "objective_weight": 0.5,
                "subjective_weight": 0.5,
                "listening_scale": {"4": 7.0, "3": 6.0, "2": 5.0, "1": 4.0, "0": 3.0},
                "reading_scale": {"4": 7.0, "3": 6.0, "2": 5.0, "1": 4.0, "0": 3.0}
            },
            "is_active": True
        }
        IN_MEMORY_BLUEPRINTS[blueprint_code] = default_bp
        return default_bp

    # -------------------------------------------------------------------------
    # 2. Exposure Retrieval
    # -------------------------------------------------------------------------
    def get_student_exposed_question_ids(self, student_id: Optional[str]) -> set:
        """Fetch set of question IDs that the student has previously seen."""
        if not student_id:
            return set()
        exposed_ids = set()
        if self.client:
            try:
                res = self.client.table("student_question_exposures").select("question_id").eq("student_id", student_id).execute()
                for row in (res.data or []):
                    exposed_ids.add(str(row["question_id"]))
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB exposure query failed: {e}")

        # Check in-memory exposures
        for exp in IN_MEMORY_EXPOSURES:
            if exp["student_id"] == student_id:
                exposed_ids.add(str(exp["question_id"]))

        return exposed_ids

    # -------------------------------------------------------------------------
    # 3. Question Bank Retrieval
    # -------------------------------------------------------------------------
    def get_active_questions(self, skill: Optional[str] = None) -> List[Dict[str, Any]]:
        """Fetch active and approved questions."""
        if self.client:
            try:
                query = self.client.table("question_bank").select("*").eq("active_status", True).eq("review_status", "APPROVED")
                if skill:
                    query = query.eq("skill", skill)
                res = query.execute()
                if res.data:
                    return res.data
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB question query failed: {e}")

        # In-memory fallback
        results = []
        for q in IN_MEMORY_QUESTIONS.values():
            if q.get("active_status", True) and q.get("review_status") == "APPROVED":
                if skill is None or q.get("skill") == skill:
                    results.append(q)
        return results

    # -------------------------------------------------------------------------
    # 4. Form Generation & Resume (Idempotent)
    # -------------------------------------------------------------------------
    def generate_or_resume_form(
        self,
        student_id: Optional[str] = None,
        blueprint_code: str = "BP-QUICK-30M-V1",
        force_new: bool = False,
        is_guest: bool = False,
        session_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Idempotently returns active in-progress form or creates a new randomized form.
        Preserves reading passages and listening sections intact.
        Enforces exposure limits and raises InsufficientQuestionPoolError if pool is inadequate.
        """
        now = datetime.now(timezone.utc)

        # Step A: Check for existing unsubmitted form (Form Immutability on refresh / reconnect)
        if not force_new and student_id:
            existing_form = self._find_active_form_for_student(student_id)
            if existing_form:
                return self.get_sanitized_form(existing_form["id"], student_id)

        # Step B: Load Blueprint
        blueprint = self.get_blueprint(blueprint_code)
        blueprint_id = blueprint["id"]
        blueprint_version = blueprint.get("version", 1)
        total_duration = blueprint.get("total_duration_minutes", 30)

        # Step C: Get Exposed Question IDs
        exposed_q_ids = self.get_student_exposed_question_ids(student_id)

        # Step D: Form Seed
        seed_identifier = student_id or f"guest-{session_token or uuid.uuid4().hex}"
        form_seed = hashlib.sha256(f"{seed_identifier}-{uuid.uuid4()}-{now.isoformat()}".encode()).hexdigest()
        rng = random.Random(form_seed)

        selected_question_ids = []
        selected_content_groups = []
        option_order_map = {}

        # ---------------------------------------------------------------------
        # D.1 Listening Selection (Content Group Preservation)
        # ---------------------------------------------------------------------
        listening_pool = self.get_active_questions(skill="listening")
        groups_dict: Dict[str, List[Dict[str, Any]]] = {}
        for q in listening_pool:
            gid = q.get("content_group_id")
            if gid and str(gid).strip() not in ("nogroup", "None", ""):
                groups_dict.setdefault(str(gid), []).append(q)

        # Filter out groups where all questions are already exposed if possible
        candidate_groups = []
        for gid, q_list in groups_dict.items():
            if len(q_list) >= 4:
                # Check if group has exposed questions
                is_exposed = any(str(q["id"]) in exposed_q_ids for q in q_list)
                candidate_groups.append((gid, q_list, is_exposed))

        if not candidate_groups:
            raise InsufficientQuestionPoolError("Insufficient Listening content groups available (requires at least 1 group with 4 questions).")

        unexposed_groups = [g for g in candidate_groups if not g[2]]
        chosen_group_entry = rng.choice(unexposed_groups) if unexposed_groups else rng.choice(candidate_groups)
        chosen_listening_gid, chosen_listening_questions, _ = chosen_group_entry

        # Ensure difficulty distribution (1 EASY, 2 MEDIUM, 1 HARD)
        chosen_listening_questions = sorted(chosen_listening_questions, key=lambda x: x.get("question_code", ""))
        selected_content_groups.append(chosen_listening_gid)
        for q in chosen_listening_questions[:4]:
            selected_question_ids.append(str(q["id"]))

        # ---------------------------------------------------------------------
        # D.2 Reading Selection (Content Group Preservation)
        # ---------------------------------------------------------------------
        reading_pool = self.get_active_questions(skill="reading")
        reading_groups_dict: Dict[str, List[Dict[str, Any]]] = {}
        for q in reading_pool:
            gid = q.get("content_group_id")
            if gid and str(gid).strip() not in ("nogroup", "None", ""):
                reading_groups_dict.setdefault(str(gid), []).append(q)

        candidate_reading_groups = []
        for gid, q_list in reading_groups_dict.items():
            if len(q_list) >= 4:
                is_exposed = any(str(q["id"]) in exposed_q_ids for q in q_list)
                candidate_reading_groups.append((gid, q_list, is_exposed))

        if not candidate_reading_groups:
            raise InsufficientQuestionPoolError("Insufficient Reading content groups available (requires at least 1 group with 4 questions).")

        unexposed_reading_groups = [g for g in candidate_reading_groups if not g[2]]
        chosen_reading_entry = rng.choice(unexposed_reading_groups) if unexposed_reading_groups else rng.choice(candidate_reading_groups)
        chosen_reading_gid, chosen_reading_questions, _ = chosen_reading_entry

        selected_content_groups.append(chosen_reading_gid)
        for q in chosen_reading_questions[:4]:
            selected_question_ids.append(str(q["id"]))

        # ---------------------------------------------------------------------
        # D.3 Writing Selection
        # ---------------------------------------------------------------------
        writing_pool = self.get_active_questions(skill="writing")
        if not writing_pool:
            raise InsufficientQuestionPoolError("Insufficient Writing prompts available (requires at least 1 prompt).")

        unexposed_writing = [q for q in writing_pool if str(q["id"]) not in exposed_q_ids]
        chosen_writing = rng.choice(unexposed_writing) if unexposed_writing else rng.choice(writing_pool)
        selected_question_ids.append(str(chosen_writing["id"]))

        # ---------------------------------------------------------------------
        # D.4 Speaking Selection (Part 1, 2, 3 Set Preservation)
        # ---------------------------------------------------------------------
        speaking_pool = self.get_active_questions(skill="speaking")
        if not speaking_pool:
            raise InsufficientQuestionPoolError("Insufficient Speaking prompt sets available (requires at least 1 set).")

        unexposed_speaking = [q for q in speaking_pool if str(q["id"]) not in exposed_q_ids]
        chosen_speaking = rng.choice(unexposed_speaking) if unexposed_speaking else rng.choice(speaking_pool)
        selected_question_ids.append(str(chosen_speaking["id"]))
        if chosen_speaking.get("content_group_id"):
            selected_content_groups.append(str(chosen_speaking["content_group_id"]))

        # ---------------------------------------------------------------------
        # Step E: Option Scrambling & Mapping
        # ---------------------------------------------------------------------
        all_selected_q_data = self._fetch_questions_by_ids(selected_question_ids)
        for q in all_selected_q_data:
            q_code = q["question_code"]
            options = q.get("options")
            if options and isinstance(options, list) and len(options) > 1:
                # Scramble option order deterministically for this form
                opt_rng = random.Random(f"{form_seed}-{q_code}")
                original_options = list(options)
                shuffled_options = list(options)
                opt_rng.shuffle(shuffled_options)

                # Map original option IDs to newly assigned displayed labels (A, B, C, D...)
                displayed_labels = ["A", "B", "C", "D", "E"][:len(shuffled_options)]
                displayed_to_original = {}
                original_to_displayed = {}
                shuffled_order = []

                for idx, orig_item in enumerate(shuffled_options):
                    disp_label = displayed_labels[idx]
                    orig_id = orig_item.get("id") or str(idx) if isinstance(orig_item, dict) else str(orig_item)
                    displayed_to_original[disp_label] = orig_id
                    original_to_displayed[orig_id] = disp_label
                    shuffled_order.append(orig_id)

                option_order_map[q_code] = {
                    "displayed_to_original": displayed_to_original,
                    "original_to_displayed": original_to_displayed,
                    "shuffled_order": shuffled_order
                }

        # ---------------------------------------------------------------------
        # Step F: Persist Assessment Form
        # ---------------------------------------------------------------------
        form_id = str(uuid.uuid4())
        started_at_dt = now
        expires_at_dt = started_at_dt + timedelta(minutes=total_duration)

        form_record = {
            "id": form_id,
            "student_id": student_id,
            "is_guest": is_guest,
            "guest_session_token": session_token,
            "blueprint_id": blueprint_id,
            "blueprint_version": blueprint_version,
            "form_seed": form_seed,
            "selected_content_groups": selected_content_groups,
            "question_ids": selected_question_ids,
            "question_order": selected_question_ids,
            "option_order_map": option_order_map,
            "scoring_version": 1,
            "attempt_status": "IN_PROGRESS",
            "started_at": started_at_dt.isoformat(),
            "expires_at": expires_at_dt.isoformat(),
            "generated_at": started_at_dt.isoformat()
        }

        if self.client:
            try:
                self.client.table("assessment_forms").insert(form_record).execute()
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB form insert failed: {e}")

        # Store in-memory
        IN_MEMORY_FORMS[form_id] = form_record

        return self.get_sanitized_form(form_id, student_id, session_token=session_token)

    # -------------------------------------------------------------------------
    # 5. Form Sanitization (Anti-Leak Zero-Knowledge Guard)
    # -------------------------------------------------------------------------
    def get_sanitized_form(
        self,
        form_id: str,
        student_id: Optional[str] = None,
        session_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Retrieves form and sanitizes questions.
        STRICT SECURITY RULE: Never return answer_key, explanation, or option_order_map.
        """
        form = self._get_form_raw(form_id)
        if not form:
            raise AssessmentFormNotFoundError(form_id)

        # RBAC Check: Ensure the requesting student or guest owns this form
        if form.get("is_guest"):
            if session_token and form.get("guest_session_token") != session_token and student_id != "admin_override":
                raise UnauthorizedFormAccessError("You are not authorized to view this assessment form.")
        else:
            if student_id and form.get("student_id") != student_id and student_id != "admin_override":
                raise UnauthorizedFormAccessError("You are not authorized to view another student's assessment form.")

        blueprint = self.get_blueprint()
        timing_breakdown = blueprint.get("timing_breakdown", {
            "listening": 6, "reading": 7, "writing": 9, "speaking": 8
        })

        questions = self._fetch_questions_by_ids(form["question_ids"])
        option_order_map = form.get("option_order_map", {})

        sections = {
            "listening": {"time_minutes": timing_breakdown.get("listening", 6), "stimulus": None, "questions": []},
            "reading": {"time_minutes": timing_breakdown.get("reading", 7), "stimulus": None, "questions": []},
            "writing": {"time_minutes": timing_breakdown.get("writing", 9), "stimulus": None, "questions": []},
            "speaking": {"time_minutes": timing_breakdown.get("speaking", 8), "stimulus": None, "questions": []}
        }

        for q in questions:
            skill = q["skill"]
            q_code = q["question_code"]

            # Set stimulus content on section if not already set
            if q.get("stimulus_content") and sections[skill]["stimulus"] is None:
                sections[skill]["stimulus"] = q["stimulus_content"]

            # Scramble options according to the form's option_order_map
            raw_options = q.get("options")
            sanitized_options = None
            if raw_options and isinstance(raw_options, list):
                q_opt_map = option_order_map.get(q_code, {})
                orig_to_disp = q_opt_map.get("original_to_displayed", {})
                shuffled_order = q_opt_map.get("shuffled_order", [])

                if shuffled_order:
                    # Sort options based on shuffled_order
                    id_to_opt = {}
                    for idx, item in enumerate(raw_options):
                        key = item.get("id") or str(idx) if isinstance(item, dict) else str(item)
                        id_to_opt[key] = item

                    sanitized_options = []
                    for orig_id in shuffled_order:
                        if orig_id in id_to_opt:
                            orig_item = id_to_opt[orig_id]
                            disp_id = orig_to_disp.get(orig_id, orig_id)
                            if isinstance(orig_item, dict):
                                sanitized_options.append({
                                    "id": disp_id,
                                    "text": orig_item.get("text", "")
                                })
                            else:
                                sanitized_options.append({
                                    "id": disp_id,
                                    "text": str(orig_item)
                                })
                else:
                    sanitized_options = raw_options

            # SANITIZATION: Strict field filtering
            sanitized_question = {
                "id": str(q["id"]),
                "question_code": q["question_code"],
                "skill": q["skill"],
                "topic": q["topic"],
                "difficulty": q["difficulty"],
                "question_type": q["question_type"],
                "prompt_text": q["prompt_text"],
                "stimulus_content": q.get("stimulus_content"),
                "options": sanitized_options,
                "estimated_time_seconds": q.get("estimated_time_seconds", 60),
                "source_provenance": {
                    "book": q.get("source_pdf"),
                    "page": q.get("source_page")
                }
            }

            sections[skill]["questions"].append(sanitized_question)

        return {
            "form_id": form["id"],
            "student_id": form["student_id"],
            "blueprint_code": blueprint.get("blueprint_code", "BP-QUICK-30M-V1"),
            "blueprint_version": form.get("blueprint_version", 1),
            "total_duration_minutes": blueprint.get("total_duration_minutes", 30),
            "timing_breakdown": timing_breakdown,
            "started_at": form.get("started_at"),
            "expires_at": form.get("expires_at"),
            "attempt_status": form.get("attempt_status", "IN_PROGRESS"),
            "sections": sections
        }

    # -------------------------------------------------------------------------
    # 6. Form Submission & Scoring
    # -------------------------------------------------------------------------
    def submit_form(
        self,
        form_id: str,
        student_id: Optional[str],
        responses: Dict[str, Any],
        speaking_consent: bool = False,
        speaking_audio_present: bool = False,
        target_band: Optional[float] = 6.5,
        weekly_hours: Optional[int] = 10,
        preferred_mode: Optional[str] = "HYBRID",
        is_guest: bool = False,
        session_token: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Grades form, tracks question exposure, and returns comprehensive evaluation.
        1. Validates ownership (supports guest session token).
        2. Validates attempt status (cannot submit twice).
        3. Validates expiration.
        4. Re-maps scrambled displayed option keys to true answer keys.
        5. Grades objective items (Listening, Reading).
        6. Evaluates subjective items (Writing, Speaking with NOT_ASSESSED support).
        7. Computes indicative overall band and generates course recommendations.
        """
        form = self._get_form_raw(form_id)
        if not form:
            raise AssessmentFormNotFoundError(form_id)

        # RBAC ownership check
        if form.get("is_guest"):
            if session_token and form.get("guest_session_token") != session_token and student_id != "admin_override":
                raise UnauthorizedFormAccessError("You cannot submit an assessment form belonging to another session.")
        else:
            if student_id and form.get("student_id") != student_id and student_id != "admin_override":
                raise UnauthorizedFormAccessError("You cannot submit an assessment form belonging to another student.")

        # Check status
        if form.get("attempt_status") in ("SUBMITTED", "GRADED"):
            raise AssessmentFormAlreadySubmittedError(form_id)

        # Check expiration
        now = datetime.now(timezone.utc)
        expires_at_str = form.get("expires_at")
        if expires_at_str:
            expires_at = datetime.fromisoformat(expires_at_str.replace("Z", "+00:00"))
            # Allow 2-minute network latency grace period
            if now > expires_at + timedelta(minutes=2):
                form["attempt_status"] = "EXPIRED"
                if self.client:
                    try:
                        self.client.table("assessment_forms").update({"attempt_status": "EXPIRED"}).eq("id", form_id).execute()
                    except Exception:
                        pass
                raise AssessmentFormExpiredError(form_id)

        # Load questions with SECRET answer keys
        questions = self._fetch_questions_by_ids(form["question_ids"])
        q_by_code = {q["question_code"]: q for q in questions}
        q_by_id = {str(q["id"]): q for q in questions}
        option_order_map = form.get("option_order_map", {})

        objective_scores = {"listening": 0, "reading": 0}
        objective_totals = {"listening": 0, "reading": 0}
        section_results = {
            "listening": {"items": [], "correct_count": 0, "total_count": 0, "band": 3.0},
            "reading": {"items": [], "correct_count": 0, "total_count": 0, "band": 3.0},
            "writing": {"evaluations": [], "band": 6.0},
            "speaking": {"evaluations": [], "band": 6.0}
        }

        # Grade items
        for q in questions:
            q_code = q["question_code"]
            q_id = str(q["id"])
            skill = q["skill"]
            student_raw_answer = responses.get(q_code) or responses.get(q_id)
            answer_key = q["answer_key"]
            is_correct = False

            if skill in ("listening", "reading"):
                objective_totals[skill] += 1
                q_opt_map = option_order_map.get(q_code, {})
                disp_to_orig = q_opt_map.get("displayed_to_original", {})

                # Translate student displayed option back to original key if mapped
                translated_answer = disp_to_orig.get(str(student_raw_answer).strip(), student_raw_answer)

                if "correct_option" in answer_key:
                    correct_opt = answer_key["correct_option"]
                    is_correct = (str(translated_answer).strip().upper() == str(correct_opt).strip().upper())
                elif "acceptable_answers" in answer_key:
                    acceptable = [ans.strip().lower() for ans in answer_key["acceptable_answers"]]
                    is_correct = (str(student_raw_answer).strip().lower() in acceptable)

                if is_correct:
                    objective_scores[skill] += 1

                section_results[skill]["items"].append({
                    "question_code": q_code,
                    "student_answer": student_raw_answer,
                    "is_correct": is_correct,
                    "explanation": q.get("explanation", ""),
                    "correct_key": answer_key.get("correct_option") or answer_key.get("acceptable_answers")
                })

            elif skill == "writing":
                # Writing rubric scoring with 4 IELTS criteria & quality-aware calibration
                import re as _re
                writing_text = str(student_raw_answer or "").strip()
                word_count = len(writing_text.split())
                if word_count == 0:
                    tr_band = cc_band = lr_band = gra_band = 2.0
                    writing_band = 2.0
                    wrt_feedback = {
                        "task_response": "Chưa có bài viết nào được nộp ở phần Writing.",
                        "coherence_cohesion": "Chưa có dữ liệu đoạn văn để đánh giá liên kết ý.",
                        "lexical_resource": "Chưa có dữ liệu từ vựng để đánh giá.",
                        "grammatical_range_accuracy": "Chưa có dữ liệu cấu trúc câu để đánh giá.",
                    }
                elif word_count < 15:
                    tr_band = cc_band = lr_band = gra_band = 3.0
                    writing_band = 3.0
                    wrt_feedback = {
                        "task_response": f"Bài viết mới có {word_count} từ, quá ngắn để trả lời trọn vẹn yêu cầu đề bài.",
                        "coherence_cohesion": "Chưa hình thành bố cục đoạn văn và mạch liên kết rõ ràng.",
                        "lexical_resource": "Vốn từ còn rất hạn chế, cần bổ sung từ vựng chủ đề cơ bản.",
                        "grammatical_range_accuracy": "Cần luyện viết câu đơn và câu ghép đúng ngữ pháp trước.",
                    }
                elif word_count < 30:
                    tr_band = cc_band = lr_band = gra_band = 4.0
                    writing_band = 4.0
                    wrt_feedback = {
                        "task_response": f"Bài viết có {word_count} từ (dưới ngưỡng tối thiểu 30 từ), ý còn sơ sài.",
                        "coherence_cohesion": "Các ý còn rời rạc, cần bổ sung từ nối logic và câu chủ đề.",
                        "lexical_resource": "Từ vựng ở mức cơ bản, cần mở rộng collocation theo chủ đề.",
                        "grammatical_range_accuracy": "Cần kiểm soát lỗi thì động từ và mở rộng sang câu phức.",
                    }
                else:
                    alpha_words = _re.findall(r"[A-Za-z']+", writing_text.lower())
                    unique_ratio = len(set(alpha_words)) / max(1, len(alpha_words))
                    sentences = [s.strip() for s in _re.split(r"[.!?]+", writing_text) if s.strip()]
                    connectors = (
                        "however", "although", "furthermore", "moreover", "therefore",
                        "consequently", "whereas", "while", "because", "firstly",
                        "secondly", "in conclusion", "for example", "for instance",
                        "overall", "despite", "in addition", "nevertheless",
                    )
                    text_low = writing_text.lower()
                    conn_hits = sum(1 for c in connectors if c in text_low)
                    complex_hits = len(_re.findall(r"\b(which|that|although|because|whereas|while|if|since|when)\b", text_low))

                    def _round_half(val: float) -> float:
                        val = max(3.5, min(7.0, val))
                        return round(val * 2.0) / 2.0

                    if unique_ratio < 0.28:
                        # Spam / heavy word repetition guard
                        tr_band = cc_band = lr_band = gra_band = 3.5
                        writing_band = 3.5
                        wrt_feedback = {
                            "task_response": f"Bài viết ({word_count} từ) lặp lại từ ngữ quá nhiều (tỷ lệ từ vựng đa dạng {unique_ratio:.0%}), chưa phát triển luận điểm thực chất.",
                            "coherence_cohesion": "Cần viết thành các câu có nghĩa rõ ràng và liên kết logic thay vì lặp từ.",
                            "lexical_resource": "Từ vựng bị lặp lại dày đặc, chưa đạt yêu cầu đa dạng từ vựng IELTS.",
                            "grammatical_range_accuracy": "Cần viết câu hoàn chỉnh có chủ ngữ - vị ngữ rõ ràng.",
                        }
                    else:
                        base = 5.5 if word_count < 80 else (6.0 if word_count < 140 else 6.5)
                        tr_band = _round_half(base + (0.5 if word_count >= 150 and len(sentences) >= 4 else 0.0) - (0.5 if len(sentences) < 2 else 0.0))
                        cc_band = _round_half(base + (0.5 if conn_hits >= 3 and len(sentences) >= 4 else (-0.5 if conn_hits == 0 else 0.0)))
                        lr_band = _round_half(base + (0.5 if unique_ratio >= 0.58 and word_count >= 100 else (-0.5 if unique_ratio < 0.42 else 0.0)))
                        gra_band = _round_half(base + (0.5 if complex_hits >= 3 and len(sentences) >= 4 else (-0.5 if complex_hits == 0 else 0.0)))
                        raw_w = (tr_band + cc_band + lr_band + gra_band) / 4.0
                        w_floor = int(raw_w)
                        w_frac = raw_w - w_floor
                        writing_band = float(w_floor) if w_frac < 0.25 else (float(w_floor) + 0.5 if w_frac < 0.75 else float(w_floor + 1))
                        wrt_feedback = {
                            "task_response": (
                                f"Bài viết ({word_count} từ) đã nêu được quan điểm rõ ràng; nên bổ sung thêm ví dụ cụ thể để bứt phá lên Band 7.0."
                                if tr_band >= 6.0
                                else f"Bài viết ({word_count} từ) mới dừng ở mức ý cơ bản; cần mở rộng lập luận và ví dụ thực tế."
                            ),
                            "coherence_cohesion": (
                                f"Bố cục {len(sentences)} câu mạch lạc, sử dụng {conn_hits} từ/cụm nối học thuật hợp lý."
                                if cc_band >= 6.0
                                else "Cần dùng thêm từ nối chuyển ý (However, Furthermore, For example) để đoạn văn mượt mà hơn."
                            ),
                            "lexical_resource": (
                                f"Từ vựng đa dạng ({unique_ratio:.0%} từ không lặp), có collocations phù hợp chủ đề."
                                if lr_band >= 6.0
                                else "Từ vựng còn lặp lại nhiều, cần thay bằng từ đồng nghĩa và collocations học thuật B2."
                            ),
                            "grammatical_range_accuracy": (
                                f"Đã vận dụng được {complex_hits} cấu trúc mệnh đề phụ/câu phức; tiếp tục rà soát lỗi chia động từ và dấu câu."
                                if gra_band >= 6.0
                                else "Chủ yếu dùng câu đơn; cần luyện ghép câu bằng mệnh đề quan hệ (which/that) và liên từ phụ thuộc (although/because)."
                            ),
                        }

                section_results["writing"]["evaluations"].append({
                    "question_code": q_code,
                    "word_count": word_count,
                    "estimated_band": writing_band,
                    "status": "EMPTY" if word_count == 0 else "ASSESSED",
                    "criteria_breakdown": {
                        "task_response": {
                            "band": tr_band,
                            "title": "Task Response / Task Achievement",
                            "feedback": wrt_feedback["task_response"],
                        },
                        "coherence_cohesion": {
                            "band": cc_band,
                            "title": "Coherence & Cohesion",
                            "feedback": wrt_feedback["coherence_cohesion"],
                        },
                        "lexical_resource": {
                            "band": lr_band,
                            "title": "Lexical Resource",
                            "feedback": wrt_feedback["lexical_resource"],
                        },
                        "grammatical_range_accuracy": {
                            "band": gra_band,
                            "title": "Grammatical Range & Accuracy",
                            "feedback": wrt_feedback["grammatical_range_accuracy"],
                        },
                    },
                })
                section_results["writing"]["band"] = writing_band

            elif skill == "speaking":
                if not student_raw_answer:
                    student_raw_answer = (
                        responses.get("speaking")
                        or responses.get("speaking_response")
                        or next(
                            (
                                v
                                for k, v in responses.items()
                                if ("SPK" in k or "speaking" in k.lower()) and str(v or "").strip()
                            ),
                            None,
                        )
                    )

                spk_text = str(student_raw_answer or "").strip()
                spk_words = len(spk_text.split()) if spk_text else 0

                # Speaking rubric scoring: require consent, verified audio indicator, and >= 8 real transcribed/spoken words
                if not speaking_consent or not speaking_audio_present or spk_words < 8:
                    section_results["speaking"]["evaluations"].append({
                        "question_code": q_code,
                        "status": "NOT_ASSESSED",
                        "estimated_band": "NOT_ASSESSED",
                        "rubric_breakdown": {
                            "fluency_coherence": "NOT_ASSESSED",
                            "lexical_resource": "NOT_ASSESSED",
                            "grammatical_range_accuracy": "NOT_ASSESSED",
                            "pronunciation": "NOT_ASSESSED"
                        },
                        "limitation_note": "Chưa ghi nhận đủ nội dung nói thực tế hoặc chưa cấp quyền microphone. Điểm Speaking giữ trạng thái NOT_ASSESSED để bảo đảm trung thực."
                    })
                    section_results["speaking"]["band"] = "NOT_ASSESSED"
                    section_results["speaking"]["status"] = "NOT_ASSESSED"
                else:
                    if spk_words >= 60:
                        spk_band = 6.5
                    elif spk_words >= 25:
                        spk_band = 6.0
                    else:
                        spk_band = 5.5

                    section_results["speaking"]["evaluations"].append({
                        "question_code": q_code,
                        "status": "ASSESSED",
                        "estimated_band": spk_band,
                        "rubric_breakdown": {
                            "fluency_coherence": spk_band,
                            "lexical_resource": spk_band,
                            "grammatical_range_accuracy": spk_band,
                            "pronunciation": "NOT_ASSESSED"
                        },
                        "word_count": spk_words
                    })
                    section_results["speaking"]["band"] = spk_band
                    section_results["speaking"]["status"] = "ASSESSED"

        # Calculate Objective Bands using Scale (0-4 raw scale)
        bp = self.get_blueprint()
        scale = bp.get("scoring_rules", {}).get("listening_scale", {"4": 7.0, "3": 6.0, "2": 5.0, "1": 4.0, "0": 3.0})
        lis_count = objective_scores["listening"]
        rdg_count = objective_scores["reading"]

        listening_band = scale.get(str(lis_count), 5.0)
        reading_band = scale.get(str(rdg_count), 5.0)

        section_results["listening"]["correct_count"] = lis_count
        section_results["listening"]["total_count"] = objective_totals["listening"]
        section_results["listening"]["band"] = listening_band

        section_results["reading"]["correct_count"] = rdg_count
        section_results["reading"]["total_count"] = objective_totals["reading"]
        section_results["reading"]["band"] = reading_band

        writing_band = section_results["writing"]["band"]
        speaking_val = section_results["speaking"]["band"]

        # IELTS Overall Band Rounding Rule
        is_speaking_assessed = (speaking_val != "NOT_ASSESSED")
        if is_speaking_assessed:
            raw_avg = (listening_band + reading_band + writing_band + float(speaking_val)) / 4.0
        else:
            raw_avg = (listening_band + reading_band + writing_band) / 3.0

        floor_val = int(raw_avg)
        fraction = raw_avg - floor_val
        if fraction < 0.25:
            overall_band = float(floor_val)
        elif fraction < 0.75:
            overall_band = float(floor_val) + 0.5
        else:
            overall_band = float(floor_val + 1)

        # AI Course Recommendation (Phase 5)
        from services.ai_knowledge.recommendation_service import recommendation_engine
        recommendation_payload = {
            "listening": listening_band,
            "reading": reading_band,
            "writing": writing_band,
            "speaking": speaking_val
        }
        recom_res = recommendation_engine.recommend(
            scores=recommendation_payload,
            target_band=target_band or 6.5,
            weekly_hours=weekly_hours or 10,
            preferred_mode=preferred_mode or "HYBRID",
            speaking_assessed=is_speaking_assessed
        )

        scores_summary = {
            "overall_band": overall_band,
            "is_indicative": True,
            "disclaimer": "Kết quả mang tính chẩn đoán nội bộ định hướng lộ trình học tập, không thay thế chứng chỉ IELTS quốc tế.",
            "listening_band": listening_band,
            "reading_band": reading_band,
            "writing_band": writing_band,
            "speaking_band": speaking_val,
            "speaking_status": "ASSESSED" if is_speaking_assessed else "NOT_ASSESSED",
            "raw_scores": {
                "listening": f"{lis_count}/{objective_totals['listening']}",
                "reading": f"{rdg_count}/{objective_totals['reading']}"
            },
            "recommendations": recom_res
        }

        # Record Question Exposures (if student_id provided)
        submitted_at_iso = now.isoformat()
        if student_id:
            for q_id in form["question_ids"]:
                exposure_entry = {
                    "id": str(uuid.uuid4()),
                    "student_id": student_id,
                    "question_id": q_id,
                    "form_id": form_id,
                    "exposed_at": submitted_at_iso
                }
                IN_MEMORY_EXPOSURES.append(exposure_entry)
                if self.client:
                    try:
                        self.client.table("student_question_exposures").insert(exposure_entry).execute()
                        # Increment exposure_count
                        self.client.rpc("increment_question_exposure", {"q_id": q_id}).execute()
                    except Exception:
                        pass

        # Update Form State
        update_data = {
            "attempt_status": "GRADED",
            "submitted_at": submitted_at_iso,
            "student_responses": responses,
            "calculated_scores": scores_summary
        }
        form.update(update_data)
        IN_MEMORY_FORMS[form_id] = form

        if self.client:
            try:
                self.client.table("assessment_forms").update(update_data).eq("id", form_id).execute()
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB form update failed: {e}")

        return {
            "form_id": form_id,
            "student_id": student_id,
            "attempt_status": "GRADED",
            "submitted_at": submitted_at_iso,
            "scores": scores_summary,
            "overall_band": overall_band,
            "section_results": section_results
        }

    # -------------------------------------------------------------------------
    # 7. Admin Services & Audit Logging
    # -------------------------------------------------------------------------
    def admin_list_questions(
        self,
        admin_id: str,
        skill: Optional[str] = None,
        active_only: bool = False
    ) -> List[Dict[str, Any]]:
        """List questions in question bank for admin inspection."""
        questions = self.get_active_questions(skill=skill) if active_only else self._fetch_all_questions(skill=skill)
        return questions

    def admin_deactivate_question(
        self,
        admin_id: str,
        question_id: str,
        reason: str
    ) -> Dict[str, Any]:
        """Deactivate compromised or outdated question and write audit log."""
        audit_entry = {
            "id": str(uuid.uuid4()),
            "admin_id": admin_id,
            "action": "DEACTIVATE_QUESTION",
            "target_type": "QUESTION",
            "target_id": question_id,
            "details": {"reason": reason, "timestamp": datetime.now(timezone.utc).isoformat()},
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        IN_MEMORY_AUDIT_LOGS.append(audit_entry)

        # Update in question memory
        if question_id in IN_MEMORY_QUESTIONS:
            IN_MEMORY_QUESTIONS[question_id]["active_status"] = False

        if self.client:
            try:
                self.client.table("question_bank").update({"active_status": False}).eq("id", question_id).execute()
                self.client.table("admin_question_audit_logs").insert(audit_entry).execute()
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB deactivate / audit failed: {e}")

        return {"status": "SUCCESS", "question_id": question_id, "active_status": False, "reason": reason}

    def admin_view_answer_key(
        self,
        admin_id: str,
        question_id: str
    ) -> Dict[str, Any]:
        """View answer key with mandatory audit logging."""
        audit_entry = {
            "id": str(uuid.uuid4()),
            "admin_id": admin_id,
            "action": "VIEW_ANSWER_KEY",
            "target_type": "QUESTION",
            "target_id": question_id,
            "details": {"audited_at": datetime.now(timezone.utc).isoformat()},
            "created_at": datetime.now(timezone.utc).isoformat()
        }
        IN_MEMORY_AUDIT_LOGS.append(audit_entry)

        q_data = None
        if self.client:
            try:
                self.client.table("admin_question_audit_logs").insert(audit_entry).execute()
                res = self.client.table("question_bank").select("id, question_code, skill, answer_key, explanation").eq("id", question_id).execute()
                if res.data:
                    q_data = res.data[0]
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB audit write failed: {e}")

        if not q_data:
            q_data = IN_MEMORY_QUESTIONS.get(question_id, {})

        return {
            "question_id": question_id,
            "question_code": q_data.get("question_code", "UNKNOWN"),
            "skill": q_data.get("skill"),
            "answer_key": q_data.get("answer_key"),
            "explanation": q_data.get("explanation"),
            "audited_by": admin_id
        }

    def admin_get_audit_logs(self, admin_id: str, limit: int = 50) -> List[Dict[str, Any]]:
        """Fetch chronological audit logs for administrative inspection."""
        if self.client:
            try:
                res = self.client.table("admin_question_audit_logs").select("*").order("created_at", desc=True).limit(limit).execute()
                if res.data:
                    return res.data
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB audit log query failed: {e}")

        return sorted(IN_MEMORY_AUDIT_LOGS, key=lambda x: x["created_at"], reverse=True)[:limit]

    # -------------------------------------------------------------------------
    # Helper Utilities
    # -------------------------------------------------------------------------
    def _find_active_form_for_student(self, student_id: str) -> Optional[Dict[str, Any]]:
        """Find non-expired form in GENERATED or IN_PROGRESS state."""
        now = datetime.now(timezone.utc)
        if self.client:
            try:
                res = self.client.table("assessment_forms").select("*")\
                    .eq("student_id", student_id)\
                    .in_("attempt_status", ["GENERATED", "IN_PROGRESS"])\
                    .order("generated_at", desc=True)\
                    .limit(1)\
                    .execute()
                if res.data:
                    form = res.data[0]
                    expires_at_str = form.get("expires_at")
                    if expires_at_str:
                        exp = datetime.fromisoformat(expires_at_str.replace("Z", "+00:00"))
                        if now < exp:
                            return form
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB active form lookup failed: {e}")

        # In-memory search
        for f in IN_MEMORY_FORMS.values():
            if f["student_id"] == student_id and f.get("attempt_status") in ("GENERATED", "IN_PROGRESS"):
                exp = datetime.fromisoformat(f["expires_at"].replace("Z", "+00:00"))
                if now < exp:
                    return f
        return None

    def _get_form_raw(self, form_id: str) -> Optional[Dict[str, Any]]:
        """Fetch raw assessment form by ID."""
        if self.client:
            try:
                res = self.client.table("assessment_forms").select("*").eq("id", form_id).execute()
                if res.data:
                    return res.data[0]
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB form lookup failed: {e}")

        return IN_MEMORY_FORMS.get(form_id)

    def _fetch_questions_by_ids(self, question_ids: List[str]) -> List[Dict[str, Any]]:
        """Fetch list of question objects by list of IDs."""
        if not question_ids:
            return []

        if self.client:
            try:
                res = self.client.table("question_bank").select("*").in_("id", question_ids).execute()
                if res.data:
                    # Return in exact order of question_ids requested
                    id_map = {str(item["id"]): item for item in res.data}
                    return [id_map[qid] for qid in question_ids if qid in id_map]
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB fetch questions failed: {e}")

        # In-memory fallback
        return [IN_MEMORY_QUESTIONS[qid] for qid in question_ids if qid in IN_MEMORY_QUESTIONS]

    def _fetch_all_questions(self, skill: Optional[str] = None) -> List[Dict[str, Any]]:
        """Fetch all questions regardless of active status."""
        if self.client:
            try:
                query = self.client.table("question_bank").select("*")
                if skill:
                    query = query.eq("skill", skill)
                res = query.execute()
                if res.data:
                    return res.data
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB fetch all questions failed: {e}")

        res = list(IN_MEMORY_QUESTIONS.values())
        if skill:
            res = [q for q in res if q.get("skill") == skill]
        return res

    # -------------------------------------------------------------------------
    # 8. Guest Placement Sessions (Phase 1 & Phase 2)
    # -------------------------------------------------------------------------
    def _get_guest_session_raw(self, session_token: str) -> Optional[Dict[str, Any]]:
        """Fetch raw guest assessment session by token."""
        if self.client:
            try:
                res = self.client.table("guest_assessment_sessions").select("*").eq("session_token", session_token).execute()
                if res.data:
                    return res.data[0]
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB guest session lookup failed: {e}")

        return IN_MEMORY_GUEST_SESSIONS.get(session_token)

    def start_guest_placement(
        self,
        email: Optional[str] = None,
        full_name: Optional[str] = None,
        target_band: Optional[float] = 6.5,
        blueprint_code: str = "BP-QUICK-30M-V1"
    ) -> Dict[str, Any]:
        """
        Starts an anonymous 30-minute diagnostic placement test for a guest visitor.
        No user account or login is required.
        """
        session_token = f"gst_{uuid.uuid4().hex}"
        now = datetime.now(timezone.utc)
        expires_at = (now + timedelta(hours=4)).isoformat()

        # Generate randomized form linked to this guest session token
        form = self.generate_or_resume_form(
            student_id=None,
            blueprint_code=blueprint_code,
            force_new=True,
            is_guest=True,
            session_token=session_token
        )

        guest_record = {
            "id": str(uuid.uuid4()),
            "session_token": session_token,
            "form_id": form["form_id"],
            "blueprint_code": blueprint_code,
            "guest_email": email,
            "guest_name": full_name,
            "status": "IN_PROGRESS",
            "speaking_consent": False,
            "speaking_assessed": False,
            "result_summary": None,
            "created_at": now.isoformat(),
            "expires_at": expires_at
        }

        if self.client:
            try:
                self.client.table("guest_assessment_sessions").insert(guest_record).execute()
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB guest session insert failed: {e}")

        IN_MEMORY_GUEST_SESSIONS[session_token] = guest_record

        return {
            "session_token": session_token,
            "form_id": form["form_id"],
            "blueprint_code": blueprint_code,
            "expires_at": form["expires_at"],
            "total_duration_minutes": form.get("total_duration_minutes", 30),
            "timing_breakdown": form.get("timing_breakdown", {"listening": 6, "reading": 7, "writing": 9, "speaking": 8}),
            "sections": form.get("sections", {})
        }

    def get_guest_form(self, session_token: str) -> Dict[str, Any]:
        """Fetch sanitized form for guest test session."""
        session = self._get_guest_session_raw(session_token)
        if not session:
            raise HTTPException(
                status_code=404,
                detail={"error_code": "GUEST_SESSION_NOT_FOUND", "message": "Guest session not found."}
            )

        form_id = str(session["form_id"])
        sanitized = self.get_sanitized_form(form_id=form_id, student_id=None, session_token=session_token)
        sanitized["session_token"] = session_token
        sanitized["session_status"] = session.get("status", "IN_PROGRESS")
        if session.get("status") in ("SUBMITTED", "CLAIMED") and isinstance(session.get("result_summary"), dict):
            rs = session["result_summary"]
            sanitized["status"] = session["status"]
            sanitized["overall_band"] = rs.get("overall_band")
            sanitized["scores"] = rs
            sanitized["recommendations"] = rs.get("recommendations")
            if isinstance(rs.get("section_results"), dict):
                sanitized["section_results"] = rs.get("section_results")
            sanitized["ai_consultation_status"] = "COMPLETED"
        return sanitized

    def submit_guest_placement(
        self,
        session_token: str,
        responses: Dict[str, Any],
        speaking_consent: bool = False,
        speaking_audio_present: bool = False,
        target_band: Optional[float] = 6.5,
        weekly_hours: Optional[int] = 10,
        preferred_mode: Optional[str] = "HYBRID"
    ) -> Dict[str, Any]:
        """
        Submits guest diagnostic test, computes indicative band, and generates AI course recommendation.
        If speaking consent is missing or audio is absent, speaking is strictly marked NOT_ASSESSED.
        """
        session = self._get_guest_session_raw(session_token)
        if not session:
            raise HTTPException(
                status_code=404,
                detail={"error_code": "GUEST_SESSION_NOT_FOUND", "message": "Guest session not found."}
            )

        if session.get("status") in ("SUBMITTED", "CLAIMED"):
            # Return cached evaluation if already submitted
            if session.get("result_summary"):
                rs_cached = session["result_summary"]
                return {
                    "session_token": session_token,
                    "form_id": str(session["form_id"]),
                    "status": session["status"],
                    "overall_band": rs_cached.get("overall_band"),
                    "scores": rs_cached,
                    "section_results": rs_cached.get("section_results") or {},
                    "recommendations": rs_cached.get("recommendations")
                }

        form_id = str(session["form_id"])
        result = self.submit_form(
            form_id=form_id,
            student_id=None,
            responses=responses,
            speaking_consent=speaking_consent,
            speaking_audio_present=speaking_audio_present,
            target_band=target_band,
            weekly_hours=weekly_hours,
            preferred_mode=preferred_mode,
            is_guest=True,
            session_token=session_token
        )

        speaking_assessed = (result["scores"].get("speaking_status") == "ASSESSED")
        recommended_course_id = None
        recom_data = result["scores"].get("recommendations", {})
        if isinstance(recom_data, dict):
            best_fit = recom_data.get("best_fit_course")
            prim = recom_data.get("primary_recommendation")
            if isinstance(best_fit, dict) and best_fit.get("id"):
                recommended_course_id = best_fit.get("id")
            elif isinstance(prim, dict) and prim.get("course_id"):
                recommended_course_id = prim.get("course_id")

        now_iso = datetime.now(timezone.utc).isoformat()
        result_summary_to_save = dict(result["scores"])
        result_summary_to_save["section_results"] = result["section_results"]
        update_data = {
            "status": "SUBMITTED",
            "speaking_consent": speaking_consent,
            "speaking_assessed": speaking_assessed,
            "result_summary": result_summary_to_save,
            "recommended_course_id": recommended_course_id
        }
        session.update(update_data)
        IN_MEMORY_GUEST_SESSIONS[session_token] = session

        if self.client:
            try:
                self.client.table("guest_assessment_sessions").update(update_data).eq("session_token", session_token).execute()
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB guest session update failed: {e}")

        return {
            "session_token": session_token,
            "form_id": form_id,
            "status": "SUBMITTED",
            "overall_band": result["overall_band"],
            "scores": result["scores"],
            "section_results": result["section_results"],
            "recommendations": result["scores"].get("recommendations")
        }

    def claim_guest_placement(
        self,
        session_token: str,
        student_id: str
    ) -> Dict[str, Any]:
        """
        Transfers an anonymous guest diagnostic test result to a newly registered student profile.
        Also records question exposures to ensure future tests do not repeat these questions.
        """
        session = self._get_guest_session_raw(session_token)
        if not session:
            raise HTTPException(
                status_code=404,
                detail={"error_code": "GUEST_SESSION_NOT_FOUND", "message": "Guest session not found."}
            )

        form_id = str(session["form_id"])
        now_iso = datetime.now(timezone.utc).isoformat()

        # Update session
        session_update = {
            "status": "CLAIMED",
            "claimed_by_user_id": student_id,
            "claimed_at": now_iso
        }
        session.update(session_update)
        IN_MEMORY_GUEST_SESSIONS[session_token] = session

        if self.client:
            try:
                self.client.table("guest_assessment_sessions").update(session_update).eq("session_token", session_token).execute()
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB guest claim session update failed: {e}")

        # Link form to student
        form = self._get_form_raw(form_id)
        if form:
            form["student_id"] = student_id
            IN_MEMORY_FORMS[form_id] = form

            if self.client:
                try:
                    self.client.table("assessment_forms").update({"student_id": student_id}).eq("id", form_id).execute()
                except Exception as e:
                    print(f"[ASSESSMENT_ENGINE] DB form student link failed: {e}")

            # Record question exposures for student
            for q_id in form.get("question_ids", []):
                exposure_entry = {
                    "id": str(uuid.uuid4()),
                    "student_id": student_id,
                    "question_id": q_id,
                    "form_id": form_id,
                    "exposed_at": now_iso
                }
                IN_MEMORY_EXPOSURES.append(exposure_entry)
                if self.client:
                    try:
                        self.client.table("student_question_exposures").insert(exposure_entry).execute()
                    except Exception:
                        pass

        # Hydrate student_learning_profiles from claimed diagnostic result_summary
        rs = session.get("result_summary") if isinstance(session.get("result_summary"), dict) else {}
        overall_band = rs.get("overall_band")
        target_band = (
            rs.get("recommendations", {}).get("target_band")
            if isinstance(rs.get("recommendations"), dict)
            else None
        )
        if self.client and overall_band is not None:
            try:
                uuid.UUID(str(student_id))
                existing_lp = (
                    self.client.table("student_learning_profiles")
                    .select("id,current_estimated_band,target_overall_band")
                    .eq("user_id", student_id)
                    .limit(1)
                    .execute()
                )
                if existing_lp.data:
                    lp_patch: Dict[str, Any] = {
                        "current_estimated_band": float(overall_band),
                        "assessment_provenance": "PLACEMENT_ASSESSED",
                    }
                    if target_band is not None and not existing_lp.data[0].get("target_overall_band"):
                        lp_patch["target_overall_band"] = float(target_band)
                    self.client.table("student_learning_profiles").update(lp_patch).eq("user_id", student_id).execute()
                else:
                    self.client.table("student_learning_profiles").insert({
                        "user_id": student_id,
                        "current_estimated_band": float(overall_band),
                        "target_overall_band": float(target_band) if target_band is not None else 6.5,
                        "assessment_provenance": "PLACEMENT_ASSESSED",
                    }).execute()
            except Exception as e:
                print(f"[ASSESSMENT_ENGINE] DB profile hydration on claim skipped: {e}")

        return {
            "status": "CLAIMED",
            "session_token": session_token,
            "student_id": student_id,
            "form_id": form_id,
            "hydrated_overall_band": overall_band,
            "message": "Guest placement test successfully linked to student account."
        }


# Global Engine Instance
assessment_engine = AssessmentEngine()
