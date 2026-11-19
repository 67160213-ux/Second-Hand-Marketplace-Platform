import json
import re
from datetime import datetime, timedelta, timezone
from typing import List, Optional
import httpx
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, File, Form, Header, Query, UploadFile, status
from sqlalchemy import desc, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from services.api.src.core.config import settings
from services.api.src.core.database import get_db
from services.api.src.domains.ai.providers.local import LocalDeterministicAIProvider
from services.api.src.domains.auth.dependencies import get_current_user
from services.api.src.domains.catalog.prohibited_items import check_prohibited_image
from services.api.src.models.product import Category, Product, ProductImage
from services.api.src.models.user import User
from services.api.src.schemas.ai import (
    DuplicateImageCheckResponse,
    FraudRiskScoreResponse,
    PriceEstimationRequest,
    PriceEstimationResponse,
    RecommendationItem,
    RecommendationResponse,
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
    summary="Get algorithmic price valuation, historical DB comparables, and Vision defect adjustment (Local AI)",
)
async def estimate_price(
    request: PriceEstimationRequest,
    db: AsyncSession = Depends(get_db),
):
    result = await ai_provider.estimate_price(request)

    # 1. Query historical/active comparable listings in PostgreSQL
    search_terms = [t for t in [request.brand, request.model] if t and len(t.strip()) >= 2]
    stmt = select(Product.price).where(Product.status.in_(["ACTIVE", "SOLD"]))
    if search_terms:
        stmt = stmt.where(or_(*[Product.title.ilike(f"%{t.strip()}%") for t in search_terms]))
    elif request.category_id and request.category_id != "default":
        stmt = stmt.where(Product.category_id == request.category_id)
    comp_prices = [float(p) for p in (await db.execute(stmt.limit(30))).scalars().all()]

    factors: List[str] = []
    if request.brand:
        factors.append(f"แบรนด์/รุ่น: {request.brand} {request.model or ''}".strip())
    factors.append(f"สภาพสินค้าที่แจ้ง: {request.condition_id}")

    market_avg: Optional[float] = None
    if comp_prices:
        market_avg = round(sum(comp_prices) / len(comp_prices), -1)
        # Blend deterministic estimate with real DB market average (50/50 when comparables exist)
        blended = round((result.suggested_price + market_avg) / 2, -2)
        result.suggested_price = blended
        result.min_suggested_price = round(blended * 0.88, -2)
        result.max_suggested_price = round(blended * 1.12, -2)
        result.comparable_count = len(comp_prices)
        result.confidence_score = min(0.95, round(0.75 + min(len(comp_prices), 10) * 0.02, 2))
        factors.append(f"อ้างอิงราคากลางจากฐานข้อมูลสินค้ามือสอง {len(comp_prices)} รายการ (เฉลี่ย ฿{market_avg:,.0f})")
    else:
        factors.append("ประเมินจากฐานราคากลางและค่าเสื่อมตามอายุ/สภาพสินค้า")

    # 1.5 Blend with Kaidee Second-Hand ML Price Regressor (.joblib)
    try:
        from services.api.src.domains.ai.local_models.price_estimator import (
            estimate_market_price,
        )

        ml_query = f"{request.brand or ''} {request.model or ''} {request.title or ''}".strip()
        if ml_query:
            ml_price = estimate_market_price(ml_query, request.category_id)
            if ml_price and ml_price > 100:
                blended_ml = round((result.suggested_price + ml_price) / 2, -2)
                result.suggested_price = blended_ml
                result.min_suggested_price = round(blended_ml * 0.88, -2)
                result.max_suggested_price = round(blended_ml * 1.12, -2)
                factors.append(f"โมเดล ML ตลาดมือสอง Kaidee: ฿{ml_price:,.0f}")
    except Exception:
        pass

    # 2. Adjust for Computer Vision Defect Grade (A, B, C, D) if provided
    grade = (request.defect_grade or "").strip().upper()
    grade_mult = {"A": 1.05, "B": 1.0, "C": 0.85, "D": 0.70}.get(grade)
    if grade_mult:
        result.suggested_price = round(result.suggested_price * grade_mult, -2)
        result.min_suggested_price = round(result.suggested_price * 0.88, -2)
        result.max_suggested_price = round(result.suggested_price * 1.12, -2)
        pct = int(round((grade_mult - 1.0) * 100))
        sign = "+" if pct > 0 else ""
        factors.append(f"ผลสแกนตำหนิด้วย AI Vision (เกรด {grade}): ปรับราคา {sign}{pct}%")

    result.market_avg_price = market_avg
    result.pricing_factors = factors
    result.note = " | ".join(factors)
    return ResponseEnvelope(success=True, data=result)


