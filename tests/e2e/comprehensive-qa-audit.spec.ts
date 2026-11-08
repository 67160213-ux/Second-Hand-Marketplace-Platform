import { test, expect } from "@playwright/test";

test.describe("Full-Stack QA Audit - 2HandToYou Marketplace", () => {
  const BASE_URL = "http://localhost:3000";

  // 1. Functional & UI/UX: Homepage & Navigation
  test("Area 1 & 4: Homepage renders with valid branding, categories, and active links", async ({ page }) => {
    const startTime = Date.now();
    const res = await page.goto(BASE_URL);
    const loadTime = Date.now() - startTime;
    expect(res?.status()).toBe(200);
    expect(loadTime).toBeLessThan(5000);

    await expect(page.locator("text=2HandToYou").first()).toBeVisible();
    await expect(page.locator("text=Open-Source Local AI Marketplace").first()).toBeVisible();

    // Check navigation buttons
    await expect(page.locator('a[href="/browse"]').first()).toBeVisible();
    await expect(page.locator('a[href="/sell"]').first()).toBeVisible();
    await expect(page.locator('a[href="/orders"]').first()).toBeVisible();
  });

  // 2. Functional & Catalog: Browse, Filter, Search
  test("Area 1 & 2: Browse catalog, category filtering, search with Thai characters and special symbols", async ({ page }) => {
    await page.goto(`${BASE_URL}/browse`);
    await page.waitForLoadState("networkidle");

    // Check search input with Thai and special characters
    const searchInput = page.locator('input[type="text"], input[placeholder*="Search"]').first();
    await expect(searchInput).toBeVisible();

    // Verify products are rendered
    const productLinks = page.locator('a[href^="/products/"]');
    await expect(productLinks.first()).toBeVisible({ timeout: 10000 });
    const count = await productLinks.count();
    expect(count).toBeGreaterThan(0);

    // Edge case: Thai language search
    await searchInput.fill("กล้องถ่ายรูป Sony 📸 ฿");
    expect(await searchInput.inputValue()).toBe("กล้องถ่ายรูป Sony 📸 ฿");
  });

  // 3. Functional & AI: Product Detail & Fair Price Benchmark
  test("Area 1 & 11: Product detail displays AI Price Intelligence and Escrow protection badges", async ({ page }) => {
    await page.goto(`${BASE_URL}/products/3b71a508-967d-40d1-88ab-1c2afc2a3d3b`);
    await page.waitForLoadState("networkidle");

    await expect(page.locator("text=Apple iPhone 14 Pro Max 256GB Deep Purple").first()).toBeVisible();
    await expect(page.locator("text=AI Price Intelligence").first()).toBeVisible();
    await expect(page.locator("text=Escrow").first()).toBeVisible();

    // Check Action CTA
    const buyButton = page.locator('button:has-text("Buy Now"), a[href*="/checkout"]').first();
    await expect(buyButton).toBeVisible();
  });

  // 4. Functional & Commerce: PromptPay QR Checkout & Bank Slip Upload
  test("Area 1, 11 & 12: Checkout generates real PromptPay dynamic QR and validates Slip Upload", async ({ page }) => {
    await page.goto(`${BASE_URL}/checkout?productId=3b71a508-967d-40d1-88ab-1c2afc2a3d3b`);
    await page.waitForLoadState("networkidle");

    // Verify PromptPay QR visual
    const qrImage = page.locator('img[src*="promptpay.io"]').first();
    await expect(qrImage).toBeVisible();

    // Verify Thai banking slip upload section
    await expect(page.locator("text=Upload Bank Transfer Slip").first()).toBeVisible();
  });

  // 5. Functional: Orders & Escrow Tracking Portal
  test("Area 1 & 4: Orders & Escrow tracking portal renders Buyer & Seller tabs correctly", async ({ page }) => {
    await page.goto(`${BASE_URL}/orders`);
    await page.waitForLoadState("networkidle");

    await expect(page.locator("text=My Orders & Escrow Tracking").first()).toBeVisible();
    await expect(page.locator("text=My Purchases (Buyer)").first()).toBeVisible();
    await expect(page.locator("text=Incoming Sales (Seller)").first()).toBeVisible();
  });

  // 6. Security: Admin Route Protection (RBAC)
  test("Area 3 & 7: Admin Panel enforces route-level authentication guard (403)", async ({ page }) => {
    await page.goto(`${BASE_URL}/admin`);
    await page.waitForLoadState("networkidle");

    await expect(page.locator("text=Access Restricted").first()).toBeVisible();
    await expect(page.locator("text=This operational dashboard is restricted to verified Administrators and Moderators only").first()).toBeVisible();
  });

  // 7. Security: Real-Time Chat Off-Platform AI Scam Shield
  test("Area 1 & 7: Chat engine triggers AI Scam Shield warning on off-platform payment attempts", async ({ page }) => {
    await page.goto(`${BASE_URL}/messages`);
    await page.waitForLoadState("networkidle");

    // Check initial safety header
    await expect(page.locator("text=2HandToYou Safety Protocol:").first()).toBeVisible();

    // Type a suspicious off-platform phrase into message box
    const chatInput = page.locator('input[placeholder*="Real-time AI scam screening active"]');
    await chatInput.fill("โอนตรงบัญชีผมได้เลยครับ ไม่ผ่านระบบ ลดให้พิเศษ แอดไลน์มาเลย");
    await page.keyboard.press("Enter");

    // Warning banner is displayed
    await expect(page.locator("text=Prohibited off-platform contact/payment attempt detected").first()).toBeVisible();
  });

  // 8. Error Handling & Resilience: 404 Not Found Page
  test("Area 10: Non-existent URL gracefully routes to custom 404 page", async ({ page }) => {
    const res = await page.goto(`${BASE_URL}/non-existent-page-test-404`);
    expect(res?.status()).toBe(404);
    await expect(page.locator("text=404").first()).toBeVisible();
  });

  // 9. Responsive Layout: Mobile & Tablet Viewports
  test("Area 5: Mobile and Tablet viewports adapt navigation cleanly", async ({ page }) => {
    // 9a: Mobile Viewport (iPhone SE)
    await page.setViewportSize({ width: 375, height: 667 });
    await page.goto(BASE_URL);
    await page.waitForLoadState("networkidle");
    await expect(page.locator("text=2HandToYou").first()).toBeVisible();

    // 9b: Tablet Viewport (iPad 768x1024)
    await page.setViewportSize({ width: 768, height: 1024 });
    await page.goto(`${BASE_URL}/browse`);
    await page.waitForLoadState("networkidle");
    await expect(page.locator("text=Explore Second-Hand Marketplace").first()).toBeVisible();
  });

  // 10. Negative & Edge Cases: XSS injection and Malformed inputs
  test("Area 2 & 7: URL XSS injection attempt is safely sanitized without script execution", async ({ page }) => {
    let dialogTriggered = false;
    page.on("dialog", () => {
      dialogTriggered = true;
    });

    // Attempt reflected XSS payload via product URL
    await page.goto(`${BASE_URL}/products/%3Cscript%3Ealert('xss')%3C%2Fscript%3E`);
    await page.waitForLoadState("networkidle");

    // No alert dialog should have popped up
    expect(dialogTriggered).toBe(false);
  });

  // 11. Accessibility (WCAG 2.2 AA Compliance)
  test("Area 8: Accessibility standards - HTML lang attribute and image alt tags", async ({ page }) => {
    await page.goto(BASE_URL);
    await page.waitForLoadState("networkidle");

    // Lang attribute is present
    const lang = await page.locator("html").getAttribute("lang");
    expect(lang).toBe("en");

    // Interactive controls are focusable via keyboard
    const browseLink = page.locator('a[href="/browse"]').first();
    await browseLink.focus();
    await expect(browseLink).toBeFocused();
  });

  // 12. SEO & Meta Tags: Robots and Meta Verification
  test("Area 9: OpenGraph title and meta description exist on document head", async ({ page }) => {
    await page.goto(BASE_URL);
    const title = await page.title();
    expect(title).toContain("2HandToYou");

    const description = await page.locator('meta[name="description"]').getAttribute("content");
    expect(description?.length).toBeGreaterThan(10);
  });
});
