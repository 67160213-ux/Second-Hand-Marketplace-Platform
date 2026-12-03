import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_wishlist_cart_and_checkout_pipeline(client: AsyncClient):
    # 1. Register Seller & Buyer
    seller_data = {
        "email": "seller.mac@example.com",
        "password": "Password123!",
        "display_name": "Mac Shop",
        "pdpa_consent": True,
    }
    buyer_data = {
        "email": "buyer.student@example.com",
        "password": "Password123!",
        "display_name": "Student Buyer",
        "pdpa_consent": True,
    }
    res_seller = await client.post("/api/v1/auth/register", json=seller_data)
    seller_token = res_seller.json()["data"]["access_token"]

    res_buyer = await client.post("/api/v1/auth/register", json=buyer_data)
    buyer_token = res_buyer.json()["data"]["access_token"]

    seller_headers = {"Authorization": f"Bearer {seller_token}"}
    buyer_headers = {"Authorization": f"Bearer {buyer_token}"}

    # 2. Get category & condition
    cat_id = (await client.get("/api/v1/categories")).json()["data"][0]["id"]
    cond_id = (await client.get("/api/v1/conditions")).json()["data"][0]["id"]

    # 3. Seller creates product
    prod_data = {
        "title": "MacBook Air M2 8GB 256GB Starlight",
        "description": "Mint condition MacBook Air M2, cycle count 35, complete box.",
        "price": 28500.0,
        "original_price": 34900.0,
        "category_id": cat_id,
        "condition_id": cond_id,
        "location_province": "Bangkok",
        "location_district": "Bang Rak",
        "is_negotiable": True,
        "images": [{"image_url": "https://example.com/macbook.jpg", "thumbnail_url": "https://example.com/macbook-thumb.jpg"}],
    }
    prod_res = await client.post("/api/v1/products", json=prod_data, headers=seller_headers)
    assert prod_res.status_code == 201
    prod_id = prod_res.json()["data"]["id"]

    # 4. Buyer adds product to Wishlist
    w_add = await client.post(f"/api/v1/wishlist/{prod_id}", headers=buyer_headers)
    assert w_add.status_code == 201

    w_list = await client.get("/api/v1/wishlist", headers=buyer_headers)
    assert w_list.status_code == 200
    assert len(w_list.json()["data"]) == 1
    assert w_list.json()["data"][0]["product_id"] == prod_id

    # 5. Buyer adds product to Cart
    c_add = await client.post("/api/v1/cart/items", json={"product_id": prod_id}, headers=buyer_headers)
    assert c_add.status_code == 201

    c_list = await client.get("/api/v1/cart", headers=buyer_headers)
    assert c_list.status_code == 200
    cart_data = c_list.json()["data"]
    assert len(cart_data["items"]) == 1
    assert cart_data["total_amount"] == 28500.0

    # 6. Checkout Order Creation
    order_payload = {
        "product_id": prod_id,
        "payment_provider": "MOCK_SANDBOX",
        "shipping_address": {
            "recipient_name": "Somchai Jaidee",
            "phone_number": "0812345678",
            "street_address": "123 Rama IV Rd",
            "district": "Bang Rak",
            "province": "Bangkok",
            "postal_code": "10500",
        },
    }
    order_res = await client.post("/api/v1/orders", json=order_payload, headers=buyer_headers)
    assert order_res.status_code == 201, order_res.text
    order_data = order_res.json()["data"]
    assert order_data["order_number"].startswith("ORD-")
    assert order_data["total_amount"] == 28500.0 + 50.0  # subtotal + 50 shipping
    assert order_data["status"] == "PENDING_PAYMENT"
    assert order_data["payment"]["status"] == "INITIALIZED"

    # Verify product is now RESERVED
    prod_check = await client.get(f"/api/v1/products/{prod_id}")
    assert prod_check.json()["data"]["status"] == "RESERVED"


