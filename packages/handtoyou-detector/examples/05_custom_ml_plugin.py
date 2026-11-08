"""Example 5: Building & Registering a Custom Community AI Plugin.

Demonstrates how external researchers, developers, or university students can extend
the HandToYou Detection engine by plugging in their own machine learning models
(e.g., PyTorch embedding model, YOLO defect detector, or custom fraud heuristics).
"""

from typing import Optional
from handtoyou_detector import (
    BaseDetectorPlugin,
    FraudCheckInput,
    FraudCheckResult,
    FraudShield,
    ModerationAction,
    SeverityLevel,
    global_registry,
)


class CryptoScamDetectorPlugin(BaseDetectorPlugin):
    """Community plugin detecting cryptocurrency and fake escrow scams."""

    @property
    def name(self) -> str:
        return "crypto-scam-shield"

    @property
    def version(self) -> str:
        return "1.0.0"

    @property
    def description(self) -> str:
        return "Detects crypto wallet address solicitations (USDT, BTC) and fake escrow links"

    def on_fraud_check(
        self, input_data: FraudCheckInput, current_result: FraudCheckResult
    ) -> Optional[FraudCheckResult]:
        content = f"{input_data.title} {input_data.description}".lower()

        # Check for crypto payment demands or fake escrow links
        crypto_keywords = ["usdt", "trc20", "erc20", "binance pay", "โอนเหรียญ"]
        detected = [kw for kw in crypto_keywords if kw in content]

        if detected:
            new_flags = list(current_result.flagged_reasons)
            new_flags.append(f"Plugin '{self.name}' flagged untraceable crypto payment terms: {detected}")

            return FraudCheckResult(
                risk_score=min(1.0, current_result.risk_score + 0.40),
                severity=SeverityLevel.CRITICAL,
                recommended_action=ModerationAction.SUSPEND_LISTING,
                is_suspended=True,
                flagged_reasons=new_flags,
                price_anomaly_detected=current_result.price_anomaly_detected,
                price_deviation_pct=current_result.price_deviation_pct,
            )

        return None


# 1. Register the community plugin into the global registry
plugin = CryptoScamDetectorPlugin()
global_registry.register(plugin)

print(f"Active Plugins in Registry: {global_registry.list_plugins()}")

# 2. Run evaluation on a listing containing crypto solicitation
shield = FraudShield()
test_listing = FraudCheckInput(
    title="MacBook Pro M2 Max สภาพนางฟ้า",
    description="รับชำระเฉพาะ USDT TRC20 เท่านั้น โอนเสร็จส่ง Kerry ทันที",
    price=45000.0,
    seller_age_days=3,
)

result = shield.evaluate_listing(test_listing)

print("\n" + "=" * 60)
print("Fraud Evaluation Result with Custom Plugin Active:")
print("=" * 60)
print(f"Risk Score:         {result.risk_score * 100:.1f}%")
print(f"Severity Tier:      {result.severity.value}")
print(f"Recommended Action: {result.recommended_action.value}")
print(f"Is Suspended:       {result.is_suspended}")
print("Flagged Reasons:")
for flag in result.flagged_reasons:
    print(f" - {flag}")

