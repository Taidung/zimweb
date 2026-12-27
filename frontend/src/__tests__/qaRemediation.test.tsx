import React from "react";
import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { render, screen, fireEvent, cleanup, waitFor } from "@testing-library/react";

const transferSpy = vi.fn().mockResolvedValue({ status: "ENROLLED" });

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn(), replace: vi.fn() }),
  usePathname: () => "/portal/admin",
}));

vi.mock("next/link", () => ({
  default: ({ href, children, ...props }: { href: string; children: React.ReactNode; [k: string]: unknown }) => (
    <a href={href} {...props}>
      {children}
    </a>
  ),
}));

vi.mock("@/context/AuthContext", () => ({
  useAuth: () => ({
    user: { id: "adm-1", fullName: "Admin", email: "admin@zimweb.vn", role: "admin" },
    loading: false,
    logout: vi.fn(),
  }),
}));

vi.mock("@/context/ThemeContext", () => ({
  useTheme: () => ({ theme: "light", toggleTheme: vi.fn() }),
}));

vi.mock("@/lib/data-service", () => ({
  transferStudentClass: (...args: unknown[]) => transferSpy(...args),
}));

import { DataTable } from "@/components/ui/DataTable";
import { ModalDialog } from "@/components/ui/ModalDialog";
import { Topbar } from "@/components/ui/Topbar";
import { formatStatusLabel } from "@/lib/status-labels";
import { AdminManualSchedulePanel } from "@/components/AdminManualSchedulePanel";

describe("Multi-Role QA & UX Remediation Regression Checks", () => {
  beforeEach(() => {
    transferSpy.mockClear();
  });

  afterEach(() => {
    cleanup();
  });

  it("DataTable resets to page 1 when data shrinks and exposes aria-sort on sortable columns", () => {
    const fullRows = Array.from({ length: 12 }, (_, idx) => ({ id: `r-${idx + 1}`, name: `Row ${idx + 1}` }));
    const { rerender } = render(
      <DataTable
        data={fullRows}
        pageSize={5}
        columns={[{ key: "name", header: "Tên", sortable: true }]}
      />
    );

    const nextBtn = screen.getByTitle("Trang sau");
    fireEvent.click(nextBtn);
    expect(screen.getByText("Row 6")).toBeTruthy();

    rerender(
      <DataTable
        data={[{ id: "r-1", name: "Filtered Single" }]}
        pageSize={5}
        columns={[{ key: "name", header: "Tên", sortable: true }]}
      />
    );
    expect(screen.getByText("Filtered Single")).toBeTruthy();

    const th = screen.getByText("Tên").closest("th");
    expect(th?.getAttribute("aria-sort")).toBe("none");
    fireEvent.click(screen.getByText("Tên"));
    expect(th?.getAttribute("aria-sort")).toBe("ascending");
  });

  it("formatStatusLabel localizes all newly added operational status badges in Vietnamese", () => {
    expect(formatStatusLabel("PROVISIONAL_AI")).not.toBe("PROVISIONAL_AI");
    expect(formatStatusLabel("OBJECTIVE_KEY")).not.toBe("OBJECTIVE_KEY");
    expect(formatStatusLabel("TEACHER_GRADED")).not.toBe("TEACHER_GRADED");
    expect(formatStatusLabel("AI_ESTIMATED")).not.toBe("AI_ESTIMATED");
    expect(formatStatusLabel("COURSE_ACTIVE")).not.toBe("COURSE_ACTIVE");
    expect(formatStatusLabel("LOW_INSUFFICIENT_DATA")).not.toBe("LOW_INSUFFICIENT_DATA");
    expect(formatStatusLabel("UNDER_REVIEW")).not.toBe("UNDER_REVIEW");
  });

  it("ModalDialog renders dialog accessibility attributes and labeled close button", () => {
    render(
      <ModalDialog isOpen={true} onClose={vi.fn()} title="Hộp thoại Kiểm thử">
        <div>Nội dung</div>
      </ModalDialog>
    );
    const dialog = screen.getByRole("dialog");
    expect(dialog.getAttribute("aria-modal")).toBe("true");
    expect(dialog.getAttribute("aria-label")).toBe("Hộp thoại Kiểm thử");
    expect(screen.getByRole("button", { name: "Đóng hộp thoại" })).toBeTruthy();
  });

  it("Topbar displays Ngoại tuyến badge when disconnected and normalizes Admin System Controller", () => {
    render(
      <Topbar
        onOpenMobileMenu={vi.fn()}
        isConnected={false}
        roleName="Quản trị"
        userName="Admin System Controller"
      />
    );
    expect(screen.getByText("Ngoại tuyến")).toBeTruthy();
    expect(screen.getByText("Ban Quản trị ZIM WEB")).toBeTruthy();
  });

  it("AdminManualSchedulePanel submits real transferStudentClass instead of random codes", async () => {
    const onTransferred = vi.fn();
    render(
      <AdminManualSchedulePanel
        students={[{ id: "stu-1", name: "Nguyễn Minh Anh", class_code: "IELTS-5565-A" }]}
        classes={[{ id: "cls-b", code: "IELTS-5565-B", name: "Section B", enrolled_count: 5, max_students: 8 }]}
        onTransferred={onTransferred}
      />
    );

    const submitBtn = screen.getByRole("button", { name: /Xác Nhận Xếp \/ Chuyển Lớp/i });
    fireEvent.click(submitBtn);

    await waitFor(() => {
      expect(transferSpy).toHaveBeenCalledTimes(1);
    });
    expect(transferSpy).toHaveBeenCalledWith(
      "stu-1",
      "cls-b",
      "Admin xếp lớp thủ công từ bảng Thời khóa biểu"
    );
    expect(onTransferred).toHaveBeenCalledTimes(1);
  });
});