@pytest.mark.asyncio
async def test_order_rejects_unapproved_offered_price_tampering(client: AsyncClient):
    """Security Test SEC-01: Verify that buyer cannot submit arbitrary offered_price without accepted offer."""
    # Register seller & buyer
    seller_res = await client.post(
        "/api/v1/auth/register",
        json={"email": "seller.tamper@example.com", "password": "Password123!", "display_name": "Seller", "pdpa_consent": True},
    )
    seller_token = seller_res.json()["data"]["access_token"]
    seller_headers = {"Authorization": f"Bearer {seller_token}"}

    buyer_res = await client.post(
        "/api/v1/auth/register",
        json={"email": "buyer.tamper@example.com", "password": "Password123!", "display_name": "Buyer", "pdpa_consent": True},
    )
    buyer_token = buyer_res.json()["data"]["access_token"]
    buyer_headers = {"Authorization": f"Bearer {buyer_token}"}

    cat_id = (await client.get("/api/v1/categories")).json()["data"][0]["id"]
    cond_id = (await client.get("/api/v1/conditions")).json()["data"][0]["id"]

    prod_res = await client.post(
        "/api/v1/products",
        json={
            "title": "Luxury Watch",
            "description": "Mint condition",
            "price": 50000.0,
            "category_id": cat_id,
            "condition_id": cond_id,
            "location_province": "Bangkok",
            "location_district": "Pathum Wan",
        },
        headers=seller_headers,
    )
    prod_id = prod_res.json()["data"]["id"]

    # Malicious buyer attempts to checkout with offered_price: 1.0 (tampering)
    malicious_order_payload = {
        "product_id": prod_id,
        "offered_price": 1.0,
        "payment_provider": "MOCK_SANDBOX",
        "shipping_address": {
            "recipient_name": "Hacker",
            "phone_number": "0812345678",
            "street_address": "Nowhere",
            "district": "Unknown",
            "province": "Bangkok",
            "postal_code": "10000",
        },
    }
    order_res = await client.post("/api/v1/orders", json=malicious_order_payload, headers=buyer_headers)
    assert order_res.status_code == 403
    assert "unapproved offered price" in order_res.json()["error"]["message"]


