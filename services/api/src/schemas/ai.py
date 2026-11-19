from typing import List, Optional
from pydantic import BaseModel, Field


class PriceEstimationRequest(BaseModel):
    category_id: str
    condition_id: str
    brand: Optional[str] = None
    model: Optional[str] = None
    original_price: Optional[float] = None
    age_months: Optional[int] = None
    defect_grade: Optional[str] = None
    title: Optional[str] = None


class PriceEstimationResponse(BaseModel):
    suggested_price: float
    min_suggested_price: float
    max_suggested_price: float
    confidence_score: float
    currency: str = "THB"
    comparable_count: int
    market_avg_price: Optional[float] = None
    pricing_factors: List[str] = Field(default_factory=list)
    note: str = "Price estimates are advisory and not guaranteed."


class SmartDescriptionRequest(BaseModel):
    brand: Optional[str] = None
    model: Optional[str] = None
    category_name: Optional[str] = None
    condition_code: Optional[str] = None
    notes: Optional[str] = None
    image_urls: List[str] = Field(default_factory=list)
    target_style: str = Field("website", description="'website' (formal/SEO) or 'social' (concise/bullets)")
    defect_grade: Optional[str] = None
    visual_summary: Optional[str] = None


class SmartDescriptionResponse(BaseModel):
    suggested_title: str
    suggested_description: str
    suggested_features: List[str]
    suggested_keywords: List[str]
    suggested_hashtags: List[str]


class DuplicateImageCheckResponse(BaseModel):
    is_duplicate: bool
    highest_similarity: float
    matching_product_ids: List[str]
    details: str


class FraudRiskScoreResponse(BaseModel):
    risk_score: float = Field(..., ge=0.0, le=1.0)
    severity: str  # LOW, MEDIUM, HIGH, CRITICAL
    flagged_reasons: List[str]
    recommended_action: str  # APPROVE, REQUIRE_REVIEW, REJECT


class RecommendationItem(BaseModel):
    id: str
    title: str
    price: float
    original_price: Optional[float] = None
    category_id: str
    category_name: str
    condition_code: str = "GOOD"
    location_province: str = "Bangkok"
    thumbnail_url: Optional[str] = None
    similarity_score: float
    match_reason: str
    is_new_arrival: bool = False


class RecommendationResponse(BaseModel):
    items: List[RecommendationItem]
    algorithm: str
    signals_used: List[str]
    new_arrivals_alert: Optional[str] = None

