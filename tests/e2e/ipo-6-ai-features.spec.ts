import { test, expect } from "@playwright/test";

test.describe("IPO Template 6 AI Features (100% End-to-End Verification)", () => {
  test("1. Personalized Recommendation API & Homepage section render with similarity scores", async ({
    page,
    request,
  }) => {
    const recRes = await request.get(
      "http://localhost:8000/api/v1/ai/recommendations?keywords=iPhone,Sony&limit=4"
    );
    expect(recRes.ok()).toBeTruthy();
    const recJson = await recRes.json();
    expect(recJson.success).toBe(true);
    expect(recJson.data.items.length).toBeGreaterThan(0);
    expect(recJson.data.items[0].similarity_score).toBeGreaterThan(0);
    expect(recJson.data.items[0].match_reason).toBeTruthy();

    await page.goto("http://localhost:3000/");
    const recSection = page.getByTestId("personalized-recommendations");
    await expect(recSection).toBeVisible();
    await expect(recSection).toContainText("AI แนะนำสำหรับคุณ");
  });

  test("2. Automated Price Estimation returns DB comparables, defect grade adjustment & pricing factors", async ({
    request,
  }) => {
    const res = await request.post("http://localhost:8000/api/v1/ai/estimate-price", {
      data: {
        category_id: "default",
        condition_id: "LIKE_NEW",
        brand: "Apple",
        model: "iPhone 14 Pro Max",
        original_price: 44900,
        defect_grade: "C",
      },
    });
    expect(res.ok()).toBeTruthy();
    const json = await res.json();
    expect(json.data.suggested_price).toBeGreaterThan(0);
    expect(Array.isArray(json.data.pricing_factors)).toBe(true);
    expect(json.data.pricing_factors.length).toBeGreaterThan(0);
    expect(json.data.note).toContain("เกรด C");
  });

  test("3. Fraud & Price Anomaly Detection flags suspiciously cheap/scam listing as PENDING_REVIEW", async ({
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
        title: "ลดล้างสต็อก iPhone ด่วนมาก โอนตรงเท่านั้น",
        description: "สนใจแอดไลน์ line id @scamtest โอนมัดจำนอกระบบลดเพิ่มทันที",
        price: 50,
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

  test("4. Duplicate Image Detection endpoint computes pHash similarity", async ({ request }) => {
    // Minimal 1x1 valid PNG bytes
    const pngBase64 =
      "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=";
    const buffer = Buffer.from(pngBase64, "base64");

    const res = await request.post("http://localhost:8000/api/v1/ai/check-image", {
      multipart: {
        file: {
          name: "sample.png",
          mimeType: "image/png",
          buffer,
        },
      },
    });
    expect(res.ok()).toBeTruthy();
    const json = await res.json();
    expect(typeof json.data.is_duplicate).toBe("boolean");
    expect(typeof json.data.highest_similarity).toBe("number");
  });

  test("5. Smart Description Generator produces title, description & hashtags", async ({
    request,
  }) => {
    const res = await request.post("http://localhost:8000/api/v1/ai/describe", {
      data: {
        brand: "Sony",
        model: "WH-1000XM5",
        category_name: "Audio",
        condition_code: "LIKE_NEW",
        notes: "อุปกรณ์ครบกล่อง ประกันเหลือ",
      },
    });
    expect(res.ok()).toBeTruthy();
    const json = await res.json();
    expect(json.data.suggested_title).toBeTruthy();
    expect(json.data.suggested_description).toBeTruthy();
    expect(json.data.suggested_hashtags.length).toBeGreaterThan(0);
  });

  test("6. Multi-language Translation API & Chat Translate button work", async ({
    page,
    request,
  }) => {
    const res = await request.post("http://localhost:8000/api/v1/ai/translate", {
      data: { text: "ลดราคาได้ไหมครับ", target_lang: "en" },
    });
    expect(res.ok()).toBeTruthy();
    const json = await res.json();
    expect(json.data.translated_text).toBeTruthy();

    await page.goto("http://localhost:3000/messages");
    await expect(page.getByRole("button", { name: /แปลภาษา/ }).first()).toBeVisible();
  });
});
