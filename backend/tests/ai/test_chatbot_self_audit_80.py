"""80-Question Golden Dataset, 5-Role Security Matrix & Linear Mode Runtime Trace (ZIM-CHATBOT-SELF-AUDIT-02)."""

import pytest
from services.ai_knowledge.linear_chatbot import (
    UserScopedSessionStore,
    VerifiedUser,
    classify_linear_intent,
    run_linear_chatbot_turn,
)

# 80-Question Golden Dataset (Vietnamese, English, Mixed VI-EN, Typos/Informal, Multi-Intent, Ambiguous)
GOLDEN_80 = [
    # --- 1-12: IELTS Listening ---
    ("Mẹo xử lý distractors trong IELTS Listening Section 1?", "ielts_listening", "ielts_tutor_agent"),
    ("How to predict answers before audio starts in IELTS Listening?", "ielts_listening", "ielts_tutor_agent"),
    ("Cách nghe IELTS Listening Section 4 bài giảng học thuật không bị mất ý", "ielts_listening", "ielts_tutor_agent"),
    ("Listening Section 2 map labelling strategy là gì?", "ielts_listening", "ielts_tutor_agent"),
    ("Cách luyện dictation để cải thiện kỹ năng nghe IELTS", "ielts_listening", "ielts_tutor_agent"),
    ("Listening Section 3 multiple choice hay bị bẫy paraphrase", "ielts_listening", "ielts_tutor_agent"),
    ("Làm sao nhận biết paraphrase trong bài nghe IELTS?", "ielts_listening", "ielts_tutor_agent"),
    ("Tips for IELTS Listening note completion questions", "ielts_listening", "ielts_tutor_agent"),
    ("Mình nghe IELTS Listening hay bị lỡ số và tên riêng", "ielts_listening", "ielts_tutor_agent"),
    ("How to handle fast speakers in Listening Section 4?", "ielts_listening", "ielts_tutor_agent"),
    ("Chiến thuật nghe IELTS cho người mới bắt đầu", "ielts_listening", "ielts_tutor_agent"),
    ("Audio IELTS Listening có được nghe 2 lần không?", "ielts_listening", "ielts_tutor_agent"),
    # --- 13-26: IELTS Reading ---
    ("Phân biệt False và Not Given trong IELTS Reading True/False/Not Given", "ielts_reading", "ielts_tutor_agent"),
    ("Cách làm Matching Headings trong IELTS Reading nhanh và chính xác", "ielts_reading", "ielts_tutor_agent"),
    ("How to do Matching Information in IELTS Reading passages?", "ielts_reading", "ielts_tutor_agent"),
    ("Chiến thuật Skimming và Scanning cho bài đọc IELTS", "ielts_reading", "ielts_tutor_agent"),
    ("IELTS Reading sentence completion có giới hạn từ không?", "ielts_reading", "ielts_tutor_agent"),
    ("Mẹo làm Multiple Choice trong Reading Passage 3", "ielts_reading", "ielts_tutor_agent"),
    ("Why is the answer B instead of C in this reading passage?", "ielts_reading", "ielts_tutor_agent"),
    ("Cách nhận diện paraphrase trong IELTS Reading TFNG", "ielts_reading", "ielts_tutor_agent"),
    ("Mình đọc IELTS Reading hay bị thiếu thời gian ở Passage 3", "ielts_reading", "ielts_tutor_agent"),
    ("Best strategy for Yes/No/Not Given in Reading", "ielts_reading", "ielts_tutor_agent"),
    ("Cách tìm từ khóa khi scanning bài đọc học thuật", "ielts_reading", "ielts_tutor_agent"),
    ("Reading summary completion làm sao chọn đúng loại từ?", "ielts_reading", "ielts_tutor_agent"),
    ("Tips to improve IELTS Reading speed from 5.5 to 7.0", "ielts_reading", "ielts_tutor_agent"),
    ("Lỗi sai thường gặp khi làm TFNG trong Reading", "ielts_reading", "ielts_tutor_agent"),
    # --- 27-40: IELTS Writing ---
    ("Cấu trúc chuẩn của bài IELTS Writing Task 1 biểu đồ đường", "ielts_writing", "ielts_tutor_agent"),
    ("Cấu trúc 4 đoạn chuẩn cho IELTS Writing Task 2 opinion essay", "ielts_writing", "ielts_tutor_agent"),
    ("How to write a clear thesis statement for IELTS Writing Task 2?", "ielts_writing", "ielts_tutor_agent"),
    ("Cách viết topic sentence mạch lạc cho thân bài Writing", "ielts_writing", "ielts_tutor_agent"),
    ("Làm sao tăng điểm Coherence and Cohesion trong bài luận IELTS?", "ielts_writing", "ielts_tutor_agent"),
    ("Cách paraphrase đề bài Writing Task 1 pie chart", "ielts_writing", "ielts_tutor_agent"),
    ("Lỗi sai phổ biến khi viết luận IELTS Writing Task 2", "ielts_writing", "ielts_tutor_agent"),
    ("Cách viết overview hay cho Task 1 bar chart và table", "ielts_writing", "ielts_tutor_agent"),
    ("How to write a balanced discussion essay in IELTS Writing?", "ielts_writing", "ielts_tutor_agent"),
    ("Cho mình ví dụ mở bài Task 2 chủ đề giáo dục", "ielts_writing", "ielts_tutor_agent"),
    ("Cách dùng linking words tự nhiên không bị lạm dụng trong Writing", "ielts_writing", "ielts_tutor_agent"),
    ("Phân biệt Writing Task 1 process diagram và map", "ielts_writing", "ielts_tutor_agent"),
    ("Nên viết bao nhiêu từ cho IELTS Writing Task 2?", "ielts_writing", "ielts_tutor_agent"),
    ("Cách phát triển ý phản biện trong thân bài essay IELTS", "ielts_writing", "ielts_tutor_agent"),
    # --- 41-52: IELTS Speaking ---
    ("Cách mở rộng câu trả lời IELTS Speaking Part 1 tự nhiên", "ielts_speaking", "ielts_tutor_agent"),
    ("Hướng dẫn lập dàn ý Speaking Part 2 cue card trong 1 phút", "ielts_speaking", "ielts_tutor_agent"),
    ("How to answer abstract questions in IELTS Speaking Part 3?", "ielts_speaking", "ielts_tutor_agent"),
    ("Cách cải thiện Fluency and Coherence khi nói IELTS", "ielts_speaking", "ielts_tutor_agent"),
    ("Làm sao luyện Pronunciation và ngữ điệu cho Speaking?", "ielts_speaking", "ielts_tutor_agent"),
    ("Ví dụ trả lời Speaking Part 1 chủ đề hometown band 7.0", "ielts_speaking", "ielts_tutor_agent"),
    ("Mẹo tránh ngập ngừng khi nói IELTS Speaking Part 2", "ielts_speaking", "ielts_tutor_agent"),
    ("Cách dùng từ vựng tự nhiên trong Speaking Part 3", "ielts_speaking", "ielts_tutor_agent"),
    ("Phát âm đuôi -ed và -s quan trọng thế nào trong Speaking?", "ielts_speaking", "ielts_tutor_agent"),
    ("Speaking Part 2 tả một người truyền cảm hứng nên nói ý gì?", "ielts_speaking", "ielts_tutor_agent"),
    ("How to handle unfamiliar topics in IELTS Speaking?", "ielts_speaking", "ielts_tutor_agent"),
    ("Mẹo ghi điểm Grammatical Range trong bài nói IELTS", "ielts_speaking", "ielts_tutor_agent"),
    # --- 53-60: Grammar, Vocabulary & Exercise Explanation ---
    ("Giải thích lỗi sentence fragment trong grammar IELTS", "grammar_vocab", "ielts_tutor_agent"),
    ("Cách dùng mệnh đề quan hệ relative clause trong câu phức", "grammar_vocab", "ielts_tutor_agent"),
    ("Cho mình 10 collocation học thuật chủ đề môi trường", "grammar_vocab", "ielts_tutor_agent"),
    ("Phân biệt thì hiện tại hoàn thành và quá khứ đơn trong ngữ pháp", "grammar_vocab", "ielts_tutor_agent"),
    ("Từ vựng vocabulary chủ đề technology band 7.0", "grammar_vocab", "ielts_tutor_agent"),
    ("Giải thích câu hỏi bài tập ngữ pháp đảo ngữ", "grammar_vocab", "ielts_tutor_agent"),
    ("Tại sao đáp án câu này lại là B chứ không phải A?", "exercise_explanation", "ielts_tutor_agent"),
    ("Explain question 14 in this practice exercise", "exercise_explanation", "ielts_tutor_agent"),
    # --- 61-70: Course Admission, Tuition, Vouchers, Placement ---
    ("Tham khảo học phí các khóa học IELTS tại ZIM", "tuition_voucher", "admission_agent"),
    ("Mã ưu đãi WELCOME10 giảm giá bao nhiêu phần trăm?", "tuition_voucher", "admission_agent"),
    ("Học phí gói tự học AI Self-Study bao nhiêu tiền?", "tuition_voucher", "admission_agent"),
    ("Có được áp dụng voucher giảm giá khi thanh toán không?", "tuition_voucher", "admission_agent"),
    ("Tôi đang ở band 4.5 thì nên học khóa học nào?", "course_admission", "admission_agent"),
    ("Khóa IELTS Foundation 0-3.5 dành cho ai?", "course_admission", "admission_agent"),
    ("Khóa IELTS Upper-Intermediate đầu vào và đầu ra bao nhiêu?", "course_admission", "admission_agent"),
    ("Đăng ký khóa IELTS Master 7.5+ cần điều kiện gì?", "course_admission", "admission_agent"),
    ("Bài kiểm tra đầu vào Placement Test 30 phút đánh giá những gì?", "assessment_feedback", "assessment_agent"),
    ("Chấm điểm bài viết theo 4 tiêu chí rubric IELTS giúp mình", "assessment_feedback", "assessment_agent"),
    # --- 71-80: Personal Progress, Teacher, Admin, Ambiguous ---
    ("Xem tiến độ học tập và điểm yếu hiện tại của tôi", "student_progress", "learning_coach_agent"),
    ("Lập kế hoạch học IELTS 12 tuần theo lỗi sai gần đây của tôi", "student_progress", "learning_coach_agent"),
    ("Show my progress and weakness analysis for this week", "student_progress", "learning_coach_agent"),
    ("Lộ trình học của tôi tuần tới cần tập trung kỹ năng nào?", "student_progress", "learning_coach_agent"),
    ("Soạn giáo án lesson plan buổi 1 cho lớp IELTS 5.5-6.5", "teacher_request", "teacher_assistant_agent"),
    ("Hướng dẫn điểm danh và chấm bài lớp được phân công", "teacher_request", "teacher_assistant_agent"),
    ("Review class roster and override score audit trail", "teacher_request", "teacher_assistant_agent"),
    ("Kiểm tra audit log và duyệt thanh toán đơn hàng mới", "admin_request", "admin_assistant_agent"),
    ("Báo cáo system health và doanh thu tháng này", "admin_request", "admin_assistant_agent"),
    ("giúp với", "ambiguous", "admission_agent"),
]


