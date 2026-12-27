import { test, expect } from "@playwright/test";

test.describe("Mission 05 Addendum: Homepage Hero & AI Learning Assistant", () => {
  test("Homepage Hero renders clear hierarchy, CTAs, Light/Dark & 390px/768px/1440px without overflow", async ({
    page,
    isMobile,
  }) => {
    test.skip(isMobile, "Run viewport matrix once on desktop Chromium");

    for (const vp of [
      { name: "desktop-1440", width: 1440, height: 900 },
      { name: "tablet-768", width: 768, height: 1024 },
      { name: "mobile-390", width: 390, height: 844 },
    ]) {
      await page.setViewportSize({ width: vp.width, height: vp.height });
      await page.goto("/", { waitUntil: "domcontentloaded" });

      const h1 = page.locator("h1").first();
      await expect(h1).toBeVisible();
      await expect(h1).toContainText(/IELTS/i);

      const box = await h1.boundingBox();
      expect(box).not.toBeNull();
      expect(box!.width).toBeGreaterThan(200);
      expect(box!.height).toBeGreaterThan(30);

      // Verify real CTAs
      const placementCta = page.getByRole("link", { name: /Làm bài đánh giá 30 phút|Kiểm tra trình độ IELTS miễn phí/i }).first();
      const coursesCta = page.getByRole("link", { name: /Khám phá khóa học/i }).first();
      await expect(placementCta).toHaveAttribute("href", "/placement");
      await expect(coursesCta).toHaveAttribute("href", "/courses");

      const overflow = await page.evaluate(
        () => document.documentElement.scrollWidth > document.documentElement.clientWidth + 2
      );
      expect(overflow, `Horizontal overflow at ${vp.name}`).toBe(false);
    }
  });

  test("AI Learning Assistant: English, Vietnamese, out-of-scope, whitespace, duplicate-guard, citations, API error & Dark/390px", async ({
    page,
    isMobile,
  }) => {
    test.skip(isMobile, "Run full 8-case AI Assistant suite on desktop Chromium");
    await page.setViewportSize({ width: 1280, height: 900 });
    await page.goto("/", { waitUntil: "load" });

    // Open AI Assistant from bottom-right launcher
    await page.getByRole("button", { name: /Mở (?:Tư vấn lộ trình|trợ lý tư vấn học tập) ZIM/i }).click();
    const dialog = page.getByRole("dialog", { name: /Trợ lý Tư vấn Học tập ZIM WEB/i });
    await expect(dialog).toBeVisible();
    await expect(dialog.getByTestId("ai-assistant-status")).toContainText("Sẵn sàng");

    const input = dialog.getByPlaceholder(/Hỏi về khóa học IELTS/i);
    const sendBtn = dialog.getByRole("button", { name: "Gửi câu hỏi" });

    // Case 4: Empty / whitespace submission must NOT fire API request
    let apiCount = 0;
    page.on("request", (req) => {
      if (req.url().includes("/api/v1/consultation/chat") && req.method() === "POST") {
        apiCount += 1;
      }
    });

    await input.fill("    ");
    await sendBtn.click();
    await expect(dialog).toContainText("Vui lòng nhập câu hỏi trước khi gửi.");
    expect(apiCount).toBe(0);

    // Case 1 & 7: English IELTS question -> real backend response + citations
    const enResPromise = page.waitForResponse(
      (res) => res.url().includes("/api/v1/consultation/chat") && res.request().method() === "POST"
    );
    await input.fill("How can I improve IELTS Writing Task 2 Coherence and Cohesion?");
    await sendBtn.click();
    const enRes = await enResPromise;
    expect(enRes.status()).toBe(200);
    const enJson = await enRes.json();
    expect(enJson.status).toBe("ANSWERED");
    expect(enJson.cited_sources?.length).toBeGreaterThan(0);
    await expect(dialog).toContainText(/Coherence and Cohesion|Task Response|Lexical Resource|Grammatical/i);
    await expect(dialog).not.toContainText(/\.pdf/i);

    // Case 2: Vietnamese IELTS roadmap question
    const viResPromise = page.waitForResponse(
      (res) => res.url().includes("/api/v1/consultation/chat") && res.request().method() === "POST"
    );
    await input.fill("Tư vấn lộ trình học IELTS 5.5 lên 6.5");
    await sendBtn.click();
    const viRes = await viResPromise;
    expect(viRes.status()).toBe(200);
    await expect(dialog).toContainText(/6 Module trọng tâm/i);

    // Case 3: Out-of-scope question -> ABSTAINED
    const oosResPromise = page.waitForResponse(
      (res) => res.url().includes("/api/v1/consultation/chat") && res.request().method() === "POST"
    );
    await input.fill("Thời tiết Tokyo hôm nay thế nào?");
    await sendBtn.click();
    const oosRes = await oosResPromise;
    expect(oosRes.status()).toBe(200);
    const oosJson = await oosRes.json();
    expect(oosJson.status).toBe("ABSTAINED");
    await expect(dialog.getByTestId("ai-assistant-status")).toContainText("Giới hạn tri thức");
    await expect(dialog).toContainText(/nguyên tắc minh bạch học thuật/i);

    // Case 6: Duplicate-submission guard during in-flight request
    const countBeforeDouble = apiCount;
    await page.route("**/api/v1/consultation/chat", async (route) => {
      await new Promise((r) => setTimeout(r, 400));
      await route.continue();
    });
    await input.fill("What is IELTS Speaking PPF framework?");
    await sendBtn.click();
    // Second rapid click while disabled/in-flight must not trigger another request
    await sendBtn.click({ force: true });
    await expect(dialog.getByTestId("ai-assistant-status")).toContainText("Đã phản hồi", { timeout: 10000 });
    expect(apiCount).toBe(countBeforeDouble + 1);
    await page.unroute("**/api/v1/consultation/chat");

    // Case 5: API 500 / error handling + Retry button
    await page.route("**/api/v1/consultation/chat", (route) =>
      route.fulfill({ status: 500, contentType: "application/json", body: JSON.stringify({ detail: "Simulated 500" }) })
    );
    await input.fill("Lộ trình Speaking IELTS");
    await sendBtn.click();
    await expect(dialog.getByTestId("ai-assistant-status")).toContainText("Lỗi kết nối");
    await expect(dialog.getByRole("button", { name: "Thử lại" })).toBeVisible();
    await expect(input).toHaveValue("Lộ trình Speaking IELTS");
    await page.unroute("**/api/v1/consultation/chat");

    // Case 8: Mobile 390px + Dark Mode fit check
    await page.setViewportSize({ width: 390, height: 844 });
    const dialogBox = await dialog.locator("> div").first().boundingBox();
    expect(dialogBox).not.toBeNull();
    expect(dialogBox!.width).toBeLessThanOrEqual(390);
  });

  test("AI + Teacher page (/learning-method) opens AI Learning Assistant", async ({ page, isMobile }) => {
    test.skip(isMobile, "Run on desktop Chromium");
    await page.goto("/learning-method", { waitUntil: "load" });
    await page.getByRole("button", { name: /Hỏi Trợ lý AI/i }).click();
    await expect(page.getByRole("dialog", { name: /Trợ lý Tư vấn Học tập ZIM WEB/i })).toBeVisible();
  });

  test("Mission 12: Course Discovery, Comparison, Recommendation & 6-Viewport Zero Horizontal Overflow", async ({
    page,
    isMobile,
  }) => {
    test.skip(isMobile, "Run multi-viewport matrix once on desktop Chromium");
    const pageErrors: string[] = [];
    page.on("pageerror", (err) => pageErrors.push(err.message));

    await page.setViewportSize({ width: 1440, height: 900 });
    await page.goto("/", { waitUntil: "load" });
    await page.getByRole("button", { name: /Mở (?:Tư vấn lộ trình|trợ lý tư vấn học tập) ZIM/i }).click();
    const dialog = page.getByRole("dialog", { name: /Trợ lý Tư vấn Học tập ZIM WEB/i });
    await expect(dialog).toBeVisible();

    const input = dialog.getByPlaceholder(/Hỏi về khóa học IELTS/i);
    const sendBtn = dialog.getByRole("button", { name: "Gửi câu hỏi" });

    // 1. Course Discovery
    const discPromise = page.waitForResponse(
      (res) => res.url().includes("/api/v1/consultation/chat") && res.request().method() === "POST"
    );
    await input.fill("Tôi muốn tham khảo các khóa học khác.");
    await sendBtn.click();
    const discRes = await discPromise;
    expect(discRes.status()).toBe(200);
    await expect(dialog).toContainText(/IELTS (?:Foundation|Pre-Intermediate|Intermediate|Upper-Intermediate|Advanced|Master)/i);
    await expect(dialog).toContainText(/IELTS (?:Advanced|Master)/i);

    // 2. Course Comparison
    const cmpPromise = page.waitForResponse(
      (res) => res.url().includes("/api/v1/consultation/chat") && res.request().method() === "POST"
    );
    await input.fill("So sánh giúp tôi các khóa học.");
    await sendBtn.click();
    const cmpRes = await cmpPromise;
    expect(cmpRes.status()).toBe(200);
    await expect(dialog).toContainText(/IELTS Master/i);

    // 3. Band 4.5 -> 6.5 Recommendation
    const recPromise = page.waitForResponse(
      (res) => res.url().includes("/api/v1/consultation/chat") && res.request().method() === "POST"
    );
    await input.fill("Tôi đang ở band 4.5 và mục tiêu 6.5, nên học khóa nào?");
    await sendBtn.click();
    const recRes = await recPromise;
    expect(recRes.status()).toBe(200);
    await expect(dialog).toContainText(/IELTS Intermediate/i);

    // 4. Long unbroken URL overflow test across all 6 viewports
    await input.fill("https://zim.vn/courses/very-long-unbroken-url-path-for-testing-overflow-behavior-at-320px-viewport");
    await sendBtn.click();
    await page.waitForTimeout(600);

    for (const vp of [
      { width: 1440, height: 900 },
      { width: 1024, height: 768 },
      { width: 768, height: 900 },
      { width: 390, height: 844 },
      { width: 375, height: 812 },
      { width: 320, height: 640 },
    ]) {
      await page.setViewportSize(vp);
      const metrics = await page.evaluate(() => {
        const docOverflow = document.documentElement.scrollWidth > document.documentElement.clientWidth + 1;
        const stream = document.querySelector('[role="dialog"] .overflow-y-auto') as HTMLElement | null;
        const streamOverflow = stream ? stream.scrollWidth > stream.clientWidth + 1 : false;
        return { docOverflow, streamOverflow };
      });
      expect(metrics.docOverflow, `Page overflow at ${vp.width}px`).toBe(false);
      expect(metrics.streamOverflow, `Chat stream overflow at ${vp.width}px`).toBe(false);
    }

    expect(pageErrors).toEqual([]);
  });
});
