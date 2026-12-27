# 07 — RULE 3.7 REGRESSION

- Tất cả các test Rule 3.7 (`test_class_scheduling_and_allocation.py` 21/21 + `test_mission_13_blocker_closure.py::test_04` + `test_student_activation_flow.py::test_08`) đều **PASS** trong batch non-live `365/368`.
- **Xác minh nhất quán:**
  - 1 lớp IELTS = đủ 4 kỹ năng (`Listening`, `Speaking`, `Reading`, `Writing`).
  - Capacity tối đa `8` học viên (`CreateClassRequest`, `AdminClassUpdateRequest`, `create_class`, `list_available_classes`, `_filter_eligible_open_classes`, `enroll_student_in_class_direct` với `CLASS_ENROLLMENT_LOCK`).
  - Không tự động enroll sau activation.
