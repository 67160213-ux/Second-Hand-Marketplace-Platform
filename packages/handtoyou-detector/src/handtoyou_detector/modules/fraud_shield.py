"""Feature 3: Fraud & Anomaly Detection + Chat Scam Screening Module.

Implements IPO Specification #3:
- Input: Listing text (title, description), price vs market baseline, seller age and history
- Process: NLP scam pattern matching, severe price anomaly detection, risk matrix scoring
- Output: Risk score, severity tier, recommended moderation action, detailed violation reasons
"""

import re
from typing import List, Optional, Tuple
from handtoyou_detector.core.config import DetectorConfig, default_config
from handtoyou_detector.core.models import (
    ChatScanInput,
    ChatScanResult,
    FraudCheckInput,
    FraudCheckResult,
    ModerationAction,
    SeverityLevel,
)
from handtoyou_detector.core.plugin import global_registry


class FraudShield:
    """Fraud and anomaly detection engine for listings and buyer-seller chat."""

    def __init__(self, config: Optional[DetectorConfig] = None):
        self.config = config or default_config

    def evaluate_listing(self, input_data: FraudCheckInput) -> FraudCheckResult:
        """Evaluate a product listing for fraud risk, scam phrases, and abnormal pricing."""
        text_corpus = f"{input_data.title} {input_data.description}".lower()
        risk_score = 0.05  # Base background risk
        flagged_reasons: List[str] = []
        price_anomaly = False
        deviation_pct: Optional[float] = None

        # 1. Textual scam pattern scanning
        for pattern in self.config.suspicious_phrases:
            if re.search(pattern, text_corpus, re.IGNORECASE):
                risk_score += self.config.fraud_suspicious_text_weight
                flagged_reasons.append(f"Contains prohibited off-platform contact/payment pattern: '{pattern}'")
                break

        # 2. Luxury brand severe price anomaly check
        for luxury_kw in self.config.luxury_keywords:
            if luxury_kw in text_corpus and input_data.price < 1500.0:
                risk_score += self.config.fraud_luxury_underpriced_weight
                flagged_reasons.append(
                    f"Severe price anomaly: Luxury item '{luxury_kw}' listed at only {input_data.price:,.2f} THB"
                )
                price_anomaly = True
                break

        # 3. Market baseline comparison anomaly check
        if input_data.market_baseline_price and input_data.market_baseline_price > 0:
            baseline = input_data.market_baseline_price
            deviation_pct = round(((input_data.price - baseline) / baseline) * 100.0, 2)
            if deviation_pct <= -65.0:  # More than 65% cheaper than fair market value
                price_anomaly = True
                risk_score += 0.35
                flagged_reasons.append(
                    f"Extreme price undercutting ({abs(deviation_pct):.1f}% below fair market median of {baseline:,.2f} THB)"
                )
            elif deviation_pct >= 250.0:  # Excessive price gouging
                risk_score += 0.15
                flagged_reasons.append(
                    f"Abnormal price inflation ({deviation_pct:.1f}% above market baseline)"
                )

        # 4. Seller behavioral trust factors
        if input_data.seller_age_days <= 1 and input_data.price > 25000.0:
            risk_score += self.config.fraud_new_account_high_value_weight
            flagged_reasons.append("Brand new account (< 24 hours) listing high-value asset (> 25,000 THB)")

        if not input_data.seller_verified and input_data.price > 35000.0:
            risk_score += self.config.fraud_unverified_seller_weight
            flagged_reasons.append("Unverified seller offering high-value item without identity verification")

        if input_data.seller_reports_count > 0:
            penalty = min(0.30, input_data.seller_reports_count * self.config.fraud_past_reports_multiplier)
            risk_score += penalty
            flagged_reasons.append(f"Seller account has {input_data.seller_reports_count} previous dispute/fraud reports")

        # Cap score between 0.0 and 1.0
        final_risk = min(max(risk_score, 0.0), 1.0)

        # 5. Severity and Action Mapping
        if final_risk >= self.config.severity_critical_threshold:
            severity = SeverityLevel.CRITICAL
            action = ModerationAction.SUSPEND_LISTING
            is_suspended = True
        elif final_risk >= self.config.severity_high_threshold:
            severity = SeverityLevel.HIGH
            action = ModerationAction.REQUIRE_REVIEW
            is_suspended = False
        elif final_risk >= self.config.severity_medium_threshold:
            severity = SeverityLevel.MEDIUM
            action = ModerationAction.REQUIRE_REVIEW
            is_suspended = False
        else:
            severity = SeverityLevel.LOW
            action = ModerationAction.APPROVE
            is_suspended = False

        result = FraudCheckResult(
            risk_score=round(final_risk, 3),
            severity=severity,
            recommended_action=action,
            is_suspended=is_suspended,
            flagged_reasons=flagged_reasons,
            price_anomaly_detected=price_anomaly,
            price_deviation_pct=deviation_pct,
        )

        # Apply any active third-party community plugins
        return global_registry.apply_fraud_hooks(input_data, result)

    def scan_chat_message(self, input_data: ChatScanInput) -> ChatScanResult:
        """Screen real-time chat messages for payment redirection, Line IDs, phone, and bank numbers."""
        warnings: List[str] = []
        is_suspicious = False
        content = input_data.message.lower()

        for pattern, reason in self.config.chat_scam_rules:
            if re.search(pattern, content, re.IGNORECASE):
                is_suspicious = True
                warnings.append(reason)

        safety_th = None
        safety_en = None
        if is_suspicious:
            safety_th = "คำเตือนความปลอดภัย: ห้ามโอนเงินผ่านบัญชีส่วนตัวหรือเปลี่ยนไปคุยผ่านแอปพลิเคชันภายนอก เพื่อรับความคุ้มครองสูงสุดจากระบบ Escrow"
            safety_en = "Safety Notice: Do not transfer money directly to private accounts or switch to external apps. Use in-platform Escrow protection."

        return ChatScanResult(
            is_suspicious=is_suspicious,
            warnings=warnings,
            safety_banner_th=safety_th,
            safety_banner_en=safety_en,
        )

