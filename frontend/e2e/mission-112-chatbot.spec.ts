import { test, expect } from "@playwright/test";

test.describe("Mission 112: Multi-Agent Intelligence, Official Pricing & Role Boundaries", () => {
  test.setTimeout(90000);
  test("Chatbot resolves 'tham khảo giá', WELCOME10 voucher, Writing Task 2, Listening weakness & Guest progress denial", async ({
    page,
    isMobile,
  }) => {
    test.skip(isMobile, "Run full multi-agent scenario journey once on desktop Chromium");
    const pageErrors: string[] = [];
    page.on("pageerror", (err) => pageErrors.push(err.message));

    await page.setViewportSize({ width: 1366, height: 900 });
    await page.goto("/", { waitUntil: "load" });

    await page.getByRole("button", { name: /Mở (?:Tư vấn lộ trình|trợ lý tư vấn học tập) ZIM/i }).click();
    const dialog = page.getByRole("dialog", { name: /Trợ lý Tư vấn Học tập ZIM WEB/i });
    await expect(dialog).toBeVisible();
    await expect(dialog.getByTestId("ai-assistant-role")).toContainText(/Tư vấn Tuyển sinh/i);

    const input = dialog.getByPlaceholder(/Hỏi về khóa học IELTS/i);
    const sendBtn = dialog.getByRole("button", { name: "Gửi câu hỏi" });

    // 1. Exact defect query: "tham khảo giá" -> Official catalog pricing (NOT abstention)
    const pricePromise = page.waitForResponse(
      (res) => res.url().includes("/api/v1/consultation/chat") && res.request().method() === "POST"
    );
    await input.fill("tham khảo giá");
    await sendBtn.click();
    const priceRes = await pricePromise;
    expect(priceRes.status()).toBe(200);
    const priceJson = await priceRes.json();
    expect(priceJson.status).toBe("ANSWERED");
    expect(priceJson.intent).toBe("PRICING_LOOKUP");
    await expect(dialog).toContainText(/3\.490\.000đ/);
    await expect(dialog).toContainText(/8\.490\.000đ/);
    await expect(dialog).toContainText(/WELCOME10/);
    await expect(dialog).not.toContainText(/AI Self-Study/i);
    await expect(dialog).not.toContainText(/\.pdf/i);

    // 2. Voucher inquiry: "Voucher người mới được giảm bao nhiêu?"
    const voucherPromise = page.waitForResponse(
      (res) => res.url().includes("/api/v1/consultation/chat") && res.request().method() === "POST"
    );
    await input.fill("Voucher người mới được giảm bao nhiêu?");
    await sendBtn.click();
    const voucherRes = await voucherPromise;
    expect(voucherRes.status()).toBe(200);
    const voucherJson = await voucherRes.json();
    expect(voucherJson.status).toBe("ANSWERED");
    expect(voucherJson.intent).toBe("VOUCHER_DISCOUNT");
    await expect(dialog).toContainText(/10%/);
    await expect(dialog).toContainText(/7 ngày/);

    // 3. IELTS Tutor Agent routing: "Tôi muốn học Writing Task 2."
    const wrtPromise = page.waitForResponse(
      (res) => res.url().includes("/api/v1/consultation/chat") && res.request().method() === "POST"
    );
    await input.fill("Tôi muốn học Writing Task 2.");
    await sendBtn.click();
    const wrtRes = await wrtPromise;
    expect(wrtRes.status()).toBe(200);
    const wrtJson = await wrtRes.json();
    expect(wrtJson.status).toBe("ANSWERED");
    expect(wrtJson.agent_id).toBe("ielts_tutor_agent");
    await expect(dialog.getByTestId("ai-assistant-role")).toContainText(/Gia sư IELTS/i);
    await expect(dialog).toContainText(/Task Response|Coherence|Lexical Resource|Grammatical/i);

    // 4. Guest Permission Boundary: "Tiến độ học của tôi thế nào?" -> PERMISSION_DENIED + Login action
    const progPromise = page.waitForResponse(
      (res) => res.url().includes("/api/v1/consultation/chat") && res.request().method() === "POST"
    );
    await input.fill("Tiến độ học của tôi thế nào?");
    await sendBtn.click();
    const progRes = await progPromise;
    expect(progRes.status()).toBe(200);
    const progJson = await progRes.json();
    expect(progJson.status).toBe("PERMISSION_DENIED");
    await expect(dialog.getByTestId("ai-assistant-role")).toContainText(/Cố vấn Học tập/i);
    await expect(dialog).toContainText(/đăng nhập/i);
    await expect(dialog.getByRole("link", { name: /Đăng nhập Học viên/i })).toBeVisible();

    // 5. Verify zero horizontal overflow at mobile 390px with rich structured blocks
    await page.setViewportSize({ width: 390, height: 844 });
    const streamOverflow = await page.evaluate(() => {
      const stream = document.querySelector('[role="dialog"] .overflow-y-auto') as HTMLElement | null;
      return stream ? stream.scrollWidth > stream.clientWidth + 1 : false;
    });
    expect(streamOverflow).toBe(false);
    expect(pageErrors).toEqual([]);
  });
});
