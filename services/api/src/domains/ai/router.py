from typing import Optional
from fastapi import APIRouter, Depends, File, Form, UploadFile, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from services.api.src.core.database import get_db
from services.api.src.domains.ai.providers.local import LocalDeterministicAIProvider
from services.api.src.domains.auth.dependencies import get_current_user
from services.api.src.models.product import ProductImage
from services.api.src.models.user import User
from services.api.src.schemas.ai import (
    DuplicateImageCheckResponse,
    FraudRiskScoreResponse,
    PriceEstimationRequest,
    PriceEstimationResponse,
    SmartDescriptionRequest,
    SmartDescriptionResponse,
)
from services.api.src.schemas.common import ResponseEnvelope

router = APIRouter(prefix="/ai", tags=["AI Intelligence"])
ai_provider = LocalDeterministicAIProvider()


@router.post(
    "/estimate-price",
    response_model=ResponseEnvelope[PriceEstimationResponse],
    summary="Get algorithmic price valuation and fair market range",
)
async def estimate_price(request: PriceEstimationRequest):
    result = await ai_provider.estimate_price(request)
    return ResponseEnvelope(success=True, data=result)


@router.post(
    "/describe",
    response_model=ResponseEnvelope[SmartDescriptionResponse],
    summary="Generate high-converting title, description, and hashtags",
)
async def generate_description(request: SmartDescriptionRequest):
    result = await ai_provider.generate_description(request)
    return ResponseEnvelope(success=True, data=result)


@router.post(
    "/check-image",
    response_model=ResponseEnvelope[DuplicateImageCheckResponse],
    summary="Check image against catalog for duplicates and perceptual similarity",
)
async def check_image(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    contents = await file.read()

    # Query all active image hashes from database
    stmt = select(ProductImage.product_id, ProductImage.phash).where(
        ProductImage.phash.is_not(None)
    )
    result = await db.execute(stmt)
    existing_hashes = [(row[0], row[1]) for row in result.all()]

    check_res = await ai_provider.detect_duplicate_image(contents, existing_hashes)
    return ResponseEnvelope(success=True, data=check_res)


@router.post(
    "/fraud-check",
    response_model=ResponseEnvelope[FraudRiskScoreResponse],
    summary="Evaluate listing fraud and scam risk",
)
async def fraud_check(
    title: str = Form(...),
    description: str = Form(...),
    price: float = Form(...),
    user_age_days: int = Form(10),
):
    score_res = await ai_provider.evaluate_fraud_risk(
        title=title,
        description=description,
        price=price,
        user_age_days=user_age_days,
    )
    return ResponseEnvelope(success=True, data=score_res)

