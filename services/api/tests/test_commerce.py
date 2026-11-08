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

