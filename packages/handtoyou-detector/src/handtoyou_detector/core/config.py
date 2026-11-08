"""Global configuration, default parameters, and tuning constants for HandToYou Detector."""

from typing import Dict, List, Tuple
from pydantic import BaseModel, Field


class DetectorConfig(BaseModel):
    """Configurable settings for AI detection and appraisal algorithms."""

    # Fraud & Anomaly Tuning
    fraud_suspicious_text_weight: float = 0.45
    fraud_luxury_underpriced_weight: float = 0.40
    fraud_new_account_high_value_weight: float = 0.25
    fraud_unverified_seller_weight: float = 0.15
    fraud_past_reports_multiplier: float = 0.10

    # Severity Thresholds
    severity_critical_threshold: float = 0.80
    severity_high_threshold: float = 0.65
    severity_medium_threshold: float = 0.40

    # Perceptual Image Hashing Tuning
    dhash_size: int = 8  # 8x8 -> 64-bit difference hash
    duplicate_hamming_max_distance: int = 8  # dist <= 8 => >= 87.5% similarity
    duplicate_similarity_alert_threshold: float = 0.88

    # Price Depreciation Rates
    condition_decay_ratios: Dict[str, Tuple[float, float]] = Field(
        default_factory=lambda: {
            "NEW": (0.85, 0.95),
            "LIKE_NEW": (0.70, 0.85),
            "GOOD": (0.55, 0.70),
            "FAIR": (0.40, 0.55),
            "POOR": (0.20, 0.35),
        }
    )
    monthly_depreciation_rate: float = 0.015  # 1.5% depreciation per month
    defect_penalty_pct: float = 0.08  # 8% deduction per CV-detected defect

    # Chat Scam Screening Regex Rules
    chat_scam_rules: List[Tuple[str, str]] = Field(
        default_factory=lambda: [
            (r"(แอดไลน์|line\s*id|line\s*:|ไอดีไลน์|ติดต่อทางไลน์)", "Redirection to Line off-platform communication"),
            (r"(โอนตรง|โอนมัดจำ|บัญชีส่วนตัว|ลดให้ถ้าโอนตรง|จ่ายเงินสดไม่ผ่านแอป)", "Soliciting direct off-platform wire payment bypass"),
            (r"(0\d{1,2}[-\s]?\d{3,4}[-\s]?\d{4})", "Sharing personal phone number in chat"),
            (r"(\b\d{3}[-\s]?\d{1}[-\s]?\d{5}[-\s]?\d{1}\b|\b\d{10,12}\b)", "Sharing raw bank account number in chat"),
            (r"(telegram|whatsapp|wechat)", "Attempting to switch to external messaging platform"),
            (r"(บัตรเติมเงิน|true\s*money|crypto|usdt)", "Soliciting untraceable alternative payment methods"),
        ]
    )

    # Suspicious phrase regex list for listing titles/descriptions
    suspicious_phrases: List[str] = Field(
        default_factory=lambda: [
            r"โอนตรง",
            r"แอดไลน์",
            r"line\s*id:?",
            r"whatsapp",
            r"telegram",
            r"โอนมัดจำ",
            r"นัดรับอย่างเดียวไม่ผ่านแอป",
            r"direct transfer",
            r"wire money",
            r"gift card",
            r"crypto payment",
            r"ส่งของก่อนแล้วค่อยโอน",
            r"บัญชีม้า",
        ]
    )

    # High-risk luxury keyword catalog
    luxury_keywords: List[str] = Field(
        default_factory=lambda: [
            "iphone 15",
            "iphone 16",
            "iphone 14",
            "macbook",
            "rolex",
            "ps5",
            "playstation 5",
            "dior",
            "chanel",
            "louis vuitton",
            "ipad pro",
        ]
    )


default_config = DetectorConfig()

