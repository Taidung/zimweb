import React from "react";
import { describe, it, expect, vi, beforeEach } from "vitest";
import { render, screen, fireEvent, waitFor } from "@testing-library/react";

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn() }),
  usePathname: () => "/placement",
}));

vi.mock("@/components/Header", () => ({
  default: () => <div data-testid="mock-header" />,
  Header: () => <div data-testid="mock-header" />,
}));

vi.mock("@/components/ThemeToggle", () => ({
  default: () => <div data-testid="mock-theme-toggle" />,
  ThemeToggle: () => <div data-testid="mock-theme-toggle" />,
}));

vi.mock("@/components/Footer", () => ({
  default: () => <div data-testid="mock-footer" />,
  Footer: () => <div data-testid="mock-footer" />,
}));

vi.mock("@/context/GuestConversionContext", () => ({
  useGuestConversion: () => ({
    markPlacementStarted: vi.fn(),
    markPlacementSubmitted: vi.fn(),
  }),
}));

import GuestPlacementPage from "@/app/placement/page";

describe("GuestPlacementPage target band 'Khác' option", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("renders custom target band input when 'OTHER' is selected, validates invalid band, and submits custom band 8.0", async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        session_token: "tok-custom-80",
        total_duration_minutes: 30,
        sections: {
          listening: { duration_minutes: 6, questions: [] },
          reading: { duration_minutes: 7, questions: [] },
          writing: { duration_minutes: 9, questions: [] },
          speaking: { duration_minutes: 8, questions: [] },
        },
      }),
    });
    vi.stubGlobal("fetch", fetchMock);

    render(<GuestPlacementPage />);

    const select = screen.getByLabelText("Mục tiêu IELTS mong muốn") as HTMLSelectElement;
    expect(screen.queryByPlaceholderText("VD: 6.0 hoặc 8.0")).toBeNull();

    fireEvent.change(select, { target: { value: "OTHER" } });
    const customInput = screen.getByPlaceholderText("VD: 6.0 hoặc 8.0") as HTMLInputElement;
    expect(customInput).toBeTruthy();

    // Invalid band 9.5 -> shows validation message and does not call fetch
    fireEvent.change(customInput, { target: { value: "9.5" } });
    const startBtn = screen.getByRole("button", { name: /Bắt đầu làm bài thi ngay/i });
    fireEvent.click(startBtn);
    expect(await screen.findByText(/Vui lòng nhập mục tiêu IELTS hợp lệ/i)).toBeTruthy();
    expect(fetchMock).not.toHaveBeenCalled();

    // Valid custom band 8.0 -> sends target_band: 8
    fireEvent.change(customInput, { target: { value: "8.0" } });
    fireEvent.click(startBtn);

    await waitFor(() => expect(fetchMock).toHaveBeenCalledTimes(1));
    const [, init] = fetchMock.mock.calls[0];
    const sentBody = JSON.parse(init.body as string);
    expect(sentBody.target_band).toBe(8);
  });
});
