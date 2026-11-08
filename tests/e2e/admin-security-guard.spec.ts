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
});
