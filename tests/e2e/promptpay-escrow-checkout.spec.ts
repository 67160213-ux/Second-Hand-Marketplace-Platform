import { test, expect } from "@playwright/test";

test.describe("PromptPay.io & Escrow Checkout E2E Flow", () => {
  test("should render real promptpay.io dynamic QR code and allow bank slip verification", async ({ page }) => {
    // Navigate to checkout with a demo product
    await page.goto("/checkout?productId=demo-iphone");

    // Verify Checkout heading
    await expect(page.locator("h1")).toContainText("Checkout");

    // Select PromptPay QR payment method
    const promptPayOption = page.locator("button:has-text('PromptPay QR')");
    await expect(promptPayOption).toBeVisible();
    await promptPayOption.click();

    // Verify promptpay.io QR Image is rendered with live URL
    const qrImage = page.locator("img[alt*='PromptPay QR']");
    await expect(qrImage).toBeVisible();

    const qrSrc = await qrImage.getAttribute("src");
    expect(qrSrc).toContain("https://promptpay.io/");
    expect(qrSrc).toMatch(/\.png$/);

    // Verify beneficiary and PromptPay account ID
    await expect(page.locator("text=2HandToYou Escrow Trust")).toBeVisible();
    await expect(page.locator("text=0812345678")).toBeVisible();

    // Verify Bank Transfer Slip upload elements
    await expect(page.locator("text=Upload Bank Transfer Slip")).toBeVisible();
    const bankSelect = page.locator("select");
    await expect(bankSelect).toBeVisible();
    await bankSelect.selectOption("KBANK");

    // Submit Escrow Order
    const submitBtn = page.locator("button[type='submit']");
    await expect(submitBtn).toBeVisible();
    await submitBtn.click();

    // Verify Escrow Success Screen
    await expect(page.locator("h1")).toContainText("Escrow Payment Successful", { timeout: 10000 });
    await expect(page.locator("text=Order Number:")).toBeVisible();
    await expect(page.locator("text=Total Paid:")).toBeVisible();
    await expect(page.locator("text=2HandToYou Escrow")).toBeVisible();
  });
});

