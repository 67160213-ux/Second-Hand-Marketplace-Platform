from abc import ABC, abstractmethod
from typing import List, Optional
from services.api.src.schemas.ai import (
    DuplicateImageCheckResponse,
    FraudRiskScoreResponse,
    PriceEstimationRequest,
    PriceEstimationResponse,
    SmartDescriptionRequest,
    SmartDescriptionResponse,
)


class BaseAIProvider(ABC):
    """Abstract interface decoupling all marketplace AI capabilities."""

    @abstractmethod
    async def estimate_price(self, request: PriceEstimationRequest) -> PriceEstimationResponse:
        """Estimate recommended selling price and acceptable price bounds."""
        pass

    @abstractmethod
    async def generate_description(
        self, request: SmartDescriptionRequest
    ) -> SmartDescriptionResponse:
        """Generate optimized product title, marketing copy, and key features."""
        pass

    @abstractmethod
    async def detect_duplicate_image(
        self, image_bytes: bytes, existing_hashes: List[tuple[str, str]]
    ) -> DuplicateImageCheckResponse:
        """Calculate perceptual hash and compare against catalog image hashes."""
        pass

    @abstractmethod
    async def evaluate_fraud_risk(
        self, title: str, description: str, price: float, user_age_days: int
    ) -> FraudRiskScoreResponse:
        """Analyze textual and pricing anomalies for scam / fraud detection."""
        pass

