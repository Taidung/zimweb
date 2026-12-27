import { test, expect, Page } from "@playwright/test";
import fs from "node:fs";
import path from "node:path";

function readEnvLocalKey(key: string): string {
  if (process.env[key]) return process.env[key] || "";
  for (const rel of [".env.local", "../.env.local"]) {
    const full = path.resolve(process.cwd(), rel);
    if (!fs.existsSync(full)) continue;
    const lines = fs.readFileSync(full, "utf-8").split(/\r?\n/);
    for (const line of lines) {
      const m = line.match(new RegExp(`^${key}=["']?([^"'\\r\\n]+)["']?$`));
      if (m) return m[1].trim();
    }
  }
  return "";
}

async function attachMonitors(page: Page) {
  const pageErrors: string[] = [];
  const consoleErrors: string[] = [];
  const serverErrors: Array<{ url: string; status: number }> = [];

  page.on("pageerror", (err) => pageErrors.push(err.message));
  page.on("console", (msg) => {
    if (msg.type() === "error") consoleErrors.push(msg.text());
  });
  page.on("response", (res) => {
    if (res.status() >= 500) serverErrors.push({ url: res.url(), status: res.status() });
  });
  return { pageErrors, consoleErrors, serverErrors };
}

test.describe("Handover Verification: 1 UI Chatbot, 3 Portal Agents, Speaking & Listening", () => {
  test.setTimeout(90000);

  test("1. UI Chatbot on Homepage (/): greeting, pricing, voucher, speaking guidance, abstention & mobile 390px", async ({
    page,
    isMobile,
  }) => {
    test.skip(isMobile, "Desktop test includes explicit mobile 390px overflow verification");
    const monitors = await attachMonitors(page);

    await page.setViewportSize({ width: 1280, height: 860 });
    await page.goto("/", { waitUntil: "load" });

    // Open UI Chatbot
    await page.getByRole("button", { name: /Mở Tư vấn lộ trình ZIM/i }).click();
    const dialog = page.getByRole("dialog", { name: /Trợ lý Tư vấn Học tập ZIM WEB/i });
    await expect(dialog).toBeVisible();
    await expect(dialog.getByTestId("ai-assistant-status")).toContainText("Sẵn sàng");

    const input = dialog.getByPlaceholder(/Hỏi về khóa học IELTS/i);
    const sendBtn = dialog.getByRole("button", { name: "Gửi câu hỏi" });

    // Empty whitespace check
    await input.fill("   ");
    await sendBtn.click();
    await expect(dialog).toContainText(/Vui lòng nhập câu hỏi/i);

    // Pricing lookup
    await input.fill("tham khảo giá");
    await sendBtn.click();
    await expect(dialog).toContainText(/3\.490\.000đ/i, { timeout: 35000 });
    await expect(dialog).toContainText(/13\.490\.000đ/i);
    await expect(dialog).not.toContainText(/AI Self-Study/i);

    // Voucher
    await input.fill("mã giảm giá WELCOME10");
    await sendBtn.click();
    await expect(dialog).toContainText(/10%/i, { timeout: 35000 });

    // Speaking guidance
    await input.fill("luyện speaking part 2 bị bí ý tưởng");
    await sendBtn.click();
    await expect(dialog).toContainText(/PPF/i, { timeout: 30000 });

    // Out-of-scope abstention
    await input.fill("Thời tiết Tokyo hôm nay thế nào?");
    await sendBtn.click();
    await expect(dialog.getByTestId("ai-assistant-status")).toContainText("Giới hạn tri thức", { timeout: 30000 });

    // Mobile 390px zero horizontal overflow
    await page.setViewportSize({ width: 390, height: 844 });
    const streamOverflow = await page.evaluate(() => {
      const stream = document.querySelector('[role="dialog"] .overflow-y-auto') as HTMLElement | null;
      return stream ? stream.scrollWidth > stream.clientWidth + 2 : false;
    });
    expect(streamOverflow).toBe(false);

    expect(monitors.pageErrors).toEqual([]);
    expect(monitors.serverErrors).toEqual([]);
  });

  test("2. Public Speaking & Listening Lessons + Placement Page render cleanly with zero overflow", async ({
    page,
    isMobile,
  }) => {
    test.skip(isMobile, "Explicit viewport sweep in single pass");
    const monitors = await attachMonitors(page);

    for (const route of ["/lessons/speaking", "/lessons/listening", "/placement"]) {
      await page.setViewportSize({ width: 1280, height: 860 });
      await page.goto(route, { waitUntil: "domcontentloaded" });
      await expect(page.locator("h1").first()).toBeVisible({ timeout: 15000 });
      const overflowDesktop = await page.evaluate(
        () => document.documentElement.scrollWidth > window.innerWidth + 2
      );
      expect(overflowDesktop, `Desktop overflow on ${route}`).toBe(false);

      await page.setViewportSize({ width: 390, height: 844 });
      const overflowMobile = await page.evaluate(
        () => document.documentElement.scrollWidth > window.innerWidth + 2
      );
      expect(overflowMobile, `Mobile overflow on ${route}`).toBe(false);
    }

    expect(monitors.pageErrors).toEqual([]);
    expect(monitors.serverErrors).toEqual([]);
  });

  test("3. Live Auth Probe + 3 Portal Agents & Speaking/Listening Studios (honestly skips if Supabase Cloud is 526)", async ({
    page,
    request,
    isMobile,
  }) => {
    test.skip(isMobile, "Run 3-role live browser flow once on desktop Chromium");

    const supaUrl = readEnvLocalKey("NEXT_PUBLIC_SUPABASE_URL") || "https://nyljdgkmmfuthfioyscx.supabase.co";
    const supaKey = readEnvLocalKey("NEXT_PUBLIC_SUPABASE_PUBLISHABLE_KEY");
    let supaStatus = 0;
    try {
      const healthRes = await request.get(`${supaUrl}/auth/v1/health`, {
        headers: supaKey ? { apikey: supaKey } : {},
        timeout: 8000,
      });
      supaStatus = healthRes.status();
    } catch {
      supaStatus = 0;
    }

    test.skip(
      supaStatus !== 200,
      `BLOCKED: External Supabase Cloud /auth/v1/health returned HTTP ${supaStatus} (Cloudflare 526 / unreachable); refusing to fake portal auth.`
    );

    const monitors = await attachMonitors(page);

    const login = async (email: string, password: string, expectedUrl: RegExp) => {
      await page.goto("/auth/login", { waitUntil: "networkidle" });
      await page.locator('input[type="email"]').fill(email);
      await page.locator('input[type="password"]').fill(password);
      await page.getByRole("button", { name: /Đăng nhập ngay/i }).click();
      await page.waitForURL(expectedUrl, { timeout: 25000 });
    };

    // Role 1: Student -> AI Learning Center (Listening + Speaking) + Portal Agent
    await login("student_a1@zimweb.vn", process.env.DEMO_STUDENT_PASSWORD || "", /\/portal\/student/);
    await page.getByRole("button", { name: /AI Learning Center/i }).first().click();

    // Listening Studio
    await page.getByRole("button", { name: /Listening/i }).first().click();
    await expect(page.locator("body")).toContainText(/Section 4:/i, { timeout: 15000 });
    await page.getByPlaceholder(/Nhập đáp án ngắn/i).first().fill("195");
    await page.getByRole("button", { name: /Nộp & Chấm Điểm Listening/i }).click();
    await expect(page.getByTestId("listening-transcript-box")).toBeVisible({ timeout: 15000 });

    // Speaking Studio
    await page.getByRole("button", { name: /Speaking/i }).first().click();
    await page.getByRole("button", { name: /Nhập văn bản/i }).click();
    await page
      .getByPlaceholder(/Ví dụ: Well, looking back/i)
      .fill("When I visit my hometown last year, air pollution was a serious problem because traffic increased.");
    await page.getByRole("button", { name: /Gửi AI Chấm Bài Nói/i }).click();
    await expect(page.getByTestId("speaking-heard-transcript")).toBeVisible({ timeout: 35000 });
    await expect(page.locator("body")).toContainText(/NOT_ASSESSED/i);

    // Student Portal Agent
    await page.locator('button[data-agent-id="ielts_tutor_agent"]').click();
    const stuDialog = page.getByRole("dialog");
    await stuDialog.getByPlaceholder(/Hỏi bài học/i).fill("luyện speaking part 2 bị bí ý tưởng");
    await stuDialog.getByRole("button", { name: "Gửi câu hỏi" }).click();
    await expect(stuDialog).toContainText(/PPF/i, { timeout: 35000 });
    await stuDialog.getByRole("button", { name: "Đóng" }).click();

    // Role 2: Teacher -> Portal Agent
    await page.getByRole("button", { name: /Đăng xuất/i }).first().click();
    await login("teacher_a@zimweb.vn", process.env.DEMO_TEACHER_PASSWORD || "", /\/portal\/teacher/);
    await page.locator('button[data-agent-id="teacher_assistant_agent"]').click();
    const tchDialog = page.getByRole("dialog");
    await tchDialog.getByPlaceholder(/Yêu cầu soạn giáo án/i).fill("soạn bài tập về nhà");
    await tchDialog.getByRole("button", { name: "Gửi câu hỏi" }).click();
    await expect(tchDialog).toContainText(/phê duyệt/i, { timeout: 20000 });
    await tchDialog.getByRole("button", { name: "Đóng" }).click();

    // Role 3: Admin -> Portal Agent
    await page.getByRole("button", { name: /Đăng xuất/i }).first().click();
    await login("admin@zimweb.vn", process.env.DEMO_ADMIN_PASSWORD || "", /\/portal\/admin/);
    await page.locator('button[data-agent-id="admin_assistant_agent"]').click();
    const admDialog = page.getByRole("dialog");
    await admDialog.getByPlaceholder(/Hỏi về KPI/i).fill("tóm tắt vận hành hôm nay");
    await admDialog.getByRole("button", { name: "Gửi câu hỏi" }).click();
    await expect(admDialog).toContainText(/8\s*(?:HV|học viên)/i, { timeout: 35000 });

    expect(monitors.pageErrors).toEqual([]);
    expect(monitors.serverErrors).toEqual([]);
  });
});
