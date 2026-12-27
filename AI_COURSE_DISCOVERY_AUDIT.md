# AI COURSE DISCOVERY AUDIT (MISSION 12)

## 1. Root Cause of Course Discovery Failure

1. **Vercel Preview Path ([`frontend/src/app/api/v1/[...path]/route.ts`](file:///D:/quang_nguyen_ptit/zimwweb/frontend/src/app/api/v1/%5B...path%5D/route.ts)):** `POST /consultation/chat` previously checked only prompt injection, restricted tuition/voucher topics, domain regex, and English vs Vietnamese. Every Vietnamese IELTS question fell through to a single hardcoded 6-module + Placement Test reply without querying `fetchCanonicalCourses()`.
2. **Local FastAPI Path ([`services/ai_knowledge/consultation_service.py`](file:///D:/quang_nguyen_ptit/zimwweb/services/ai_knowledge/consultation_service.py)):** Line 135 matched `"khóa học"` / `"lộ trình"` and immediately returned `APPROVED_COURSE_OVERVIEW` for Band 5.5–6.5 only, ignoring requests for other courses, course lists, comparisons, or Band 4.5 recommendations.

## 2. Implemented Intent Matrix (Both Runtimes)

| Intent | Triggers | Grounded Output |
| :--- | :--- | :--- |
| `COURSE_PRICE` | học phí, voucher, giảm giá, cam kết, tuition | Existing transparent abstention + `/courses` pointer |
| `COURSE_COMPARISON` | so sánh, khác nhau, compare, vs | Compares all 6 official courses (`entry`, `target`, `duration`, `delivery_format`, `description`) |
| `COURSE_DISCOVERY` | khóa học khác, other courses, ngoài khóa | Lists the 5 other courses beyond Upper-Intermediate (5.5–6.5) |
| `COURSE_LIST` | những khóa học nào, what courses, danh sách khóa | Lists all 6 published courses from catalog |
| `COURSE_RECOMMENDATION` | đang ở band X, mục tiêu Y, từ đầu, nên học khóa nào | Matches catalog course(s) by entry/target band; asks 1 follow-up if level is omitted |
| `LEARNING_METHOD` | 6 module, phương pháp học, 5.5 lên 6.5 | Preserves 6-module (`Module A..F`) overview |
| `PLACEMENT_TEST` | placement test, kiểm tra trình độ | Explains 30-min 4-skill Placement Test (`/placement`) |
| `GENERAL_CONSULTATION` | Other IELTS questions | Strategy / RAG-grounded guidance with citations |
