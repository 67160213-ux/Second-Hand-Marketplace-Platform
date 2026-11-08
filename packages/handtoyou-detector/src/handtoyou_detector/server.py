"""Standalone FastAPI REST Server for HandToYou Detection & Intelligence Engine.

Allows external platforms (Node.js, Go, PHP, Java, Python) to deploy and call
the AI detection engine as an independent microservice via HTTP/JSON.
"""

import json
from typing import List, Optional
from fastapi import FastAPI, File, Form, UploadFile, status
from fastapi.middleware.cors import CORSMiddleware
from handtoyou_detector import (
    AutoCatalogInput,
    AutoCatalogResult,
    AutoCataloger,
    ChatScanInput,
    ChatScanResult,
    DetectorConfig,
    DisputeEvidenceComparator,
    DisputeEvidenceInput,
    DisputeEvidenceResult,
    DuplicateCheckInput,
    DuplicateCheckResult,
    DuplicateDetector,
    FraudCheckInput,
    FraudCheckResult,
    FraudShield,
    ImageHashResult,
    MarketplaceTranslator,
    PhotoAuthenticityInput,
    PhotoAuthenticityResult,
    PhotoAuthenticator,
    PriceValuationInput,
    PriceValuationResult,
    PriceValuator,
    RecommendationEngine,
    RecommendationInput,
    RecommendationResult,
    SmartDescriptionGenerator,
    SmartDescriptionInput,
    SmartDescriptionResult,
    TranslationInput,
    TranslationResult,
    VisualDefectGrader,
    VisualDefectInput,
    VisualDefectResult,
    __version__,
    global_registry,
)

