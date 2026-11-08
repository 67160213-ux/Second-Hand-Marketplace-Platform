from fastapi.testclient import TestClient
import pytest
from handtoyou_detector.server import app

client = TestClient(app)


def test_server_health_check():
    res = client.get("/health")
    assert res.status_code == 200
    data = res.json()
    assert data["status"] == "healthy"
    assert data["service"] == "handtoyou-detector"


def test_api_fraud_evaluation():
    payload = {
        "title": "iPhone 15 Pro",
        "description": "แอดไลน์ด่วน line: scammer123 โอนตรงเท่านั้น",
        "price": 2000.0,
        "market_baseline_price": 38000.0,
        "seller_age_days": 1,
    }
    res = client.post("/v1/fraud/evaluate", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["risk_score"] > 0.4
    assert len(data["flagged_reasons"]) > 0


def test_api_chat_scan():
    payload = {"message": "โอนเข้าบัญชี 123-4-56789-0 ได้เลยครับ"}
    res = client.post("/v1/fraud/scan-chat", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["is_suspicious"] is True
    assert len(data["warnings"]) > 0


def test_api_price_valuation():
    payload = {
        "brand": "Sony",
        "model": "WH-1000XM4",
        "condition": "GOOD",
        "original_price": 12000.0,
        "age_months": 12,
    }
    res = client.post("/v1/valuation/estimate", json=payload)
    assert res.status_code == 200
    data = res.json()
    assert data["suggested_price"] > 0
    assert "factor_breakdown" in data
