"""Interactive 4-Skill IELTS Practice Studio Backend (Listening & Reading + Closed-Loop Persistence).

Provides structured, zero-knowledge-sanitized IELTS Listening and Reading practice sets,
deterministic objective-key scoring (`OBJECTIVE_KEY`), passage/transcript evidence reveal
after submission, and non-fatal closed-loop recording into `student_learning_events` and
`student_mistakes` (strictly keeping `source='AI_CLASSROOM'`, ZIM-12 compliant).
"""

from __future__ import annotations

import re
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

try:
    from .business_operations_service import business_ops_service
    from .hybrid_platform_service import hybrid_service
except ImportError:
    from business_operations_service import business_ops_service
    from hybrid_platform_service import hybrid_service


CANONICAL_DEFAULT_COURSE_ID = "caaaaaaa-5565-4444-8888-556555655565"

LISTENING_PRACTICE_SETS: List[Dict[str, Any]] = [
    {
        "id": "lis-set-sec1-housing",
        "section": "Section 1",
        "level": "Band 4.5–5.5",
        "title": "Campus Accommodation & Meal Plan Inquiry",
        "topic": "Everyday Accommodation & Self-Correction Distractors",
        "duration_minutes": 6,
        "transcript": (
            "Receptionist: Good morning, Greenfield University Accommodation Office. How can I help?\n"
            "Student: Hi, I'm a new postgraduate student and I'd like to book a single studio for the autumn term.\n"
            "Receptionist: Certainly. Our standard studios in Elm Hall are 185 pounds per week, or wait—that was last year's rate. "
            "For this September intake it is 195 pounds per week, including heating and Wi-Fi.\n"
            "Student: That sounds reasonable. Can I include a weekday breakfast plan?\n"
            "Receptionist: Yes. Make sure to submit your deposit before Friday the 14th of August—sorry, let me check the calendar—Friday is the 15th of August.\n"
            "Student: Got it. And where do I collect my room key on arrival?\n"
            "Receptionist: Not at the Main Gate security desk; please go directly to the West Wing Reception."
        ),
        "questions": [
            {
                "id": "lis1-q1",
                "question_type": "SHORT_ANSWER",
                "prompt_text": "What is the weekly rent (in pounds) for the September intake? (Write a number only)",
                "acceptable_answers": ["195", "£195"],
                "evidence_quote": "For this September intake it is 195 pounds per week, including heating and Wi-Fi.",
                "explanation": "Nhân viên đính chính từ mức cũ 185 pounds sang mức mới cho kỳ tháng 9 là 195 pounds.",
                "mistake_type": "Listening Distractor (Self-Correction)",
            },
            {
                "id": "lis1-q2",
                "question_type": "MCQ",
                "prompt_text": "When is the deadline to submit the accommodation deposit?",
                "options": [
                    {"id": "A", "text": "Thursday, 14th August"},
                    {"id": "B", "text": "Friday, 15th August"},
                    {"id": "C", "text": "Monday, 18th August"},
                ],
                "correct_option": "B",
                "evidence_quote": "sorry, let me check the calendar—Friday is the 15th of August.",
                "explanation": "Người nói ban đầu nhắc 14th August nhưng ngay lập tức tự sửa lại: 'sorry, let me check the calendar—Friday is the 15th of August'.",
                "mistake_type": "Listening Date Distractor",
            },
            {
                "id": "lis1-q3",
                "question_type": "MCQ",
                "prompt_text": "Where must the student collect their room key upon arrival?",
                "options": [
                    {"id": "A", "text": "Main Gate security desk"},
                    {"id": "B", "text": "Elm Hall basement office"},
                    {"id": "C", "text": "West Wing Reception"},
                ],
                "correct_option": "C",
                "evidence_quote": "Not at the Main Gate security desk; please go directly to the West Wing Reception.",
                "explanation": "Nhân viên phủ định trực tiếp Main Gate security desk ('Not at the Main Gate...') và chỉ rõ West Wing Reception.",
                "mistake_type": "Listening Negation Trap",
            },
        ],
    },
    {
        "id": "lis-set-sec2-campus-tour",
        "section": "Section 2",
        "level": "Band 5.0–6.0",
        "title": "Campus Library & Study Hub Orientation",
        "topic": "Monologue, Spatial Cues & Schedule Revisions",
        "duration_minutes": 6,
        "transcript": (
            "Coordinator: Welcome everyone to the Northgate Campus Library orientation. "
            "During term time, our main reading hall used to close at 9 p.m., but starting this Monday we are extending weekday hours until 11 p.m.\n"
            "Coordinator: If you are looking for the Quiet Writing Pod, do not head to the Ground Floor atrium—take the lift to Level 2, right next to the Archive Room.\n"
            "Coordinator: Please note that bottled water is permitted in all study zones, while hot coffee and snacks are strictly banned inside the Quiet Writing Pod.\n"
            "Coordinator: Finally, group seminar rooms must be reserved online at least 24 hours in advance; walk-in bookings at the front desk are no longer accepted."
        ),
        "questions": [
            {
                "id": "lis3-q1",
                "question_type": "SHORT_ANSWER",
                "prompt_text": "Until what time (p.m.) is the main reading hall open on weekdays starting this Monday? (Number only)",
                "acceptable_answers": ["11", "11 pm", "11 p.m.", "23:00"],
                "evidence_quote": "starting this Monday we are extending weekday hours until 11 p.m.",
                "explanation": "Người hướng dẫn nêu giờ cũ là 9 p.m. nhưng thông báo gia hạn từ thứ Hai này tới 11 p.m.",
                "mistake_type": "Listening Schedule Revision Trap",
            },
            {
                "id": "lis3-q2",
                "question_type": "MCQ",
                "prompt_text": "Where is the Quiet Writing Pod located?",
                "options": [
                    {"id": "A", "text": "Ground Floor atrium"},
                    {"id": "B", "text": "Level 2, next to the Archive Room"},
                    {"id": "C", "text": "Front desk reception"},
                ],
                "correct_option": "B",
                "evidence_quote": "take the lift to Level 2, right next to the Archive Room.",
                "explanation": "Người nói phủ định Ground Floor atrium ('do not head to...') và chỉ vị trí đúng ở Level 2 cạnh Archive Room.",
                "mistake_type": "Listening Spatial Negation Trap",
            },
            {
                "id": "lis3-q3",
                "question_type": "MCQ",
                "prompt_text": "Which item is allowed inside the Quiet Writing Pod?",
                "options": [
                    {"id": "A", "text": "Hot coffee"},
                    {"id": "B", "text": "Snacks"},
                    {"id": "C", "text": "Bottled water"},
                ],
                "correct_option": "C",
                "evidence_quote": "bottled water is permitted in all study zones, while hot coffee and snacks are strictly banned inside the Quiet Writing Pod.",
                "explanation": "Nước đóng chai ('bottled water') được phép mang vào mọi khu tự học, còn cà phê nóng và đồ ăn nhẹ bị cấm.",
                "mistake_type": "Listening Contrast & Prohibition",
            },
            {
                "id": "lis3-q4",
                "question_type": "SHORT_ANSWER",
                "prompt_text": "How many hours in advance must group seminar rooms be reserved online? (Number only)",
                "acceptable_answers": ["24", "twenty-four"],
                "evidence_quote": "group seminar rooms must be reserved online at least 24 hours in advance",
                "explanation": "Phòng thảo luận nhóm phải đặt trực tuyến trước ít nhất 24 giờ ('at least 24 hours in advance').",
                "mistake_type": "Listening Numeric Requirement",
            },
        ],
    },
    {
        "id": "lis-set-sec3-research",
        "section": "Section 3",
        "level": "Band 5.5–6.5",
        "title": "Academic Tutorial: Urban Stormwater & Water Runoff",
        "topic": "Academic Discussion & Speaker Agreement",
        "duration_minutes": 7,
        "transcript": (
            "Tutor: Liam and Maya, have you reviewed the stormwater dataset for your dissertation?\n"
            "Maya: Yes, Dr. Evans. I expected concrete pavements to increase peak flooding by about 20 percent, "
            "but our measurements actually showed a 35 percent surge during heavy rainfall.\n"
            "Liam: True, and what surprised me most wasn't the drainage pipe diameter—it was how poorly maintained street gutters blocked water flow.\n"
            "Tutor: Good observation. Should your next chapter focus on green roofs or permeable pavements?\n"
            "Maya: Green roofs look visually appealing, though permeable pavements are far cheaper for municipal councils to retrofit across whole districts.\n"
            "Liam: I completely agree with Maya—cost-effectiveness is the deciding factor for local authorities."
        ),
        "questions": [
            {
                "id": "lis2-q1",
                "question_type": "SHORT_ANSWER",
                "prompt_text": "By what percentage did stormwater flooding actually surge according to their measurements? (Number only)",
                "acceptable_answers": ["35", "35%"],
                "evidence_quote": "our measurements actually showed a 35 percent surge during heavy rainfall.",
                "explanation": "Maya ban đầu dự đoán 20%, nhưng số đo thực tế ghi nhận mức tăng 35% ('35 percent surge').",
                "mistake_type": "Listening Expectation vs Reality Trap",
            },
            {
                "id": "lis2-q2",
                "question_type": "MCQ",
                "prompt_text": "What factor surprised Liam the most in the dataset?",
                "options": [
                    {"id": "A", "text": "Narrow drainage pipe diameter"},
                    {"id": "B", "text": "Poorly maintained street gutters blocking flow"},
                    {"id": "C", "text": "Unexpectedly low seasonal rainfall"},
                ],
                "correct_option": "B",
                "evidence_quote": "what surprised me most wasn't the drainage pipe diameter—it was how poorly maintained street gutters blocked water flow.",
                "explanation": "Liam dùng cấu trúc nhấn mạnh phủ định: 'wasn't the drainage pipe diameter—it was how poorly maintained street gutters blocked water flow'.",
                "mistake_type": "Listening Contrast Cue",
            },
            {
                "id": "lis2-q3",
                "question_type": "MCQ",
                "prompt_text": "Which solution do both Maya and Liam agree to prioritize in the next chapter?",
                "options": [
                    {"id": "A", "text": "Green roofs for aesthetic appeal"},
                    {"id": "B", "text": "Expanding underground concrete tunnels"},
                    {"id": "C", "text": "Permeable pavements due to lower retrofit cost"},
                ],
                "correct_option": "C",
                "evidence_quote": "I completely agree with Maya—cost-effectiveness is the deciding factor for local authorities.",
                "explanation": "Maya đề xuất permeable pavements vì rẻ hơn cho hội đồng thành phố và Liam khẳng định: 'I completely agree with Maya'.",
                "mistake_type": "Listening Speaker Agreement",
            },
        ],
    },
    {
        "id": "lis-set-sec4-microplastics",
        "section": "Section 4",
        "level": "Band 6.5–7.5",
        "title": "Academic Lecture: Coastal Microplastics & Marine Ecosystems",
        "topic": "Academic Signposting, Unit Precision & Research Contrast",
        "duration_minutes": 8,
        "transcript": (
            "Lecturer: Today we examine how microplastic fibers enter coastal food webs. "
            "Early marine surveys attributed nearly 60 percent of coastal fibers to discarded fishing nets; "
            "however, recent sediment spectroscopy reveals that domestic laundry runoff actually accounts for 72 percent of the particles.\n"
            "Lecturer: Let's turn to biological uptake. Filter-feeding mussels do not selectively reject synthetic fibers—instead, they ingest particles smaller than 50 micrometers alongside natural algae.\n"
            "Lecturer: Although laboratory tanks showed rapid tissue inflammation, Dr. Patel's team warns against assuming immediate mass mortality in open oceans, because tidal currents constantly dilute particle density.\n"
            "Lecturer: To conclude, upgrading municipal wastewater filters can capture up to 90 percent of synthetic microfibers before they reach estuaries."
        ),
        "questions": [
            {
                "id": "lis4-q1",
                "question_type": "SHORT_ANSWER",
                "prompt_text": "According to recent sediment spectroscopy, what percentage of coastal microplastic fibers comes from domestic laundry runoff? (Number only)",
                "acceptable_answers": ["72", "72%"],
                "evidence_quote": "recent sediment spectroscopy reveals that domestic laundry runoff actually accounts for 72 percent of the particles.",
                "explanation": "Khảo sát cũ đưa ra 60% từ lưới đánh cá, nhưng phương pháp mới ('recent sediment spectroscopy') chỉ ra 72% từ nước giặt sinh hoạt.",
                "mistake_type": "Listening Outdated vs Recent Finding",
            },
            {
                "id": "lis4-q2",
                "question_type": "SHORT_ANSWER",
                "prompt_text": "Filter-feeding mussels ingest synthetic fibers smaller than how many micrometers? (Number only)",
                "acceptable_answers": ["50", "fifty"],
                "evidence_quote": "they ingest particles smaller than 50 micrometers alongside natural algae.",
                "explanation": "Bài giảng nêu rõ trai biển hấp thụ các hạt nhỏ hơn 50 micrometers ('smaller than 50 micrometers').",
                "mistake_type": "Listening Quantitative Threshold",
            },
            {
                "id": "lis4-q3",
                "question_type": "MCQ",
                "prompt_text": "Why does Dr. Patel's team caution against assuming immediate mass mortality in open oceans?",
                "options": [
                    {"id": "A", "text": "Mussels can digest synthetic fibers completely"},
                    {"id": "B", "text": "Tidal currents continuously dilute particle concentration"},
                    {"id": "C", "text": "Laboratory tanks used larger plastic fragments"},
                ],
                "correct_option": "B",
                "evidence_quote": "because tidal currents constantly dilute particle density.",
                "explanation": "Nhóm của TS. Patel lưu ý dòng thủy triều ngoài đại dương làm loãng mật độ hạt nhựa ('tidal currents constantly dilute particle density').",
                "mistake_type": "Listening Academic Caution Cue",
            },
            {
                "id": "lis4-q4",
                "question_type": "SHORT_ANSWER",
                "prompt_text": "Upgrading municipal wastewater filters can capture up to what percentage of synthetic microfibers? (Number only)",
                "acceptable_answers": ["90", "90%"],
                "evidence_quote": "upgrading municipal wastewater filters can capture up to 90 percent of synthetic microfibers before they reach estuaries.",
                "explanation": "Tín hiệu kết bài ('To conclude') nhấn mạnh bộ lọc nước thải nâng cấp giữ lại tới 90% sợi vi nhựa.",
                "mistake_type": "Listening Signposting Summary",
            },
        ],
    },
]


