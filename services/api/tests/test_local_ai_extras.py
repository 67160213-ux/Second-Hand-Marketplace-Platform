import pytest
from httpx import AsyncClient


@pytest.mark.asyncio
async def test_local_ai_translation(client: AsyncClient):
    # Thai to English
    res_th_en = await client.post(
        "/api/v1/ai/translate",
        json={"text": "Apple iPhone สภาพเหมือนใหม่ อุปกรณ์ครบกล่อง", "target_lang": "en"},
    )
    assert res_th_en.status_code == 200
    data = res_th_en.json()["data"]
    assert "Like New Condition" in data["translated_text"]
    assert "Complete with Original Box" in data["translated_text"]

    # English to Thai
    res_en_th = await client.post(
        "/api/v1/ai/translate",
        json={"text": "Sony Headphones brand new with warranty", "target_lang": "th"},
    )
    assert res_en_th.status_code == 200
    data_th = res_en_th.json()["data"]
    assert "ของใหม่ มือหนึ่ง" in data_th["translated_text"]
    assert "มีประกัน" in data_th["translated_text"]


@pytest.mark.asyncio
async def test_local_ai_chat_scam_screening(client: AsyncClient):
    # Suspicious message attempting off-platform line transfer
    res_scam = await client.post(
        "/api/v1/ai/scan-chat",
        json={"content": "ลดราคาให้ 500 บาทถ้าโอนตรง แอดไลน์ line id: hacker123"},
    )
    assert res_scam.status_code == 200
    scam_data = res_scam.json()["data"]
    assert scam_data["is_suspicious"] is True
    assert len(scam_data["warnings"]) >= 1
    assert "คำเตือนความปลอดภัย" in scam_data["safety_recommendation"]

    # Clean message
    res_clean = await client.post(
        "/api/v1/ai/scan-chat",
        json={"content": "สามารถนัดรับสินค้าที่สถานีรถไฟฟ้าสยามได้ไหมครับ"},
    )
    assert res_clean.status_code == 200
    clean_data = res_clean.json()["data"]
    assert clean_data["is_suspicious"] is False
    assert len(clean_data["warnings"]) == 0

