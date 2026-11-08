import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_catalog_lifecycle_and_search(client: AsyncClient):
    # 1. Fetch categories
    res_cat = await client.get("/api/v1/categories")
    assert res_cat.status_code == 200
    categories = res_cat.json()["data"]
    assert len(categories) > 0
    cat_id = categories[0]["id"]

    # 2. Fetch conditions
    res_cond = await client.get("/api/v1/conditions")
    assert res_cond.status_code == 200
    conditions = res_cond.json()["data"]
    assert len(conditions) > 0
    cond_id = next(c["id"] for c in conditions if c["code"] == "LIKE_NEW")

    # 3. Register a seller
    seller_reg = {
        "email": "seller.bangkok@example.com",
        "password": "PasswordSeller123!",
        "display_name": "Pro Seller BKK",
        "pdpa_consent": True,
    }
    res_seller = await client.post("/api/v1/auth/register", json=seller_reg)
    token = res_seller.json()["data"]["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    # 4. Create product listing
    prod_payload = {
        "title": "Apple iPad Air 5 (M1) 64GB Space Grey",
        "description": "Mint condition iPad Air 5 with M1 chip. Battery health 98%, no scratches.",
        "price": 14500.0,
        "original_price": 20900.0,
        "category_id": cat_id,
        "condition_id": cond_id,
        "location_province": "Bangkok",
        "location_district": "Watthana",
        "is_negotiable": True,
        "images": [
            {
                "image_url": "https://example.com/ipad-air-front.jpg",
                "thumbnail_url": "https://example.com/ipad-air-front-thumb.jpg",
                "phash": "a1b2c3d4e5f60718",
                "is_primary": True,
            }
        ],
        "attributes": [
            {"attribute_key": "Storage", "attribute_value": "64GB"},
            {"attribute_key": "Chip", "attribute_value": "Apple M1"},
        ],
    }
    res_prod = await client.post("/api/v1/products", json=prod_payload, headers=headers)
    assert res_prod.status_code == 201, res_prod.text
    product = res_prod.json()["data"]
    prod_id = product["id"]
    assert product["title"] == "Apple iPad Air 5 (M1) 64GB Space Grey"
    assert product["price"] == 14500.0
    assert len(product["images"]) == 1

    # 5. Query single product and verify view count increment
    res_single = await client.get(f"/api/v1/products/{prod_id}")
    assert res_single.status_code == 200
    assert res_single.json()["data"]["view_count"] == 1

    # 6. Search products
    res_search = await client.get("/api/v1/products?q=iPad&min_price=10000&max_price=20000")
    assert res_search.status_code == 200
    search_data = res_search.json()
    assert search_data["meta"]["total"] >= 1
    assert search_data["data"][0]["id"] == prod_id