READING_PRACTICE_SETS: List[Dict[str, Any]] = [
    {
        "id": "rdg-set-green-roofs",
        "level": "Band 5.5–6.5",
        "title": "Urban Microclimates & The Economics of Living Roofs",
        "topic": "Environment & Urban Architecture",
        "duration_minutes": 10,
        "passage_paragraphs": [
            {
                "label": "A",
                "text": (
                    "Modern metropolitan centers regularly record ambient temperatures between 2°C and 5°C higher than surrounding rural landscapes, "
                    "a phenomenon known as the Urban Heat Island (UHI) effect. Dark asphalt roads and tar-covered rooftops absorb solar radiation throughout "
                    "the afternoon and release it slowly after sunset, elevating evening cooling demands and air-conditioning electricity consumption."
                ),
            },
            {
                "label": "B",
                "text": (
                    "To counteract excessive heat retention, municipal planners in Singapore, Basel, and Toronto have incentivized vegetative 'living roofs'. "
                    "Rather than reflecting sunlight passively like white paint, planted roof substrates cool surrounding air via evapotranspiration. "
                    "Field trials conducted across twelve commercial buildings in Basel demonstrated that vegetated roofs reduced peak summer surface temperatures "
                    "by up to 18°C compared with adjacent gravel roofs."
                ),
            },
            {
                "label": "C",
                "text": (
                    "Critics often highlight the higher upfront structural and waterproofing costs of living roofs, which can be roughly 40 percent more expensive "
                    "to install than conventional roofing. However, longitudinal engineering audits indicate that shading soil layers shields waterproof membranes "
                    "from ultraviolet degradation, effectively doubling roof lifespan from 20 years to nearly 40 years."
                ),
            },
            {
                "label": "D",
                "text": (
                    "Nevertheless, living roofs are not universally suitable for every building. Older brick warehouses frequently lack the load-bearing capacity "
                    "required to support saturated soil during monsoon storms unless expensive steel reinforcement is added first."
                ),
            },
        ],
        "questions": [
            {
                "id": "rdg1-q1",
                "question_type": "MCQ",
                "prompt_text": "TRUE / FALSE / NOT GIVEN: White reflective paint cools the air through the exact same biological process as vegetative roofs.",
                "options": [
                    {"id": "TRUE", "text": "TRUE — Khẳng định đúng theo đoạn văn"},
                    {"id": "FALSE", "text": "FALSE — Mâu thuẫn trực tiếp với đoạn văn"},
                    {"id": "NOT GIVEN", "text": "NOT GIVEN — Không có thông tin xác nhận"},
                ],
                "correct_option": "FALSE",
                "paragraph_ref": "B",
                "evidence_quote": "Rather than reflecting sunlight passively like white paint, planted roof substrates cool surrounding air via evapotranspiration.",
                "explanation": "Đoạn [B] nêu rõ mái cây làm mát bằng thoát hơi nước (evapotranspiration) chứ không phải phản xạ thụ động như sơn trắng — mâu thuẫn trực tiếp nên đáp án là FALSE.",
                "mistake_type": "Reading TFNG Contrast Confusion",
            },
            {
                "id": "rdg1-q2",
                "question_type": "MCQ",
                "prompt_text": "TRUE / FALSE / NOT GIVEN: Basel has outlawed all conventional gravel roofs on new commercial buildings.",
                "options": [
                    {"id": "TRUE", "text": "TRUE — Khẳng định đúng theo đoạn văn"},
                    {"id": "FALSE", "text": "FALSE — Mâu thuẫn trực tiếp với đoạn văn"},
                    {"id": "NOT GIVEN", "text": "NOT GIVEN — Không có thông tin xác nhận"},
                ],
                "correct_option": "NOT GIVEN",
                "paragraph_ref": "B",
                "evidence_quote": "municipal planners in Singapore, Basel, and Toronto have incentivized vegetative 'living roofs'.",
                "explanation": "Bài chỉ nói nhà quy hoạch khuyến khích ('incentivized') mái xanh và thử nghiệm trên 12 tòa nhà ở Basel, không hề đề cập lệnh cấm mái sỏi → NOT GIVEN.",
                "mistake_type": "Reading FALSE vs NOT GIVEN Trap",
            },
            {
                "id": "rdg1-q3",
                "question_type": "SHORT_ANSWER",
                "prompt_text": "Complete the summary: Vegetated layers protect waterproof membranes from ultraviolet damage, extending roof lifespan to almost ____ years. (Number only)",
                "acceptable_answers": ["40", "forty"],
                "paragraph_ref": "C",
                "evidence_quote": "effectively doubling roof lifespan from 20 years to nearly 40 years.",
                "explanation": "Đoạn [C] chỉ rõ tuổi thọ mái tăng gấp đôi từ 20 năm lên gần 40 năm ('nearly 40 years').",
                "mistake_type": "Reading Summary Scanning",
            },
            {
                "id": "rdg1-q4",
                "question_type": "MCQ",
                "prompt_text": "What limitation prevents some older buildings from installing living roofs immediately?",
                "options": [
                    {"id": "A", "text": "Lack of municipal electricity subsidies"},
                    {"id": "B", "text": "Insufficient structural load-bearing capacity for wet soil"},
                    {"id": "C", "text": "Excessive ultraviolet light exposure during winter"},
                ],
                "correct_option": "B",
                "paragraph_ref": "D",
                "evidence_quote": "Older brick warehouses frequently lack the load-bearing capacity required to support saturated soil during monsoon storms",
                "explanation": "Đoạn [D] giải thích các nhà kho gạch cũ thiếu khả năng chịu tải ('load-bearing capacity') cho lớp đất ngậm nước mưa.",
                "mistake_type": "Reading Cause-Effect Extraction",
            },
        ],
    },
    {
        "id": "rdg-set-sleep-memory",
        "level": "Band 6.0–7.5",
        "title": "Sleep Architecture and Language Memory Consolidation",
        "topic": "Cognitive Science & Learning",
        "duration_minutes": 10,
        "passage_paragraphs": [
            {
                "label": "A",
                "text": (
                    "For decades, cognitive psychologists assumed that sleep merely sheltered newly memorized vocabulary from waking interference. "
                    "Neuroimaging experiments over the last fifteen years have overturned that passive view, showing that the sleeping brain actively "
                    "replays and reorganizes fragile hippocampal traces into durable neocortical networks."
                ),
            },
            {
                "label": "B",
                "text": (
                    "Slow-wave sleep (SWS), which dominates the first half of the night, is closely linked to declarative facts such as word definitions "
                    "and grammatical rules. By contrast, rapid eye movement (REM) sleep surges toward early morning and integrates new expressions into "
                    "existing semantic webs, helping learners retrieve words flexibly in spontaneous speech."
                ),
            },
            {
                "label": "C",
                "text": (
                    "Importantly, cramming vocabulary until 3:00 a.m. curtails both SWS and late-night REM cycles. A controlled study of university "
                    "language students found that participants who studied for 45 minutes and slept seven hours outperformed peers who studied twice "
                    "as long on four hours of sleep when tested 48 hours later."
                ),
            },
        ],
        "questions": [
            {
                "id": "rdg2-q1",
                "question_type": "MCQ",
                "prompt_text": "TRUE / FALSE / NOT GIVEN: Recent neuroimaging research confirms that the sleeping brain performs only passive protection against forgetting.",
                "options": [
                    {"id": "TRUE", "text": "TRUE"},
                    {"id": "FALSE", "text": "FALSE"},
                    {"id": "NOT GIVEN", "text": "NOT GIVEN"},
                ],
                "correct_option": "FALSE",
                "paragraph_ref": "A",
                "evidence_quote": "Neuroimaging experiments over the last fifteen years have overturned that passive view, showing that the sleeping brain actively replays and reorganizes",
                "explanation": "Đoạn [A] nói các thí nghiệm chụp ảnh thần kinh đã bác bỏ ('overturned') quan điểm thụ động đó → FALSE.",
                "mistake_type": "Reading TFNG Negation",
            },
            {
                "id": "rdg2-q2",
                "question_type": "MCQ",
                "prompt_text": "Which sleep stage primarily supports integrating new phrases into flexible spontaneous speaking?",
                "options": [
                    {"id": "A", "text": "Slow-wave sleep (SWS)"},
                    {"id": "B", "text": "Rapid eye movement (REM) sleep"},
                    {"id": "C", "text": "Daytime micro-naps under 5 minutes"},
                ],
                "correct_option": "B",
                "paragraph_ref": "B",
                "evidence_quote": "rapid eye movement (REM) sleep surges toward early morning and integrates new expressions into existing semantic webs, helping learners retrieve words flexibly in spontaneous speech.",
                "explanation": "Đoạn [B] nêu rõ giấc ngủ REM kết nối cụm từ mới vào mạng ngữ nghĩa hỗ trợ nói tự phát.",
                "mistake_type": "Reading Detail Matching",
            },
            {
                "id": "rdg2-q3",
                "question_type": "SHORT_ANSWER",
                "prompt_text": "How many hours later were the university language students tested in the controlled sleep study? (Number only)",
                "acceptable_answers": ["48", "forty-eight"],
                "paragraph_ref": "C",
                "evidence_quote": "outperformed peers who studied twice as long on four hours of sleep when tested 48 hours later.",
                "explanation": "Đoạn [C] ghi rõ mốc kiểm tra lại là 48 giờ sau ('48 hours later').",
                "mistake_type": "Reading Quantitative Scanning",
            },
        ],
    },
]


