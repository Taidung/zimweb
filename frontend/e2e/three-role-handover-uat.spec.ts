import { test, expect, Page } from "@playwright/test";

interface NetworkIssue {
  url: string;
  status: number;
  method: string;
}

async function attachMonitors(page: Page) {
  const pageErrors: string[] = [];
  const consoleErrors: string[] = [];
  const serverErrors: NetworkIssue[] = [];
  const clientErrors: NetworkIssue[] = [];

  page.on("pageerror", (err) => pageErrors.push(err.message));
  page.on("console", (msg) => {
    if (msg.type() === "error") {
      consoleErrors.push(msg.text());
    }
  });
  page.on("response", (res) => {
    const status = res.status();
    const url = res.url();
    const method = res.request().method();
    if (status >= 500) {
      serverErrors.push({ url, status, method });
    } else if (status >= 400 && !url.includes("favicon")) {
      clientErrors.push({ url, status, method });
    }
  });

  return { pageErrors, consoleErrors, serverErrors, clientErrors };
}

async function loginReliable(
  page: Page,
  email: string,
  password: string,
  expectedUrlPart: RegExp
) {
  await page.goto("/auth/login", { waitUntil: "networkidle" });
  const emailInput = page.locator('input[type="email"]');
  const passInput = page.locator('input[type="password"]');

  await emailInput.waitFor({ state: "visible", timeout: 15000 });
  await emailInput.fill(email);
  await passInput.fill(password);

  // Guard against React hydration clearing controlled inputs
  if ((await emailInput.inputValue()) !== email) {
    await emailInput.fill(email);
  }
  if ((await passInput.inputValue()) !== password) {
    await passInput.fill(password);
  }

  await expect(emailInput).toHaveValue(email);
  await expect(passInput).toHaveValue(password);

  await page.getByRole("button", { name: /Đăng nhập ngay/i }).click();
  await page.waitForURL(expectedUrlPart, { timeout: 25000 });
}

async function checkNoHorizontalOverflow(page: Page, contextLabel: string) {
  const overflow = await page.evaluate(() => {
    return document.documentElement.scrollWidth > window.innerWidth + 2;
  });
  expect(overflow, `Horizontal overflow detected on ${contextLabel}`).toBe(false);
}

async function checkNoRawNullOrUndefined(page: Page, contextLabel: string) {
  const bodyText = await page.locator("body").innerText();
  expect(bodyText, `Raw 'undefined' found in ${contextLabel}`).not.toMatch(/\bundefined\b/);
  expect(bodyText, `Raw 'NaN' found in ${contextLabel}`).not.toMatch(/\bNaN\b/);
  expect(bodyText, `Raw '[object Object]' found in ${contextLabel}`).not.toContain("[object Object]");
}

