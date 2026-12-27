import React from "react";
import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { render, screen, fireEvent, cleanup, act } from "@testing-library/react";

let mockPathname = "/";

vi.mock("next/navigation", () => ({
  usePathname: () => mockPathname,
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
  useAuth: () => ({ user: null, loading: false, logout: vi.fn() }),
}));

import { ThemeProvider, THEME_STORAGE_KEY } from "@/context/ThemeContext";
import { ThemeToggle } from "@/components/ThemeToggle";
import HomePage from "@/app/page";

describe("Theme System (Light / Dark / System) & ZIM-19 Editorial Homepage", () => {
  beforeEach(() => {
    window.localStorage.clear();
    document.documentElement.classList.remove("dark");
    mockPathname = "/";
    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => [],
    }) as unknown as typeof fetch;
  });

  afterEach(() => {
    cleanup();
    vi.restoreAllMocks();
  });

  it("ThemeToggle switches Light, Dark, and System modes and persists across reload", () => {
    const view = render(
      <ThemeProvider>
        <ThemeToggle showLabels />
      </ThemeProvider>
    );

    // Switch to dark mode
    fireEvent.click(screen.getByTestId("theme-toggle-dark"));
    expect(document.documentElement.classList.contains("dark")).toBe(true);
    expect(window.localStorage.getItem(THEME_STORAGE_KEY)).toBe("dark");

    // Simulate reload -> still dark!
    view.unmount();
    render(
      <ThemeProvider>
        <ThemeToggle showLabels />
      </ThemeProvider>
    );
    expect(document.documentElement.classList.contains("dark")).toBe(true);
    expect(screen.getByTestId("theme-toggle-dark")).toHaveAttribute("aria-pressed", "true");

    // Switch to light mode
    fireEvent.click(screen.getByTestId("theme-toggle-light"));
    expect(document.documentElement.classList.contains("dark")).toBe(false);
    expect(window.localStorage.getItem(THEME_STORAGE_KEY)).toBe("light");

    // Switch to system mode (OS preference false -> light, OS true -> dark)
    fireEvent.click(screen.getByTestId("theme-toggle-system"));
    expect(window.localStorage.getItem(THEME_STORAGE_KEY)).toBe("system");
    expect(document.documentElement.classList.contains("dark")).toBe(false);
  });

  it("ThemeProvider responds to OS prefers-color-scheme updates in system mode", () => {
    let changeHandler: (() => void) | null = null;
    let matchesDark = false;
    window.matchMedia = vi.fn().mockImplementation((q: string) => ({
      matches: matchesDark,
      media: q,
      onchange: null,
      addListener: vi.fn(),
      removeListener: vi.fn(),
      addEventListener: (_ev: string, fn: () => void) => {
        changeHandler = fn;
      },
      removeEventListener: vi.fn(),
      dispatchEvent: vi.fn(),
    }));

    window.localStorage.setItem(THEME_STORAGE_KEY, "system");
    render(
      <ThemeProvider>
        <ThemeToggle />
      </ThemeProvider>
    );
    expect(document.documentElement.classList.contains("dark")).toBe(false);

    act(() => {
      matchesDark = true;
      changeHandler?.();
    });
    expect(document.documentElement.classList.contains("dark")).toBe(true);
  });

  it("Homepage contains required academic editorial messaging and removes technical RAG/6-PDF jargon", async () => {
    await act(async () => {
      render(
        <ThemeProvider>
          <HomePage />
        </ThemeProvider>
      );
    });

    const text = document.body.textContent || "";

    // Required ZIM brand headings, canonical CTAs, nav & skill concepts
    expect(text).toContain("Làm bài đánh giá 30 phút");
    expect(text).toContain("Khám phá khóa học");
    expect(text).toContain("Phương pháp học tập toàn diện");
    expect(text).toContain("Academic Grammar");
    expect(text).toContain("Topic-based Vocabulary");
    expect(text).toContain("IELTS Question Strategies");
    expect(text).toContain("Error Analysis & Personalized Practice");
    const headerText = document.querySelector("header")?.textContent || "";
    expect(text).toContain("Học liệu IELTS tham chiếu");
    expect(headerText).toContain("Khóa học");
    expect(headerText).toContain("Lộ trình IELTS");
    expect(headerText).toContain("Học liệu");
    expect(headerText).toContain("AI + Giảng viên");
    expect(headerText).toContain("Kiểm tra đầu vào");
    expect(headerText).not.toContain("Không gian học viên");
    expect(headerText).not.toContain("Không gian giảng viên");

    // Forbidden technical / legacy 6-PDF / unverified strings
    const forbidden = [
      "Đã số hóa RAG",
      "RAG indexed",
      "Vector Database",
      "Gemini Embedding",
      "6 giáo trình",
      "6 Giáo trình",
      "Hồ sơ mẫu (Demo)",
      "Kiểm tra 30M",
      "chuẩn RLS",
    ];
    for (const term of forbidden) {
      expect(text).not.toContain(term);
    }
  });
});
