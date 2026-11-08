import json
import time
import uuid
import httpx
import pytest

BASE_API = "http://localhost:8000/api/v1"

def test_api_health_and_latency():
    start = time.perf_counter()
    with httpx.Client(timeout=5.0) as client:
        res = client.get("http://localhost:8000/health")
        latency_ms = (time.perf_counter() - start) * 1000
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert latency_ms < 1500  # Latency under 1500ms

def test_sqli_input_handling_in_search():
    with httpx.Client(timeout=5.0) as client:
        # SQL Injection attempt in query param
        res = client.get(f"{BASE_API}/products?q=' OR 1=1 --")
    assert res.status_code == 200
    json_data = res.json()
    assert json_data["success"] is True
    assert isinstance(json_data["data"], list)

def test_anti_replay_slip_verification():
    with httpx.Client(timeout=5.0) as client:
        # 1. Login as seller to create listings
        seller_login = client.post(
            f"{BASE_API}/auth/login",
            json={"email": "seller.somchai@example.com", "password": "Password123!"}
        )
        seller_token = seller_login.json()["data"]["access_token"]
        seller_headers = {"Authorization": f"Bearer {seller_token}"}

        # 2. Get category & condition
        cats = client.get(f"{BASE_API}/categories").json()["data"]
        conds = client.get(f"{BASE_API}/conditions").json()["data"]
        cat_id = cats[0]["id"]
        cond_id = conds[0]["id"]

        # 3. Create 2 test products
        p1_res = client.post(
            f"{BASE_API}/products",
            headers=seller_headers,
            json={
                "title": f"QA Test Product 1 {uuid.uuid4().hex[:6]}",
                "description": "Test item for escrow verification",
                "price": 1500.0,
                "category_id": cat_id,
                "condition_id": cond_id,
                "location_province": "Bangkok",
                "location_district": "Pathum Wan"
            }
        )
        p1_id = p1_res.json()["data"]["id"]

        p2_res = client.post(
            f"{BASE_API}/products",
            headers=seller_headers,
            json={
                "title": f"QA Test Product 2 {uuid.uuid4().hex[:6]}",
                "description": "Test item 2 for duplicate slip replay check",
                "price": 2000.0,
                "category_id": cat_id,
                "condition_id": cond_id,
                "location_province": "Bangkok",
                "location_district": "Pathum Wan"
            }
        )
        p2_id = p2_res.json()["data"]["id"]

        # 4. Login as buyer
        buyer_login = client.post(
            f"{BASE_API}/auth/login",
            json={"email": "buyer.alice@example.com", "password": "Password123!"}
        )
        buyer_token = buyer_login.json()["data"]["access_token"]
        buyer_headers = {"Authorization": f"Bearer {buyer_token}"}

        # 5. Buyer creates Order 1
        order_res1 = client.post(
            f"{BASE_API}/orders",
            headers=buyer_headers,
            json={
                "product_id": p1_id,
                "payment_provider": "PROMPTPAY",
                "shipping_address": {
                    "recipient_name": "Alice Tester",
                    "phone_number": "0812345678",
                    "street_address": "99 Sukhumvit",
                    "district": "Watthana",
                    "province": "Bangkok",
                    "postal_code": "10110"
                }
            }
        )
        assert order_res1.status_code == 201
        order_id1 = order_res1.json()["data"]["id"]
        total1 = order_res1.json()["data"]["total_amount"]

        # 6. Buyer creates Order 2
        order_res2 = client.post(
            f"{BASE_API}/orders",
            headers=buyer_headers,
            json={
                "product_id": p2_id,
                "payment_provider": "PROMPTPAY",
                "shipping_address": {
                    "recipient_name": "Alice Tester",
                    "phone_number": "0812345678",
                    "street_address": "99 Sukhumvit",
                    "district": "Watthana",
                    "province": "Bangkok",
                    "postal_code": "10110"
                }
            }
        )
        assert order_res2.status_code == 201
        order_id2 = order_res2.json()["data"]["id"]
        total2 = order_res2.json()["data"]["total_amount"]

        reused_slip_ref = f"SLIP-REPLAY-{uuid.uuid4().hex[:8].upper()}"

        # 7. First Slip Verification on Order 1 (Valid)
        slip_payload1 = {
            "bank_name": "Kasikornbank (KBank)",
            "transferred_amount": total1,
            "transaction_ref": reused_slip_ref,
        }
        verify_1 = client.post(
            f"{BASE_API}/orders/{order_id1}/verify-slip",
            headers=buyer_headers,
            json=slip_payload1
        )
        assert verify_1.status_code == 200
        assert verify_1.json()["data"]["is_valid"] is True
        assert verify_1.json()["data"]["escrow_status"] == "ESCROW_LOCKED"

        # 8. Anti-Replay: Duplicate Slip Upload on Order 2 -> Expect 409 Conflict
        slip_payload2 = {
            "bank_name": "Kasikornbank (KBank)",
            "transferred_amount": total2,
            "transaction_ref": reused_slip_ref,
        }
        verify_2 = client.post(
            f"{BASE_API}/orders/{order_id2}/verify-slip",
            headers=buyer_headers,
            json=slip_payload2
        )
        assert verify_2.status_code == 409
        assert "Duplicate slip detected" in verify_2.json()["error"]["message"]

