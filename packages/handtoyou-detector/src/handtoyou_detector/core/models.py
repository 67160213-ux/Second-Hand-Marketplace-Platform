"""Data models and IPO schema definitions for HandToYou Detection & Intelligence Engine.

Strictly aligned with the 2HandToYou IPO Specifications:
- Feature 1: Personalized Recommendation (Collaborative Filtering)
- Feature 2: Automated Price Estimation (Econometric & Defect Appraisal)
- Feature 3: Fraud & Anomaly Detection (Scam Keywords & Price Anomalies)
- Feature 4: Duplicate Image Detection (Perceptual Image Hashing)
- Feature 5: Smart Description Generator (NLP Synthesis & SEO Hashtags)
- Feature 6: Multi-language Translation (Commerce Context Translation)
"""

from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Dict, List, Optional
from pydantic import BaseModel, Field


class SeverityLevel(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class ModerationAction(str, Enum):
    APPROVE = "APPROVE"
    REQUIRE_REVIEW = "REQUIRE_REVIEW"
    REJECT = "REJECT"
    SUSPEND_LISTING = "SUSPEND_LISTING"


class ProductCondition(str, Enum):
    NEW = "NEW"
    LIKE_NEW = "LIKE_NEW"
    GOOD = "GOOD"
    FAIR = "FAIR"
    POOR = "POOR"


# ---------------------------------------------------------
# Feature 3: Fraud & Anomaly Detection (IPO #3)
# ---------------------------------------------------------

class FraudCheckInput(BaseModel):
    """Input specification for listing fraud & anomaly detection."""
    title: str = Field(..., description="Product listing title", min_length=2)
    description: str = Field(..., description="Product description text")
    price: float = Field(..., description="Seller proposed listing price in THB", ge=0.0)
    market_baseline_price: Optional[float] = Field(
        None, description="Known average market price for this item/category if available"
    )
    seller_age_days: int = Field(
        10, description="Age of the seller account in days", ge=0
    )
    seller_verified: bool = Field(
        False, description="Whether the seller has completed KYC-Lite verification"
    )
    seller_reports_count: int = Field(
        0, description="Number of past user complaints/reports against seller", ge=0
    )


class FraudCheckResult(BaseModel):
    """Output specification for fraud & anomaly detection."""
    risk_score: float = Field(..., ge=0.0, le=1.0, description="Calculated risk score 0.0 to 1.0")
    severity: SeverityLevel = Field(..., description="Risk severity tier")
    recommended_action: ModerationAction = Field(..., description="Recommended system/moderation action")
    is_suspended: bool = Field(False, description="Whether listing should be immediately suspended/held")
    flagged_reasons: List[str] = Field(default_factory=list, description="Detailed explanation of detected flags")
    price_anomaly_detected: bool = Field(False, description="Whether severe under/over pricing was detected")
    price_deviation_pct: Optional[float] = Field(None, description="Percentage deviation from market price")


class ChatScanInput(BaseModel):
    """Input specification for real-time chat scam screening."""
    message: str = Field(..., description="Chat message content", min_length=1)


class ChatScanResult(BaseModel):
    """Output specification for real-time chat scam screening."""
    is_suspicious: bool = Field(..., description="True if scam/off-platform pattern detected")
    warnings: List[str] = Field(default_factory=list, description="Specific detected safety violations")
    safety_banner_th: Optional[str] = Field(None, description="Localized Thai safety alert for buyer/seller")
    safety_banner_en: Optional[str] = Field(None, description="English safety alert for buyer/seller")


# ---------------------------------------------------------
# Feature 4: Duplicate Image Detection (IPO #4)
# ---------------------------------------------------------

class ImageHashResult(BaseModel):
    """Perceptual hash computed from an image."""
    dhash: str = Field(..., description="64-bit difference hash in hex")
    ahash: Optional[str] = Field(None, description="64-bit average hash in hex")
    image_width: int
    image_height: int


class DuplicateCheckInput(BaseModel):
    """Input for checking an image against an existing hash registry."""
    image_bytes: bytes = Field(..., description="Raw bytes of the newly uploaded image")
    gallery_hashes: List[tuple[str, str]] = Field(
        default_factory=list,
        description="List of (item_id, hex_hash) pairs representing existing images in system",
    )
    similarity_threshold: float = Field(
        0.88, ge=0.5, le=1.0, description="Cosine/Hamming similarity threshold to trigger duplicate alert"
    )


class DuplicateCheckResult(BaseModel):
    """Output specification for duplicate image detection."""
    is_duplicate: bool = Field(..., description="True if perceptual match exceeds threshold")
    computed_hash: str = Field(..., description="Hex perceptual hash of uploaded image")
    highest_similarity: float = Field(..., ge=0.0, le=1.0, description="Highest similarity score (0-1)")
    matching_item_ids: List[str] = Field(default_factory=list, description="IDs of matching duplicate items")
    warning_message_th: Optional[str] = Field(None, description="Thai alert against image impersonation")
    details: str = Field(..., description="Technical audit log details")


# ---------------------------------------------------------
# Feature 2: Automated Price Estimation (IPO #2)
# ---------------------------------------------------------

class PriceValuationInput(BaseModel):
    """Input specification for automated second-hand price estimation."""
    brand: Optional[str] = Field(None, description="Brand name (e.g., Apple, Sony, Canon)")
    model: Optional[str] = Field(None, description="Model name (e.g., iPhone 13, WH-1000XM4)")
    category_id: Optional[str] = Field("general", description="Category identifier")
    condition: ProductCondition = Field(ProductCondition.GOOD, description="Condition grade")
    original_price: Optional[float] = Field(None, description="Original MSRP or retail purchase price", ge=0.0)
    age_months: int = Field(6, description="Estimated age of item in months", ge=0)
    detected_defects_count: int = Field(0, description="Defects or flaws found via CV inspection", ge=0)


class PriceFactorBreakdown(BaseModel):
    """Report analyzing factors determining the valuation."""
    baseline_retail: float
    condition_multiplier: float
    age_depreciation_multiplier: float
    defect_deduction: float
    estimated_depreciation_pct: float


class PriceValuationResult(BaseModel):
    """Output specification for automated price estimation."""
    suggested_price: float = Field(..., description="Suggested median selling price in THB")
    min_suggested_price: float = Field(..., description="Recommended lower selling bound in THB")
    max_suggested_price: float = Field(..., description="Recommended upper selling bound in THB")
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence score of estimate")
    currency: str = "THB"
    factor_breakdown: PriceFactorBreakdown = Field(..., description="Itemized valuation factors")
    disclaimer: str = Field(
        "Price estimates are algorithmic advisories based on market patterns and do not guarantee final transaction value."
    )


# ---------------------------------------------------------
# Feature 1: Personalized Recommendation (IPO #1)
# ---------------------------------------------------------

class UserInteraction(BaseModel):
    """User interaction record for collaborative filtering."""
    user_id: str
    item_id: str
    weight: float = Field(1.0, description="1.0 for view, 3.0 for wishlist, 5.0 for purchase")
    category: str


class RecommendationInput(BaseModel):
    """Input specification for recommendation engine."""
    target_user_id: str
    interactions: List[UserInteraction] = Field(default_factory=list)
    available_items: List[Dict[str, Any]] = Field(default_factory=list)
    top_k: int = Field(10, ge=1, le=50)


class ItemRecommendation(BaseModel):
    """Single recommended item result."""
    item_id: str
    score: float = Field(..., description="Similarity or preference score")
    reason: str = Field(..., description="Human-readable explanation of why this was recommended")


class RecommendationResult(BaseModel):
    """Output specification for personalized recommendations."""
    target_user_id: str
    recommendations: List[ItemRecommendation] = Field(default_factory=list)
    algorithm_used: str = "Collaborative Filtering + Category Preference Vector"
    total_recommendations: int


# ---------------------------------------------------------
# Feature 5: Smart Description Generator (IPO #5)
# ---------------------------------------------------------

class SmartDescriptionInput(BaseModel):
    """Input specification for smart description generation."""
    title_short: str = Field(..., min_length=2, description="Short product title or name")
    brand: Optional[str] = None
    model: Optional[str] = None
    category_name: Optional[str] = "General"
    condition: ProductCondition = ProductCondition.GOOD
    seller_notes: Optional[str] = None


class SmartDescriptionResult(BaseModel):
    """Output specification for smart description generation."""
    generated_title: str
    generated_description_markdown: str
    key_selling_points: List[str]
    search_keywords: List[str]
    seo_hashtags: List[str]


# ---------------------------------------------------------
# Feature 6: Multi-language Translation (IPO #6)
# ---------------------------------------------------------

class TranslationInput(BaseModel):
    """Input specification for commerce multi-language translation."""
    text: str = Field(..., min_length=1)
    source_lang: str = Field("auto", description="Source language ('th', 'en', 'auto')")
    target_lang: str = Field("en", description="Target language ('th' or 'en')")


class TranslationResult(BaseModel):
    """Output specification for commerce translation."""
    original_text: str
    translated_text: str
    source_lang: str
    target_lang: str
    confidence: float = 0.95
    engine: str = "Local Second-Hand Domain Lexical Transformer"


# ---------------------------------------------------------
# Advanced Feature 7: Proof-of-Possession & Stock Photo Detector
# ---------------------------------------------------------

class PhotoAuthenticityInput(BaseModel):
    """Input specification for real photo vs stock/scraped image detection."""
    image_bytes: bytes = Field(..., description="Raw bytes of the uploaded photo")
    expected_seller_name: Optional[str] = Field(
        None, description="Username or seller ID that should appear on verification note"
    )


class PhotoAuthenticityResult(BaseModel):
    """Output specification for photo authenticity & proof of possession."""
    is_authentic_real_photo: bool = Field(
        ..., description="True if determined to be genuine physical photo taken in natural environment"
    )
    is_stock_photo: bool = Field(
        ..., description="True if detected as white studio commercial catalog or web scraped image"
    )
    stock_photo_confidence: float = Field(..., ge=0.0, le=1.0)
    has_verification_tag: bool = Field(
        ..., description="True if handwritten name/date paper note was detected in frame"
    )
    badge: str = Field(
        ..., description="Public trust badge ('VERIFIED_REAL_PHOTO', 'NATURAL_PHOTO', 'STOCK_SUSPECTED')"
    )
    details: str = Field(..., description="Technical audit details of background and lighting analysis")


# ---------------------------------------------------------
# Advanced Feature 8: Visual Defect & Condition Grading
# ---------------------------------------------------------

class ConditionGrade(str, Enum):
    GRADE_A = "GRADE_A"  # Like New / Flawless
    GRADE_B = "GRADE_B"  # Good condition / Minor micro-scratches
    GRADE_C = "GRADE_C"  # Fair condition / Noticeable scratches or minor dents
    GRADE_D = "GRADE_D"  # Poor / Severe cracks or deep damage


class VisualDefectInput(BaseModel):
    """Input specification for AI visual defect scanning."""
    image_bytes: bytes = Field(..., description="Close-up photo bytes of product surface/screen")
    category: Optional[str] = Field("electronics", description="Category context (electronics, fashion, etc.)")


class VisualDefectResult(BaseModel):
    """Output specification for visual defect and condition grading."""
    grade: ConditionGrade = Field(..., description="Objective condition grade A/B/C/D")
    clarity_score: float = Field(..., ge=0.0, le=1.0, description="Image sharpness & focus quality")
    defect_count: int = Field(..., ge=0, description="Estimated count of detected scratches/cracks")
    defect_severity: SeverityLevel = Field(..., description="Severity of detected surface anomalies")
    suggested_condition_discount_pct: float = Field(
        ..., description="Recommended percentage markdown from retail due to visual flaws"
    )
    defect_summary_th: str = Field(..., description="Thai human-readable summary of detected defects")
    technical_metrics: Dict[str, float] = Field(default_factory=dict)


# ---------------------------------------------------------
# Advanced Feature 9: Auto-Cataloging & Spec Extraction
# ---------------------------------------------------------

class AutoCatalogInput(BaseModel):
    """Input specification for automated category and spec extraction."""
    title_hint: str = Field(..., description="Short title, user description, or voice prompt")
    image_bytes: Optional[bytes] = Field(None, description="Optional photo bytes for visual classification")


class AutoCatalogResult(BaseModel):
    """Output specification for auto-cataloging and spec extraction."""
    predicted_category: str = Field(..., description="Predicted top-level marketplace category")
    predicted_subcategory: str = Field(..., description="Specific subcategory")
    predicted_brand: Optional[str] = Field(None, description="Extracted brand name")
    predicted_model: Optional[str] = Field(None, description="Extracted model or series name")
    extracted_specs: Dict[str, Any] = Field(
        default_factory=dict, description="Key specifications (storage, RAM, color, size, etc.)"
    )
    confidence: float = Field(..., ge=0.0, le=1.0)
    suggested_tags: List[str] = Field(default_factory=list)


# ---------------------------------------------------------
# Advanced Feature 10: Dispute Resolution Evidence Comparator
# ---------------------------------------------------------

class DisputeResolutionRecommendation(str, Enum):
    REFUND_BUYER = "REFUND_BUYER"
    RELEASE_TO_SELLER = "RELEASE_TO_SELLER"
    REQUIRE_MORE_EVIDENCE = "REQUIRE_MORE_EVIDENCE"
    MANUAL_INVESTIGATION = "MANUAL_INVESTIGATION"


class DisputeEvidenceInput(BaseModel):
    """Input specification for buyer-seller dispute evidence comparison."""
    dispute_id: str
    claimed_defect_description: str
    pre_shipment_image_bytes: bytes = Field(..., description="Seller listing / pre-shipment photo")
    post_delivery_image_bytes: bytes = Field(..., description="Buyer unboxing / post-delivery defect photo")


class DisputeEvidenceResult(BaseModel):
    """Output specification for dispute resolution evidence analysis."""
    dispute_id: str
    evidence_match_score: float = Field(
        ..., ge=0.0, le=1.0, description="Visual similarity score between items"
    )
    defect_originated_prior_to_shipment: bool = Field(
        ..., description="True if defect was already visible in seller's original photos"
    )
    defect_newly_introduced_in_transit: bool = Field(
        ..., description="True if defect appears exclusively in buyer unboxing photo"
    )
    recommendation: DisputeResolutionRecommendation
    confidence: float = Field(..., ge=0.0, le=1.0)
    rationale_th: str = Field(..., description="Thai objective reasoning report for human moderator")


