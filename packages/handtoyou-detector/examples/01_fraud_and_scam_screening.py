"""Example 1: Listing Fraud & Chat Scam Screening with HandToYou Detector.

Demonstrates IPO Feature #3:
- Inspecting suspicious listings for off-platform redirection and price anomalies.
- Real-time screening of in-flight chat messages for bank accounts, phone numbers, and Line IDs.
"""

from handtoyou_detector import (
    ChatScanInput,
    FraudCheckInput,
    FraudShield,
    ModerationAction,
)

shield = FraudShield()

print("=" * 60)
print("Scenario A: Suspicious Listing with Line ID & Heavy Discount")
print("=" * 60)

suspicious_listing = FraudCheckInput(
    title="iPhone 15 Pro Max 256GB เครื่องศูนย์ไทย สภาพสวย",
    description="แอดไลน์มาคุย line: scammer99 โอนตรงลดให้อีก 2,000 นัดรับไม่สะดวก",
    price=1200.0,  # Ridiculously cheap for an iPhone 15 Pro Max
    market_baseline_price=35000.0,
    seller_age_days=1,
    seller_verified=False,
    seller_reports_count=2,
)

result_a = shield.evaluate_listing(suspicious_listing)
print(f"Risk Score:         {result_a.risk_score * 100:.1f}%")
print(f"Severity Tier:      {result_a.severity.value}")
print(f"Recommended Action: {result_a.recommended_action.value}")
print(f"Is Suspended:       {result_a.is_suspended}")
print(f"Price Anomaly:      {result_a.price_anomaly_detected} ({result_a.price_deviation_pct}%)")
print("Violation Flags:")
for reason in result_a.flagged_reasons:
    print(f" - {reason}")

print("\n" + "=" * 60)
print("Scenario B: Real-Time Chat Scam Screening")
print("=" * 60)

chat_msg = ChatScanInput(
    message="พี่ครับ รบกวนโอนตรงเข้าบัญชี 123-4-56789-0 หรือแอดไลน์ line id: seller_fast เพื่อรับส่วนลดพิเศษครับ"
)

chat_result = shield.scan_chat_message(chat_msg)
print(f"Is Suspicious: {chat_result.is_suspicious}")
print(f"Warnings Detected:")
for warn in chat_result.warnings:
    print(f" - {warn}")
if chat_result.safety_banner_th:
    print(f"\nSafety Alert: {chat_result.safety_banner_th}")

