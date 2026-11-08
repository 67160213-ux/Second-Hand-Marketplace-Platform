from typing import List, Optional
from pydantic import BaseModel, Field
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
from handtoyou_detector import (
    AutoCatalogInput,
    DisputeEvidenceInput,
    PhotoAuthenticityInput,
    VisualDefectInput,
)

router = APIRouter(prefix="/ai", tags=["Local AI Intelligence"])
ai_provider = LocalDeterministicAIProvider()


class TranslationRequest(BaseModel):
    text: str = Field(..., min_length=1)
    target_lang: str = Field("en", description="'en' for English or 'th' for Thai")


class TranslationResponse(BaseModel):
    original_text: str
    translated_text: str
    target_lang: str
    provider: str = "Local Offline Dictionary Engine"


class ChatScanRequest(BaseModel):
    content: str = Field(..., min_length=1)


class ChatScanResponse(BaseModel):
    is_suspicious: bool
    warnings: List[str]
    safety_recommendation: Optional[str] = None


@router.post(
    "/estimate-price",
    response_model=ResponseEnvelope[PriceEstimationResponse],
    summary="Get algorithmic price valuation and fair market range (Local AI)",
)
async def estimate_price(request: PriceEstimationRequest):
    result = await ai_provider.estimate_price(request)
    return ResponseEnvelope(success=True, data=result)


@router.post(
    "/describe",
    response_model=ResponseEnvelope[SmartDescriptionResponse],
    summary="Generate high-converting title, description, and hashtags (Local AI)",
)
async def generate_description(request: SmartDescriptionRequest):
    result = await ai_provider.generate_description(request)
    return ResponseEnvelope(success=True, data=result)


@router.post(
    "/check-image",
    response_model=ResponseEnvelope[DuplicateImageCheckResponse],
    summary="Check image against catalog for duplicates and perceptual similarity (Local pHash)",
)
async def check_image(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    contents = await file.read()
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
    summary="Evaluate listing fraud and scam risk (Local AI)",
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


@router.post(
    "/translate",
    response_model=ResponseEnvelope[TranslationResponse],
    summary="Offline terminology translation between Thai and English (Local AI)",
)
async def translate_text(request: TranslationRequest):
    translated = ai_provider.translate_text(request.text, request.target_lang)
    return ResponseEnvelope(
        success=True,
        data=TranslationResponse(
            original_text=request.text,
            translated_text=translated,
            target_lang=request.target_lang,
        ),
    )


@router.post(
    "/scan-chat",
    response_model=ResponseEnvelope[ChatScanResponse],
    summary="Real-time scan for off-platform payment scam patterns in chat (Local AI)",
)
async def scan_chat(request: ChatScanRequest):
    is_suspicious, warnings = ai_provider.scan_chat_message(request.content)
    rec = None
    if is_suspicious:
        rec = "คำเตือนความปลอดภัย: ห้ามโอนเงินผ่านบัญชีส่วนตัวหรือคุยผ่าน Line นอกระบบ เพื่อความคุ้มครองจาก 2HandToYou Escrow"

    return ResponseEnvelope(
        success=True,
        data=ChatScanResponse(
            is_suspicious=is_suspicious,
            warnings=warnings,
            safety_recommendation=rec,
        ),
    )


# -------------------------------------------------------------
# Advanced Features: Photo Authenticity, Defect Grading, Cataloging, Disputes
# -------------------------------------------------------------

@router.post(
    "/verify-photo",
    summary="Detect whether photo is genuine physical item vs white studio stock photo (Local AI)",
)
async def verify_photo(file: UploadFile = File(...)):
    contents = await file.read()
    res = ai_provider._authenticator.analyze(PhotoAuthenticityInput(image_bytes=contents))
    return ResponseEnvelope(success=True, data=res)


@router.post(
    "/grade-defects",
    summary="Inspect product surface photo for scratches/cracks and assign grade A/B/C/D (Local AI)",
)
async def grade_defects(file: UploadFile = File(...), category: str = Form("electronics")):
    contents = await file.read()
    res = ai_provider._defect_grader.inspect_defects(
        VisualDefectInput(image_bytes=contents, category=category)
    )
    return ResponseEnvelope(success=True, data=res)


@router.post(
    "/auto-catalog",
    summary="Auto-extract brand, model, specs, and category from title hint (Local AI)",
)
async def auto_catalog(payload: AutoCatalogInput):
    res = ai_provider._auto_cataloger.extract_specs(payload)
    return ResponseEnvelope(success=True, data=res)


@router.post(
    "/compare-evidence",
    summary="Compare pre-shipment listing photo vs buyer unboxing defect photo for dispute settling (Local AI)",
)
async def compare_dispute_evidence(
    dispute_id: str = Form(...),
    claimed_defect: str = Form("Transit damage claim"),
    pre_image: UploadFile = File(...),
    post_image: UploadFile = File(...),
):
    bytes_pre = await pre_image.read()
    bytes_post = await post_image.read()
    inp = DisputeEvidenceInput(
        dispute_id=dispute_id,
        claimed_defect_description=claimed_defect,
        pre_shipment_image_bytes=bytes_pre,
        post_delivery_image_bytes=bytes_post,
    )
    res = ai_provider._dispute_comparator.compare_evidence(inp)
    return ResponseEnvelope(success=True, data=res)
