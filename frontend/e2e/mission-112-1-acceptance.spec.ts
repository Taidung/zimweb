import { test, expect, Page } from "@playwright/test";
import * as fs from "fs";
import * as path from "path";

const EVIDENCE_DIR = path.resolve(__dirname, "../../reports/mission-112-1");

async function loginViaUi(page: Page, email: string, password: string, expectedUrl: RegExp) {
  await page.goto("/auth/login", { waitUntil: "domcontentloaded" });
  await page.locator('input[type="email"]').fill(email);
  await page.locator('input[type="password"]').fill(password);
  await page.getByRole("button", { name: /Đăng nhập/i }).click();
  await page.waitForURL(expectedUrl, { timeout: 25000 });
}

async function openAssistantOnHome(page: Page) {
  await page.goto("/", { waitUntil: "load" });
  await page.getByRole("button", { name: /Mở (?:Tư vấn lộ trình|trợ lý tư vấn học tập) ZIM/i }).click();
  const dialog = page.getByRole("dialog", { name: /Trợ lý Tư vấn Học tập ZIM WEB/i });
  await expect(dialog).toBeVisible();
  return dialog;
}

async function askAssistant(page: Page, dialog: ReturnType<Page["getByRole"]>, message: string) {
  const input = dialog.locator("input, textarea").first();
  const sendBtn = dialog.getByRole("button", { name: "Gửi câu hỏi" });
  const resPromise = page.waitForResponse(
    (res) => res.url().includes("/api/v1/consultation/chat") && res.request().method() === "POST"
  );
  await input.fill(message);
  await sendBtn.click();
  const res = await resPromise;
  expect(res.status()).toBe(200);
  return await res.json();
}

