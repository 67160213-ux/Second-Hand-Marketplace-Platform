import io
import pytest
from httpx import AsyncClient
from PIL import Image


@pytest.mark.asyncio
async def test_ai_price_estimation(client: AsyncClient):
    req_payload = {
        "category_id": "test-cat",
        "condition_id": "LIKE_NEW",
        "brand": "Apple",
        "model": "iPhone 14 Pro",
        "original_price": 39900.0,
        "age_months": 12,
    }
    res = await client.post("/api/v1/ai/estimate-price", json=req_payload)
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert data["currency"] == "THB"
    assert data["min_suggested_price"] > 0
    assert data["max_suggested_price"] > data["min_suggested_price"]
    assert data["min_suggested_price"] <= data["suggested_price"] <= data["max_suggested_price"]
    assert data["confidence_score"] >= 0.8


@pytest.mark.asyncio
async def test_ai_smart_description(client: AsyncClient):
    req_payload = {
        "brand": "Sony",
        "model": "WH-1000XM5",
        "category_name": "Audio & Headphones",
        "condition_code": "LIKE_NEW",
        "notes": "Includes original case, USB-C cable and box. Used on two flights only.",
    }
    res = await client.post("/api/v1/ai/describe", json=req_payload)
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert "Sony" in data["suggested_title"]
    assert "WH-1000XM5" in data["suggested_title"]
    assert "2HandToYou" in data["suggested_description"]
    assert len(data["suggested_features"]) >= 3
    assert len(data["suggested_hashtags"]) >= 3


@pytest.mark.asyncio
async def test_ai_fraud_detection(client: AsyncClient):
    # Legitimate listing
    res_clean = await client.post(
        "/api/v1/ai/fraud-check",
        data={
            "title": "Logitech MX Master 3S Mouse",
            "description": "Used for 3 months, works smoothly.",
            "price": "2100",
            "user_age_days": "45",
        },
    )
    assert res_clean.status_code == 200
    clean_data = res_clean.json()["data"]
    assert clean_data["risk_score"] < 0.35
    assert clean_data["severity"] == "LOW"
    assert clean_data["recommended_action"] == "APPROVE"

    # Suspicious listing with off-platform line id and unrealistic price
    res_scam = await client.post(
        "/api/v1/ai/fraud-check",
        data={
            "title": "iPhone 15 Pro Max 256GB Urgent Sale",
            "description": "New in box, โอนตรงเท่านั้น แอดไลน์ line id: scammer99",
            "price": "900",  # Unrealistic price
            "user_age_days": "1",
        },
    )
    assert res_scam.status_code == 200
    scam_data = res_scam.json()["data"]
    assert scam_data["risk_score"] >= 0.70
    assert scam_data["severity"] in ["HIGH", "CRITICAL"]
    assert scam_data["recommended_action"] in ["REQUIRE_REVIEW", "SUSPEND_LISTING"]
    assert len(scam_data["flagged_reasons"]) >= 2


@pytest.mark.asyncio
async def test_ai_image_duplicate_check(client: AsyncClient):
    # Generate a simple 100x100 RGB image in-memory
    img = Image.new("RGB", (100, 100), color=(120, 180, 240))
    buffer = io.BytesIO()
    img.save(buffer, format="JPEG")
    buffer.seek(0)

    files = {"file": ("test_product.jpg", buffer, "image/jpeg")}
    res = await client.post("/api/v1/ai/check-image", files=files)
    assert res.status_code == 200, res.text
    data = res.json()["data"]
    assert "is_duplicate" in data
    assert "highest_similarity" in data