def _resolve_student_profile_id(student_user_id: str) -> Optional[str]:
    client = getattr(business_ops_service, "client", None)
    if not client or not student_user_id:
        return None
    try:
        uuid.UUID(str(student_user_id))
        res = client.table("student_profiles").select("id").eq("user_id", student_user_id).limit(1).execute()
        if res.data:
            return str(res.data[0]["id"])
    except Exception:
        return None
    return None


def _resolve_student_course_id(student_user_id: str) -> str:
    """Resolve student's enrolled or unlocked course_id from Supabase, falling back to canonical default."""
    client = getattr(business_ops_service, "client", None)
    if not client or not student_user_id:
        return CANONICAL_DEFAULT_COURSE_ID
    try:
        uuid.UUID(str(student_user_id))
    except Exception:
        return CANONICAL_DEFAULT_COURSE_ID
    try:
        cm_res = (
            client.table("class_members")
            .select("class_id")
            .eq("student_id", student_user_id)
            .in_("enrollment_status", ["ENROLLED", "ACTIVE"])
            .limit(1)
            .execute()
        )
        if cm_res.data and cm_res.data[0].get("class_id"):
            cls_res = (
                client.table("classes")
                .select("course_id")
                .eq("id", cm_res.data[0]["class_id"])
                .limit(1)
                .execute()
            )
            if cls_res.data and cls_res.data[0].get("course_id"):
                return str(cls_res.data[0]["course_id"])
    except Exception:
        pass
    try:
        ul_res = (
            client.table("student_course_unlocks")
            .select("course_id")
            .eq("user_id", student_user_id)
            .limit(1)
            .execute()
        )
        if ul_res.data and ul_res.data[0].get("course_id"):
            return str(ul_res.data[0]["course_id"])
    except Exception:
        pass
    return CANONICAL_DEFAULT_COURSE_ID


