# 🛡️ HandToYou AI Detection & Intelligence Engine

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python: 3.10+](https://img.shields.io/badge/Python-3.10%2B-brightgreen.svg)](pyproject.toml)
[![Architecture: Local AI](https://img.shields.io/badge/Architecture-Local%20AI%20(Zero%20Cloud%20Cost)-orange.svg)](README.md)
[![Tests: 100% Pass](https://img.shields.io/badge/Tests-100%25%20Passing-success.svg)](tests/)

**HandToYou Detector** is an open-source, modular, local AI detection and intelligence engine specifically engineered for second-hand marketplaces, e-commerce platforms, and classifieds communities.

It provides out-of-the-box protection against listing fraud, image theft/copyright impersonation, off-platform payment scams, and pricing anomalies, while delivering fair market valuations, personalized recommendations, and domain-adapted translations—**all running locally on standard CPUs with zero external cloud API costs**.

---

## 📋 IPO (Input-Process-Output) Specification Matrix

HandToYou Detector directly implements the standard **IPO Template** defined in `2HandToYou_IPO_Template (Feature AI).xlsx`:

| No. | Feature / Module (ฟีเจอร์/ระบบย่อย) | Input (ข้อมูลนำเข้า) | Process (กระบวนการทำงาน / Local AI) | Output (ผลลัพธ์ที่ได้) |
|:---:|:---|:---|:---|:---|
| **1** | **Personalized Recommendation**<br>(AI แนะนำสินค้าที่ตรงความสนใจ) | • User interaction history (clicks, views, purchases)<br>• Interested categories<br>• Available catalog candidates | • User-User Collaborative Filtering (Cosine similarity)<br>• Category affinity vector accumulation<br>• Popularity damping weights | • Top-K personalized product recommendations<br>• Human-readable recommendation explanations<br>• New item preference matching alerts |
| **2** | **Automated Price Estimation**<br>(AI ประเมินราคาสินค้ามือสอง) | • Brand & Model<br>• Product condition grade (New/Good/Poor)<br>• Original MSRP / retail purchase price<br>• Item age in months<br>• CV-detected defect count | • Condition retention decay curve<br>• Compound econometric monthly depreciation<br>• Visual defect penalty deduction matrix | • Recommended selling price (median THB)<br>• Fair price trading bounds (min / max)<br>• Itemized price factor breakdown report |
| **3** | **Fraud & Anomaly Detection**<br>(AI ตรวจจับประกาศผิดปกติ) | • Listing title & description text<br>• Proposed price vs. fair market baseline<br>• Seller age, KYC status, and dispute reports | • Off-platform payment pattern screening (Line, wire, deposit)<br>• Severe price anomaly & luxury undercutting detection<br>• Seller trust & dispute risk aggregation | • Risk score (0.00 – 1.00) & Severity (Low/Med/High/Critical)<br>• Automated listing suspension for critical risks<br>• Flagged violation reasons for moderation review |
| **4** | **Duplicate Image Detection**<br>(AI ตรวจสอบรูปภาพซ้ำ) | • Uploaded product image bytes<br>• Catalog gallery perceptual hash registry<br>• Configurable similarity threshold | • 64-bit Difference Hash (dHash) & Average Hash (aHash)<br>• Bitwise Hamming distance computation<br>• Batch distance comparison & ranking | • Duplicate verification status (Pass / Duplicate Found)<br>• Highest similarity percentage & matched item IDs<br>• Anti-impersonation notice for sellers |
| **5** | **Smart Description Generator**<br>(AI แนะนำคำอธิบายสินค้า) | • Short product name/title<br>• Brand & model<br>• Condition grade & seller raw notes | • NLP listing synthesis & structured Markdown generation<br>• Key selling point extraction<br>• Buyer escrow reassurance formatting | • High-converting listing title<br>• Structured Markdown description<br>• Search keywords & SEO hashtags (#) |
| **6** | **Multi-Language Translation**<br>(AI แปลข้อความหลายภาษา) | • In-flight chat messages<br>• Second-hand product descriptions | • Offline domain-adapted lexical translation<br>• Bidirectional Thai ⇄ English commerce preservation | • Instant translated message for seamless chat<br>• Escrow and transaction terminology consistency |
| **7** | **Proof-of-Possession & Stock Detector**<br>(AI ตรวจสอบรูปถ่ายของจริง vs สต็อก) | • Uploaded photo bytes<br>• Expected seller username/ID | • White studio background forensic boundary analysis<br>• Handwritten verification note (paper card OCR/variance) | • Real photo verification status (`is_authentic`)<br>• Stock photo detection & confidence score<br>• Trust badge (`VERIFIED_REAL_PHOTO`) |
| **8** | **Visual Defect & Condition Grading**<br>(AI ตรวจสอบรอยตำหนิและให้เกรดสภาพ) | • High-resolution surface/screen photo bytes<br>• Product category context | • Discrete Laplacian spatial 2nd derivative convolution<br>• High-frequency scratch/crack density anomaly scoring | • Objective condition grade (**Grade A/B/C/D**)<br>• Estimated defect count & clarity score<br>• Suggested discount deduction percentage |
| **9** | **Auto-Cataloging & Spec Extraction**<br>(AI จัดหมวดหมู่และดึงสเปกอัตโนมัติ) | • Short title hint or speech text snippet | • Multi-tier brand & series keyword extraction<br>• Storage, RAM, color, and category auto-matching | • Form auto-fill in 3 seconds<br>• Categorization, brand, model, and itemized specs |
| **10** | **Dispute Evidence Comparator**<br>(AI ผู้ช่วยไกล่เกลี่ยข้อพิพาท) | • Pre-shipment listing photo bytes<br>• Post-delivery buyer unboxing defect photo | • Perceptual dHash alignment verification<br>• Differential anomaly mapping (flaw origin forensics) | • Defect origination analysis (pre-existing vs transit)<br>• Recommendation (`REFUND_BUYER` / `SELLER`) |

---

## 🏛️ System Architecture

```mermaid
flowchart TD
    subgraph CoreEngine ["HandToYou AI Detection Engine (packages/handtoyou-detector)"]
        FS["FraudShield\n(IPO #3 + Chat Scam)"]
        DD["DuplicateDetector\n(IPO #4: dHash / aHash)"]
        PV["PriceValuator\n(IPO #2: Econometric Decay)"]
        RE["RecommendationEngine\n(IPO #1: Collaborative Filtering)"]
        SD["SmartDescriptionGenerator\n(IPO #5: Markdown & SEO)"]
        MT["MarketplaceTranslator\n(IPO #6: Commerce Lexicon)"]
        
        REG["PluginRegistry\n(Extensible Hook Architecture)"]
        REG -.->|Hooks| FS
        REG -.->|Hooks| DD
        REG -.->|Hooks| PV
    end

    subgraph CommunityPlugins ["Community & Custom ML Plugins"]
        P1["PyTorch / ONNX Embeddings"]
        P2["YOLOv8 Defect Inspector"]
        P3["Local LLM (Ollama / Qwen)"]
        P4["Crypto & Scammer Shield"]
    end

    P1 & P2 & P3 & P4 -->|Register| REG

    subgraph Consumers ["Consumers & Deployments"]
        CLI["Terminal CLI\n(python -m handtoyou_detector.cli)"]
        REST["Standalone FastAPI Server / Docker\n(:8000 REST API)"]
        PY["Python Library Import\n(from handtoyou_detector import ...)"]
        MKT["2HandToYou Marketplace Platform\n(services/api)"]
    end

    FS & DD & PV & RE & SD & MT --> CLI
    FS & DD & PV & RE & SD & MT --> REST
    FS & DD & PV & RE & SD & MT --> PY
    FS & DD & PV & RE & SD & MT --> MKT
```

---

## 🚀 Quickstart

### 1. Installation

#### As a Python Package
```bash
pip install handtoyou-detector
# Or install locally in editable mode:
pip install -e packages/handtoyou-detector
```

#### Run Standalone REST API Server
```bash
# Install with server dependencies:
pip install handtoyou-detector[server]

# Launch the microservice:
uvicorn handtoyou_detector.server:app --host 0.0.0.0 --port 8000
```
Interactive Swagger documentation will be available at: `http://localhost:8000/docs`

#### Run via Docker
```bash
docker build -t handtoyou-detector packages/handtoyou-detector
docker run -d -p 8000:8000 --name ai-detector handtoyou-detector
```

---

### 2. Python SDK Usage

#### Fraud & Chat Scam Screening
```python
from handtoyou_detector import FraudShield, FraudCheckInput, ChatScanInput

shield = FraudShield()

# Screen a suspicious product listing
result = shield.evaluate_listing(FraudCheckInput(
    title="iPhone 15 Pro Max 256GB",
    description="แอดไลน์มาคุย line: scammer99 โอนตรงลดให้ 2,000",
    price=1200.0,
    market_baseline_price=35000.0,
    seller_age_days=1,
))

print(result.risk_score)           # e.g., 0.95
print(result.severity)             # SeverityLevel.CRITICAL
print(result.recommended_action)   # ModerationAction.SUSPEND_LISTING
print(result.flagged_reasons)

# Screen an in-flight chat message
chat_check = shield.scan_chat_message(ChatScanInput(
    message="โอนเงินมัดจำเข้าบัญชี 123-4-56789-0 ได้เลยครับ"
))
print(chat_check.is_suspicious)    # True
print(chat_check.warnings)         # ["Soliciting direct off-platform wire payment bypass", ...]
```

#### Duplicate Image Hashing
```python
from handtoyou_detector import DuplicateDetector, DuplicateCheckInput

detector = DuplicateDetector()

# Extract 64-bit dHash
image_bytes = open("item_photo.jpg", "rb").read()
img_hash = detector.calculate_dhash(image_bytes)

# Compare with existing gallery
check_res = detector.check_duplicate(DuplicateCheckInput(
    image_bytes=image_bytes,
    gallery_hashes=[("existing-listing-42", img_hash)],
    similarity_threshold=0.88,
))

print(check_res.is_duplicate)      # True
print(check_res.highest_similarity)# 1.0 (100% match)
```

#### Second-Hand Fair Price Valuation
```python
from handtoyou_detector import PriceValuator, PriceValuationInput, ProductCondition

valuator = PriceValuator()

valuation = valuator.estimate_price(PriceValuationInput(
    brand="Sony",
    model="WH-1000XM4",
    condition=ProductCondition.GOOD,
    original_price=11990.0,
    age_months=12,
    detected_defects_count=1,
))

print(valuation.suggested_price)       # e.g., 5,750.71 THB
print(valuation.min_suggested_price)   # 5,060.63 THB
print(valuation.max_suggested_price)   # 6,440.80 THB
print(valuation.factor_breakdown)      # Itemized depreciation factors
```

---

### 3. Command-Line Interface (CLI)

Test detection rules immediately from your terminal without writing code:

```bash
# Scan a suspicious chat message
python -m handtoyou_detector.cli scan-chat "แอดไลน์โอนตรงเข้าบัญชี 123-4-56789-0"

# Evaluate listing fraud & extreme underpricing
python -m handtoyou_detector.cli fraud-check \
  --title "iPhone 15 Pro" \
  --price 1200 \
  --market-price 35000 \
  --seller-age-days 1

# Calculate fair market valuation
python -m handtoyou_detector.cli estimate-price \
  --brand Sony \
  --model "WH-1000XM4" \
  --condition GOOD \
  --original-price 11990 \
  --age-months 14

# Generate smart listing copy
python -m handtoyou_detector.cli describe \
  --title "MacBook Air M1" \
  --condition LIKE_NEW \
  --category "Laptops"

# Translate commerce phrases
python -m handtoyou_detector.cli translate "สภาพเหมือนใหม่ มีประกันศูนย์ พร้อมส่ง" --target en
```

---

## 🔌 Developing & Contributing Community Plugins

We encourage developers, researchers, and open-source contributors to extend the engine with custom models (e.g., PyTorch embeddings, YOLO defect detection, or LLM synthesis).

To create a plugin, inherit from `BaseDetectorPlugin` and register it into `global_registry`:

```python
from typing import Optional
from handtoyou_detector import (
    BaseDetectorPlugin,
    FraudCheckInput,
    FraudCheckResult,
    ModerationAction,
    SeverityLevel,
    global_registry,
)

class MyCustomFraudShield(BaseDetectorPlugin):
    @property
    def name(self) -> str:
        return "anti-crypto-scam"

    @property
    def version(self) -> str:
        return "1.0.0"

    def on_fraud_check(
        self, input_data: FraudCheckInput, current_result: FraudCheckResult
    ) -> Optional[FraudCheckResult]:
        content = f"{input_data.title} {input_data.description}".lower()
        if "usdt" in content or "binance pay" in content:
            new_flags = list(current_result.flagged_reasons)
            new_flags.append("Flagged: Untraceable cryptocurrency payment requested.")
            return FraudCheckResult(
                risk_score=1.0,
                severity=SeverityLevel.CRITICAL,
                recommended_action=ModerationAction.SUSPEND_LISTING,
                is_suspended=True,
                flagged_reasons=new_flags,
                price_anomaly_detected=current_result.price_anomaly_detected,
                price_deviation_pct=current_result.price_deviation_pct,
            )
        return None

# Register into the global runtime
global_registry.register(MyCustomFraudShield())
```

See [examples/05_custom_ml_plugin.py](examples/05_custom_ml_plugin.py) for a complete working implementation.

---

## 🧪 Testing

Run the comprehensive unit test suite:
```bash
pytest packages/handtoyou-detector/tests/ -v
```

All 18 unit tests cover:
- Prohibited pattern matching & chat scam screening.
- Difference hash & average hash bitwise distance verification.
- Econometric depreciation decay curves.
- User-item collaborative filtering similarity.
- Standalone FastAPI server endpoints.
- Third-party plugin isolation and hook lifecycle.

---

## 📄 License

This project is licensed under the **MIT License** — you are free to use, modify, embed, and commercialize this software without restrictions.

