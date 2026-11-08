import { test, expect } from "@playwright/test";

test.describe("Mobile CRO & UX Features (Sticky Bar, Bottom Nav, PromptPay Copy)", () => {
  // Test 1: Mobile Sticky Bottom Bar on Product Detail Page
  test("Feature 1: Product Detail renders thumb-zone Sticky Bottom Bar on mobile viewport", async ({ page }) => {
    // Set mobile viewport (iPhone 13 / 390x844)
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/products/demo-iphone");
    await page.waitForLoadState("networkidle");

    // The sticky action bar at bottom should be visible
    const stickyBar = page.locator("aside[aria-label='การสั่งซื้อด่วน']");
    await expect(stickyBar).toBeVisible();

    // Verify Sticky Bar contains: Price, Escrow assurance, Chat button, Orange CTA button
    await expect(stickyBar.locator("text=คุ้มครองด้วย Escrow")).toBeVisible();
    await expect(stickyBar.locator("a[aria-label='แช็ตคุยกับผู้ขาย']")).toBeVisible();
    
    const buyButton = stickyBar.locator("button:has-text('ซื้อทันที (Escrow)')");
    await expect(buyButton).toBeVisible();

    // Clicking buy navigates to checkout
    await buyButton.click();
    await page.waitForURL("**/checkout?productId=demo-iphone");
  });

  // Test 2: Checkout Page Upgrades (PromptPay Quick-Copy & Escrow Trust Signal)
  test("Feature 2: Checkout renders PromptPay quick-copy button & Escrow Guarantee Box", async ({ page, context }) => {
    await context.grantPermissions(["clipboard-read", "clipboard-write"]);
    await page.goto("/checkout?productId=demo-iphone");
    await page.waitForLoadState("networkidle");

    // Verify Escrow Trust Assurance Card
    await expect(page.locator("text=การันตีความปลอดภัยด้วย Escrow 100%")).toBeVisible();
    await expect(page.locator("text=ยอดเงินจะถูกพักไว้ที่ระบบกลางอย่างปลอดภัย")).toBeVisible();

    // Verify PromptPay quick-copy button
    const copyButton = page.locator("button:has-text('คัดลอก')").first();
    await expect(copyButton).toBeVisible();

    // Click copy button
    await copyButton.click();
    // Feedback changes to "คัดลอกแล้ว!"
    await expect(page.locator("text=คัดลอกแล้ว!").first()).toBeVisible();

    // Verify Orange Primary CTA button
    const submitBtn = page.locator("button[type='submit']");
    await expect(submitBtn).toBeVisible();
    await expect(submitBtn).toContainText("Confirm & Pay (Escrow)");
  });

  // Test 3: Mobile Bottom Navigation Bar (5 tabs)
  test("Feature 3: Mobile Bottom Navigation renders on mobile screens and navigates correctly", async ({ page }) => {
    await page.setViewportSize({ width: 390, height: 844 });
    await page.goto("/");
    await page.waitForLoadState("networkidle");

    const bottomNav = page.locator("nav[aria-label='เมนูหลักสำหรับมือถือ']");
    await expect(bottomNav).toBeVisible();

    // Check menu items
    await expect(bottomNav.locator("text=หน้าแรก")).toBeVisible();
    await expect(bottomNav.locator("text=แคตตาล็อก")).toBeVisible();
    await expect(bottomNav.locator("text=ลงขาย AI")).toBeVisible();
    await expect(bottomNav.locator("text=แช็ต/ดีล")).toBeVisible();
    await expect(bottomNav.locator("text=คำสั่งซื้อ")).toBeVisible();

    // Click "แคตตาล็อก" and verify navigation
    await bottomNav.locator("text=แคตตาล็อก").click();
    await page.waitForURL("**/browse");
    await expect(page.locator("text=Explore Second-Hand Marketplace").first()).toBeVisible();
  });
});

