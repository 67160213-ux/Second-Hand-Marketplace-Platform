from typing import List, Optional
from pydantic import BaseModel, Field


class PriceEstimationRequest(BaseModel):
    category_id: str
    condition_id: str
    brand: Optional[str] = None
    model: Optional[str] = None
    original_price: Optional[float] = None
    age_months: Optional[int] = None


class PriceEstimationResponse(BaseModel):
    suggested_price: float
    min_suggested_price: float
    max_suggested_price: float
    confidence_score: float
    currency: str = "THB"
    comparable_count: int
    note: str = "Price estimates are advisory and not guaranteed."


class SmartDescriptionRequest(BaseModel):
    brand: Optional[str] = None
    model: Optional[str] = None
    category_name: Optional[str] = None
    condition_code: Optional[str] = None
    notes: Optional[str] = None
    image_urls: List[str] = Field(default_factory=list)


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

