import React, { useState } from "react";
import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { render, screen, fireEvent, cleanup, act } from "@testing-library/react";

let mockAuthUser: { id: string; fullName: string; email: string; role: "student" | "teacher" | "admin" } | null = null;

vi.mock("next/navigation", () => ({
  usePathname: () => "/",
  useRouter: () => ({ push: vi.fn(), replace: vi.fn() }),
}));

vi.mock("next/link", () => ({
  default: ({ href, children, ...props }: { href: string; children: React.ReactNode; [k: string]: unknown }) => (
    <a href={href} {...props}>
      {children}
    </a>
  ),
}));

vi.mock("@/context/AuthContext", () => ({
  useAuth: () => ({ user: mockAuthUser, loading: false, logout: vi.fn() }),
}));

import { ThemeProvider } from "@/context/ThemeContext";
import HomePage from "@/app/page";
import { AppShell } from "@/components/ui/AppShell";
import { LayoutDashboard, CreditCard, BookOpen } from "lucide-react";

describe("4-Role Homepage Quick-Action Bar & Portal Quick Jump Search", () => {
  beforeEach(() => {
    mockAuthUser = null;
    Element.prototype.scrollIntoView = vi.fn();
    global.fetch = vi.fn().mockResolvedValue({ ok: true, json: async () => [] }) as unknown as typeof fetch;
  });

  afterEach(() => {
    cleanup();
    vi.restoreAllMocks();
  });

  it("renders Guest CTAs including Hỏi Tư vấn AI and clickable Placement Card without role bar", async () => {
    await act(async () => {
      render(
        <ThemeProvider>
          <HomePage />
        </ThemeProvider>
      );
    });
    expect(screen.queryByTestId("homepage-role-bar")).toBeNull();
    expect(screen.getByText("Hỏi Tư vấn AI")).toBeTruthy();
    const cardLink = screen.getByText("Bắt đầu bài kiểm tra 30 phút miễn phí").closest("a");
    expect(cardLink?.getAttribute("href")).toBe("/placement");
  });

  it("renders role-specific quick-action bars on Homepage for Student, Teacher, and Admin", async () => {
    const cases: Array<{
      user: NonNullable<typeof mockAuthUser>;
      expectedHref: string;
      expectedAgent: string;
    }> = [
      {
        user: { id: "s1", fullName: "Nguyễn Minh Anh", email: "student_a1@zimweb.vn", role: "student" },
        expectedHref: "/placement",
        expectedAgent: "Tư vấn Tuyển sinh AI",
      },
      {
        user: { id: "t1", fullName: "Thầy Trần Gia Huy", email: "teacher_a@zimweb.vn", role: "teacher" },
        expectedHref: "/portal/teacher?tab=grading_queue",
        expectedAgent: "Trợ lý Giảng viên AI",
      },
      {
        user: { id: "a1", fullName: "Quản trị viên", email: "admin@zimweb.vn", role: "admin" },
        expectedHref: "/portal/admin?tab=reconciliation",
        expectedAgent: "Trợ lý Quản trị AI",
      },
    ];

    for (const c of cases) {
      mockAuthUser = c.user;
      await act(async () => {
        render(
          <ThemeProvider>
            <HomePage />
          </ThemeProvider>
        );
      });
      const bar = screen.getByTestId("homepage-role-bar");
      expect(bar.textContent).toContain(c.user.fullName);
      const links = Array.from(bar.querySelectorAll("a")).map((a) => a.getAttribute("href"));
      expect(links).toContain(c.expectedHref);
      expect(bar.textContent).toContain(c.expectedAgent);
      cleanup();
    }
  });

  it("Topbar Quick Jump search matches accentless Vietnamese and jumps on Enter", () => {
    const onSelectSpy = vi.fn();
    function Harness() {
      const [q, setQ] = useState("");
      return (
        <ThemeProvider>
          <AppShell
            roleTitle="Admin"
            roleBadge="QUẢN TRỊ"
            activeId="dashboard"
            onSelect={onSelectSpy}
            searchValue={q}
            onSearchChange={setQ}
            groups={[
              {
                groupTitle: "TỔNG QUAN",
                items: [
                  { id: "dashboard", label: "Dashboard Điều Hành", icon: LayoutDashboard },
                  { id: "lesson_plan", label: "Kế Hoạch Giảng Dạy & Giáo Án", icon: BookOpen },
                  { id: "reconciliation", label: "Đối Soát Thanh Toán QR", icon: CreditCard },
                ],
              },
            ]}
          >
            <div>Body</div>
          </AppShell>
        </ThemeProvider>
      );
    }

    render(<Harness />);
    const input = screen.getByLabelText("Tìm kiếm nhanh trong không gian làm việc");
    fireEvent.change(input, { target: { value: "doi soat" } });
    expect(screen.getByRole("listbox")).toBeTruthy();
    fireEvent.keyDown(input, { key: "Enter" });
    expect(onSelectSpy).toHaveBeenCalledWith("reconciliation");
  });
});
