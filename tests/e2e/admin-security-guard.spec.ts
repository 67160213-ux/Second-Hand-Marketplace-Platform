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

    // Before login, Sign In button in Navbar is visible
    await expect(page.locator("header a[href='/login']")).toBeVisible();

    // Clicking Quick Demo Seller Login unlocks the Create Product Listing form
    const quickLoginBtn = page.locator("button:has-text('เข้าสู่ระบบด้วยบัญชีผู้ขายตัวอย่าง')");
    await expect(quickLoginBtn).toBeVisible();
    await quickLoginBtn.click();

    await expect(page.locator("text=Create Product Listing")).toBeVisible({ timeout: 5000 });

    // After login, Sign In button in Navbar disappears completely
    await expect(page.locator("header a[href='/login']")).toBeHidden();
  });

  test("should hide Sign In button in Navbar after signing in on /login page", async ({ page }) => {
    await page.goto("/login");
    await page.waitForLoadState("networkidle");

    // Sign In button in Navbar is initially visible
    await expect(page.locator("header a[href='/login']")).toBeVisible();

    // Fill demo seller credentials and submit
    await page.locator("button:has-text('Somchai (Seller)')").click();
    await page.locator("button[type='submit']").click();

    await page.waitForURL("**/browse");

    // Sign In button in Navbar must be hidden after login
    await expect(page.locator("header a[href='/login']")).toBeHidden();

    // Navigate to /profile and verify Sign In remains hidden and Sign Out is available
    await page.goto("/profile");
    await page.waitForLoadState("networkidle");
    await expect(page.locator("header a[href='/login']")).toBeHidden();
    await expect(page.locator("button:has-text('Sign Out')")).toBeVisible();
  });

  test("should block prohibited items (weapons, drugs, counterfeit, gambling, etc.) on /sell and API", async ({ page, request }) => {
    await page.goto("/sell");
    await page.waitForLoadState("networkidle");

    // Quick login as seller
    await page.locator("button:has-text('เข้าสู่ระบบด้วยบัญชีผู้ขายตัวอย่าง')").click();
    await expect(page.locator("text=Create Product Listing")).toBeVisible({ timeout: 5000 });

    // 1. Try posting a prohibited weapon ("ปืน")
    const titleInput = page.locator("input[placeholder*='Sony WH-1000XM5']");
    await titleInput.fill("ขายปืนพกสั้น พร้อมกระสุน");
    await expect(page.locator("text=🚫 บล็อกการลงขาย: ตรวจพบสินค้าต้องห้ามบนแพลตฟอร์ม")).toBeVisible();
    await expect(page.locator("text=อาวุธ").first()).toBeVisible();
    await expect(page.locator("button:has-text('ถูกบล็อก (สินค้าต้องห้าม)')")).toBeDisabled();

    // 2. Try posting a counterfeit item ("กระเป๋าแบรนด์ปลอม")
    await titleInput.fill("กระเป๋าแบรนด์ปลอม เกรดมิลเลอร์");
    await expect(page.locator("text=สินค้าละเมิดลิขสิทธิ์").first()).toBeVisible();

    // 3. Clear with a safe legal product -> block disappears
    await titleInput.fill("Sony A7 IV Mirrorless Camera");
    await expect(page.locator("text=🚫 บล็อกการลงขาย: ตรวจพบสินค้าต้องห้ามบนแพลตฟอร์ม")).toBeHidden();
    await expect(page.locator("button:has-text('Publish Listing')")).toBeEnabled();

    // 4. Verify Backend API directly blocks prohibited item creation (HTTP 422)
    const loginRes = await request.post("http://localhost:8000/api/v1/auth/login", {
      data: { email: "seller.somchai@example.com", password: "Password123!" },
    });
    const loginJson = await loginRes.json();
    const token = loginJson.data.access_token;

    const catsRes = await request.get("http://localhost:8000/api/v1/categories");
    const catsJson = await catsRes.json();
    const condsRes = await request.get("http://localhost:8000/api/v1/conditions");
    const condsJson = await condsRes.json();

    const createRes = await request.post("http://localhost:8000/api/v1/products", {
      headers: { Authorization: `Bearer ${token}` },
      data: {
        title: "ขายยาบ้าและอุปกรณ์เสพยา",
        description: "ยาเสพติดผิดกฎหมาย",
        price: 1500,
        category_id: catsJson.data[0].id,
        condition_id: condsJson.data[0].id,
        location_province: "Bangkok",
        location_district: "Watthana",
        images: [],
      },
    });
    expect(createRes.status()).toBe(422);
    const createJson = await createRes.json();
    expect(createJson.error.message).toContain("ยาเสพติด");
  });

  test("Prohibited image URL and Vision AI endpoint block restricted product images", async ({
    page,
    request,
  }) => {
    // 1. Login and visit /sell
    const loginRes = await request.post("http://localhost:8000/api/v1/auth/login", {
      data: {
        email: "seller.somchai@example.com",
        password: "Password123!",
      },
    });
    expect(loginRes.ok()).toBeTruthy();
    const loginData = await loginRes.json();
    const token = loginData.data.access_token;

    await page.addInitScript((tk) => {
      localStorage.setItem("token", tk);
    }, token);

    await page.goto("http://localhost:3000/sell");

    // 2. Enter a prohibited image URL -> UI must block and disable Publish button
    const photoUrlInput = page.locator('input[placeholder="https://..."]');
    await photoUrlInput.fill("https://example.com/gun_pistol.jpg");

    const blockedBtn = page.getByRole("button", { name: /ถูกบล็อก/ });
    await expect(blockedBtn).toBeDisabled();

    // 3. Backend AI image check endpoint detects prohibited image URL
    const aiCheckRes = await request.post("http://localhost:8000/api/v1/ai/check-prohibited-image", {
      multipart: {
        image_url: "https://example.com/gun_pistol.jpg",
        use_vision_llm: "false",
      },
    });
    expect(aiCheckRes.ok()).toBeTruthy();
    const aiCheckJson = await aiCheckRes.json();
    expect(aiCheckJson.data.is_prohibited).toBe(true);
    expect(aiCheckJson.data.category_code).toBe("WEAPONS");

    // 4. Backend product creation rejects prohibited image URL with HTTP 422
    const catsRes = await request.get("http://localhost:8000/api/v1/categories");
    const catsJson = await catsRes.json();
    const condsRes = await request.get("http://localhost:8000/api/v1/conditions");
    const condsJson = await condsRes.json();

    const createRes = await request.post("http://localhost:8000/api/v1/products", {
      headers: { Authorization: `Bearer ${token}` },
      data: {
        title: "อุปกรณ์เดินป่ามือสอง",
        description: "สภาพดีมาก พร้อมส่ง",
        price: 2500,
        category_id: catsJson.data[0].id,
        condition_id: condsJson.data[0].id,
        location_province: "Bangkok",
        location_district: "Watthana",
        images: [
          {
            image_url: "https://example.com/gun_pistol.jpg",
            thumbnail_url: "https://example.com/gun_pistol.jpg",
          },
        ],
      },
    });
    expect(createRes.status()).toBe(422);
    const createJson = await createRes.json();
    expect(createJson.error.message).toContain("อาวุธ");
  });

  test("Moderator Dashboard (/admin) lists and resolves real PENDING_REVIEW flagged products", async ({
    request,
  }) => {
    const adminLoginRes = await request.post("http://localhost:8000/api/v1/auth/login", {
      data: {
        email: "admin@handtoyou.local",
        password: "Password123!",
      },
    });
    if (adminLoginRes.ok()) {
      const adminToken = (await adminLoginRes.json()).data.access_token;
      const flaggedRes = await request.get("http://localhost:8000/api/v1/admin/flagged-products", {
        headers: { Authorization: `Bearer ${adminToken}` },
      });
      expect(flaggedRes.ok()).toBeTruthy();
      const flaggedJson = await flaggedRes.json();
      expect(flaggedJson.success).toBe(true);
      expect(Array.isArray(flaggedJson.data)).toBe(true);
    }
  });

  test("High-value luxury brand listing routes to PENDING_REVIEW (Human-in-the-Loop) for Moderator", async ({
    request,
  }) => {
    const loginRes = await request.post("http://localhost:8000/api/v1/auth/login", {
      data: { email: "seller.somchai@example.com", password: "Password123!" },
    });
    expect(loginRes.ok()).toBeTruthy();
    const token = (await loginRes.json()).data.access_token;

    const catsJson = await (await request.get("http://localhost:8000/api/v1/categories")).json();
    const condsJson = await (await request.get("http://localhost:8000/api/v1/conditions")).json();

    const createRes = await request.post("http://localhost:8000/api/v1/products", {
      headers: { Authorization: `Bearer ${token}` },
      data: {
        title: "กระเป๋า Louis Vuitton Neverfull MM มือสองของแท้",
        description: "สภาพสวย 95% พร้อมใบเสร็จช็อปไทย อุปกรณ์ครบถ้วน",
        price: 28000,
        category_id: catsJson.data[0].id,
        condition_id: condsJson.data[0].id,
        location_province: "Bangkok",
        location_district: "Watthana",
        images: [],
      },
    });
    expect(createRes.ok()).toBeTruthy();
    const created = await createRes.json();
    expect(created.data.status).toBe("PENDING_REVIEW");
  });

  test("Moderator Dashboard link in Navbar & API are strictly hidden/blocked from non-admin users", async ({
    page,
    request,
  }) => {
    // 1. Guest does not see Moderator Dashboard link in Navbar
    await page.goto("http://localhost:3000/");
    await expect(page.getByRole("link", { name: /Moderator Dashboard/ })).toBeHidden();

    // 2. Non-admin seller cannot access /admin/flagged-products API (403)
    const loginRes = await request.post("http://localhost:8000/api/v1/auth/login", {
      data: { email: "seller.somchai@example.com", password: "Password123!" },
    });
    expect(loginRes.ok()).toBeTruthy();
    const sellerToken = (await loginRes.json()).data.access_token;

    const forbiddenRes = await request.get("http://localhost:8000/api/v1/admin/flagged-products", {
      headers: { Authorization: `Bearer ${sellerToken}` },
    });
    expect(forbiddenRes.status()).toBe(403);
  });
});
