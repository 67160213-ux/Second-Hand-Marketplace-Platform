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

  test("should display similar products by name/category and recommended items on product detail page", async ({ page }) => {
    await page.goto("/products/442b0523-2f44-462f-9b9e-ce74f226c074");
    await page.waitForLoadState("networkidle");

    // Verify main product title
    await expect(page.locator("h1")).toContainText("Apple iPhone 15 Pro");

    // Verify Similar & Same-Category section is visible
    await expect(page.locator("text=สินค้าที่คล้ายกันและในหมวดหมู่เดียวกัน")).toBeVisible();

    // Verify filter buttons exist and work
    const nameMatchBtn = page.locator("button:has-text('ชื่อ/รุ่นใกล้เคียงกัน')");
    const catMatchBtn = page.locator("button:has-text('ในหมวดเดียวกัน')");
    await expect(nameMatchBtn).toBeVisible();
    await expect(catMatchBtn).toBeVisible();

    // Verify similar iPhone/Apple items are recommended
    await expect(
      page.locator("text=Apple iPhone 14 Pro Max").or(page.locator("text=Apple iPad")).first()
    ).toBeVisible({ timeout: 5000 });

    // Click filter tabs
    await nameMatchBtn.click();
    await expect(page.locator("text=ชื่อ/รุ่นใกล้เคียงกัน").first()).toBeVisible();

    await catMatchBtn.click();
    const similarCards = page.locator("section[aria-label='สินค้าที่คล้ายกันและอยู่ในหมวดเดียวกัน'] a[href^='/products/']");
    expect(await similarCards.count()).toBeGreaterThan(0);

    // Verify Recommended For You section is visible
    await expect(page.locator("text=สินค้าแนะนำที่คุณอาจสนใจ (Recommended For You)")).toBeVisible();
  });
});
