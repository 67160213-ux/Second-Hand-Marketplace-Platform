# 2HandToYou 🤝🤖
> **Open-Source AI-Powered Second-Hand Marketplace Platform**

[![CI Status](https://img.shields.io/badge/build-passing-brightgreen)](#)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue.svg)](LICENSE)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.111+-009688.svg?logo=fastapi)](https://fastapi.tiangolo.com)
[![Next.js](https://img.shields.io/badge/Next.js-14-black.svg?logo=next.js)](https://nextjs.org)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-336791.svg?logo=postgresql)](https://postgresql.org)
[![PDPA Ready](https://img.shields.io/badge/Privacy-PDPA%20Compliant-emerald)](#)

**2HandToYou** is a modern, extensible second-hand marketplace engineered to solve asymmetric information, pricing uncertainty, and marketplace fraud by natively embedding machine learning and computer vision into every transaction.

---

## 🌟 Key Capabilities

- **🤖 Native AI Valuation Engine:** Algorithmic price guidance analyzing depreciation curves and market transaction history.
- **🖼️ Perceptual Hashing & Duplicate Photo Shield:** Prevents stock photo reuse and re-uploaded scam images using $pHash$ and Hamming distance detection.
- **✨ Multimodal Smart Description Generator:** Generates high-converting titles, bullet-point specs, and hashtags from product details in seconds.
- **🛡️ Real-Time Fraud & Anomaly Shield:** Proactively identifies suspicious off-platform contact attempts and pricing anomalies prior to publication.
- **💬 Real-Time In-Chat Offers & Counter-Offers:** Live WebSocket buyer-seller chat with in-app structured price negotiations and automatic item lock reservation.
- **📦 Escrow-Ready Order State Machine:** Complete commerce flow from offer acceptance to payment, tracked shipping, and verified reviews.
- **🔒 PDPA & OWASP Compliant:** Granular data subject consent, encryption at rest, and zero plaintext credentials with Argon2id hashing.

---

## 🛡️ Standalone Open-Source AI Detection Engine (`packages/handtoyou-detector`)

The marketplace AI detection and intelligence system is packaged as an independent, open-source library that external platforms, researchers, and developers can use or extend directly:

- **100% Local AI Execution:** Runs entirely on CPU with zero cloud API costs and zero external vendor lock-in.
- **Strict IPO Implementation:** Implements all 6 modules from `2HandToYou_IPO_Template (Feature AI).xlsx`:
  1. `RecommendationEngine`: Collaborative filtering & user behavior similarity
  2. `PriceValuator`: Econometric condition decay matrix & defect deduction
  3. `FraudShield`: Prohibited keywords, scam phrases, luxury severe price anomalies, and real-time chat screening
  4. `DuplicateDetector`: Perceptual difference hashing (`dHash`/`aHash`) and bitwise Hamming distance
  5. `SmartDescriptionGenerator`: SEO hashtags & buyer assurance copy
  6. `MarketplaceTranslator`: Domain-adapted offline Thai ⇄ English commerce translation
- **Multiple Integration Modes:**
  - **Python SDK:** `from handtoyou_detector import FraudShield, DuplicateDetector, PriceValuator`
  - **Standalone Microservice:** Run `uvicorn handtoyou_detector.server:app --port 8000` with full Swagger docs
  - **CLI Tool:** Run `python -m handtoyou_detector.cli scan-chat "แอดไลน์โอนตรง"`
  - **Extensible Plugin System:** Community developers can register custom PyTorch, YOLO, or LLM plugins via `BaseDetectorPlugin`

👉 Full documentation, IPO matrices, and examples: [`packages/handtoyou-detector/README.md`](packages/handtoyou-detector/README.md)

---

## 🏗️ Architecture Overview

The system is architected as a **Modular Monolith** for core marketplace operations, separating AI capabilities through decoupled provider interfaces (`BaseAIProvider`):

```
apps/
  ├── web/                 # Next.js 14 App Router (Tailwind + shadcn/ui)
packages/
  └── handtoyou-detector/  # Open-Source Local AI Detection Engine (Fraud, Hashing, Price Valuation)
services/
  └── api/                 # FastAPI Modular Monolith (Auth, Catalog, Chat, Orders)
infrastructure/
  └── docker/              # Nginx, MinIO, Redis, PostgreSQL orchestration
docs/
  └── architecture/        # Master Architecture Blueprint & ERDs
```

Full architecture specifications and Mermaid diagrams are available in [`docs/architecture/PROJECT_BLUEPRINT.md`](docs/architecture/PROJECT_BLUEPRINT.md).

---

## 🚀 Quick Start (Local Development)

### Prerequisites
- Python 3.11+
- Node.js 18+
- Docker & Docker Compose (Optional for local SQLite/Redis mode)

### 1. Clone the Repository
```bash
git clone https://github.com/2handtoyou/2handtoyou.git
cd 2handtoyou
```

### 2. Configure Environment
```bash
cp .env.example .env
```

### 3. Run Backend (FastAPI)
```bash
# Set up Python virtual environment
python -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Install dependencies
pip install -r services/api/requirements.txt

# Run automated tests
pytest services/api/tests

# Launch development API server
uvicorn services.api.src.main:app --reload --port 8000
```
API Documentation will be live at: [http://localhost:8000/api/v1/docs](http://localhost:8000/api/v1/docs)

### 4. Run Frontend (Next.js)
```bash
npm install
npm run dev --workspace=apps/web
```
Web Application will be live at: [http://localhost:3000](http://localhost:3000)

### 5. Running with Docker Compose (Full Stack)
```bash
docker compose up -d
```

---

## 🧪 Testing

The platform includes unit, integration, and E2E test suites:

```bash
# Run backend pytest suite
pytest -v services/api/tests
```

All 8 integration test scenarios (Auth, Catalog FTS, Price Estimation, Image Hashing, Fraud Shield, Wishlist/Cart/Checkout, and Real-Time Chat Negotiations) pass in under 2.5 seconds.

---

## 🤝 Contributing

We welcome community contributors, students, and researchers! Please read our [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md) before submitting pull requests.

---

## 📄 License

Licensed under the Apache License, Version 2.0. See [LICENSE](LICENSE) for details.

