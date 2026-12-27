import { test, expect, Page } from "@playwright/test";

async function loginAs(page: Page, email: string, password: string, expectedUrlPart: RegExp) {
  await page.goto("/auth/login", { waitUntil: "networkidle" });
  const emailInput = page.locator('input[type="email"]');
  const passInput = page.locator('input[type="password"]');
  await emailInput.fill(email);
  await passInput.fill(password);
  if ((await emailInput.inputValue()) !== email) {
    await emailInput.fill(email);
  }
  await page.getByRole("button", { name: /Đăng nhập ngay/i }).click();
  await page.waitForURL(expectedUrlPart, { timeout: 25000 });
}

test.describe("ZIM WEB Authenticated 3-Portal E2E", () => {
  test.setTimeout(60000);
  test("Student login, Student Orders tab, ZIM-12 separation & Admin route isolation", async ({ page, isMobile }) => {
    test.skip(isMobile, "Run authenticated portal flow on desktop Chromium");
    const pageErrors: string[] = [];
    page.on("pageerror", (err) => pageErrors.push(err.message));

    await loginAs(page, "student_a1@zimweb.vn", process.env.DEMO_STUDENT_PASSWORD || "", /\/portal\/student/);
    await expect(page.locator("body")).toContainText(/Tổng quan/i, { timeout: 15000 });
    // Verify combined role-switcher, internal technical badges, and old sidebar Orders item are hidden from Student
    await expect(page.locator("body")).not.toContainText(/Phân Hệ ZIM WEB/i);
    await expect(page.locator("body")).not.toContainText(/PostgreSQL 17\.12/i);
    await expect(page.getByRole("button", { name: /Đơn Hàng & Thanh Toán/i })).toHaveCount(0);

    // Open Hồ sơ cá nhân tab (Rule 4 — Course registration & payment status live cleanly inside Personal Profile)
    await page.getByRole("button", { name: /Hồ sơ cá nhân/i }).click();
    await expect(page.locator("body")).toContainText(/Trạng Thái Ghi Danh & Xác Nhận Khóa Học/i);

    // Verify Student cannot access Teacher or Admin Portal (AuthGuard renders 403 Forbidden barrier)
    await page.goto("/portal/teacher", { waitUntil: "domcontentloaded" });
    await expect(page.locator("body")).toContainText(/Truy cập bị từ chối \(403 Forbidden\)/i, { timeout: 15000 });
    await page.goto("/portal/admin", { waitUntil: "domcontentloaded" });
    await expect(page.locator("body")).toContainText(/Truy cập bị từ chối \(403 Forbidden\)/i, { timeout: 15000 });
    await expect(page.locator("body")).not.toContainText(/Đối Soát Thanh Toán QR/i);
    expect(pageErrors).toEqual([]);
  });

  test("Teacher login renders Teacher Workspace and enforces 403 on Student/Admin routes", async ({ page, isMobile }) => {
    test.skip(isMobile, "Run authenticated portal flow on desktop Chromium");
    const pageErrors: string[] = [];
    page.on("pageerror", (err) => pageErrors.push(err.message));

    await loginAs(page, "teacher_a@zimweb.vn", process.env.DEMO_TEACHER_PASSWORD || "", /\/portal\/teacher/);
    await expect(page.locator("body")).toContainText(/Thầy Trần Gia Huy/i);
    await expect(page.locator("body")).not.toContainText(/Phân Hệ ZIM WEB/i);

    await page.goto("/portal/student", { waitUntil: "domcontentloaded" });
    await expect(page.locator("body")).toContainText(/Truy cập bị từ chối \(403 Forbidden\)/i, { timeout: 15000 });
    await page.goto("/portal/admin", { waitUntil: "domcontentloaded" });
    await expect(page.locator("body")).toContainText(/Truy cập bị từ chối \(403 Forbidden\)/i, { timeout: 15000 });
    expect(pageErrors).toEqual([]);
  });

  test("Admin login renders Reconciliation & Email Verification tabs and enforces 403 on Student/Teacher routes", async ({ page, isMobile }) => {
    test.skip(isMobile, "Run authenticated portal flow on desktop Chromium");
    const pageErrors: string[] = [];
    page.on("pageerror", (err) => pageErrors.push(err.message));

    await loginAs(page, "admin@zimweb.vn", process.env.DEMO_ADMIN_PASSWORD || "", /\/portal\/admin/);
    await page.getByRole("button", { name: /Đối Soát Thanh Toán QR/i }).click();
    await expect(page.locator("body")).toContainText(/Đối Soát Thanh Toán Techcombank QR/i);

    await page.getByRole("button", { name: /Xác Minh Email & SMTP/i }).click();
    await expect(page.locator("body")).toContainText(/Hệ Thống Email Giao Dịch \(Outbox\)/i);

    await page.goto("/portal/student", { waitUntil: "domcontentloaded" });
    await expect(page.locator("body")).toContainText(/Truy cập bị từ chối \(403 Forbidden\)/i, { timeout: 15000 });
    await page.goto("/portal/teacher", { waitUntil: "domcontentloaded" });
    await expect(page.locator("body")).toContainText(/Truy cập bị từ chối \(403 Forbidden\)/i, { timeout: 15000 });
    expect(pageErrors).toEqual([]);
  });

  test("Course discovery -> Course detail -> WELCOME10 voucher pricing flow", async ({ page, isMobile }) => {
    test.skip(isMobile, "Run course-to-voucher flow on desktop Chromium");
    await page.goto("/courses", { waitUntil: "load" });
    await expect(page.locator("body")).toContainText(/IELTS/i);
    await page.getByRole("link", { name: /Xem chi tiết/i }).first().click();
    await page.waitForURL(/\/courses\/.+/);
    await expect(page.locator("body")).toContainText(/WELCOME10/i, { timeout: 15000 });
    await expect(page.locator("body")).toContainText(/10%/i);
  });
});
