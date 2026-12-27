import React from "react";
import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { render, screen, cleanup } from "@testing-library/react";

let mockSearch = new URLSearchParams();

vi.mock("next/navigation", () => ({
  useRouter: () => ({ push: vi.fn(), replace: vi.fn() }),
  useSearchParams: () => mockSearch,
}));

vi.mock("next/link", () => ({
  default: ({ href, children, ...props }: { href: string; children: React.ReactNode; [k: string]: unknown }) => (
    <a href={href} {...props}>
      {children}
    </a>
  ),
}));

vi.mock("@/context/AuthContext", () => ({
  useAuth: () => ({ user: null, loading: false, login: vi.fn() }),
}));

vi.mock("@/lib/supabase", () => ({
  getSupabase: () => ({
    auth: {
      exchangeCodeForSession: vi.fn().mockResolvedValue({ error: null }),
    },
  }),
}));

import { ThemeProvider } from "@/context/ThemeContext";
import LoginPage from "@/app/auth/login/page";

describe("Auth Email Confirmation Flow on /auth/login", () => {
  beforeEach(() => {
    mockSearch = new URLSearchParams();
  });

  afterEach(() => {
    cleanup();
  });

  it("renders confirmation success banner when ?verified=1 is present", () => {
    mockSearch = new URLSearchParams("verified=1");
    render(
      <ThemeProvider>
        <LoginPage />
      </ThemeProvider>
    );
    expect(screen.getByText(/Email của bạn đã được xác nhận thành công/i)).toBeTruthy();
  });

  it("renders friendly Vietnamese message when email link is expired or invalid", () => {
    mockSearch = new URLSearchParams("error_description=Email+link+is+invalid+or+has+expired");
    render(
      <ThemeProvider>
        <LoginPage />
      </ThemeProvider>
    );
    expect(screen.getByText(/Liên kết xác nhận email đã hết hạn hoặc đã được sử dụng/i)).toBeTruthy();
  });
});