def record_ai_practice_outcome(
    student_user_id: str,
    skill: str,
    content_id: str,
    estimated_band: Optional[float] = None,
    is_correct: Optional[bool] = None,
    mistakes_to_log: Optional[List[Dict[str, str]]] = None,
    duration_seconds: int = 120,
) -> Dict[str, Any]:
    """Non-fatal closed-loop persistence into `student_learning_events` and `student_mistakes`."""
    logged_events = 0
    logged_mistakes = 0
    resolved_course_id = _resolve_student_course_id(student_user_id)
    try:
        hybrid_service.log_learning_event(
            student_id=student_user_id,
            course_id=resolved_course_id,
            skill=skill.lower(),
            activity_type=f"AI_{skill.upper()}_STUDIO",
            content_id=content_id,
            source="AI_CLASSROOM",
            is_correct=is_correct,
            evaluation_result={"estimated_band": estimated_band, "provenance": "AI_ESTIMATED" if skill in ("writing", "speaking") else "OBJECTIVE_KEY"},
            confidence_score=0.9 if skill in ("listening", "reading") else 0.78,
            duration_seconds=max(10, duration_seconds),
        )
        logged_events += 1
    except Exception:
        pass

    client = getattr(business_ops_service, "client", None)
    sp_id = _resolve_student_profile_id(student_user_id)
    if client and sp_id and mistakes_to_log:
        for item in mistakes_to_log[:2]:
            wrong = str(item.get("original") or "").strip()
            corr = str(item.get("correction") or "").strip()
            m_type = str(item.get("mistake_type") or f"IELTS {skill.title()} Practice").strip()
            if not wrong or not corr:
                continue
            try:
                client.table("student_mistakes").insert({
                    "student_id": sp_id,
                    "skill": skill.lower(),
                    "mistake_type": m_type[:120],
                    "student_response": wrong[:500],
                    "correction": corr[:500],
                    "source_document_id": "ZIM AI Learning Center",
                    "source_chunk_id": content_id[:60],
                    "resolved": False,
                }).execute()
                logged_mistakes += 1
            except Exception:
                pass

    return {"logged_events": logged_events, "logged_mistakes": logged_mistakes}


