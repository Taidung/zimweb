/**
 * Canonical Vietnamese display labels for internal ZIM WEB workflow enums.
 * Presentation-only: never alters backend API payloads or database enum values.
 */

const EXACT_STATUS_LABELS: Record<string, string> = {
  ACTIVE: "Đang hoạt động",
  INACTIVE: "Ngừng hoạt động",
  DEACTIVATED: "Tạm khóa",
  IN_PROGRESS: "Đang thực hiện",
  PROPOSED: "Chờ duyệt",
  PENDING: "Chờ xử lý",
  PENDING_MANUAL: "Chờ xác nhận",
  AWAITING_PAYMENT: "Chờ thanh toán",
  PAID: "Đã thanh toán",
  PAYMENT_FAILED: "Thanh toán thất bại",
  EXPIRED: "Hết hạn",
  REFUNDED: "Đã hoàn tiền",
  CANCELLED: "Đã hủy",
  APPROVED: "Đã phê duyệt",
  REJECTED: "Đã từ chối",
  COMPLETED: "Hoàn thành",
  SUBMITTED: "Đã nộp bài",
  REVIEWED: "Đã chấm điểm",
  GRADED: "Đã chấm điểm",
  PRESENT: "Có mặt",
  LATE: "Đi muộn",
  ABSENT: "Vắng mặt",
  EXCUSED: "Có phép",
  NOT_ASSESSED: "Chưa đánh giá",
  SIMULATED: "Mô phỏng",
  VERIFIED: "Đã xác minh",
  ENROLLED: "Đang theo học",
  WAITLISTED: "Danh sách chờ",
  SEAT_RESERVED: "Đã giữ chỗ",
  HOLD: "Đang giữ chỗ",
  "FULL (8/8)": "Đã đủ sĩ số (8/8)",
  PROVISIONAL_AI: "AI sơ chấm",
  UNDER_REVIEW: "Đang đối soát",
  SUSPENDED: "Tạm ngưng",
  UNVERIFIED: "Chưa xác minh",
  REAL_PAYMENT: "Thanh toán thực",
  COURSE_ACTIVE: "Đã kích hoạt",
  NO_ORDERS: "Chưa có đơn",
  LOW_INSUFFICIENT_DATA: "Cần thêm dữ liệu",
  HIGH: "Độ tin cậy cao",
  MEDIUM: "Độ tin cậy trung bình",
  OBJECTIVE_KEY: "Đáp án chuẩn",
  AI_ESTIMATED: "AI ước tính",
  TEACHER_GRADED: "Giảng viên chấm",
  TEACHER_REVIEWED: "Giảng viên đã duyệt",
  TEACHER_OVERRIDDEN: "Giảng viên đã sửa điểm",
  REVISION_REQUESTED: "Yêu cầu làm lại",
  PUBLISHED: "Đang mở",
  ARCHIVED: "Đã lưu trữ",
  QUEUED: "Đang chờ gửi",
  SENT: "Đã gửi",
  FAILED: "Thất bại",
  SUCCESS: "Thành công",
  FALLBACK: "Chấm theo quy tắc",
  PLACEMENT_DIAGNOSTIC: "Kiểm tra đầu vào",
};

export function formatStatusLabel(rawStatus: string): string {
  if (!rawStatus) return "—";
  const trimmed = rawStatus.trim();
  const upper = trimmed.toUpperCase();
  if (EXACT_STATUS_LABELS[upper]) {
    return EXACT_STATUS_LABELS[upper];
  }
  return trimmed;
}
