import { describe, it, expect } from "vitest";
import fs from "node:fs";
import path from "node:path";

describe("Canonical Placement CTA & ZIM-VISUAL-100 Homepage Contract", () => {
  const header = fs.readFileSync(path.resolve(__dirname, "../components/Header.tsx"), "utf-8");
  const hero = fs.readFileSync(path.resolve(__dirname, "../components/Hero.tsx"), "utf-8");
  const home = fs.readFileSync(path.resolve(__dirname, "../app/page.tsx"), "utf-8");

  it("uses canonical 'Kiểm tra đầu vào' in Header pointing to /placement", () => {
    expect(header).toContain('label: "Kiểm tra đầu vào"');
    expect(header).not.toContain("Test đầu vào (Miễn phí)");
  });

  it("uses ZIM-VISUAL-100 CTAs in Hero and clean progress-bar Assessment Card", () => {
    expect(hero).toContain("Làm bài đánh giá 30 phút");
    expect(hero).toContain("Khám phá khóa học");
    expect(hero).toContain("Đánh giá 4 kỹ năng toàn diện");
    expect(hero).toContain("Gợi ý lộ trình học phù hợp");
    expect(hero).toContain("AI đồng hành,");
  });

  it("aligns closing homepage CTA and uses Vietnamese-safe heading class", () => {
    expect(home).toContain("Làm bài đánh giá 30 phút");
    expect(home).toContain("zim-heading-h1");
    expect(home).not.toContain("leading-[1.2]");
  });
});
