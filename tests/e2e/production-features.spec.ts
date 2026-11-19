import { test, expect } from "@playwright/test";

test.describe("Production Completeness Features (Storage, KYC, Disputes, Payouts, Forgot Password, Notifications)", () => {
  test("1. Forgot Password page renders and password-reset API works", async ({ page, request }) => {
    await page.goto("http://localhost:3000/forgot-password");
    await expect(page.getByRole("heading", { name: "กู้คืนรหัสผ่าน" })).toBeVisible();

    const res = await request.post("http://localhost:8000/api/v1/auth/password-reset/request", {
      data: { email: "seller.somchai@example.com" },
    });
    expect(res.ok()).toBeTruthy();
  });

  test("2. Standalone image upload saves file and returns accessible URL", async ({ request }) => {
    const loginRes = await request.post("http://localhost:8000/api/v1/auth/login", {
      data: { email: "seller.somchai@example.com", password: "Password123!" },
    });
    const token = (await loginRes.json()).data.access_token;

    const imgResp = await request.get(
      "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=200&auto=format&fit=crop"
    );
    const buffer = await imgResp.body();

    const upRes = await request.post("http://localhost:8000/api/v1/products/upload-image", {
      headers: { Authorization: `Bearer ${token}` },
      multipart: {
        file: { name: "iphone_sample.jpg", mimeType: "image/jpeg", buffer },
      },
    });
    expect(upRes.ok()).toBeTruthy();
    const upJson = await upRes.json();
    expect(upJson.data.relative_url).toContain("/uploads/products/");
  });

  test("3. Payouts & Real Notifications APIs return live DB data for authenticated user", async ({
    request,
  }) => {
    const loginRes = await request.post("http://localhost:8000/api/v1/auth/login", {
      data: { email: "seller.somchai@example.com", password: "Password123!" },
    });
    const token = (await loginRes.json()).data.access_token;

    const payoutRes = await request.get("http://localhost:8000/api/v1/payouts/me", {
      headers: { Authorization: `Bearer ${token}` },
    });
    expect(payoutRes.ok()).toBeTruthy();
    const payoutJson = await payoutRes.json();
    expect(typeof payoutJson.data.net_withdrawable).toBe("number");

    const notifRes = await request.get("http://localhost:8000/api/v1/notifications/me", {
      headers: { Authorization: `Bearer ${token}` },
    });
    expect(notifRes.ok()).toBeTruthy();
    const notifJson = await notifRes.json();
    expect(Array.isArray(notifJson.data)).toBe(true);
  });

  test("4. Admin KYC & Disputes endpoints enforce ADMIN-only access", async ({ request }) => {
    const sellerLogin = await request.post("http://localhost:8000/api/v1/auth/login", {
      data: { email: "seller.somchai@example.com", password: "Password123!" },
    });
    const sellerToken = (await sellerLogin.json()).data.access_token;

    const forbiddenKyc = await request.get("http://localhost:8000/api/v1/admin/kyc-requests", {
      headers: { Authorization: `Bearer ${sellerToken}` },
    });
    expect(forbiddenKyc.status()).toBe(403);

    const forbiddenDisp = await request.get("http://localhost:8000/api/v1/admin/disputes", {
      headers: { Authorization: `Bearer ${sellerToken}` },
    });
    expect(forbiddenDisp.status()).toBe(403);

    const forbiddenPayouts = await request.get("http://localhost:8000/api/v1/admin/payouts", {
      headers: { Authorization: `Bearer ${sellerToken}` },
    });
    expect(forbiddenPayouts.status()).toBe(403);
  });

  test("5. Phone SMS OTP request & verification bind phone to user account", async ({
    request,
  }) => {
    const loginRes = await request.post("http://localhost:8000/api/v1/auth/login", {
      data: { email: "seller.somchai@example.com", password: "Password123!" },
    });
    const token = (await loginRes.json()).data.access_token;

    const reqOtp = await request.post("http://localhost:8000/api/v1/auth/phone-otp/request", {
      headers: { Authorization: `Bearer ${token}` },
      data: { phone: "0891234567" },
    });
    expect(reqOtp.ok()).toBeTruthy();
    const otpJson = await reqOtp.json();
    expect(otpJson.data.dev_otp).toHaveLength(6);

    const verOtp = await request.post("http://localhost:8000/api/v1/auth/phone-otp/verify", {
      headers: { Authorization: `Bearer ${token}` },
      data: { phone: "0891234567", otp: otpJson.data.dev_otp },
    });
    expect(verOtp.ok()).toBeTruthy();
    expect((await verOtp.json()).data.phone).toBe("0891234567");
  });

  test("6. Free Auto Bank Webhook rejects invalid secret (403) and parses exact THB amount", async ({
    request,
  }) => {
    const badRes = await request.post("http://localhost:8000/api/v1/payments/bank-webhook", {
      headers: { "x-webhook-secret": "wrong-secret" },
      data: { message: "เงินเข้าบัญชี 99,999.00 บาท" },
    });
    expect(badRes.status()).toBe(403);

    const okRes = await request.post("http://localhost:8000/api/v1/payments/bank-webhook", {
      headers: { "x-webhook-secret": "handtoyou-bank-webhook-secret" },
      data: { message: "เงินเข้าบัญชี 99,999.00 บาท จาก SCB" },
    });
    expect(okRes.ok()).toBeTruthy();
    const okJson = await okRes.json();
    expect(okJson.data.amount).toBe(99999);
  });
});
