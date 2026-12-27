import React from "react";
import { describe, it, expect, vi, beforeEach, afterEach } from "vitest";
import { render, screen, act, fireEvent, cleanup } from "@testing-library/react";

// Mutable mocks for next/navigation and AuthContext
let mockPathname = "/";
let mockAuthState: { user: { id: string; email: string; fullName: string; role: "student" | "teacher" | "admin" } | null; loading: boolean } = {
  user: null,
  loading: false,
};

vi.mock("next/navigation", () => ({
  usePathname: () => mockPathname,
  useRouter: () => ({ push: vi.fn(), replace: vi.fn() }),
  useSearchParams: () => new URLSearchParams(),
}));

vi.mock("next/link", () => ({
  default: ({ href, children, ...props }: { href: string; children: React.ReactNode; [k: string]: unknown }) => (
    <a href={href} {...props}>
      {children}
    </a>
  ),
}));

vi.mock("@/context/AuthContext", () => ({
  useAuth: () => mockAuthState,
}));

import { GuestConversionProvider, useGuestConversion } from "@/context/GuestConversionContext";
import GuestVoucherPopup from "@/components/GuestVoucherPopup";
import {
  GUEST_CONVERSION_STORAGE_KEY,
  TAB_INSTANCE_STORAGE_KEY,
  HOME_DWELL_THRESHOLD_MS,
  DISMISS_COOLDOWN_MS,
  createInitialConversionData,
  advanceHomeDwell,
  transitionAIConsultationCompleted,
} from "@/lib/guestConversionStateMachine";

function HarnessProbe() {
  const ctx = useGuestConversion();
  return (
    <div>
      <div data-testid="conv-state">{ctx.state}</div>
      <div data-testid="conv-dwell">{ctx.dwellMs}</div>
      <div data-testid="conv-visible">{String(ctx.isPopupVisible)}</div>
      <div data-testid="conv-branch">{String(ctx.activeBranch)}</div>
      <button type="button" data-testid="btn-start-placement" onClick={() => ctx.markPlacementStarted("gst_test_001")}>
        start
      </button>
      <button type="button" data-testid="btn-submit-placement" onClick={() => ctx.markPlacementSubmitted()}>
        submit
      </button>
      <button type="button" data-testid="btn-ai-pending" onClick={() => ctx.markAIConsultationPending()}>
        pending
      </button>
      <button
        type="button"
        data-testid="btn-ai-success"
        onClick={() =>
          ctx.evaluatePlacementResultsReady({
            sessionToken: "gst_test_001",
            placementValid: true,
            resultSaved: true,
            aiConsultationValid: true,
            resultsUiRendered: true,
          })
        }
      >
        ai-ok
      </button>
      <button
        type="button"
        data-testid="btn-ai-error"
        onClick={() =>
          ctx.evaluatePlacementResultsReady({
            sessionToken: "gst_test_001",
            placementValid: true,
            resultSaved: true,
            aiConsultationValid: false,
            resultsUiRendered: true,
          })
        }
      >
        ai-fail
      </button>
      <button type="button" data-testid="btn-register" onClick={() => ctx.markRegistered()}>
        reg
      </button>
    </div>
  );
}

function renderConversionApp() {
  return render(
    <GuestConversionProvider>
      <HarnessProbe />
      <GuestVoucherPopup />
    </GuestConversionProvider>
  );
}

function setVisibility(state: "visible" | "hidden") {
  Object.defineProperty(document, "visibilityState", {
    configurable: true,
    get: () => state,
  });
  document.dispatchEvent(new Event("visibilitychange"));
}

