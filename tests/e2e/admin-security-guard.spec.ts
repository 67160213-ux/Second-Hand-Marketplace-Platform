import { test, expect } from "@playwright/test";

test.describe("Security & Admin Route Guard Flow", () => {
  test("should block unauthenticated visitors from accessing admin panel", async ({ page }) => {
    // Navigate directly to admin portal as unauthenticated visitor
    await page.goto("/admin");

    // Route guard check: should display 403 Access Restricted screen
    const restrictedHeader = page.locator("text=Access Restricted");
    await expect(restrictedHeader).toBeVisible({ timeout: 5000 });
    await expect(page.locator("text=This operational dashboard is restricted")).toBeVisible();
    await expect(page.locator("text=Sign In with Admin Account")).toBeVisible();
  });

  test("should require login before accessing Sell with AI (/sell) and unlock after seller login", async ({ page }) => {
    await page.goto("/sell");
    await page.waitForLoadState("networkidle");

    // Unauthenticated visitor sees Login Required gate screen
    await expect(page.locator("text=กรุณาเข้าสู่ระบบก่อนลงขายสินค้าด้วย AI")).toBeVisible({ timeout: 5000 });
    await expect(page.locator("a[href='/login?redirect=/sell']")).toBeVisible();

    // Clicking Quick Demo Seller Login unlocks the Create Product Listing form
    const quickLoginBtn = page.locator("button:has-text('เข้าสู่ระบบด้วยบัญชีผู้ขายตัวอย่าง')");
    await expect(quickLoginBtn).toBeVisible();
    await quickLoginBtn.click();

    await expect(page.locator("text=Create Product Listing")).toBeVisible({ timeout: 5000 });

    // Verify that the "Sign In" button in the Navbar disappears after signing in
    await expect(page.locator("header a[href='/login']")).toBeHidden();
    await expect(page.locator("header button:has-text('Sign Out')")).toBeVisible();
  });
});