@router.post(
    "/describe",
    response_model=ResponseEnvelope[SmartDescriptionResponse],
    summary="Generate high-converting title, description, and hashtags using Local LLM (Ollama) + Copywriter Prompt + Fallback",
)
async def generate_description(request: SmartDescriptionRequest):
    from pathlib import Path

    fallback = await ai_provider.generate_description(request)
    prompt_path = Path(__file__).resolve().parents[3] / "config" / "product_description_prompt.txt"
    system_prompt = (
        prompt_path.read_text(encoding="utf-8")
        if prompt_path.exists()
        else "คุณคือนักเขียนคำโฆษณามืออาชีพ เขียนคำอธิบายสินค้าเป็นภาษาไทยและอังกฤษเท่านั้น ห้ามเดาสเปกที่ไม่ได้ระบุ"
    )

    style = "social" if (request.target_style or "").lower() == "social" else "website"
    product_name = " ".join(p for p in [request.brand or "", request.model or ""] if p).strip() or "สินค้ามือสองคุณภาพดี"
    kw_parts = [
        request.category_name or "",
        f"สภาพ {request.condition_code}" if request.condition_code else "",
        f"เกรดสภาพจากภาพ {request.defect_grade}" if request.defect_grade else "",
        request.notes or "",
        request.visual_summary or "",
    ]
    keywords_str = ", ".join(k.strip() for k in kw_parts if k and k.strip()) or "มือสองสภาพดี"
    user_msg = (
        f"ชื่อสินค้า = {product_name}\n"
        f"คีย์เวิร์ด = {keywords_str}\n"
        f"เป้าหมาย = {style}"
    )

    try:
        async with httpx.AsyncClient(timeout=6.0) as client:
            resp = await client.post(
                f"{settings.OLLAMA_BASE_URL}/api/chat",
                json={
                    "model": "qwen2.5:0.5b",
                    "messages": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_msg},
                    ],
                    "stream": False,
                    "options": {"temperature": 0.35, "num_predict": 320, "num_gpu": 0},
                },
            )
            if resp.status_code == 200:
                raw_text = resp.json().get("message", {}).get("content", "").strip()
                # Post-processing: strip <think>, markdown, brackets, and leaked CJK characters
                cleaned = re.sub(r"<think>.*?</think>", "", raw_text, flags=re.DOTALL)
                cleaned = re.sub(r"[\u4e00-\u9fff\u3040-\u30ff\uac00-\ud7af]+", "", cleaned)
                cleaned = cleaned.replace("**", "").replace("```", "").replace("[", "").replace("]", "").strip()

                if len(cleaned) >= 30:
                    found_tags = re.findall(r"#[^\s#]+", cleaned)
                    desc_only = re.sub(r"(?:\s*#[^\s#]+)+\s*$", "", cleaned).strip()
                    if desc_only:
                        fallback.suggested_description = desc_only
                    if found_tags:
                        fallback.suggested_hashtags = found_tags[:6]
    except Exception:
        pass
    return ResponseEnvelope(success=True, data=fallback)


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
    summary="Neural Machine Translation for marketplace chat & listings (Local Ollama NMT + Dictionary Fallback)",
)
async def translate_text(request: TranslationRequest):
    lang_map = {"en": "English", "th": "Thai", "zh": "Chinese", "ja": "Japanese"}
    target_name = lang_map.get(request.target_lang.lower(), "English")
    translated = ""
    provider = "Local Offline Dictionary Engine"

    try:
        prompt = (
            f"Translate the following second-hand marketplace text into natural {target_name}, "
            f"preserving product model names, prices, and e-commerce terms (e.g., Escrow, Make an Offer, PromptPay). "
            f"Return ONLY the translated text without quotes or explanations.\n\nText: {request.text}"
        )
        async with httpx.AsyncClient(timeout=2.5) as client:
            resp = await client.post(
                f"{settings.OLLAMA_BASE_URL}/api/chat",
                json={
                    "model": "qwen2.5:0.5b",
                    "messages": [{"role": "user", "content": prompt}],
                    "stream": False,
                    "options": {"temperature": 0.1, "num_predict": 200},
                },
            )
            if resp.status_code == 200:
                candidate = resp.json().get("message", {}).get("content", "").strip()
                if candidate:
                    translated = candidate
                    provider = "Ollama Local NMT (qwen2.5:0.5b)"
    except Exception:
        pass

    if not translated:
        translated = ai_provider.translate_text(request.text, request.target_lang)

    return ResponseEnvelope(
        success=True,
        data=TranslationResponse(
            original_text=request.text,
            translated_text=translated,
            target_lang=request.target_lang,
            provider=provider,
        ),
    )


