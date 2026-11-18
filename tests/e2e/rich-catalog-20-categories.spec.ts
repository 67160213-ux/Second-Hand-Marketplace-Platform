import { test, expect } from "@playwright/test";

test.describe("Rich Marketplace Catalog (20+ Categories & 100+ Products)", () => {
  test("should have at least 20 categories and at least 100 active products loaded", async ({ page }) => {
    await page.goto("/browse");
    await page.waitForLoadState("networkidle");

    // 1. Verify Category Section
    await expect(page.locator("text=หมวดหมู่สินค้า").first()).toBeVisible({ timeout: 10000 });
    
    // Toggle expand categories to see all 24 categories
    const expandBtn = page.locator("button:has-text('ดูครบทั้ง')");
    if (await expandBtn.isVisible()) {
      await expandBtn.click();
    }

    // Verify at least 20 category buttons are rendered
    const categoryButtons = page.locator("button:has-text('(')");
    const catCount = await categoryButtons.count();
    expect(catCount).toBeGreaterThanOrEqual(20);

    // 2. Verify at least 100 product cards are rendered
    const productCards = page.locator("a[href^='/products/']");
    await expect(productCards.first()).toBeVisible({ timeout: 10000 });
    const productCount = await productCards.count();
    expect(productCount).toBeGreaterThanOrEqual(100);

    // 3. Verify total count indicator in UI
    await expect(page.locator("text=พบสินค้า").first()).toBeVisible();
    await expect(page.locator(`strong:has-text('${productCount}')`).first()).toBeVisible();

    // 4. Verify no broken image placeholder exists
    const images = page.locator("a[href^='/products/'] img");
    const imgCount = await images.count();
    expect(imgCount).toBeGreaterThanOrEqual(100);
    
    // Check that primary items have valid src
    for (let i = 0; i < Math.min(imgCount, 15); i++) {
      const src = await images.nth(i).getAttribute("src");
      expect(src).toBeTruthy();
      expect(src).not.toContain("camera_sample.png");
    }
  });

  test("should accurately filter products when selecting specific category", async ({ page }) => {
    await page.goto("/browse");
    await page.waitForLoadState("networkidle");

    // Click on "Cameras & Photography" category
    const cameraCatBtn = page.locator("button:has-text('Cameras & Photography')").first();
    await expect(cameraCatBtn).toBeVisible();
    await cameraCatBtn.click();

    // Products filter down to camera items
    await expect(page.locator("a[href^='/products/']").first()).toBeVisible({ timeout: 5000 });
    const filteredCount = await page.locator("a[href^='/products/']").count();
    expect(filteredCount).toBeGreaterThan(0);
    expect(filteredCount).toBeLessThan(50);

    // Camera product titles should be visible
    await expect(page.locator("text=Sony A7 IV").or(page.locator("text=Fujifilm X-T4")).first()).toBeVisible();

    // Click "All Categories" to restore full 100+ items
    const allCatBtn = page.locator("button:has-text('All Categories')").first();
    await allCatBtn.click();
    await expect(page.locator("text=พบสินค้า 121 รายการ").or(page.locator("text=121")).first()).toBeVisible({ timeout: 5000 });
    const restoredCount = await page.locator("a[href^='/products/']").count();
    expect(restoredCount).toBeGreaterThanOrEqual(100);
  });
});

