import { test, expect } from "@playwright/test";

test.describe("Real Search System Flow (Home, Autocomplete, Browse, Query URL)", () => {
  // Test 1: Homepage Search Bar & Live Autocomplete
  test("Search 1: Homepage search input shows live autocomplete preview and navigates on Enter", async ({ page }) => {
    await page.goto("/");
    await page.waitForLoadState("networkidle");

    const searchInput = page.locator("input[placeholder*='What are you looking for today']");
    await expect(searchInput).toBeVisible();

    // Type "Sony" to trigger live matching dropdown
    await searchInput.fill("Sony");
    
    // Live matching dropdown appears
    const autocompleteDropdown = page.locator("text=ผลการค้นหาแบบสด (Live Matching)");
    await expect(autocompleteDropdown).toBeVisible({ timeout: 5000 });

    // Live preview contains matching items
    await expect(page.locator("text=Sony A7 IV").first()).toBeVisible();

    // Press Enter to perform full search
    await searchInput.press("Enter");
    await page.waitForURL("**/browse?q=Sony");

    // On browse page, verify search badge and matching product
    await expect(page.locator("text=ผลการค้นหาสำหรับ:").first()).toBeVisible();
    await expect(page.locator("text=Sony").first()).toBeVisible();
  });

  // Test 2: Popular Search Pills (Chips) on Homepage
  test("Search 2: Clicking popular search pill navigates to browse page with matching query", async ({ page }) => {
    await page.goto("/");
    await page.waitForLoadState("networkidle");

    // Click "Rolex" pill
    const rolexPill = page.locator("button:has-text('Rolex')");
    await expect(rolexPill).toBeVisible();
    await rolexPill.click();

    await page.waitForURL("**/browse?q=Rolex");

    // Verify Rolex product is displayed
    await expect(page.locator("text=Rolex Submariner Date").first()).toBeVisible();
    await expect(page.locator("text=฿435,000").first()).toBeVisible();
  });

  // Test 3: Search within Browse Catalog Page with Real-Time Filter & Clear
  test("Search 3: Browse page search input filters listings and supports clearing", async ({ page }) => {
    await page.goto("/browse");
    await page.waitForLoadState("networkidle");

    // Verify all initial products are listed
    const browseSearchInput = page.locator("input[placeholder*='Search products']");
    await expect(browseSearchInput).toBeVisible();

    // Search for "iPhone"
    await browseSearchInput.fill("iPhone");
    await expect(page.locator("text=Apple iPhone 14 Pro Max").first()).toBeVisible();

    // Clear search using the X button
    const clearBtn = page.locator("button[title='Clear search']");
    await expect(clearBtn).toBeVisible();
    await clearBtn.click();

    // Verify query is cleared and all products return
    await expect(browseSearchInput).toHaveValue("");
  });

  // Test 4: Empty Search State & Recovery
  test("Search 4: Unmatched query shows clear suggestions and recovery button", async ({ page }) => {
    await page.goto("/browse?q=nonexistentitem12345678");
    await page.waitForLoadState("networkidle");

    // Empty state is rendered
    await expect(page.locator("text=ไม่พบสินค้าที่ตรงกับคำค้นหา")).toBeVisible();
    
    // Click recovery button to reset
    const resetBtn = page.locator("button:has-text('ล้างตัวกรองและดูสินค้าทั้งหมด')");
    await expect(resetBtn).toBeVisible();
    await resetBtn.click();

    // Products reappear
    await expect(page.locator("text=Sony A7 IV").first()).toBeVisible();
  });
});

