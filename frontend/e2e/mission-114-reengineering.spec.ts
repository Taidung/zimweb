import { test, expect, Page } from "@playwright/test";
import * as fs from "fs";
import * as path from "path";

const EVIDENCE_DIR = path.resolve(__dirname, "../../reports/mission-114-reengineering");

async function loginAs(page: Page, email: string, password: string, expectedUrlPart: RegExp) {
  await page.goto("/auth/login", { waitUntil: "networkidle" });
  await page.locator('input[type="email"]').fill(email);
  await page.locator('input[type="password"]').fill(password);
  await page.getByRole("button", { name: /Đăng nhập ngay/i }).click();
  await page.waitForURL(expectedUrlPart, { timeout: 30000 });
}

test.describe("Master Mission 114 — Business Logic Reengineering UI & Visual Acceptance", () => {
  test("Captures all 9 required AFTER screenshots & verifies Student, Teacher, Admin reengineered workflows", async ({
    browser,
    isMobile,
  }) => {
    test.skip(isMobile, "Desktop acceptance & full visual capture run on Chromium");
    test.setTimeout(150000);
    fs.mkdirSync(EVIDENCE_DIR, { recursive: true });

    // =========================================================================
    // 1. STUDENT PORTAL VERIFICATION (Screenshots 1, 2, 3 + Speaking NOT_ASSESSED)
    // =========================================================================
    const studentCtx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const studentPage = await studentCtx.newPage();
    await loginAs(studentPage, "student_a1@zimweb.vn", process.env.DEMO_STUDENT_PASSWORD || "", /\/portal\/student/);

    // Rule 4: Verify "Đơn Hàng & Thanh Toán" is completely removed from Student sidebar
    await expect(studentPage.getByRole("button", { name: /Đơn Hàng & Thanh Toán/i })).toHaveCount(0);
    await expect(studentPage.getByRole("button", { name: /^Tổng quan$/i })).toBeVisible();
    await expect(studentPage.getByRole("button", { name: /^Lớp học$/i })).toBeVisible();
    await expect(studentPage.getByRole("button", { name: /Tiến độ cá nhân/i })).toBeVisible();
    await expect(studentPage.getByRole("button", { name: /^Hồ sơ cá nhân$/i })).toBeVisible();
    await studentPage.screenshot({ path: path.join(EVIDENCE_DIR, "after-01-student-dashboard-clean-sidebar.png") });

    // Rule 1: Student class view shows Section A & Section B both teaching all 4 skills (no Writing/Speaking vs Reading/Listening split!)
    await studentPage.getByRole("button", { name: /^Lớp học$/i }).click();
    await expect(studentPage.locator("body")).toContainText(/IELTS 5\.5–6\.5 — Section A/i);
    await expect(studentPage.locator("body")).toContainText(/IELTS 5\.5–6\.5 — Section B/i);
    await expect(studentPage.locator("body")).toContainText(/Listening • Reading • Writing • Speaking/i);
    await studentPage.screenshot({ path: path.join(EVIDENCE_DIR, "after-02-student-classes-4-skills.png") });

    // Rule 2 & Rule 8: Tiến độ cá nhân shows Provenance + Actionable AI Recommendations + "Câu chưa hoàn chỉnh (Sentence Fragment)"
    await studentPage.getByRole("button", { name: /Tiến độ cá nhân/i }).click();
    await expect(studentPage.locator("body")).toContainText(/Đề Xuất Hành Động Học Tập Cá Nhân Hóa/i);
    await expect(studentPage.locator("body")).toContainText(/Câu chưa hoàn chỉnh \(Sentence Fragment\)/i);
    await expect(studentPage.locator("body")).not.toContainText(/câu què/i);

    // Rule 8: AI Speaking shows Pronunciation = NOT_ASSESSED
    await studentPage.getByRole("button", { name: /^AI Learning Center$/i }).click();
    await studentPage.getByRole("button", { name: /Tôi Đồng Ý Cấp Quyền Microphone/i }).click();
    await studentPage.getByRole("button", { name: /Bắt Đầu Ghi Âm/i }).click();
    await studentPage.waitForTimeout(400);
    await studentPage.getByRole("button", { name: /Dừng & Gửi AI Chấm/i }).click();
    await expect(studentPage.locator("body")).toContainText(/NOT_ASSESSED/, { timeout: 20000 });
    await studentPage.screenshot({ path: path.join(EVIDENCE_DIR, "after-02b-student-speaking-not-assessed.png") });

    // Rule 4: Hồ sơ cá nhân contains course registration & payment status cleanly
    await studentPage.getByRole("button", { name: /^Hồ sơ cá nhân$/i }).click();
    await expect(studentPage.locator("body")).toContainText(/Trạng Thái Ghi Danh & Xác Nhận Khóa Học/i);
    await studentPage.screenshot({ path: path.join(EVIDENCE_DIR, "after-03-student-profile-enrollment-status.png") });

    // Responsive check at 375px mobile width (zero horizontal overflow)
    await studentPage.setViewportSize({ width: 375, height: 812 });
    await studentPage.waitForTimeout(300);
    const hasStudentMobileOverflow = await studentPage.evaluate(
      () => document.documentElement.scrollWidth > window.innerWidth + 2
    );
    expect(hasStudentMobileOverflow).toBe(false);
    await studentCtx.close();

    // =========================================================================
    // 2. TEACHER PORTAL VERIFICATION (Screenshot 4)
    // =========================================================================
    const teacherCtx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const teacherPage = await teacherCtx.newPage();
    await loginAs(teacherPage, "teacher_a@zimweb.vn", process.env.DEMO_TEACHER_PASSWORD || "", /\/portal\/teacher/);
    await teacherPage.getByRole("button", { name: /Hồ Sơ Trí Tuệ Học Thuật/i }).click();
    await expect(teacherPage.locator("body")).toContainText(/Phối Hợp Giảng Viên & AI/i);
    await expect(teacherPage.locator("body")).toContainText(/Câu chưa hoàn chỉnh \(Sentence Fragment\)/i);
    await expect(teacherPage.locator("body")).not.toContainText(/câu què/i);
    await teacherPage.screenshot({ path: path.join(EVIDENCE_DIR, "after-04-teacher-class-intelligence-and-ai-recs.png") });
    await teacherCtx.close();

    // =========================================================================
    // 3. ADMIN PORTAL VERIFICATION (Screenshots 5, 6, 7, 8, 9)
    // =========================================================================
    const adminCtx = await browser.newContext({ viewport: { width: 1440, height: 900 } });
    const adminPage = await adminCtx.newPage();
    await loginAs(adminPage, "admin@zimweb.vn", process.env.DEMO_ADMIN_PASSWORD || "", /\/portal\/admin/);

    // Screenshot 5: Admin Student Management
    await adminPage.getByRole("button", { name: /Học Viên Pilot/i }).click();
    await adminPage.waitForTimeout(500);
    await adminPage.screenshot({ path: path.join(EVIDENCE_DIR, "after-05-admin-student-crud.png") });

    // Screenshot 6: Admin Class Management (4 skills, 8/8 capacity, Create Class & Roster controls)
    await adminPage.getByRole("button", { name: /Lớp Học & Sĩ Số/i }).click();
    await expect(adminPage.locator("body")).toContainText(/Mở Lớp Mới \(Section\)/i);
    await expect(adminPage.locator("body")).toContainText(/Listening • Reading • Writing • Speaking/i);
    await adminPage.screenshot({ path: path.join(EVIDENCE_DIR, "after-06-admin-class-management-4-skills.png") });

    // Screenshot 7: Admin Course & Curriculum Management
    await adminPage.getByRole("button", { name: /Chương Trình & Bài Học/i }).click();
    await expect(adminPage.locator("body")).toContainText(/Thêm Khóa Học Mới/i);
    await adminPage.screenshot({ path: path.join(EVIDENCE_DIR, "after-07-admin-course-curriculum-crud.png") });

    // Screenshot 8: Admin Payment Reconciliation & Simulation Mode (`PAYMENT_MODE=simulation`)
    await adminPage.getByRole("button", { name: /Đối Soát Thanh Toán QR/i }).click();
    await expect(adminPage.locator("body")).toContainText(/AWAITING_PAYMENT/i);
    await expect(adminPage.locator("body")).toContainText(/PAYMENT_FAILED/i);
    await adminPage.screenshot({ path: path.join(EVIDENCE_DIR, "after-08-admin-payment-simulation.png") });

    // Screenshot 9: Admin Transactional Email Outbox & HTML Confirmation Preview
    await adminPage.getByRole("button", { name: /Xác Minh Email & SMTP/i }).click();
    await expect(adminPage.locator("body")).toContainText(/Xem Trước Mẫu Email HTML Giao Dịch ZIM WEB/i);
    await expect(adminPage.locator("body")).toContainText(/quangdz230504@gmail\.com/i);
    await adminPage.waitForTimeout(700);
    await adminPage.screenshot({ path: path.join(EVIDENCE_DIR, "after-09-admin-html-email-preview-and-outbox.png") });

    await adminCtx.close();
  });
});