def list_sanitized_listening_sets() -> List[Dict[str, Any]]:
    return [
        {
            "id": s["id"],
            "section": s["section"],
            "level": s["level"],
            "title": s["title"],
            "topic": s["topic"],
            "duration_minutes": s["duration_minutes"],
            "transcript": s["transcript"],
            "questions": [
                {
                    "id": q["id"],
                    "question_type": q["question_type"],
                    "prompt_text": q["prompt_text"],
                    "options": q.get("options"),
                }
                for q in s["questions"]
            ],
        }
        for s in LISTENING_PRACTICE_SETS
    ]


_NUMBER_WORD_MAP = {
    "fifteen": "15",
    "twenty": "20",
    "twenty four": "24",
    "thirty five": "35",
    "forty": "40",
    "fifty": "50",
    "sixty": "60",
    "seventy two": "72",
    "ninety": "90",
}


def _normalize_listening_answer(raw: str) -> str:
    """Normalize short-answer Listening responses for currency, percent, punctuation, and number words."""
    txt = (raw or "").strip().lower()
    if not txt:
        return ""
    txt = txt.replace("£", "").replace("$", "").replace("%", "")
    txt = re.sub(r"\b(pounds?|gbp|percent|per cent|hours?|hrs?|micrometers?|micrometres?)\b", "", txt)
    txt = re.sub(r"[^\w\s]", " ", txt)
    txt = " ".join(txt.split())
    return _NUMBER_WORD_MAP.get(txt, txt)