def test_auth_unauthorized_access():
    with httpx.Client(timeout=5.0) as client:
        # Access protected order endpoint without token
        res = client.get(f"{BASE_API}/orders")
        assert res.status_code == 401

def test_bank_webhook_realtime_push():
    with httpx.Client(timeout=5.0) as client:
        # 1. Login as seller & create listing
        seller_login = client.post(
            f"{BASE_API}/auth/login",
            json={"email": "seller.somchai@example.com", "password": "Password123!"}
        )
        seller_token = seller_login.json()["data"]["access_token"]
        seller_headers = {"Authorization": f"Bearer {seller_token}"}
        cats = client.get(f"{BASE_API}/categories").json()["data"]
        conds = client.get(f"{BASE_API}/conditions").json()["data"]

        prod_res = client.post(
            f"{BASE_API}/products",
            headers=seller_headers,
            json={
                "title": f"Webhook Test Item {uuid.uuid4().hex[:6]}",
                "description": "Testing automated banking webhook",
                "price": 3500.0,
                "category_id": cats[0]["id"],
                "condition_id": conds[0]["id"],
                "location_province": "Bangkok",
                "location_district": "Pathum Wan"
            }
        )
        prod_id = prod_res.json()["data"]["id"]

        # 2. Buyer creates order
        buyer_login = client.post(
            f"{BASE_API}/auth/login",
            json={"email": "buyer.alice@example.com", "password": "Password123!"}
        )
        buyer_token = buyer_login.json()["data"]["access_token"]
        buyer_headers = {"Authorization": f"Bearer {buyer_token}"}

        order_res = client.post(
            f"{BASE_API}/orders",
            headers=buyer_headers,
            json={
                "product_id": prod_id,
                "payment_provider": "PROMPTPAY",
                "shipping_address": {
                    "recipient_name": "Alice Tester",
                    "phone_number": "0812345678",
                    "street_address": "99 Sukhumvit",
                    "district": "Watthana",
                    "province": "Bangkok",
                    "postal_code": "10110"
                }
            }
        )
        order_id = order_res.json()["data"]["id"]
        total = order_res.json()["data"]["total_amount"]

        # 3. Bank sends automated Webhook Push Callback
        webhook_txn = f"BANK-PUSH-{uuid.uuid4().hex[:8].upper()}"
        webhook_payload = {
            "event": "PAYMENT_RECEIVED",
            "transaction_id": webhook_txn,
            "order_id": order_id,
            "amount": total,
            "sender_bank": "SCB EASY",
            "timestamp": "2026-11-08T15:30:00Z",
            "signature": "simulated_bank_signature_hash"
        }
        webhook_res = client.post(
            f"{BASE_API}/orders/webhook/bank-transfer",
            json=webhook_payload
        )
        assert webhook_res.status_code == 200
        assert webhook_res.json()["data"]["is_valid"] is True
        assert webhook_res.json()["data"]["escrow_status"] == "ESCROW_LOCKED"
        assert "Real-time banking push notification verified" in webhook_res.json()["data"]["message"]

        # 4. Anti-Replay: same webhook txn sent again to another order -> 409 Conflict
        prod_res2 = client.post(
            f"{BASE_API}/products",
            headers=seller_headers,
            json={
                "title": f"Webhook Item 2 {uuid.uuid4().hex[:6]}",
                "description": "Testing webhook duplicate detection",
                "price": 3500.0,
                "category_id": cats[0]["id"],
                "condition_id": conds[0]["id"],
                "location_province": "Bangkok",
                "location_district": "Pathum Wan"
            }
        )
        prod_id2 = prod_res2.json()["data"]["id"]
        order_res2 = client.post(
            f"{BASE_API}/orders",
            headers=buyer_headers,
            json={
                "product_id": prod_id2,
                "payment_provider": "PROMPTPAY",
                "shipping_address": {
                    "recipient_name": "Alice Tester",
                    "phone_number": "0812345678",
                    "street_address": "99 Sukhumvit",
                    "district": "Watthana",
                    "province": "Bangkok",
                    "postal_code": "10110"
                }
            }
        )
        order_id2 = order_res2.json()["data"]["id"]

        webhook_dup_res = client.post(
            f"{BASE_API}/orders/webhook/bank-transfer",
            json={
                "event": "PAYMENT_RECEIVED",
                "transaction_id": webhook_txn,
                "order_id": order_id2,
                "amount": total,
                "sender_bank": "SCB EASY"
            }
        )
        assert webhook_dup_res.status_code == 409
        assert "Duplicate payment transaction" in webhook_dup_res.json()["error"]["message"]

