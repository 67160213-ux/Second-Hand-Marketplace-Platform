import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_chat_and_counter_offer_workflow(client: AsyncClient):
    # 1. Register Seller & Buyer
    seller_data = {
        "email": "seller.guitar@example.com",
        "password": "Password123!",
        "display_name": "Music Collector",
        "pdpa_consent": True,
    }
    buyer_data = {
        "email": "buyer.musician@example.com",
        "password": "Password123!",
        "display_name": "Rock Star",
        "pdpa_consent": True,
    }
    res_seller = await client.post("/api/v1/auth/register", json=seller_data)
    seller_token = res_seller.json()["data"]["access_token"]

    res_buyer = await client.post("/api/v1/auth/register", json=buyer_data)
    buyer_token = res_buyer.json()["data"]["access_token"]

    seller_headers = {"Authorization": f"Bearer {seller_token}"}
    buyer_headers = {"Authorization": f"Bearer {buyer_token}"}

    cat_id = (await client.get("/api/v1/categories")).json()["data"][0]["id"]
    cond_id = (await client.get("/api/v1/conditions")).json()["data"][0]["id"]

    # 2. Seller lists item
    prod_data = {
        "title": "Fender Stratocaster Japan Vintage",
        "description": "1994 Made in Japan Fender Stratocaster in sunburst finish.",
        "price": 22000.0,
        "category_id": cat_id,
        "condition_id": cond_id,
        "location_province": "Chiang Mai",
        "location_district": "Mueang",
        "is_negotiable": True,
    }
    prod_res = await client.post("/api/v1/products", json=prod_data, headers=seller_headers)
    prod_id = prod_res.json()["data"]["id"]

    # 3. Buyer initiates conversation
    conv_res = await client.post(f"/api/v1/chat/conversations/start/{prod_id}", headers=buyer_headers)
    assert conv_res.status_code == 201
    conv_id = conv_res.json()["data"]["id"]

    # 4. Buyer sends message
    msg_res = await client.post(
        f"/api/v1/chat/conversations/{conv_id}/messages",
        json={"content": "Hello! Is this guitar still available?"},
        headers=buyer_headers,
    )
    assert msg_res.status_code == 201
    assert msg_res.json()["data"]["content"] == "Hello! Is this guitar still available?"

    # 5. Buyer makes offer: 19,500 THB
    offer_res = await client.post(
        "/api/v1/chat/offers",
        json={"product_id": prod_id, "offered_price": 19500.0},
        headers=buyer_headers,
    )
    assert offer_res.status_code == 201
    offer_data = offer_res.json()["data"]
    assert offer_data["offered_price"] == 19500.0
    assert offer_data["status"] == "PENDING"
    offer_id = offer_data["id"]

    # 6. Seller counters with 20,500 THB
    counter_res = await client.post(
        f"/api/v1/chat/offers/{offer_id}/action",
        json={"action": "COUNTER", "counter_price": 20500.0},
        headers=seller_headers,
    )
    assert counter_res.status_code == 200
    counter_data = counter_res.json()["data"]
    assert counter_data["offered_price"] == 20500.0
    assert counter_data["status"] == "PENDING"
    new_offer_id = counter_data["id"]

    # 7. Buyer accepts the counter offer
    accept_res = await client.post(
        f"/api/v1/chat/offers/{new_offer_id}/action",
        json={"action": "ACCEPT"},
        headers=buyer_headers,
    )
    assert accept_res.status_code == 200
    assert accept_res.json()["data"]["status"] == "ACCEPTED"