def submit_listening_practice(
    student_user_id: str,
    set_id: str,
    answers: Dict[str, Any],
    duration_seconds: int = 180,
) -> Dict[str, Any]:
    target = next((s for s in LISTENING_PRACTICE_SETS if s["id"] == set_id), None)
    if not target:
        raise ValueError(f"Listening set '{set_id}' not found.")

    results: List[Dict[str, Any]] = []
    mistakes_to_log: List[Dict[str, str]] = []
    missed_traps: List[str] = []
    correct_count = 0

    for q in target["questions"]:
        qid = q["id"]
        user_ans = str(answers.get(qid) or "").strip()
        m_type = q.get("mistake_type", "Listening Comprehension")
        if q["question_type"] == "MCQ":
            expected = str(q["correct_option"]).strip()
            is_ok = user_ans.upper() == expected.upper()
            expected_display = expected
        else:
            user_norm = _normalize_listening_answer(user_ans)
            acceptable_norms = {_normalize_listening_answer(a) for a in q.get("acceptable_answers", [])}
            is_ok = bool(user_norm) and user_norm in acceptable_norms
            expected_display = q.get("acceptable_answers", [""])[0]

        if is_ok:
            correct_count += 1
        else:
            if m_type not in missed_traps:
                missed_traps.append(m_type)
            mistakes_to_log.append({
                "original": f"{q['prompt_text']} -> Trả lời: '{user_ans or '(bỏ trống)'}'",
                "correction": f"Đáp án chuẩn: {expected_display}. {q['explanation']}",
                "mistake_type": m_type,
            })

        results.append({
            "question_id": qid,
            "user_answer": user_ans,
            "correct_answer": expected_display,
            "is_correct": is_ok,
            "mistake_type": m_type,
            "evidence_quote": q.get("evidence_quote"),
            "explanation": q["explanation"],
        })

    total = len(target["questions"])
    ratio = correct_count / max(1, total)
    estimated_band = round((4.0 + ratio * 3.5) * 2) / 2
    persisted = record_ai_practice_outcome(
        student_user_id=student_user_id,
        skill="listening",
        content_id=set_id,
        estimated_band=estimated_band,
        is_correct=(correct_count == total),
        mistakes_to_log=mistakes_to_log,
        duration_seconds=duration_seconds,
    )

    return {
        "set_id": set_id,
        "title": target["title"],
        "score": correct_count,
        "total": total,
        "accuracy_percent": round(ratio * 100, 1),
        "estimated_band": estimated_band,
        "provenance": "OBJECTIVE_KEY",
        "trap_summary": missed_traps,
        "transcript": target["transcript"],
        "results": results,
        "persisted": persisted,
        "submitted_at": datetime.now(timezone.utc).isoformat(),
    }