def test_product_image_upload_with_phash():
    import io
    from PIL import Image
    with httpx.Client(timeout=5.0) as client:
        # 1. Login as seller & create listing
        seller_login = client.post(
            f"{BASE_API}/auth/login",
            json={"email": "seller.somchai@example.com", "password": "Password123!"}
        )
        seller_token = seller_login.json()["data"]["access_token"]
        seller_headers = {"Authorization": f"Bearer {seller_token}"}
        cats = client.get(f"{BASE_API}/categories").json()["data"]
        conds = client.get(f"{BASE_API}/conditions").json()["data"]

        prod_res = client.post(
            f"{BASE_API}/products",
            headers=seller_headers,
            json={
                "title": f"Camera for Image Upload {uuid.uuid4().hex[:6]}",
                "description": "Item to test multipart image upload and phash",
                "price": 12000.0,
                "category_id": cats[0]["id"],
                "condition_id": conds[0]["id"],
                "location_province": "Bangkok",
                "location_district": "Pathum Wan"
            }
        )
        prod_id = prod_res.json()["data"]["id"]

        # 2. Create raw dummy PNG image bytes
        img = Image.new("RGB", (100, 100), color=(73, 109, 137))
        img_byte_arr = io.BytesIO()
        img.save(img_byte_arr, format="PNG")
        img_bytes = img_byte_arr.getvalue()

        # 3. Upload image via multipart
        files = {"file": ("camera_sample.png", img_bytes, "image/png")}
        data = {"is_primary": "true"}
        upload_res = client.post(
            f"{BASE_API}/products/{prod_id}/images",
            headers=seller_headers,
            files=files,
            data=data
        )
        assert upload_res.status_code == 200
        img_data = upload_res.json()["data"]
        assert img_data["phash"] is not None
        assert len(img_data["phash"]) > 0
        assert img_data["is_primary"] is True