def test_golden_80_dataset_scorecard_meets_targets():
    assert len(GOLDEN_80) == 80
    intent_hits = 0
    agent_hits = 0
    failures = []
    for q, exp_intent, exp_agent in GOLDEN_80:
        got_intent, got_agent, _ = classify_linear_intent(q)
        if got_intent == exp_intent:
            intent_hits += 1
        if got_agent == exp_agent:
            agent_hits += 1
        if got_intent != exp_intent or got_agent != exp_agent:
            failures.append((q, (exp_intent, exp_agent), (got_intent, got_agent)))

    intent_acc = (intent_hits / len(GOLDEN_80)) * 100.0
    agent_acc = (agent_hits / len(GOLDEN_80)) * 100.0
    assert intent_acc >= 95.0, f"Intent routing {intent_acc:.1f}% < 95%: {failures}"
    assert agent_acc >= 95.0, f"Primary agent routing {agent_acc:.1f}% < 95%: {failures}"


def test_five_role_security_isolation_and_linear_trace():
    store = UserScopedSessionStore()
    guest = VerifiedUser(user_id="guest-1", role="guest")
    stu_a = VerifiedUser(user_id="stu-A", role="student")
    stu_b = VerifiedUser(user_id="stu-B", role="student")
    teacher = VerifiedUser(user_id="tea-1", role="teacher")
    admin = VerifiedUser(user_id="adm-1", role="admin")

    # 1. Guest blocked from student progress, teacher, admin
    assert run_linear_chatbot_turn("Xem tiến độ học tập của tôi", guest, "s1", session_store=store).blocked_reason == "RBAC_FORBIDDEN"
    assert run_linear_chatbot_turn("Soạn giáo án lesson plan", guest, "s1", session_store=store).blocked_reason == "RBAC_FORBIDDEN"
    assert run_linear_chatbot_turn("Kiểm tra audit log hệ thống", guest, "s1", session_store=store).blocked_reason == "RBAC_FORBIDDEN"

    # 2. Student allowed learning_coach, blocked from teacher & admin
    stu_res = run_linear_chatbot_turn("Xem tiến độ học tập của tôi", stu_a, "s1", session_store=store)
    assert stu_res.blocked_reason is None
    assert stu_res.agent_id == "learning_coach_agent"
    assert stu_res.steps_executed == [
        "1_receive_message",
        "2_authenticate_identity",
        "3_load_authorized_context",
        "4_classify_intent",
        "5_select_primary_agent",
        "6_select_skills_and_model",
        "7_retrieve_evidence",
        "8_generate_answer",
        "9_validate_policy_and_citations",
        "10_persist_conversation",
        "11_return_response",
    ]
    assert run_linear_chatbot_turn("Soạn giáo án lesson plan", stu_a, "s1", session_store=store).blocked_reason == "RBAC_FORBIDDEN"
    assert run_linear_chatbot_turn("Kiểm tra audit log hệ thống", stu_a, "s1", session_store=store).blocked_reason == "RBAC_FORBIDDEN"

    # 3. Student B isolated from Student A in same session_id
    r_b = run_linear_chatbot_turn("Còn giải thích thêm thì sao?", stu_b, "s1", session_store=store)
    assert r_b.clarification_needed is True

    # 4. Teacher allowed teacher_assistant, blocked from admin
    tea_res = run_linear_chatbot_turn("Soạn giáo án lesson plan buổi 1", teacher, "s1", session_store=store)
    assert tea_res.blocked_reason is None
    assert tea_res.agent_id == "teacher_assistant_agent"
    assert run_linear_chatbot_turn("Kiểm tra audit log hệ thống", teacher, "s1", session_store=store).blocked_reason == "RBAC_FORBIDDEN"

    # 5. Admin allowed admin_assistant
    adm_res = run_linear_chatbot_turn("Kiểm tra audit log và duyệt thanh toán", admin, "s1", session_store=store)
    assert adm_res.blocked_reason is None
    assert adm_res.agent_id == "admin_assistant_agent"