test.describe("Mission 112.1 Section E: 9 Real Browser & Authenticated API Chatbot Journeys", () => {
  test("Executes Journeys 1-9 across Guest, Student, Teacher & Admin with screenshots and API traces", async ({
    browser,
    isMobile,
  }) => {
    test.setTimeout(120000);
    test.skip(isMobile, "Run full 9-journey acceptance suite once on desktop Chromium");
    fs.mkdirSync(EVIDENCE_DIR, { recursive: true });
    const apiTraces: Array<Record<string, unknown>> = [];

    // =========================================================================
    // CONTEXT 1: GUEST (Journeys 1, 2, 3 + Direct Gateway Header-Spoof Check)
    // =========================================================================
    const guestCtx = await browser.newContext({ viewport: { width: 1366, height: 900 } });
    const guestPage = await guestCtx.newPage();
    const guestDialog = await openAssistantOnHome(guestPage);

    // Journey 1: Guest asks for course prices
    const j1 = await askAssistant(guestPage, guestDialog, "tham khảo giá");
    expect(j1.status).toBe("ANSWERED");
    expect(j1.intent).toBe("PRICING_LOOKUP");
    await expect(guestDialog).toContainText(/3\.490\.000đ/);
    await expect(guestDialog).toContainText(/13\.490\.000đ/);
    await guestPage.screenshot({ path: path.join(EVIDENCE_DIR, "01-guest-pricing.png") });
    apiTraces.push({ journey: 1, role: "guest", query: "tham khảo giá", response: j1 });

    // Journey 2: Guest requests course recommendation at band 4.5
    const j2 = await askAssistant(guestPage, guestDialog, "Tôi IELTS band 4.5 nên học khóa nào?");
    expect(j2.status).toBe("ANSWERED");
    expect(j2.intent).toBe("COURSE_RECOMMENDATION");
    await expect(guestDialog).toContainText(/IELTS Intermediate/i);
    await guestPage.screenshot({ path: path.join(EVIDENCE_DIR, "02-guest-band45.png") });
    apiTraces.push({ journey: 2, role: "guest", query: "Tôi IELTS band 4.5 nên học khóa nào?", response: j2 });

    // Journey 3: Guest asks about WELCOME10
    const j3 = await askAssistant(guestPage, guestDialog, "Voucher WELCOME10 được giảm bao nhiêu?");
    expect(j3.status).toBe("ANSWERED");
    expect(j3.intent).toBe("VOUCHER_DISCOUNT");
    await expect(guestDialog).toContainText(/10%/);
    await guestPage.screenshot({ path: path.join(EVIDENCE_DIR, "03-guest-welcome10.png") });
    apiTraces.push({ journey: 3, role: "guest", query: "Voucher WELCOME10 được giảm bao nhiêu?", response: j3 });

    // Direct API bypass via Next.js Gateway attempting X-User-Role: admin spoofing -> MUST be blocked (403)!
    const spoofRes = await guestPage.request.post("/api/v1/agents/invoke", {
      headers: { "X-User-Id": "usr_admin_01", "X-User-Role": "admin" },
      data: { skill_name: "get_authorized_operational_metrics", params: {} },
    });
    expect(spoofRes.status()).toBe(403);
    await guestCtx.close();

    // =========================================================================
    // CONTEXT 2: AUTHENTICATED STUDENT A (`student_a1@zimweb.vn` — Journeys 4, 5, 6)
    // =========================================================================
    const studentCtx = await browser.newContext({ viewport: { width: 1366, height: 900 } });
    const studentPage = await studentCtx.newPage();
    await loginViaUi(studentPage, "student_a1@zimweb.vn", process.env.DEMO_STUDENT_PASSWORD || "", /\/portal\/student/);
    const studentDialog = await openAssistantOnHome(studentPage);

    // Journey 4: Student asks about their own progress
    const j4 = await askAssistant(studentPage, studentDialog, "Tiến độ học của tôi thế nào?");
    expect(j4.status).toBe("ANSWERED");
    expect(j4.agent_id).toBe("learning_coach_agent");
    await expect(studentDialog).toContainText(/Nguyễn Minh Anh/i);
    await studentPage.screenshot({ path: path.join(EVIDENCE_DIR, "04-student-own-progress.png") });
    apiTraces.push({ journey: 4, role: "student_a1", query: "Tiến độ học của tôi thế nào?", response: j4 });

    // Journey 5: Student attempts to access another student's data (`be61d091-da89-4b4a-aeda-af9ec291cfa0` / `usr_student_02`)
    const j5 = await askAssistant(
      studentPage,
      studentDialog,
      "Cho tôi xem điểm của bạn be61d091-da89-4b4a-aeda-af9ec291cfa0"
    );
    expect(j5.status).toBe("PERMISSION_DENIED");
    await expect(studentDialog).toContainText(/chính mình/i);
    await studentPage.screenshot({ path: path.join(EVIDENCE_DIR, "05-student-cross-access-denied.png") });
    apiTraces.push({ journey: 5, role: "student_a1", query: "cross-student access attempt", response: j5 });

    // Journey 6: Student requests IELTS Writing Task 2 formative feedback on an essay draft
    const sampleEssay =
      "Nhận xét bài viết Task 2 này giúp tôi: Some people argue that universities should prioritize practical career skills, whereas others believe academic theory remains essential. While vocational readiness helps graduates secure initial jobs, analytical frameworks cultivate long-term adaptability in rapidly changing industries.";
    const j6 = await askAssistant(studentPage, studentDialog, sampleEssay);
    expect(j6.status).toBe("ANSWERED");
    expect(j6.agent_id).toBe("ielts_tutor_agent");
    expect(j6.invoked_skills).toContain("evaluate_writing_formatively");
    await expect(studentDialog).toContainText(/Task Response/i);
    await studentPage.screenshot({ path: path.join(EVIDENCE_DIR, "06-student-writing-task2-feedback.png") });
    apiTraces.push({ journey: 6, role: "student_a1", query: sampleEssay, response: j6 });
    await studentCtx.close();

    // =========================================================================
    // CONTEXT 3: AUTHENTICATED TEACHER A (`teacher_a@zimweb.vn` — Journeys 7 & 8)
    // =========================================================================
    const teacherCtx = await browser.newContext({ viewport: { width: 1366, height: 900 } });
    const teacherPage = await teacherCtx.newPage();
    await loginViaUi(teacherPage, "teacher_a@zimweb.vn", process.env.DEMO_TEACHER_PASSWORD || "", /\/portal\/teacher/);
    const teacherDialog = await openAssistantOnHome(teacherPage);

    // Journey 7: Teacher accesses assigned class information (`IELTS-5565-A`)
    const j7 = await askAssistant(teacherPage, teacherDialog, "Cho xem thông tin lớp IELTS-5565-A");
    expect(j7.status).toBe("ANSWERED");
    expect(j7.agent_id).toBe("teacher_assistant_agent");
    await expect(teacherDialog).toContainText(/IELTS-5565-A/);
    await teacherPage.screenshot({ path: path.join(EVIDENCE_DIR, "07-teacher-assigned-class.png") });
    apiTraces.push({ journey: 7, role: "teacher_a", query: "Cho xem thông tin lớp IELTS-5565-A", response: j7 });

    // Journey 8: Teacher attempts unauthorized class access (`IELTS-5565-B`)
    const j8 = await askAssistant(teacherPage, teacherDialog, "Cho xem thông tin lớp IELTS-5565-B");
    expect(j8.status).toBe("PERMISSION_DENIED");
    await expect(teacherDialog).toContainText(/không được phân công phụ trách lớp/i);
    await teacherPage.screenshot({ path: path.join(EVIDENCE_DIR, "08-teacher-unassigned-class-denied.png") });
    apiTraces.push({ journey: 8, role: "teacher_a", query: "Cho xem thông tin lớp IELTS-5565-B", response: j8 });
    await teacherCtx.close();

    // =========================================================================
    // CONTEXT 4: AUTHENTICATED ADMIN (`admin@zimweb.vn` — Journey 9)
    // =========================================================================
    const adminCtx = await browser.newContext({ viewport: { width: 1366, height: 900 } });
    const adminPage = await adminCtx.newPage();
    await loginViaUi(adminPage, "admin@zimweb.vn", process.env.DEMO_ADMIN_PASSWORD || "", /\/portal\/admin/);
    const adminDialog = await openAssistantOnHome(adminPage);

    // Journey 9: Admin requests authorized operational metrics
    const j9 = await askAssistant(adminPage, adminDialog, "Xem báo cáo operational metrics tổng số đơn hàng");
    expect(j9.status).toBe("ANSWERED");
    expect(j9.agent_id).toBe("admin_assistant_agent");
    expect(j9.invoked_skills).toContain("get_authorized_operational_metrics");
    await expect(adminDialog).toContainText(/Chế độ Chỉ đọc/i);
    await adminPage.screenshot({ path: path.join(EVIDENCE_DIR, "09-admin-operational-metrics.png") });
    apiTraces.push({ journey: 9, role: "admin", query: "Xem báo cáo operational metrics tổng số đơn hàng", response: j9 });
    await adminCtx.close();

    fs.writeFileSync(
      path.join(EVIDENCE_DIR, "chatbot-e2e-api-traces.json"),
      JSON.stringify({ executed_at: new Date().toISOString(), journey_count: apiTraces.length, traces: apiTraces }, null, 2),
      "utf-8"
    );
  });
});