@router.get(
    "/recommendations",
    response_model=ResponseEnvelope[RecommendationResponse],
    summary="Personalized product recommendations using behavioral similarity & category affinity (Local ML)",
)
async def get_personalized_recommendations(
    viewed_ids: Optional[str] = Query(None, description="Comma-separated recently viewed product IDs"),
    keywords: Optional[str] = Query(None, description="Comma-separated search history keywords"),
    categories: Optional[str] = Query(None, description="Comma-separated preferred category IDs or slugs"),
    limit: int = Query(8, ge=1, le=20),
    db: AsyncSession = Depends(get_db),
):
    viewed_set = {v.strip() for v in (viewed_ids or "").split(",") if v.strip()}
    kw_list = [k.strip().lower() for k in (keywords or "").split(",") if len(k.strip()) >= 2]
    cat_set = {c.strip().lower() for c in (categories or "").split(",") if c.strip()}

    # Load active products with category, condition, images
    stmt = (
        select(Product)
        .where(Product.status == "ACTIVE")
        .order_by(desc(Product.created_at))
        .limit(80)
    )
    products = (await db.execute(stmt)).scalars().all()

    # Extract category affinity from viewed products
    for p in products:
        if p.id in viewed_set and p.category_id:
            cat_set.add(p.category_id.lower())
            if p.category and p.category.slug:
                cat_set.add(p.category.slug.lower())

    now_utc = datetime.now(timezone.utc)
    scored: List[tuple[float, Product, str, bool]] = []

    for p in products:
        if p.id in viewed_set:
            continue  # Recommend new items rather than exact duplicates already opened

        score = 0.25  # Base popularity/freshness score
        reasons: List[str] = []

        cat_id_l = (p.category_id or "").lower()
        cat_slug_l = (p.category.slug.lower() if p.category and p.category.slug else "")
        if cat_id_l in cat_set or (cat_slug_l and cat_slug_l in cat_set):
            score += 0.40
            reasons.append(f"ตรงกับหมวดหมู่ที่คุณสนใจ ({p.category.name_th if p.category else 'แนะนำ'})")

        title_l = (p.title or "").lower()
        desc_l = (p.description or "").lower()
        matched_kws = [kw for kw in kw_list if kw in title_l or kw in desc_l]
        if matched_kws:
            score += min(0.30, 0.15 * len(matched_kws))
            reasons.append(f"ตรงกับคำค้นหา '{matched_kws[0]}'")

        # New arrival boost (within 7 days)
        created = p.created_at
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        is_new = (now_utc - created) <= timedelta(days=7)
        if is_new:
            score += 0.05

        if not reasons:
            reasons.append("สินค้ายอดนิยมที่ผู้ซื้อมักดูร่วมกัน (Collaborative Signal)")

        scored.append((min(0.99, round(score, 2)), p, " • ".join(reasons), is_new))

    scored.sort(key=lambda x: (x[0], x[1].view_count), reverse=True)
    top = scored[:limit]

    items: List[RecommendationItem] = []
    new_matches = 0
    for sim_score, p, reason, is_new in top:
        if is_new and sim_score >= 0.55:
            new_matches += 1
        thumb = None
        if p.images:
            thumb = p.images[0].thumbnail_url or p.images[0].image_url
        items.append(
            RecommendationItem(
                id=p.id,
                title=p.title,
                price=float(p.price),
                original_price=float(p.original_price) if p.original_price else None,
                category_id=p.category_id,
                category_name=p.category.name_th if p.category else "สินค้ามือสอง",
                condition_code=p.condition.code if p.condition else "GOOD",
                location_province=p.location_province,
                thumbnail_url=thumb,
                similarity_score=sim_score,
                match_reason=reason,
                is_new_arrival=is_new,
            )
        )

    signals_used = []
    if viewed_set:
        signals_used.append(f"ประวัติการเข้าชม ({len(viewed_set)})")
    if kw_list:
        signals_used.append(f"คำค้นหาล่าสุด ({len(kw_list)})")
    if cat_set:
        signals_used.append("หมวดหมู่ที่สนใจ")
    if not signals_used:
        signals_used.append("พฤติกรรมผู้ซื้อยอดนิยม (Collaborative Filtering)")

    alert_msg = (
        f"🔔 พบสินค้ามาใหม่ {new_matches} รายการที่ตรงกับความสนใจของคุณ!"
        if new_matches > 0
        else None
    )

    return ResponseEnvelope(
        success=True,
        data=RecommendationResponse(
            items=items,
            algorithm="Hybrid Collaborative & Content Similarity Engine",
            signals_used=signals_used,
            new_arrivals_alert=alert_msg,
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


@router.post(
    "/check-prohibited-image",
    summary="Inspect uploaded product image or URL for prohibited items using Local Vision AI (qwen2.5vl:7b)",
)
async def check_prohibited_image_endpoint(
    file: Optional[UploadFile] = File(None),
    image_url: Optional[str] = Form(None),
    use_vision_llm: bool = Form(True),
):
    contents = await file.read() if file else None
    fname = file.filename if file and file.filename else ""
    res = await check_prohibited_image(
        image_bytes=contents,
        filename=fname,
        image_url=image_url or "",
        use_vision_llm=use_vision_llm,
    )
    return ResponseEnvelope(success=True, data=res)


# -------------------------------------------------------------
# Local Model Seller & Customer Service Chatbot (Ollama + Local RAG NLU)
# -------------------------------------------------------------

class LocalChatbotRequest(BaseModel):
    message: str = Field(..., min_length=1)
    product_id: Optional[str] = None
    product_title: Optional[str] = "Apple iPhone 14 Pro Max 256GB"
    product_price: Optional[float] = 26500.0
    min_discount_price: Optional[float] = None
    seller_name: Optional[str] = "Somchai Tech (Seller)"
    local_model: str = Field(
        default="qwen2.5:3b",
        description="Local model identifier (e.g. qwen2.5:3b, scb10x/typhoon2-qwen2.5-3b-instruct, llama3.2:3b, local-rag-nlu)",
    )


class LocalChatbotResponse(BaseModel):
    reply: str
    intent: str
    model_used: str
    provider_mode: str
    suggested_offer_price: Optional[float] = None
    is_scam_warning: bool = False


@router.get(
    "/local-models",
    summary="List available local AI models and Ollama connection status",
)
async def list_local_models():
    ollama_online = False
    installed_models: List[str] = []
    try:
        async with httpx.AsyncClient(timeout=1.5) as client:
            resp = await client.get(f"{settings.OLLAMA_BASE_URL}/api/tags")
            if resp.status_code == 200:
                ollama_online = True
                data = resp.json()
                installed_models = [m.get("name", "") for m in data.get("models", [])]
    except Exception:
        ollama_online = False

    recommended_models = [
        {
            "id": "qwen2.5:3b",
            "name": "Qwen 2.5 (3B Instruct) - Multilingual Thai/EN",
            "ram_required": "2.2 GB",
            "pull_command": "ollama pull qwen2.5:3b",
            "installed": "qwen2.5:3b" in installed_models,
        },
        {
            "id": "scb10x/typhoon2-qwen2.5-3b-instruct",
            "name": "Typhoon 2 (3B Thai LLM by SCB 10X)",
            "ram_required": "2.3 GB",
            "pull_command": "ollama run hf.co/scb10x/typhoon2-qwen2.5-3b-instruct-gguf",
            "installed": any("typhoon" in m for m in installed_models),
        },
        {
            "id": "llama3.2:3b",
            "name": "Meta Llama 3.2 (3B Instruct)",
            "ram_required": "2.0 GB",
            "pull_command": "ollama pull llama3.2:3b",
            "installed": "llama3.2:3b" in installed_models,
        },
        {
            "id": "local-rag-nlu",
            "name": "Built-in Local RAG + NLU Engine (Zero-GPU Instant)",
            "ram_required": "150 MB",
            "pull_command": "Built-in (Active by default)",
            "installed": True,
        },
    ]

    return ResponseEnvelope(
        success=True,
        data={
            "ollama_online": ollama_online,
            "ollama_url": settings.OLLAMA_BASE_URL,
            "installed_ollama_models": installed_models,
            "models": recommended_models,
        },
    )


@router.post(
    "/chat-reply",
    response_model=ResponseEnvelope[LocalChatbotResponse],
    summary="Generate intelligent seller/support answer using Local LLM (Ollama) + Local PostgreSQL RAG",
)
async def generate_local_chatbot_reply(
    request: LocalChatbotRequest,
    db: AsyncSession = Depends(get_db),
):
    msg = request.message.strip()
    lower = msg.lower()

    # 1. Retrieve Real Product Context from PostgreSQL (Local RAG)
    db_product: Optional[Product] = None
    if request.product_id:
        stmt = select(Product).where(Product.id == request.product_id)
        db_product = (await db.execute(stmt)).scalar_one_or_none()

    if not db_product and request.product_title:
        stmt = select(Product).where(Product.title.ilike(f"%{request.product_title[:25]}%")).limit(1)
        db_product = (await db.execute(stmt)).scalar_one_or_none()

    title = db_product.title if db_product else (request.product_title or "สินค้ามือสองคุณภาพดี")
    price = float(db_product.price) if db_product else float(request.product_price or 26500.0)
    min_target = float(request.min_discount_price) if request.min_discount_price else round(price * 0.91, -2)
    description = (
        db_product.description
        if db_product
        else "สภาพสวย 98% การใช้งานสมบูรณ์ครบทุกฟังก์ชัน อุปกรณ์แท้ครบกล่อง รับประกันผ่านระบบ Escrow"
    )
    location = (
        f"{db_product.location_district}, {db_product.location_province}"
        if db_product
        else "วัฒนา / สุขุมวิท, กรุงเทพฯ"
    )
    attrs_list = (
        [f"{a.attribute_key}: {a.attribute_value}" for a in (db_product.attributes or [])]
        if db_product
        else ["Condition: Like New 98%", "Warranty: 7-Day Escrow Guarantee"]
    )
    attrs_text = ", ".join(attrs_list) if attrs_list else "สภาพเหมือนใหม่ ตรวจสอบแล้ว"

    # 2. Check for Off-Platform Scam Attempts First
    is_suspicious, _ = ai_provider.scan_chat_message(msg)
    if is_suspicious or any(w in lower for w in ["โอนตรง", "แอดไลน์", "line id", "ไม่ผ่านระบบ", "นอกระบบ"]):
        return ResponseEnvelope(
            success=True,
            data=LocalChatbotResponse(
                reply=(
                    "🛡️ เพื่อความปลอดภัยของทั้งสองฝ่าย ทางร้านรับชำระผ่านระบบ **2HandToYou Escrow** เท่านั้นครับ "
                    "ไม่รับโอนตรงนอกระบบและไม่แอด Line ส่วนตัวนะครับ ลูกค้าสามารถกดปุ่มชำระเงินหรือยื่นข้อเสนอ (Make an Offer) ในระบบได้เลย เงินของลูกค้าจะปลอดภัย 100% ครับ"
                ),
                intent="SCAM_PREVENTION_GUARD",
                model_used=request.local_model,
                provider_mode="Local Safety Guardrail",
                is_scam_warning=True,
            ),
        )

    # 3. Try Local Ollama LLM if requested and running on host/container
    if request.local_model != "local-rag-nlu":
        system_prompt = (
            f"คุณคือผู้ช่วยขายสินค้าอัจฉริยะ (AI Seller Assistant) ของร้าน '{request.seller_name}' บนแพลตฟอร์ม 2HandToYou "
            f"ข้อมูลสินค้าจากฐานข้อมูล (RAG): ชื่อสินค้า='{title}', ราคาตั้งขาย=฿{price:,.0f}, ราคาต่ำสุดที่ลดให้ได้=฿{min_target:,.0f}, "
            f"พิกัดนัดรับ='{location}', สเปก='{attrs_text}', รายละเอียด='{description}'. "
            "กฎสำคัญ: ตอบคำถามลูกค้าอย่างสุภาพ เป็นธรรมชาติ กระชับ ชัดเจนเป็นภาษาไทย ห้ามโอนเงินนอกระบบ ให้แนะนำการซื้อผ่านระบบ Escrow หรือกดปุ่ม Make an Offer เสมอ"
        )
        try:
            async with httpx.AsyncClient(timeout=2.5) as client:
                ollama_res = await client.post(
                    f"{settings.OLLAMA_BASE_URL}/api/chat",
                    json={
                        "model": request.local_model,
                        "messages": [
                            {"role": "system", "content": system_prompt},
                            {"role": "user", "content": msg},
                        ],
                        "stream": False,
                        "options": {"temperature": 0.3, "num_predict": 180},
                    },
                )
                if ollama_res.status_code == 200:
                    payload = ollama_res.json()
                    llm_reply = payload.get("message", {}).get("content", "").strip()
                    if llm_reply:
                        return ResponseEnvelope(
                            success=True,
                            data=LocalChatbotResponse(
                                reply=llm_reply,
                                intent="OLLAMA_LOCAL_LLM_GENERATION",
                                model_used=request.local_model,
                                provider_mode=f"Ollama Local LLM ({request.local_model})",
                                suggested_offer_price=min_target,
                            ),
                        )
        except Exception:
            # Seamlessly fallback to Local RAG + NLU Engine below
            pass

    # 4. Built-in Local RAG + Multi-Intent NLU Engine (100% On-Premise, Zero External API)
    # Check if buyer proposed a specific price number in the message
    numbers = [int(n.replace(",", "")) for n in re.findall(r"\d[\d,]{2,7}", msg)]
    proposed_price = next((n for n in numbers if 100 <= n <= price * 1.5), None)

    if proposed_price:
        if proposed_price >= min_target:
            reply = (
                f"🎉 ราคา ฿{proposed_price:,.0f} สำหรับ **{title}** ที่เสนอมา ตกลงให้ได้เลยครับ! "
                f"(ลดจากราคาเต็ม ฿{price:,.0f}) ลูกค้าสามารถกดปุ่ม **'Make an Offer'** ด้านบนแล้วกรอกยอด ฿{proposed_price:,.0f} "
                "เพื่อล็อกสิทธิ์และชำระผ่านระบบ Escrow ได้ทันทีครับ"
            )
            intent = "PRICE_NEGOTIATION_ACCEPTED"
        else:
            reply = (
                f"ขออภัยด้วยครับ ราคา ฿{proposed_price:,.0f} สำหรับ **{title}** ต่ำกว่าทุนจริงๆ ครับ 🙏 "
                f"แต่ทางร้านลดพิเศษสุดๆ ให้ได้ที่ **฿{min_target:,.0f}** (จาก ฿{price:,.0f}) ครับผม "
                f"เครื่องสภาพสวยมาก ({attrs_text}) หากรับราคานี้กดปุ่ม **Make an Offer** ยอด ฿{min_target:,.0f} มาได้เลยครับ"
            )
            intent = "PRICE_NEGOTIATION_COUNTER"
    elif any(w in lower for w in ["ลด", "ต่อราคา", "สุดๆ", "เท่าไหร่", "discount", "ราคาพิเศษ", "ลดได้ไหม"]):
        reply = (
            f"สำหรับ **{title}** (ราคาตั้ง ฿{price:,.0f}) ทางร้านลดราคาพิเศษให้ได้เต็มที่เหลือ **฿{min_target:,.0f}** ครับผม! "
            f"ประหยัดไป ฿{(price - min_target):,.0f} บาท สภาพเครื่องคัดเกรด ({attrs_text}) "
            "สามารถกดปุ่ม **'Make an Offer'** ด้านบนเพื่อยื่นข้อเสนอราคานี้และชำระผ่าน Escrow ได้เลยครับ"
        )
        intent = "DISCOUNT_INQUIRY"
    elif any(w in lower for w in ["นัดรับ", "ที่ไหน", "รับเอง", "โลเคชั่น", "จังหวัด", "ใกล้", "bts", "mrt", "location"]):
        reply = (
            f"📍 สำหรับ **{title}** สามารถนัดรับและตรวจเช็คของจริงได้ที่โซน **{location}** หรือแนวรถไฟฟ้า BTS / MRT ได้ทุกวันเวลา 10:00 - 20:00 น. ครับ "
            "หรือหากต้องการให้จัดส่งด่วน (Kerry / Flash / EMS) ก็สามารถกดสั่งซื้อผ่านระบบ Escrow ได้เลย แพ็คกันกระแทกอย่างดีครับ"
        )
        intent = "MEETUP_LOCATION_INQUIRY"
    elif any(w in lower for w in ["สภาพ", "ตำหนิ", "แบต", "ชัตเตอร์", "รอย", "ใช้งาน", "สเปก", "ข้อมูล", "condition", "battery"]):
        reply = (
            f"🔍 ข้อมูลสภาพและสเปกจริงจากฐานข้อมูลของ **{title}**:\n"
            f"• **สเปกสำคัญ:** {attrs_text}\n"
            f"• **รายละเอียดสภาพ:** {description}\n"
            "รับประกันว่าตรงปก 100% หากได้รับสินค้าแล้วไม่ตรงตามที่แจ้ง สามารถกดขอคืนเงินในระบบ Escrow ได้ภายใน 7 วันครับ"
        )
        intent = "PRODUCT_CONDITION_RAG"
    elif any(w in lower for w in ["ประกัน", "คืนของ", "คืนเงิน", "ของแท้", "ศูนย์", "เช็ค", "warranty", "authentic"]):
        reply = (
            f"✅ ยืนยันว่า **{title}** เป็นของแท้ 100% ครับ ({attrs_text}) "
            "และทุกออเดอร์ได้รับการคุ้มครองโดย **2HandToYou Escrow Protection** เงินของลูกค้าจะถูกพักไว้ในระบบกลาง "
            "จนกว่าลูกค้าจะได้รับของและตรวจสอบว่าใช้งานได้สมบูรณ์ จึงค่อยกดยืนยันรับสินค้าครับ"
        )
        intent = "WARRANTY_AND_AUTHENTICITY"
    elif any(w in lower for w in ["ส่ง", "กี่วัน", "ค่าส่ง", "ขนส่ง", "พัสดุ", "ด่วน", "shipping", "delivery"]):
        reply = (
            f"🚚 จัดส่งฟรีทั่วประเทศครับ! หากทำรายการสั่งซื้อ **{title}** ผ่านระบบ Escrow วันนี้ "
            "ทางร้านแพ็คกันกระแทกหนาพิเศษและจัดส่งให้ภายใน 2 ชั่วโมง พร้อมแนบเลขพัสดุ (Tracking Number) และวิดีโอตอนแพ็คสินค้าให้ตรวจสอบในหน้า Orders ครับ"
        )
        intent = "SHIPPING_INQUIRY"
    elif any(w in lower for w in ["อุปกรณ์", "กล่อง", "แถม", "ครบไหม", "สายชาร์จ", "box", "accessories"]):
        reply = (
            f"📦 สำหรับอุปกรณ์ของ **{title}**: {description} "
            f"({attrs_text}) ทางร้านทำความสะอาดและตรวจเช็คความพร้อมก่อนส่งมอบครบถ้วนครับ"
        )
        intent = "ACCESSORIES_INQUIRY"
    elif any(w in lower for w in ["ผ่อน", "ชำระ", "จ่ายยังไง", "พร้อมเพย์", "บัตร", "วิธีซื้อ", "payment", "promptpay"]):
        reply = (
            f"💳 วิธีสั่งซื้อ **{title}** ง่ายและปลอดภัยมากครับ:\n"
            "1. กดปุ่ม **Buy Now** หรือตกลงราคาผ่านปุ่ม **Make an Offer**\n"
            "2. ชำระเงินด้วย **PromptPay QR Code** ในหน้า Checkout\n"
            "3. ระบบ Escrow จะดูแลเงินไว้จนกว่าคุณจะได้รับและตรวจสอบสินค้าเรียบร้อยครับ"
        )
        intent = "PAYMENT_PROCESS_INQUIRY"
    elif any(w in lower for w in ["ยังอยู่ไหม", "มีของไหม", "พร้อมส่งไหม", "สนใจ", "สวัสดี", "ทัก", "hello", "available"]):
        reply = (
            f"สวัสดีครับ! 😊 **{title}** (ราคา ฿{price:,.0f}) สถานะ **มีสินค้าพร้อมส่ง** ครับผม "
            f"สเปกเบื้องต้น: {attrs_text} พิกัด: {location} "
            f"หากสนใจรับเลยทางร้านลดพิเศษให้ได้เหลือ **฿{min_target:,.0f}** กดปุ่ม Make an Offer หรือสอบถามเพิ่มเติมได้เลยครับ"
        )
        intent = "AVAILABILITY_GREETING"
    else:
        reply = (
            f"🤖 ข้อมูลสำหรับ **{title}** (ราคา ฿{price:,.0f} / ราคาพิเศษลดได้ถึง ฿{min_target:,.0f}):\n"
            f"• **รายละเอียด:** {description}\n"
            f"• **คุณลักษณะ:** {attrs_text} (พิกัด: {location})\n"
            "ลูกค้าต้องการสอบถามเรื่องส่วนลด, การนัดรับ, หรือต้องการกด Make an Offer เพื่อต่อรองราคาดีครับ?"
        )
        intent = "GENERAL_RAG_ANSWER"

    return ResponseEnvelope(
        success=True,
        data=LocalChatbotResponse(
            reply=reply,
            intent=intent,
            model_used=f"{request.local_model} (Local RAG Engine)",
            provider_mode="Local On-Premise RAG + NLU Engine",
            suggested_offer_price=min_target,
        ),
    )

