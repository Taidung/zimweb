import { test, expect } from "@playwright/test";
import AxeBuilder from "@axe-core/playwright";

const PUBLIC_ROUTES = [
  { path: "/", titleMatch: /ZIM/i },
  { path: "/courses", titleMatch: /ZIM/i },
  { path: "/lessons", titleMatch: /ZIM/i },
  { path: "/lessons/listening", titleMatch: /ZIM/i },
  { path: "/lessons/reading", titleMatch: /ZIM/i },
  { path: "/lessons/writing", titleMatch: /ZIM/i },
  { path: "/lessons/speaking", titleMatch: /ZIM/i },
  { path: "/resources", titleMatch: /ZIM/i },
  { path: "/learning-method", titleMatch: /ZIM/i },
  { path: "/placement", titleMatch: /ZIM/i },
  { path: "/auth/login", titleMatch: /ZIM/i },
  { path: "/auth/register", titleMatch: /ZIM/i },
];

const A11Y_ROUTES = ["/", "/courses", "/lessons", "/resources", "/learning-method", "/placement", "/auth/login", "/auth/register"];

test.describe("ZIM WEB Public Pages, Responsive & Theme Smoke Suite", () => {
  for (const route of PUBLIC_ROUTES) {
    test(`renders ${route.path} without page errors or horizontal overflow`, async ({ page }) => {
      const pageErrors: string[] = [];
      page.on("pageerror", (err) => pageErrors.push(err.message));

      const response = await page.goto(route.path, { waitUntil: "domcontentloaded" });
      expect(response?.status()).toBeLessThan(400);
      await expect(page).toHaveTitle(route.titleMatch);
      expect(pageErrors).toEqual([]);

      const hasHorizontalOverflow = await page.evaluate(() => {
        return document.documentElement.scrollWidth > document.documentElement.clientWidth + 2;
      });
      expect(hasHorizontalOverflow).toBe(false);
    });
  }

  test("Theme toggle persists dark mode across reload", async ({ page }) => {
    await page.goto("/", { waitUntil: "load" });
    const darkBtn = page.locator('[data-testid="theme-toggle-dark"]:visible').first();
    await darkBtn.click();
    await expect(page.locator("html")).toHaveClass(/dark/);
    await page.reload({ waitUntil: "load" });
    await expect(page.locator("html")).toHaveClass(/dark/);
  });

  test("Mobile 390px viewport navigation drawer opens and shows approved Mission 110.1 routes", async ({ page, isMobile }) => {
    test.skip(!isMobile, "Mobile drawer test runs on mobile-chrome project");
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/", { waitUntil: "load" });
    const menuBtn = page.getByRole("button", { name: "Mở menu điều hướng" });
    await menuBtn.click();
    const mobileDialog = page.getByRole("dialog", { name: "Menu điều hướng di động" });
    await expect(mobileDialog).toBeVisible();
    await expect(mobileDialog.getByRole("link", { name: /^Khóa học$/i })).toBeVisible();
    await expect(mobileDialog.getByRole("link", { name: /Lộ trình IELTS/i })).toBeVisible();
    await expect(mobileDialog.getByRole("link", { name: /^Học liệu$/i })).toBeVisible();
    await expect(mobileDialog.getByRole("link", { name: /AI \+ Giảng viên/i })).toBeVisible();
    await expect(mobileDialog.getByRole("link", { name: /Test đầu vào \(Miễn phí\)/i })).toBeVisible();
  });

  test("Register form enforces required fields on empty submit", async ({ page }) => {
    await page.goto("/auth/register", { waitUntil: "domcontentloaded" });
    await page.getByRole("button", { name: /Tạo tài khoản|Đăng ký/i }).first().click();
    const invalidCount = await page.locator("input:invalid").count();
    expect(invalidCount).toBeGreaterThan(0);
  });

  test("Scenario A & B: Global public header consistency and unauthenticated portal links absent", async ({ page, isMobile }) => {
    test.skip(isMobile, "Desktop public header flow");
    await page.goto("/", { waitUntil: "domcontentloaded" });
    const header = page.locator("header").first();

    // Unauthenticated header must NOT expose Student or Teacher portals
    await expect(header).not.toContainText(/Không gian học viên/i);
    await expect(header).not.toContainText(/Không gian giảng viên/i);
    await expect(header).toContainText(/Khóa học/i);
    await expect(header).toContainText(/Lộ trình/i);
    await expect(header).toContainText(/Học liệu/i);
    await expect(header).toContainText(/AI \+ Giảng viên|AI \+ GV/i);
    await expect(header).toContainText(/Kiểm tra đầu vào|Test đầu vào/i);
    await expect(header).toContainText(/Đăng nhập/i);
    await expect(header).toContainText(/Đăng ký/i);

    // Click Khóa học dropdown -> Tất cả khóa học IELTS -> header must remain consistent
    await header.getByRole("navigation", { name: "Điều hướng chính" }).getByRole("button", { name: /Khóa học/i }).click();
    await header.getByRole("menuitem", { name: /Tất cả khóa học IELTS/i }).or(header.getByRole("link", { name: /Tất cả khóa học IELTS/i })).first().click();
    await page.waitForURL(/\/courses/);
    await expect(page.locator("header").first()).toContainText(/AI \+ Giảng viên|AI \+ GV/i);

    // Navigate to AI + Giảng viên -> Phương pháp AI + Giảng viên -> header remains consistent
    await page.locator("header").first().getByRole("navigation", { name: "Điều hướng chính" }).getByRole("button", { name: /AI \+ Giảng viên|AI \+ GV/i }).click();
    await page.locator("header").first().getByRole("menuitem", { name: /Phương pháp AI \+ Giảng viên/i }).or(page.locator("header").first().getByRole("link", { name: /Phương pháp AI \+ Giảng viên/i })).first().click();
    await page.waitForURL(/\/learning-method/);
    await expect(page.locator("header").first()).toContainText(/Khóa học/i);

    // Return to homepage via brand logo
    await page.locator("header").first().getByRole("link", { name: /Trang chủ ZIM ACADEMIC/i }).click();
    await page.waitForURL(/\/$/);
    await expect(page.locator("header").first()).toContainText(/Khóa học/i);
  });
});

test.describe("ZIM WEB Automated Accessibility Audit (axe-core)", () => {
  for (const route of A11Y_ROUTES) {
    test(`${route} has zero critical accessibility violations`, async ({ page, isMobile }) => {
      test.skip(isMobile, "Run axe-core once per route on desktop Chromium");
      await page.goto(route, { waitUntil: "domcontentloaded" });
      const results = await new AxeBuilder({ page }).withTags(["wcag2a", "wcag2aa"]).analyze();
      const critical = results.violations.filter((v) => v.impact === "critical");
      const serious = results.violations.filter((v) => v.impact === "serious");
      expect(critical, `Critical a11y issues on ${route}: ${JSON.stringify(critical.map((c) => c.id))}`).toEqual([]);
      expect(serious, `Serious a11y issues on ${route}: ${JSON.stringify(serious.map((s) => s.id))}`).toEqual([]);
    });
  }
});
