import { test, expect } from "@playwright/test";

test.describe("Marketplace Browse & Catalog Flow", () => {
  test("should display marketplace navigation, search, and category taxonomy", async ({ page }) => {
    await page.goto("/browse");

    // Header & Brand Check
    await expect(page.locator("header")).toBeVisible();
    await expect(page.locator("text=SecondSense").or(page.locator("text=2HandToYou")).first()).toBeVisible();

    // Check Search bar and Filter Controls
    const searchInput = page.locator('input[placeholder*="Search"]').first();
    await expect(searchInput).toBeVisible();

    // Check Category Pills / Badges
    await expect(page.locator("text=All Categories")).toBeVisible();

    // Verify Product Listing Grid
    const firstProduct = page.locator("article, a[href*='/products/']").first();
    await expect(firstProduct).toBeVisible({ timeout: 10000 });
    const productCards = page.locator("article, a[href*='/products/']");
    const count = await productCards.count();
    expect(count).toBeGreaterThan(0);
  });

  test("should allow navigating to product detail and inspect AI Price Benchmark", async ({ page }) => {
    await page.goto("/browse");

    // Click on the first product
    const firstProduct = page.locator("a[href*='/products/']").first();
    await firstProduct.click();

    // Verify Product Detail Page
    await expect(page.locator("h1")).toBeVisible();
    await expect(page.locator("text=฿").first()).toBeVisible();

    // Check AI Price & Condition Benchmark elements
    const aiInsightBadge = page.locator("text=AI Price Intelligence").or(page.locator("text=Escrow Protected"));
    await expect(aiInsightBadge.first()).toBeVisible();
  });
});
