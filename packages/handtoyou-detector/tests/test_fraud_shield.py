import pytest
from handtoyou_detector import (
    ChatScanInput,
    FraudCheckInput,
    FraudShield,
    ModerationAction,
    SeverityLevel,
)


def test_clean_listing_low_risk():
    shield = FraudShield()
    inp = FraudCheckInput(
        title="กระเป๋าสะพายเดินทาง แบรนด์แท้",
        description="ใช้งานน้อย สภาพดีมาก เก็บในตู้ตลอด อุปกรณ์ครบ",
        price=1200.0,
        market_baseline_price=1400.0,
        seller_age_days=180,
        seller_verified=True,
    )
    result = shield.evaluate_listing(inp)

    assert result.risk_score < 0.35
    assert result.severity == SeverityLevel.LOW
    assert result.recommended_action == ModerationAction.APPROVE
    assert result.is_suspended is False
    assert len(result.flagged_reasons) == 0


def test_prohibited_contact_and_off_platform_payment():
    shield = FraudShield()
    inp = FraudCheckInput(
        title="iPad Air 5 64GB WiFi",
        description="สภาพสวย แอดไลน์ line: seller_fast โอนตรงลดให้อีก 1,000",
        price=14000.0,
        seller_age_days=5,
    )
    result = shield.evaluate_listing(inp)

    assert result.risk_score >= 0.45
    assert result.recommended_action in [ModerationAction.REQUIRE_REVIEW, ModerationAction.SUSPEND_LISTING]
    assert any("prohibited off-platform" in reason for reason in result.flagged_reasons)


def test_severe_luxury_price_anomaly():
    shield = FraudShield()
    inp = FraudCheckInput(
        title="Rolex Submariner Date ของแท้ 100%",
        description="ของแท้แน่นอน ร้อนเงิน ปล่อยด่วน",
        price=850.0,  # Unrealistic price for Rolex
        seller_age_days=2,
    )
    result = shield.evaluate_listing(inp)

    assert result.price_anomaly_detected is True
    assert result.risk_score >= 0.40
    assert any("Severe price anomaly" in reason for reason in result.flagged_reasons)


def test_chat_scam_screening():
    shield = FraudShield()
    scam_msg = ChatScanInput(
        message="โอนตรงเข้าบัญชี 098-7-65432-1 นัดรับอย่างเดียวไม่ผ่านแอปนะครับ"
    )
    result = shield.scan_chat_message(scam_msg)

    assert result.is_suspicious is True
    assert len(result.warnings) >= 2
    assert result.safety_banner_th is not None
    assert "Escrow" in result.safety_banner_th