app = FastAPI(
    title="HandToYou Open-Source AI Detection Engine API",
    description=(
        "Production-grade, zero-cloud-cost Local AI microservice for second-hand marketplaces. "
        "Provides Fraud Shield, Duplicate Image Hashing, Fair Price Valuation, "
        "Chat Scam Screening, Photo Authenticity, Visual Defect Grading, Auto-Cataloging, "
        "and Dispute Resolution Evidence Comparison."
    ),
    version=__version__,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize engines
fraud_shield = FraudShield()
duplicate_detector = DuplicateDetector()
price_valuator = PriceValuator()
recommender = RecommendationEngine()
describer = SmartDescriptionGenerator()
translator = MarketplaceTranslator()
authenticator = PhotoAuthenticator()
defect_grader = VisualDefectGrader()
auto_cataloger = AutoCataloger()
dispute_comparator = DisputeEvidenceComparator()


@app.get("/health", summary="Service Health Check")
def health_check():
    return {
        "status": "healthy",
        "service": "handtoyou-detector",
        "version": __version__,
        "active_plugins": len(global_registry.list_plugins()),
    }


# -------------------------------------------------------------
# Feature 3: Fraud & Anomaly Detection + Chat Scam Screening
# -------------------------------------------------------------

@app.post(
    "/v1/fraud/evaluate",
    response_model=FraudCheckResult,
    summary="Evaluate listing fraud and price anomaly risk (IPO #3)",
)
def evaluate_fraud(payload: FraudCheckInput):
    return fraud_shield.evaluate_listing(payload)


@app.post(
    "/v1/fraud/scan-chat",
    response_model=ChatScanResult,
    summary="Real-time scan for off-platform payment scam patterns in chat",
)
def scan_chat(payload: ChatScanInput):
    return fraud_shield.scan_chat_message(payload)


# -------------------------------------------------------------
# Feature 4: Duplicate Image Detection & Perceptual Hashing
# -------------------------------------------------------------

@app.post(
    "/v1/images/hash",
    response_model=ImageHashResult,
    summary="Calculate 64-bit dHash and aHash for an uploaded image",
)
async def compute_hash(image: UploadFile = File(...)):
    contents = await image.read()
    return duplicate_detector.compute_image_hashes(contents)


@app.post(
    "/v1/images/duplicate-check",
    response_model=DuplicateCheckResult,
    summary="Check uploaded image against existing gallery hashes for duplication (IPO #4)",
)
async def check_duplicate_image(
    image: UploadFile = File(...),
    gallery_hashes_json: str = Form("[]", description="JSON list of [item_id, hex_hash] pairs"),
    similarity_threshold: float = Form(0.88),
):
    contents = await image.read()
    try:
        gallery_list = json.loads(gallery_hashes_json)
    except Exception:
        gallery_list = []

    inp = DuplicateCheckInput(
        image_bytes=contents,
        gallery_hashes=gallery_list,
        similarity_threshold=similarity_threshold,
    )
    return duplicate_detector.check_duplicate(inp)


# -------------------------------------------------------------
# Feature 2: Automated Price Estimation
# -------------------------------------------------------------

@app.post(
    "/v1/valuation/estimate",
    response_model=PriceValuationResult,
    summary="Calculate fair second-hand selling valuation & price factor report (IPO #2)",
)
def estimate_price(payload: PriceValuationInput):
    return price_valuator.estimate_price(payload)


# -------------------------------------------------------------
# Feature 1: Personalized Recommendation
# -------------------------------------------------------------

@app.post(
    "/v1/recommendations/personalize",
    response_model=RecommendationResult,
    summary="Generate personalized item recommendations via Collaborative Filtering (IPO #1)",
)
def personalize_recommendations(payload: RecommendationInput):
    return recommender.recommend(payload)


# -------------------------------------------------------------
# Feature 5: Smart Description Generator
# -------------------------------------------------------------

@app.post(
    "/v1/listings/smart-description",
    response_model=SmartDescriptionResult,
    summary="Synthesize high-converting listing title, copy, and SEO hashtags (IPO #5)",
)
def generate_smart_description(payload: SmartDescriptionInput):
    return describer.generate(payload)


# -------------------------------------------------------------
# Feature 6: Multi-language Translation
# -------------------------------------------------------------

@app.post(
    "/v1/nlp/translate",
    response_model=TranslationResult,
    summary="Translate second-hand commerce terms between Thai and English (IPO #6)",
)
def translate_commerce_text(payload: TranslationInput):
    return translator.translate(payload)


# -------------------------------------------------------------
# Advanced Feature 7: Proof-of-Possession & Stock Photo Detector
# -------------------------------------------------------------

@app.post(
    "/v1/vision/verify-photo",
    response_model=PhotoAuthenticityResult,
    summary="Detect whether photo is genuine physical item vs white studio stock photo",
)
async def verify_photo(image: UploadFile = File(...)):
    contents = await image.read()
    return authenticator.analyze(PhotoAuthenticityInput(image_bytes=contents))


# -------------------------------------------------------------
# Advanced Feature 8: Visual Defect & Condition Grading
# -------------------------------------------------------------

@app.post(
    "/v1/vision/grade-defects",
    response_model=VisualDefectResult,
    summary="Inspect surface photo for scratches/cracks and assign condition grade A/B/C/D",
)
async def grade_defects(
    image: UploadFile = File(...),
    category: str = Form("electronics"),
):
    contents = await image.read()
    return defect_grader.inspect_defects(
        VisualDefectInput(image_bytes=contents, category=category)
    )


# -------------------------------------------------------------
# Advanced Feature 9: Auto-Cataloging & Spec Extraction
# -------------------------------------------------------------

@app.post(
    "/v1/catalog/auto-extract",
    response_model=AutoCatalogResult,
    summary="Auto-extract brand, model, specs, and category from title hint",
)
def auto_extract_catalog(payload: AutoCatalogInput):
    return auto_cataloger.extract_specs(payload)


# -------------------------------------------------------------
# Advanced Feature 10: Dispute Resolution Evidence Comparator
# -------------------------------------------------------------

@app.post(
    "/v1/disputes/compare-evidence",
    response_model=DisputeEvidenceResult,
    summary="Compare pre-shipment listing photo vs buyer unboxing defect photo for dispute settling",
)
async def compare_dispute_evidence(
    dispute_id: str = Form(...),
    claimed_defect: str = Form("Dispute damage claim"),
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
    return dispute_comparator.compare_evidence(inp)


# -------------------------------------------------------------
# Plugin Registry Introspection
# -------------------------------------------------------------

@app.get("/v1/plugins", summary="List active community plugins")
def list_plugins():
    return {"plugins": global_registry.list_plugins()}