describe("Smart Guest Voucher State Machine & 60s vs Post-Placement Tests (ZIM-19)", () => {
  beforeEach(() => {
    vi.useFakeTimers();
    vi.setSystemTime(new Date("2026-11-25T10:00:00.000Z"));
    window.localStorage.clear();
    window.sessionStorage.clear();
    mockPathname = "/";
    mockAuthState = { user: null, loading: false };
    Object.defineProperty(document, "visibilityState", {
      configurable: true,
      get: () => "visible",
    });
  });

  afterEach(() => {
    cleanup();
    vi.useRealTimers();
  });

  it("Test 1: Does NOT show popup after 59s active visible time on Homepage", async () => {
    renderConversionApp();

    await act(async () => {
      vi.advanceTimersByTime(59_000);
    });

    expect(screen.getByTestId("conv-state").textContent).toBe("GUEST_HOME_DWELLING");
    expect(Number(screen.getByTestId("conv-dwell").textContent)).toBe(59_000);
    expect(screen.queryByTestId("guest-voucher-popup")).toBeNull();
  });

  it("Test 2: Shows Branch A homepage popup at exactly 60s active visible time", async () => {
    renderConversionApp();

    await act(async () => {
      vi.advanceTimersByTime(60_000);
    });

    const popup = screen.getByTestId("guest-voucher-popup");
    expect(popup).toHaveAttribute("data-branch", "HOME");
    expect(popup.textContent).toContain("Một khởi đầu tốt cho hành trình IELTS của bạn");
    expect(screen.getByTestId("guest-voucher-cta").textContent).toContain("Đăng ký nhận ưu đãi");
    expect(screen.getByTestId("guest-voucher-cta")).toHaveAttribute("href", "/auth/register");
  });

  it("Test 3: Switching tab / document hidden pauses homepage timer indefinitely", async () => {
    renderConversionApp();

    await act(async () => {
      vi.advanceTimersByTime(30_000);
    });
    expect(Number(screen.getByTestId("conv-dwell").textContent)).toBe(30_000);

    await act(async () => {
      setVisibility("hidden");
      vi.advanceTimersByTime(90_000);
    });

    expect(Number(screen.getByTestId("conv-dwell").textContent)).toBe(30_000);
    expect(screen.queryByTestId("guest-voucher-popup")).toBeNull();
  });

  it("Test 4: Leaving homepage pauses dwell timer", async () => {
    const view = renderConversionApp();

    // Spend 40s on Homepage
    await act(async () => {
      vi.advanceTimersByTime(40_000);
    });
    expect(Number(screen.getByTestId("conv-dwell").textContent)).toBe(40_000);

    // Navigate away to /courses for 45s -> must NOT advance or popup
    mockPathname = "/courses";
    view.rerender(
      <GuestConversionProvider>
        <HarnessProbe />
        <GuestVoucherPopup />
      </GuestConversionProvider>
    );

    await act(async () => {
      vi.advanceTimersByTime(45_000);
    });
    expect(Number(screen.getByTestId("conv-dwell").textContent)).toBe(40_000);
    expect(screen.queryByTestId("guest-voucher-popup")).toBeNull();
  });

  it("Test 5: Returning to homepage resumes saved dwell time cleanly without resetting", async () => {
    const view = renderConversionApp();

    await act(async () => {
      vi.advanceTimersByTime(40_000);
    });

    mockPathname = "/courses";
    view.rerender(
      <GuestConversionProvider>
        <HarnessProbe />
        <GuestVoucherPopup />
      </GuestConversionProvider>
    );
    await act(async () => {
      vi.advanceTimersByTime(45_000);
    });

    // Return to Homepage -> requires 20s more (not 60s fresh)
    mockPathname = "/";
    view.rerender(
      <GuestConversionProvider>
        <HarnessProbe />
        <GuestVoucherPopup />
      </GuestConversionProvider>
    );

    await act(async () => {
      vi.advanceTimersByTime(19_000);
    });
    expect(screen.queryByTestId("guest-voucher-popup")).toBeNull();

    await act(async () => {
      vi.advanceTimersByTime(1_000);
    });
    expect(screen.getByTestId("guest-voucher-popup")).toHaveAttribute("data-branch", "HOME");
  });

  it("Test 6: Reloading page preserves dwell state and prevents duplicate popups", async () => {
    const view = renderConversionApp();

    await act(async () => {
      vi.advanceTimersByTime(35_000);
    });
    expect(Number(screen.getByTestId("conv-dwell").textContent)).toBe(35_000);

    // Simulate full browser reload by unmounting and remounting
    view.unmount();
    renderConversionApp();

    await act(async () => {
      vi.advanceTimersByTime(25_000);
    });

    const popups = screen.getAllByTestId("guest-voucher-popup");
    expect(popups).toHaveLength(1);
    expect(popups[0]).toHaveAttribute("data-branch", "HOME");

    // Reloading again stays a single popup with no restart loop
    cleanup();
    renderConversionApp();
    expect(screen.getAllByTestId("guest-voucher-popup")).toHaveLength(1);
  });

  it("Test 7: Entering Placement Test cancels Homepage 60s timer immediately", async () => {
    const view = renderConversionApp();

    await act(async () => {
      vi.advanceTimersByTime(50_000);
    });

    fireEvent.click(screen.getByTestId("btn-start-placement"));
    mockPathname = "/placement";
    view.rerender(
      <GuestConversionProvider>
        <HarnessProbe />
        <GuestVoucherPopup />
      </GuestConversionProvider>
    );

    expect(screen.getByTestId("conv-state").textContent).toBe("PLACEMENT_STARTED");
    expect(screen.queryByTestId("guest-voucher-popup")).toBeNull();
  });

  it("Test 8: Staying longer than 60s inside Placement Test does NOT trigger Branch A popup", async () => {
    mockPathname = "/placement";
    renderConversionApp();

    fireEvent.click(screen.getByTestId("btn-start-placement"));
    await act(async () => {
      vi.advanceTimersByTime(90_000);
    });

    expect(screen.getByTestId("conv-state").textContent).toBe("PLACEMENT_STARTED");
    expect(screen.queryByTestId("guest-voucher-popup")).toBeNull();
  });

  it("Test 9: Placement submitted while AI consultation pending displays NO popup", async () => {
    renderConversionApp();
    fireEvent.click(screen.getByTestId("btn-start-placement"));
    fireEvent.click(screen.getByTestId("btn-submit-placement"));
    mockPathname = "/placement/results";

    await act(async () => {
      vi.advanceTimersByTime(70_000);
    });

    expect(screen.getByTestId("conv-state").textContent).toBe("AI_CONSULTATION_PENDING");
    expect(screen.queryByTestId("guest-voucher-popup")).toBeNull();
  });

  it("Test 10: AI consultation completed + results UI rendered opens Branch B popup with claim_token", async () => {
    mockPathname = "/placement/results";
    renderConversionApp();

    fireEvent.click(screen.getByTestId("btn-start-placement"));
    fireEvent.click(screen.getByTestId("btn-submit-placement"));
    fireEvent.click(screen.getByTestId("btn-ai-success"));

    const popup = screen.getByTestId("guest-voucher-popup");
    expect(popup).toHaveAttribute("data-branch", "PLACEMENT");
    expect(popup.textContent).toContain("Lộ trình IELTS của bạn đã sẵn sàng!");
    const cta = screen.getByTestId("guest-voucher-cta");
    expect(cta.textContent).toContain("Đăng ký và lưu kết quả");
    expect(cta).toHaveAttribute("href", "/auth/register?claim_token=gst_test_001");
  });

  it("Test 11: Dismissing popup enforces 7-day cooldown and stops reappearing until cooldown expires", async () => {
    const baseTime = new Date("2026-11-25T10:00:00.000Z").getTime();
    vi.setSystemTime(baseTime);
    renderConversionApp();

    await act(async () => {
      vi.advanceTimersByTime(HOME_DWELL_THRESHOLD_MS);
    });
    expect(screen.getByTestId("guest-voucher-popup")).toBeInTheDocument();

    fireEvent.click(screen.getByTestId("guest-voucher-close"));
    expect(screen.queryByTestId("guest-voucher-popup")).toBeNull();
    expect(screen.getByTestId("conv-state").textContent).toBe("PROMOTION_DISMISSED");

    // 6 days later + remount -> STILL dismissed (no popup even after 65s dwell)
    cleanup();
    vi.setSystemTime(baseTime + 6 * 24 * 60 * 60 * 1000);
    renderConversionApp();
    await act(async () => {
      vi.advanceTimersByTime(65_000);
    });
    expect(screen.queryByTestId("guest-voucher-popup")).toBeNull();

    // Past full 7-day cooldown since dismiss click (baseTime + 60s + 7d + 1s) -> fresh cycle allowed
    cleanup();
    vi.setSystemTime(baseTime + HOME_DWELL_THRESHOLD_MS + DISMISS_COOLDOWN_MS + 1000);
    renderConversionApp();
    await act(async () => {
      vi.advanceTimersByTime(HOME_DWELL_THRESHOLD_MS);
    });
    expect(screen.getByTestId("guest-voucher-popup")).toBeInTheDocument();
  });

  it("Test 12: Completing registration immediately closes popup and stops future guest promotions", async () => {
    renderConversionApp();

    await act(async () => {
      vi.advanceTimersByTime(HOME_DWELL_THRESHOLD_MS);
    });
    expect(screen.getByTestId("guest-voucher-popup")).toBeInTheDocument();

    fireEvent.click(screen.getByTestId("btn-register"));
    expect(screen.getByTestId("conv-state").textContent).toBe("REGISTERED");
    expect(screen.queryByTestId("guest-voucher-popup")).toBeNull();

    // Even if user revisits Homepage or completes Placement, stays REGISTERED with no popup
    fireEvent.click(screen.getByTestId("btn-ai-success"));
    expect(screen.queryByTestId("guest-voucher-popup")).toBeNull();
  });

  it("Test 13: Already logged-in user NEVER sees guest voucher popup on Homepage or Results", async () => {
    mockAuthState = {
      user: { id: "u-123", email: "student@zim.vn", fullName: "Student A", role: "student" },
      loading: false,
    };

    const view = renderConversionApp();
    await act(async () => {
      vi.advanceTimersByTime(90_000);
    });
    expect(screen.getByTestId("conv-state").textContent).toBe("REGISTERED");
    expect(screen.queryByTestId("guest-voucher-popup")).toBeNull();

    mockPathname = "/placement/results";
    view.rerender(
      <GuestConversionProvider>
        <HarnessProbe />
        <GuestVoucherPopup />
      </GuestConversionProvider>
    );
    fireEvent.click(screen.getByTestId("btn-ai-success"));
    expect(screen.queryByTestId("guest-voucher-popup")).toBeNull();
  });

  it("Test 14: Refreshing /placement/results preserves Branch B eligibility and claim_token", () => {
    mockPathname = "/placement/results";
    window.sessionStorage.setItem("zim_guest_token", "gst_persist_999");

    const view = renderConversionApp();
    fireEvent.click(screen.getByTestId("btn-start-placement"));
    fireEvent.click(screen.getByTestId("btn-ai-success"));
    expect(screen.getByTestId("guest-voucher-cta")).toHaveAttribute(
      "href",
      "/auth/register?claim_token=gst_test_001"
    );

    // Remount with session token in storage (browser refresh)
    window.sessionStorage.setItem("zim_guest_token", "gst_test_001");
    view.unmount();
    renderConversionApp();

    const ctaAfterRefresh = screen.getByTestId("guest-voucher-cta");
    expect(ctaAfterRefresh).toHaveAttribute("href", "/auth/register?claim_token=gst_test_001");
  });

  it("Test 15: Multi-tab lock prevents concurrent popups and avoids double-counting dwell time", () => {
    let state = createInitialConversionData(1000);

    // Tab A ticks 1000ms at t=2000; Tab B ticks 1000ms at t=2100 -> total dwell MUST NOT double-count!
    state = advanceHomeDwell({
      data: state,
      currentTabId: "tab-A",
      isHomeRoute: true,
      isTabVisible: true,
      isAuthenticated: false,
      deltaMs: 1000,
      now: 2000,
    });
    expect(state.dwellMs).toBe(1000);

    state = advanceHomeDwell({
      data: state,
      currentTabId: "tab-B",
      isHomeRoute: true,
      isTabVisible: true,
      isAuthenticated: false,
      deltaMs: 1000,
      now: 2100,
    });
    expect(state.dwellMs).toBe(1100); // Only +100ms true wall-clock elapsed

    // Once Tab A crosses 60s and acquires lock, Tab B is locked out of showing duplicate popup
    state = { ...state, dwellMs: 59_500, updatedAt: 60_000, lastTickTabId: "tab-A" };
    state = advanceHomeDwell({
      data: state,
      currentTabId: "tab-A",
      isHomeRoute: true,
      isTabVisible: true,
      isAuthenticated: false,
      deltaMs: 1000,
      now: 61_000,
    });
    expect(state.state).toBe("PROMOTION_DISPLAYED");
    expect(state.activeTabLock?.tabId).toBe("tab-A");

    // Mount Tab B with tabId="tab-B" reading that locked state -> popup stays hidden in Tab B
    window.sessionStorage.setItem(TAB_INSTANCE_STORAGE_KEY, "tab-B");
    window.localStorage.setItem(GUEST_CONVERSION_STORAGE_KEY, JSON.stringify(state));

    renderConversionApp();
    expect(screen.queryByTestId("guest-voucher-popup")).toBeNull();
  });

  it("Test 16: AI consultation error keeps Branch B promotion strictly suppressed", () => {
    mockPathname = "/placement/results";
    renderConversionApp();

    fireEvent.click(screen.getByTestId("btn-start-placement"));
    fireEvent.click(screen.getByTestId("btn-submit-placement"));
    fireEvent.click(screen.getByTestId("btn-ai-error"));

    expect(screen.getByTestId("conv-state").textContent).toBe("AI_CONSULTATION_PENDING");
    expect(screen.queryByTestId("guest-voucher-popup")).toBeNull();

    // Verify pure gate function independently rejects missing AI consultation
    const base = createInitialConversionData(1000);
    const evaluated = transitionAIConsultationCompleted({
      data: base,
      currentTabId: "tab-1",
      isAuthenticated: false,
      placementValid: true,
      resultSaved: true,
      aiConsultationValid: false,
      resultsUiRendered: true,
      now: 2000,
    });
    expect(evaluated.state).toBe("AI_CONSULTATION_PENDING");
    expect(evaluated.activeBranch).toBeNull();
  });
});
