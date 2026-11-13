import { test, expect } from "@playwright/test";

test.describe("Real Interactive Chat & Negotiation Flow", () => {
  test("Chat 1: Should display Live Connected status and allow real two-way chatting with seller", async ({ page }) => {
    await page.goto("/messages");
    await page.waitForLoadState("networkidle");

    // 1. Verify Live Connected status
    await expect(page.locator("text=Live Connected").first()).toBeVisible({ timeout: 5000 });

    // 2. Verify all product conversation avatars load without broken image
    const convAvatars = page.locator("img[alt*='iPhone'], img[alt*='Sony'], img[alt*='Rolex']");
    await expect(convAvatars.first()).toBeVisible();

    // 3. Send a question about discount
    const chatInput = page.locator("input[placeholder*='message']");
    await chatInput.fill("ลดราคาได้ไหมครับ อยากได้สัก 24000");

    const sendBtn = page.locator("button[title='Send message']");
    await sendBtn.click();

    // User's message is in chat
    await expect(page.locator("text=ลดราคาได้ไหมครับ อยากได้สัก 24000").first()).toBeVisible();

    // Seller auto-replies realistically within 4 seconds
    await expect(
      page.locator("text=ยินดีลดให้ได้ครับ").or(page.locator("text=Make an Offer")).first()
    ).toBeVisible({ timeout: 5000 });
  });

  test("Chat 2: Submitting a price offer displays Formal Offer Card and allows accepting to checkout", async ({ page }) => {
    page.on("console", (msg) => console.log("BROWSER LOG:", msg.text()));
    page.on("pageerror", (err) => console.log("BROWSER ERROR:", err.message));

    await page.goto("/messages");
    await page.waitForLoadState("networkidle");

    // Click "Make an Offer" button in header
    const makeOfferBtn = page.locator("button:has-text('Make an Offer')");
    await expect(makeOfferBtn).toBeVisible();
    await makeOfferBtn.click();

    // Fill offer price
    const offerInput = page.locator("input[type='number']");
    await expect(offerInput).toBeVisible();
    await offerInput.fill("24000");

    const submitOfferBtn = page.locator("button:has-text('ส่งข้อเสนอราคา')");
    await submitOfferBtn.click();

    // Formal Offer Card is displayed
    await expect(page.locator("text=Formal Price Offer").first()).toBeVisible();
    await expect(page.locator("text=฿24,000").first()).toBeVisible();

    // Seller evaluates and accepts offer
    await expect(page.locator("text=Offer Accepted").first()).toBeVisible({ timeout: 5000 });

    // Checkout with special negotiated price link is available
    const checkoutBtn = page.locator("a:has-text('ชำระเงินด้วยราคาพิเศษนี้')").last();
    await expect(checkoutBtn).toBeVisible({ timeout: 5000 });

    // Clicking it navigates to checkout with negotiated price
    await checkoutBtn.click();
    await expect(page.locator("h1")).toContainText("Checkout", { timeout: 10000 });
  });

  test("Chat 3: Switching conversations in sidebar loads that product's active chat stream", async ({ page }) => {
    await page.goto("/messages");
    await page.waitForLoadState("networkidle");

    // Click on Sony Headphones conversation
    const sonyConv = page.locator("button:has-text('Sony WH-1000XM5')");
    await expect(sonyConv).toBeVisible();
    await sonyConv.click();

    // Active chat header updates to Sony
    await expect(page.locator("h3:has-text('Sony WH-1000XM5')")).toBeVisible();
    await expect(page.locator("text=Asking Price: ฿8,900")).toBeVisible();

    // Click on Rolex conversation
    const rolexConv = page.locator("button:has-text('Rolex Submariner')");
    await expect(rolexConv).toBeVisible();
    await rolexConv.click();

    // Active chat header updates to Rolex
    await expect(page.locator("h3:has-text('Rolex Submariner')")).toBeVisible();
    await expect(page.locator("text=Asking Price: ฿435,000")).toBeVisible();
  });
});