test.describe("ZIM WEB 3-Role Comprehensive User Acceptance Test", () => {
  test.setTimeout(90000);

  test("Role 1: Student full portal journey, Writing Studio, Quiz & RBAC", async ({
    page,
    isMobile,
  }) => {
    test.skip(isMobile, "Desktop UAT includes explicit mobile viewport check");
    const monitors = await attachMonitors(page);

    await loginReliable(page, "student_a1@zimweb.vn", process.env.DEMO_STUDENT_PASSWORD || "", /\/portal\/student/);

    // Wait for StudentActivationGate to finish checking
    await expect(page.locator("body")).toContainText(/Tổng quan/i, { timeout: 20000 });
    await expect(page.locator("body")).toContainText(/Nguyễn Minh Anh/i);
    await checkNoRawNullOrUndefined(page, "Student Dashboard");
    await checkNoHorizontalOverflow(page, "Student Dashboard (Desktop)");

    // Walk all Student sidebar tabs
    const studentTabs = [
      { label: /Lớp học/i, expected: /Lịch học|Giảng viên|Lớp/i },
      { label: /Giáo trình và bài học/i, expected: /Giáo trình|Bài học/i },
      { label: /Bài tập và đánh giá/i, expected: /Bài tập|Đánh giá/i },
      { label: /AI Learning Center/i, expected: /Writing|Speaking|AI/i },
      { label: /Tiến độ cá nhân/i, expected: /Tiến độ|Lộ trình|Band/i },
      { label: /Hồ sơ cá nhân/i, expected: /Trạng Thái Ghi Danh & Xác Nhận Khóa Học/i },
    ];

    for (const tab of studentTabs) {
      await page.getByRole("button", { name: tab.label }).first().click();
      await expect(page.locator("body")).toContainText(tab.expected, { timeout: 10000 });
      await checkNoRawNullOrUndefined(page, `Student Tab ${tab.label}`);
      await checkNoHorizontalOverflow(page, `Student Tab ${tab.label}`);
    }

    // Interactive check: Lesson Quiz submission on 'Giáo trình và bài học'
    await page.getByRole("button", { name: /Giáo trình và bài học/i }).first().click();
    const quizRadio = page.locator('input[type="radio"]').first();
    if ((await quizRadio.count()) > 0) {
      await quizRadio.check();
      const submitQuizBtn = page.getByRole("button", { name: /Nộp bài|Kiểm tra/i }).first();
      if ((await submitQuizBtn.count()) > 0 && (await submitQuizBtn.isEnabled())) {
        await submitQuizBtn.click();
        await page.waitForTimeout(1000);
      }
    }

    // Interactive check: WritingPracticeStudio inside AI Learning Center
    await page.getByRole("button", { name: /AI Learning Center/i }).first().click();
    const essayTextarea = page.locator("textarea").first();
    if ((await essayTextarea.count()) > 0) {
      await essayTextarea.fill(
        "Nowadays, many people believe that technology improves education significantly. In my opinion, digital tools help students access learning materials faster and practice more effectively every day."
      );
      const evalBtn = page.getByRole("button", { name: /Chấm bài|Đánh giá AI/i }).first();
      if ((await evalBtn.count()) > 0 && (await evalBtn.isEnabled())) {
        await evalBtn.click();
        await expect(page.locator("body")).toContainText(/Task|Coherence|Lexical|Grammar|Band/i, {
          timeout: 20000,
        });
      }
    }

    // Mobile viewport check
    await page.setViewportSize({ width: 390, height: 844 });
    await page.waitForTimeout(300);
    await checkNoHorizontalOverflow(page, "Student Portal (Mobile 390px)");
    await page.setViewportSize({ width: 1280, height: 800 });

    // RBAC isolation
    await page.goto("/portal/teacher", { waitUntil: "domcontentloaded" });
    await expect(page.locator("body")).toContainText(/Truy cập bị từ chối \(403 Forbidden\)/i, {
      timeout: 15000,
    });
    await page.goto("/portal/admin", { waitUntil: "domcontentloaded" });
    await expect(page.locator("body")).toContainText(/Truy cập bị từ chối \(403 Forbidden\)/i, {
      timeout: 15000,
    });

    expect(monitors.pageErrors, `Student pageErrors: ${JSON.stringify(monitors.pageErrors)}`).toEqual([]);
    expect(monitors.serverErrors, `Student 5xx: ${JSON.stringify(monitors.serverErrors)}`).toEqual([]);
    expect(monitors.consoleErrors, `Student consoleErrors: ${JSON.stringify(monitors.consoleErrors)}`).toEqual([]);
    expect(monitors.clientErrors, `Student 4xx: ${JSON.stringify(monitors.clientErrors)}`).toEqual([]);
  });

  test("Role 2: Teacher full portal journey, Roster, Grading, Attendance & RBAC", async ({
    page,
    isMobile,
  }) => {
    test.skip(isMobile, "Desktop UAT includes explicit mobile viewport check");
    const monitors = await attachMonitors(page);

    await loginReliable(page, "teacher_a@zimweb.vn", process.env.DEMO_TEACHER_PASSWORD || "", /\/portal\/teacher/);
    await expect(page.locator("body")).toContainText(/Thầy Trần Gia Huy/i, { timeout: 20000 });
    await checkNoRawNullOrUndefined(page, "Teacher Dashboard");
    await checkNoHorizontalOverflow(page, "Teacher Dashboard (Desktop)");

    const teacherTabs = [
      { label: /Dashboard Lớp Học/i, expected: /IELTS-5565-A|Tổng quan/i },
      { label: /Hồ Sơ Trí Tuệ Học Thuật/i, expected: /Trí Tuệ|Band|Học viên/i },
      { label: /Hàng Đợi Chấm Bài Lớp Học/i, expected: /Chấm|Bài/i },
      { label: /Danh Sách.*Học Viên/i, expected: /Học viên|Nguyễn Minh Anh|Band/i },
      { label: /Điểm Danh Chuyên Cần/i, expected: /Điểm danh|Chuyên cần/i },
      { label: /Can Thiệp Sư Phạm/i, expected: /Can thiệp/i },
      { label: /Kế Hoạch Giảng Dạy & Giáo Án/i, expected: /Giáo án|Kế hoạch/i },
    ];

    for (const tab of teacherTabs) {
      await page.getByRole("button", { name: tab.label }).first().click();
      await expect(page.locator("body")).toContainText(tab.expected, { timeout: 10000 });
      await checkNoRawNullOrUndefined(page, `Teacher Tab ${tab.label}`);
      await checkNoHorizontalOverflow(page, `Teacher Tab ${tab.label}`);
    }

    // Mobile viewport check
    await page.setViewportSize({ width: 390, height: 844 });
    await page.waitForTimeout(300);
    await checkNoHorizontalOverflow(page, "Teacher Portal (Mobile 390px)");
    await page.setViewportSize({ width: 1280, height: 800 });

    // RBAC isolation
    await page.goto("/portal/student", { waitUntil: "domcontentloaded" });
    await expect(page.locator("body")).toContainText(/Truy cập bị từ chối \(403 Forbidden\)/i, {
      timeout: 15000,
    });
    await page.goto("/portal/admin", { waitUntil: "domcontentloaded" });
    await expect(page.locator("body")).toContainText(/Truy cập bị từ chối \(403 Forbidden\)/i, {
      timeout: 15000,
    });

    expect(monitors.pageErrors, `Teacher pageErrors: ${JSON.stringify(monitors.pageErrors)}`).toEqual([]);
    expect(monitors.serverErrors, `Teacher 5xx: ${JSON.stringify(monitors.serverErrors)}`).toEqual([]);
    expect(monitors.consoleErrors, `Teacher consoleErrors: ${JSON.stringify(monitors.consoleErrors)}`).toEqual([]);
    expect(monitors.clientErrors, `Teacher 4xx: ${JSON.stringify(monitors.clientErrors)}`).toEqual([]);
  });

  test("Role 3: Admin full portal journey across all operational tabs & RBAC", async ({
    page,
    isMobile,
  }) => {
    test.skip(isMobile, "Desktop UAT includes explicit mobile viewport check");
    const monitors = await attachMonitors(page);

    await loginReliable(page, "admin@zimweb.vn", process.env.DEMO_ADMIN_PASSWORD || "", /\/portal\/admin/);
    await expect(page.locator("body")).toContainText(/QUẢN TRỊ/i, { timeout: 20000 });
    await checkNoRawNullOrUndefined(page, "Admin Dashboard");
    await checkNoHorizontalOverflow(page, "Admin Dashboard (Desktop)");

    const adminTabs = [
      /Tối Ưu Vận Hành AI/i,
      /Phân Tích Tiến Độ 12 Tuần/i,
      /^Học Viên/i,
      /Đội Ngũ Giảng Viên/i,
      /Chương Trình & Bài Học/i,
      /Lớp Học & Sĩ Số/i,
      /Thời Khóa Biểu & Xếp Lớp/i,
      /Đánh Giá Đầu Vào 30m/i,
      /Ngân Hàng Câu Hỏi/i,
      /Điểm Danh Chuyên Cần/i,
      /Can Thiệp Sư Phạm/i,
      /Hệ Sinh Thái 6 AI Agents/i,
      /Viễn Trắc & Chi Phí AI/i,
      /Kho Tri Thức 6 PDFs/i,
      /Đối Soát Thanh Toán QR/i,
      /Xác Minh Email & SMTP/i,
      /Nhật Ký Kiểm Toán/i,
      /Bảo Mật 61 Bảng RLS/i,
    ];

    for (const tabLabel of adminTabs) {
      const btn = page.getByRole("button", { name: tabLabel }).first();
      await btn.click();
      await page.waitForTimeout(250);
      await checkNoRawNullOrUndefined(page, `Admin Tab ${tabLabel}`);
      await checkNoHorizontalOverflow(page, `Admin Tab ${tabLabel}`);
    }

    // Mobile viewport check
    await page.setViewportSize({ width: 390, height: 844 });
    await page.waitForTimeout(300);
    await checkNoHorizontalOverflow(page, "Admin Portal (Mobile 390px)");
    await page.setViewportSize({ width: 1280, height: 800 });

    // RBAC isolation
    await page.goto("/portal/student", { waitUntil: "domcontentloaded" });
    await expect(page.locator("body")).toContainText(/Truy cập bị từ chối \(403 Forbidden\)/i, {
      timeout: 15000,
    });
    await page.goto("/portal/teacher", { waitUntil: "domcontentloaded" });
    await expect(page.locator("body")).toContainText(/Truy cập bị từ chối \(403 Forbidden\)/i, {
      timeout: 15000,
    });

    expect(monitors.pageErrors, `Admin pageErrors: ${JSON.stringify(monitors.pageErrors)}`).toEqual([]);
    expect(monitors.serverErrors, `Admin 5xx: ${JSON.stringify(monitors.serverErrors)}`).toEqual([]);
    expect(monitors.consoleErrors, `Admin consoleErrors: ${JSON.stringify(monitors.consoleErrors)}`).toEqual([]);
    expect(monitors.clientErrors, `Admin 4xx: ${JSON.stringify(monitors.clientErrors)}`).toEqual([]);
  });
});