@pytest.mark.asyncio
async def test_promptpay_order_and_slip_verification(client: AsyncClient):
    """Test PromptPay QR creation with promptpay.io and bank transfer slip verification."""
    # Register seller & buyer
    seller_res = await client.post(
        "/api/v1/auth/register",
        json={"email": "seller.pp@example.com", "password": "Password123!", "display_name": "PPSeller", "pdpa_consent": True},
    )
    seller_token = seller_res.json()["data"]["access_token"]
    seller_headers = {"Authorization": f"Bearer {seller_token}"}

    buyer_res = await client.post(
        "/api/v1/auth/register",
        json={"email": "buyer.pp@example.com", "password": "Password123!", "display_name": "PPBuyer", "pdpa_consent": True},
    )
    buyer_token = buyer_res.json()["data"]["access_token"]
    buyer_headers = {"Authorization": f"Bearer {buyer_token}"}

    cat_id = (await client.get("/api/v1/categories")).json()["data"][0]["id"]
    cond_id = (await client.get("/api/v1/conditions")).json()["data"][0]["id"]

    prod_res = await client.post(
        "/api/v1/products",
        json={
            "title": "iPad Air M2 128GB Blue",
            "description": "Like new condition with box",
            "price": 20000.0,
            "category_id": cat_id,
            "condition_id": cond_id,
            "location_province": "Bangkok",
            "location_district": "Chatuchak",
        },
        headers=seller_headers,
    )
    prod_id = prod_res.json()["data"]["id"]

    # Buyer creates order with PROMPTPAY
    order_payload = {
        "product_id": prod_id,
        "payment_provider": "PROMPTPAY",
        "shipping_address": {
            "recipient_name": "PromptPay Buyer",
            "phone_number": "0899999999",
            "street_address": "456 Sukhumvit Road",
            "district": "Watthana",
            "province": "Bangkok",
            "postal_code": "10110",
        },
    }
    order_res = await client.post("/api/v1/orders", json=order_payload, headers=buyer_headers)
    assert order_res.status_code == 201
    order_data = order_res.json()["data"]
    order_id = order_data["id"]
    assert order_data["status"] == "PENDING_PAYMENT"
    assert "https://promptpay.io/0812345678" in order_data["payment"]["qr_code_url"]

    # Verify slip with matching amount
    slip_payload = {
        "transferred_amount": 20050.0,  # 20,000 + 50 shipping
        "bank_name": "KBANK",
        "transaction_ref": "SLIP-TEST-12345",
    }
    verify_res = await client.post(f"/api/v1/orders/{order_id}/verify-slip", json=slip_payload, headers=buyer_headers)
    assert verify_res.status_code == 200
    verify_data = verify_res.json()["data"]
    assert verify_data["is_valid"] is True
    assert verify_data["escrow_status"] == "ESCROW_LOCKED"

    # Anti-replay: submitting duplicate slip for another order should be rejected
    prod2_res = await client.post(
        "/api/v1/products",
        json={
            "title": "AirPods Pro 2",
            "description": "Mint condition",
            "price": 5000.0,
            "category_id": cat_id,
            "condition_id": cond_id,
            "location_province": "Bangkok",
            "location_district": "Chatuchak",
        },
        headers=seller_headers,
    )
    prod2_id = prod2_res.json()["data"]["id"]
    order2_res = await client.post(
        "/api/v1/orders",
        json={
            "product_id": prod2_id,
            "payment_provider": "PROMPTPAY",
            "shipping_address": {
                "recipient_name": "PromptPay Buyer",
                "phone_number": "0899999999",
                "street_address": "456 Sukhumvit Road",
                "district": "Watthana",
                "province": "Bangkok",
                "postal_code": "10110",
            },
        },
        headers=buyer_headers,
    )
    assert order2_res.status_code == 201
    order2_id = order2_res.json()["data"]["id"]

    # Reuse previous slip reference
    duplicate_slip = {
        "transferred_amount": 5050.0,
        "bank_name": "KBANK",
        "transaction_ref": "SLIP-TEST-12345",
    }
    dup_res = await client.post(f"/api/v1/orders/{order2_id}/verify-slip", json=duplicate_slip, headers=buyer_headers)
    assert dup_res.status_code == 409
    assert "Duplicate slip detected" in dup_res.json()["error"]["message"]

    # --- Test Full Order Lifecycle: Ship -> Confirm Delivery -> Escrow Settlement ---
    # 1. Seller ships order
    ship_res = await client.post(
        f"/api/v1/orders/{order_id}/ship",
        json={"carrier": "THAILAND_POST", "tracking_number": "THP12345678TH"},
        headers=seller_headers,
    )
    assert ship_res.status_code == 200
    assert ship_res.json()["data"]["status"] == "SHIPPED"
    assert ship_res.json()["data"]["shipment"]["tracking_number"] == "THP12345678TH"

    # 2. Buyer confirms delivery & releases escrow
    confirm_res = await client.post(
        f"/api/v1/orders/{order_id}/confirm-delivery",
        headers=buyer_headers,
    )
    assert confirm_res.status_code == 200
    assert confirm_res.json()["data"]["status"] == "COMPLETED"

    # 3. Buyer lists their orders
    list_res = await client.get("/api/v1/orders?role=buyer", headers=buyer_headers)
    assert list_res.status_code == 200
    assert len(list_res.json()["data"]) >= 1

    # 4. Tracking endpoint returns structured or live checkpoints
    track_res = await client.get(f"/api/v1/orders/{order_id}/tracking", headers=buyer_headers)
    assert track_res.status_code == 200
    track_data = track_res.json()["data"]
    assert track_data["tracking_number"] == "THP12345678TH"
    assert len(track_data["checkpoints"]) >= 2

    # 5. Double Withdrawal Guard: seller can withdraw completed balance only once
    payout_before = await client.get("/api/v1/payouts/me", headers=seller_headers)
    assert payout_before.status_code == 200
    assert payout_before.json()["data"]["available_balance"] == 20050.0

    withdraw_payload = {
        "bank_name": "KBANK",
        "account_number": "1234567890",
        "account_name": "PPSeller",
    }
    w1 = await client.post("/api/v1/payouts/withdraw", json=withdraw_payload, headers=seller_headers)
    assert w1.status_code == 200
    assert w1.json()["data"]["gross_amount"] == 20050.0

    payout_after = await client.get("/api/v1/payouts/me", headers=seller_headers)
    assert payout_after.status_code == 200
    assert payout_after.json()["data"]["available_balance"] == 0.0

    w2 = await client.post("/api/v1/payouts/withdraw", json=withdraw_payload, headers=seller_headers)
    assert w2.status_code == 422


@pytest.mark.asyncio
async def test_phone_otp_request_verify_and_consume(client: AsyncClient):
    """Test SMS OTP request, verification, and single-use consumption."""
    reg = await client.post(
        "/api/v1/auth/register",
        json={"email": "otp.user@example.com", "password": "Password123!", "display_name": "OTPUser", "pdpa_consent": True},
    )
    token = reg.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    req_res = await client.post("/api/v1/auth/phone-otp/request", json={"phone": "0812345678"}, headers=headers)
    assert req_res.status_code == 200
    otp = req_res.json()["data"]["dev_otp"]
    assert otp is not None and len(otp) == 6

    ver_res = await client.post(
        "/api/v1/auth/phone-otp/verify",
        json={"phone": "0812345678", "otp": otp},
        headers=headers,
    )
    assert ver_res.status_code == 200

    # Replaying same OTP must fail
    replay_res = await client.post(
        "/api/v1/auth/phone-otp/verify",
        json={"phone": "0812345678", "otp": otp},
        headers=headers,
    )
    assert replay_res.status_code == 422