def list_sanitized_reading_sets() -> List[Dict[str, Any]]:
    return [
        {
            "id": s["id"],
            "level": s["level"],
            "title": s["title"],
            "topic": s["topic"],
            "duration_minutes": s["duration_minutes"],
            "passage_paragraphs": s["passage_paragraphs"],
            "questions": [
                {
                    "id": q["id"],
                    "question_type": q["question_type"],
                    "prompt_text": q["prompt_text"],
                    "options": q.get("options"),
                }
                for q in s["questions"]
            ],
        }
        for s in READING_PRACTICE_SETS
    ]


def submit_reading_practice(
    student_user_id: str,
    set_id: str,
    answers: Dict[str, Any],
    duration_seconds: int = 300,
) -> Dict[str, Any]:
    target = next((s for s in READING_PRACTICE_SETS if s["id"] == set_id), None)
    if not target:
        raise ValueError(f"Reading set '{set_id}' not found.")

    results: List[Dict[str, Any]] = []
    mistakes_to_log: List[Dict[str, str]] = []
    correct_count = 0

    for q in target["questions"]:
        qid = q["id"]
        user_ans = str(answers.get(qid) or "").strip()
        if q["question_type"] == "MCQ":
            expected = str(q["correct_option"]).strip()
            is_ok = user_ans.upper() == expected.upper()
            expected_display = expected
        else:
            acceptable = [a.strip().lower() for a in q.get("acceptable_answers", [])]
            is_ok = user_ans.lower() in acceptable
            expected_display = q.get("acceptable_answers", [""])[0]

        if is_ok:
            correct_count += 1
        else:
            mistakes_to_log.append({
                "original": f"{q['prompt_text']} -> Trả lời: '{user_ans or '(bỏ trống)'}'",
                "correction": f"Đáp án: {expected_display} (Đoạn {q.get('paragraph_ref', '-')}). {q['explanation']}",
                "mistake_type": q.get("mistake_type", "Reading Evidence Analysis"),
            })

        results.append({
            "question_id": qid,
            "user_answer": user_ans,
            "correct_answer": expected_display,
            "is_correct": is_ok,
            "paragraph_ref": q.get("paragraph_ref"),
            "evidence_quote": q.get("evidence_quote"),
            "explanation": q["explanation"],
        })

    total = len(target["questions"])
    ratio = correct_count / max(1, total)
    estimated_band = round((4.0 + ratio * 3.5) * 2) / 2
    persisted = record_ai_practice_outcome(
        student_user_id=student_user_id,
        skill="reading",
        content_id=set_id,
        estimated_band=estimated_band,
        is_correct=(correct_count == total),
        mistakes_to_log=mistakes_to_log,
        duration_seconds=duration_seconds,
    )

    return {
        "set_id": set_id,
        "title": target["title"],
        "score": correct_count,
        "total": total,
        "accuracy_percent": round(ratio * 100, 1),
        "estimated_band": estimated_band,
        "provenance": "OBJECTIVE_KEY",
        "results": results,
        "persisted": persisted,
        "submitted_at": datetime.now(timezone.utc).isoformat(),
    }
