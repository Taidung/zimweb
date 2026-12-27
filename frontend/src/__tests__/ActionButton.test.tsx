import React from "react";
import { describe, it, expect, vi, afterEach } from "vitest";
import { render, screen, fireEvent, cleanup } from "@testing-library/react";

vi.mock("next/link", () => ({
  default: ({ href, children, ...props }: { href: string; children: React.ReactNode; [k: string]: unknown }) => (
    <a href={href} {...props}>
      {children}
    </a>
  ),
}));

import ActionButton, { ActionButtonVariant } from "@/components/ui/ActionButton";

describe("ActionButton Premium Interaction System", () => {
  afterEach(() => {
    cleanup();
  });

  it("renders all 7 variants (primary, secondary, outline, ghost, text, icon, destructive) with zim-action class", () => {
    const variants: ActionButtonVariant[] = [
      "primary",
      "secondary",
      "outline",
      "ghost",
      "text",
      "icon",
      "destructive",
    ];

    for (const v of variants) {
      const { unmount } = render(<ActionButton variant={v}>Btn-{v}</ActionButton>);
      const btn = screen.getByRole("button", { name: `Btn-${v}` });
      expect(btn.className).toContain("zim-action");
      expect(btn).toHaveProperty("disabled", false);
      unmount();
    }
  });

  it("prevents duplicate clicks and renders accessible busy spinner when loading=true", () => {
    const onClick = vi.fn();
    render(
      <ActionButton loading loadingLabel="Đang gửi..." onClick={onClick}>
        Gửi ngay
      </ActionButton>
    );

    const btn = screen.getByRole("button", { name: "Đang gửi..." });
    expect(btn).toHaveProperty("disabled", true);
    expect(btn.getAttribute("aria-busy")).toBe("true");
    fireEvent.click(btn);
    expect(onClick).not.toHaveBeenCalled();
  });

  it("supports href link mode and aria-disabled state when disabled", () => {
    const { rerender } = render(
      <ActionButton href="/placement" variant="primary" size="lg">
        Test đầu vào
      </ActionButton>
    );
    const link = screen.getByRole("link", { name: "Test đầu vào" });
    expect(link.getAttribute("href")).toBe("/placement");

    rerender(
      <ActionButton href="/placement" disabled>
        Test đầu vào
      </ActionButton>
    );
    const disabledLink = screen.getByRole("link", { name: "Test đầu vào" });
    expect(disabledLink.getAttribute("aria-disabled")).toBe("true");
    expect(disabledLink.getAttribute("href")).toBeNull();
  });
});
