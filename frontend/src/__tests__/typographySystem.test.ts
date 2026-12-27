import { describe, it, expect } from "vitest";
import fs from "node:fs";
import path from "node:path";

describe("Vietnamese-Safe Academic Typography System (P0 Fix)", () => {
  const css = fs.readFileSync(path.resolve(__dirname, "../app/globals.css"), "utf-8");
  const hero = fs.readFileSync(path.resolve(__dirname, "../components/Hero.tsx"), "utf-8");

  it("defines Vietnamese-safe display and heading line-height tokens (>= 1.28)", () => {
    expect(css).toContain("--type-display-lh: 1.32;");
    expect(css).toContain("--type-h1-lh: 1.34;");
    expect(css).toContain("--type-h2-lh: 1.36;");
    expect(css).toContain(".zim-heading-display");
  });

  it("removes colliding leading-[1.16] and excessive tracking-[-0.025em] from Hero heading", () => {
    expect(hero).not.toContain("leading-[1.16]");
    expect(hero).not.toContain("tracking-[-0.025em]");
    expect(hero).toContain("zim-heading-display");
  });
});
