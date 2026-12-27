import { describe, it, expect } from "vitest";
import { formatStatusLabel } from "@/lib/status-labels";

describe("Vietnamese Status Label Localization (TSK-119)", () => {
  it("maps internal workflow enums to clear Vietnamese labels", () => {
    expect(formatStatusLabel("IN_PROGRESS")).toBe("Đang thực hiện");
    expect(formatStatusLabel("PROPOSED")).toBe("Chờ duyệt");
    expect(formatStatusLabel("ACTIVE")).toBe("Đang hoạt động");
    expect(formatStatusLabel("PENDING")).toBe("Chờ xử lý");
    expect(formatStatusLabel("AWAITING_PAYMENT")).toBe("Chờ thanh toán");
    expect(formatStatusLabel("PAID")).toBe("Đã thanh toán");
    expect(formatStatusLabel("APPROVED")).toBe("Đã phê duyệt");
    expect(formatStatusLabel("REJECTED")).toBe("Đã từ chối");
    expect(formatStatusLabel("COMPLETED")).toBe("Hoàn thành");
    expect(formatStatusLabel("NOT_ASSESSED")).toBe("Chưa đánh giá");
    expect(formatStatusLabel("FULL (8/8)")).toBe("Đã đủ sĩ số (8/8)");
  });

  it("preserves already-localized Vietnamese labels unchanged", () => {
    expect(formatStatusLabel("Đang học")).toBe("Đang học");
    expect(formatStatusLabel("Chờ giảng viên chấm")).toBe("Chờ giảng viên chấm");
  });
});
