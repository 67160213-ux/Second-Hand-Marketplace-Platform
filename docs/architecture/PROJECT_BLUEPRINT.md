# 2HandToYou: Master Architecture Blueprint & Requirements Specification
**Document Version:** 1.0.0-RELEASE  
**Classification:** Core System Architecture Document  
**Status:** Approved for Implementation  
**Project Lead:** Elite Engineering Team (Software Architect, Full-Stack, AI/ML, Database, UI/UX, DevOps, QA, Open-Source Community)

---

## 1. Executive Project Overview

**2HandToYou** is an enterprise-grade, community-driven, open-source second-hand marketplace platform engineered to bridge the gap between circular economy accessibility and state-of-the-art Artificial Intelligence. 

Modern consumer-to-consumer (C2C) and business-to-consumer (B2C) second-hand platforms suffer from systemic pain points: asymmetric product condition data, pricing uncertainty, rampant fraudulent listings, counterfeit goods, tedious manual listing creation, and fragmented cross-border/cross-language communication. 

2HandToYou resolves these issues by embedding autonomous, privacy-conscious AI models natively into the transactional workflow:
- **Computer Vision & Perceptual Hashing** detect image reuse, scrape fraud, and classify product conditions.
- **Dynamic Price Estimation Engine** analyzes historical marketplace transactions, condition decay curves, and market demand to suggest fair pricing.
- **Multimodal LLM Description Generator** drafts high-converting, accurate titles, descriptions, and attribute tags from uploaded photos with human-in-the-loop validation.
- **Real-Time Fraud & Anomaly Shield** evaluates behavioral and textual risk factors prior to listing publication.
- **Modular Monolith Foundation with AI Service Decoupling** guarantees rapid local development without premature microservices complexity while maintaining independent scalability.

The platform is published under an open-source license, engineered with extensible plugin hooks, provider adapters, standard Docker orchestration, and compliance with the Thailand Personal Data Protection Act (PDPA) and international privacy frameworks.

---

## 2. Problem Statement & Objectives

### 2.1 The Second-Hand Marketplace Dilemma
1. **The Trust Deficit:** Buyers hesitate to purchase high-value used items due to unverified seller claims, altered photos, and off-platform payment scams.
2. **Seller Listing Fatigue:** Composing search-optimized titles, writing comprehensive descriptions, cataloging technical specifications, and researching market prices creates massive friction, causing 40% of draft listings to be abandoned.
3. **Pricing Mismatch:** Overpriced goods fail to liquidate; underpriced goods are captured by predatory automated scraping bots, depriving legitimate community members of fair transactions.
4. **Walled Garden Platforms:** Existing commercial marketplaces impose exorbitant take-rates (10%–25%), lock user data, and offer zero developer extensibility or community governance.

### 2.2 Core Objectives
- **Objective 1 (Complete Marketplace Engine):** Provide an end-to-end commerce pipeline including multi-role auth, product lifecycle, faceted discovery, shopping cart, escrow-ready checkout, buyer-seller chat with in-app counter-offers, and verified reviews.
- **Objective 2 (Native AI Augmentation):** Integrate multimodal AI into the listing, search, and pricing pipelines as swappable, model-independent services.
- **Objective 3 (Trust & Safety by Design):** Enforce human-in-the-loop AI moderation, duplicate photo hashing, seller verification tiers, audit logs, and PDPA compliance.
- **Objective 4 (Extensible Plugin Architecture):** Expose stable event hooks and driver interfaces for third-party AI models, payment processors, and shipping logistics.
- **Objective 5 (Zero-Friction Local Setup):** Deliver a deterministic `docker-compose` environment enabling a new contributor to spin up frontend, backend, database, cache, storage, and mock AI in under 5 minutes.
- **Objective 6 (Production Scalability):** Build upon a clean Modular Monolith in FastAPI and Next.js, ready to scale horizontally behind reverse proxies and asynchronous workers.

---

## 3. Complete Feature Specification

### 3.1 Authentication & Identity Management
- **Self-Service Onboarding:** Email/password registration with Argon2id hashing and email token verification via secure magic links.
- **Dual Persona Model:** Every user account seamlessly operates as both a Buyer and a Seller without account switching.
- **Role-Based Access Control (RBAC):** Five deterministic roles: `Guest`, `Buyer`, `Seller`, `Moderator`, `Administrator`.
- **Identity & Verification (KYC-Lite):** Seller verification via National ID / Passport image upload to encrypted MinIO buckets, watermarked, reviewed by moderators, with automated face-matching verification hooks.
- **Session Management:** Secure HTTP-only JWTs with rotating refresh tokens stored in Redis with revocation blacklists.

### 3.2 Product & Catalog Management
- **Listing Lifecycle:** Draft $\rightarrow$ Under Review (AI/Manual) $\rightarrow$ Active $\rightarrow$ Reserved $\rightarrow$ Sold $\rightarrow$ Archived.
- **Condition Grading:** Standardized condition taxonomy: `New`, `Like New`, `Good`, `Fair`, `Poor`, accompanied by visual inspection criteria.
- **Multimodal Assets:** Upload up to 10 high-resolution images per listing with automated WebP compression, thumbnail generation, perceptual hashing, and EXIF sanitization.
- **Taxonomy & Attributes:** Hierarchical categories (e.g., Electronics $\rightarrow$ Computers $\rightarrow$ Laptops) with typed dynamic schema attributes (RAM, Storage, CPU, Screen Size, Battery Health).
- **Location Support:** City/District/Postal code indexing with optional geohash coordinates for proximity-based discovery.

### 3.3 Discovery & Search Engine
- **Hybrid Search Engine:** Combines PostgreSQL Full-Text Search (tsvector + tsquery with English and Thai dictionary tokenization) and vector semantic search.
- **Faceted Filtering:** Real-time multi-attribute facets (Category, Price range, Condition, Distance/Location, Seller Rating, Verification status).
- **Sorting Algorithms:** `Newest`, `Price: Low to High`, `Price: High to Low`, `Distance`, and `Relevance / Popularity` (decay-weighted view and favorite velocity).
- **Autocomplete & Suggestions:** Sub-millisecond prefix search powered by Redis sorted sets and category lookahead.

### 3.4 Shopping, Checkout & Order Pipeline
- **Wishlist & Saved Searches:** User wishlists with price-drop alerts triggered asynchronously.
- **Cart & Direct Checkout:** Flexible support for direct Buy-Now purchases or bundled multi-item checkouts from the same seller.
- **Order State Machine:** `Created` $\rightarrow$ `Payment Pending` $\rightarrow$ `Paid / In Escrow` $\rightarrow$ `Shipped` $\rightarrow$ `Delivered` $\rightarrow$ `Completed` (or `Disputed` / `Cancelled` / `Refunded`).
- **Payment & Shipping Adapter Interfaces:** Decoupled driver abstraction allowing immediate mock sandbox usage, PromptPay/Omise/Stripe for payments, and Thailand Post / Kerry Express / Flash Express for shipping label generation and webhook tracking.

### 3.5 Real-Time Communication & Negotiations
- **WebSocket Chat Engine:** Bidirectional real-time messaging backed by Redis Pub/Sub for horizontal node synchronization.
- **In-Chat Offers:** Structured negotiation widget enabling buyers to make formal monetary offers, with seller options to `Accept`, `Counter`, or `Reject`.
- **Offer-to-Order Conversion:** Accepted offers automatically generate a time-limited reserved order lock for the buyer.
- **Safety Watermarking:** In-chat scam detection monitors phone numbers, external banking accounts, line IDs, and abusive patterns, displaying proactive warnings to the buyer.

### 3.6 Reviews & Reputation System
- **Verified Purchase Requirement:** Reviews can exclusively be authored following a transition to `Completed` order status.
- **Two-Way Feedback:** Buyer rates Seller on item accuracy, packaging, and communication; Seller rates Buyer on transaction speed.
- **Composite Seller Trust Score:** Calculated via Bayesian average of historical ratings, completed order ratio, response time, and identity verification level.

---

## 4. Functional & Non-Functional Requirements

### 4.1 Functional Requirements (FR)
| ID | Domain | Requirement Description | Priority |
| :--- | :--- | :--- | :--- |
| **FR-01** | Auth | User registration, password reset, email verification, and secure login with rate limiting. | P0 |
| **FR-02** | Auth | RBAC enforcement across all REST endpoints and WebSocket channels. | P0 |
| **FR-03** | Product | Multi-image upload with client-side preview, S3 storage, and thumbnail generation. | P0 |
| **FR-04** | Product | Listing CRUD with validation for price, category, condition, location, and inventory. | P0 |
| **FR-05** | Discovery | Text search with Thai/English stemmers, category hierarchy filtering, and price range sorting. | P0 |
| **FR-06** | Chat | Real-time chat with delivery confirmation, unread badge counters, and media attachments. | P0 |
| **FR-07** | Negotiation | In-chat offer submission, counter-offer, acceptance, and automated listing reservation. | P0 |
| **FR-08** | Order | Order creation, payment adapter interface, status transitions, and tracking number binding. | P0 |
| **FR-09** | Reviews | 5-star rating and textual review submission restricted to verified completed orders. | P1 |
| **FR-10** | AI Vision | Automated perceptual hash computation ($pHash$) and duplicate photo detection against existing catalog. | P1 |
| **FR-11** | AI Price | Algorithmic price recommendation returning min, max, and median suggested selling prices. | P1 |
| **FR-12** | AI Text | Vision-to-Text and LLM prompt orchestrator generating SEO-optimized titles and descriptions. | P1 |
| **FR-13** | AI Safety | Listing content and image moderation pipeline assigning risk scores ($0.0 - 1.0$) prior to publishing. | P1 |
| **FR-14** | Admin | Moderation dashboard to inspect flagged listings, adjudicate disputes, and ban abusive users. | P0 |
| **FR-15** | Plugin | Extensible hook lifecycle executing registered external plugins safely. | P2 |

### 4.2 Non-Functional Requirements (NFR)
- **Performance:** 95th percentile (P95) API response time $< 150\text{ ms}$ for non-AI queries under a nominal load of 1,000 requests/sec. Product search response time $< 100\text{ ms}$.
- **Scalability:** Stateless backend architecture supporting horizontal pod autoscaling (HPA). Database read replicas for read-heavy catalog traffic.
- **Availability:** 99.9% uptime target. Graceful degradation: if AI services are unavailable, listings are queued for async moderation without blocking the seller.
- **Security:** Zero plaintext credentials. Argon2id password hashing. AES-256 encryption at rest for KYC assets. OWASP Top 10 compliance. Rate limiting via Redis sliding window.
- **Data Privacy:** Full compliance with Thailand Personal Data Protection Act (PDPA). Explicit consent collection, granular data subject access request (DSAR) export, and right-to-erasure (hard deletion or cryptographic pseudonymization).
- **Internationalization (i18n):** Native support for Thai (`th-TH`) and English (`en-US`) across all UI elements, notification templates, and system messages.

---

## 5. User Roles and Permissions Matrix

| Permission / Capability | Guest | Buyer | Seller | Moderator | Administrator |
| :--- | :---: | :---: | :---: | :---: | :---: |
| Browse / Search Active Listings | ✅ | ✅ | ✅ | ✅ | ✅ |
| View Public Seller Profiles & Reviews | ✅ | ✅ | ✅ | ✅ | ✅ |
| Add Items to Wishlist / Cart | ❌ | ✅ | ✅ | ✅ | ✅ |
| Initiate Chat / Make Counter-Offer | ❌ | ✅ | ✅ | ✅ | ✅ |
| Create / Edit / Delete Own Listings | ❌ | ❌ | ✅ | ✅ | ✅ |
| Access AI Smart Description & Pricing | ❌ | ❌ | ✅ | ✅ | ✅ |
| Submit Seller Verification Documents | ❌ | ✅ | ✅ | ❌ | ❌ |
| Checkout & Complete Purchases | ❌ | ✅ | ✅ | ❌ | ❌ |
| Submit Verified Review Post-Order | ❌ | ✅ | ✅ | ❌ | ❌ |
| View AI Moderation Queue & Flagged Items | ❌ | ❌ | ❌ | ✅ | ✅ |
| Approve / Reject Flagged Listings | ❌ | ❌ | ❌ | ✅ | ✅ |
| Resolve Buyer-Seller Disputes & Refunds | ❌ | ❌ | ❌ | ✅ | ✅ |
| Suspend / Ban User Accounts | ❌ | ❌ | ❌ | ❌ | ✅ |
| Manage Categories & Global Platform Fees | ❌ | ❌ | ❌ | ❌ | ✅ |
| Manage Plugins & API Keys | ❌ | ❌ | ❌ | ❌ | ✅ |
| Access System Audit Logs & Metrics | ❌ | ❌ | ❌ | ❌ | ✅ |

---

## 6. User Stories & Acceptance Criteria

### US-01: AI-Assisted Listing Creation (Seller)
> **As a** casual seller with an iPhone to sell,  
> **I want to** upload 3 photos and have the platform generate title, category, condition suggestions, and fair pricing,  
> **So that** I can publish a high-quality listing in under 60 seconds without research fatigue.

- **Acceptance Criteria:**
  - *Given* a seller uploads 3 valid images (JPEG/PNG/WebP, $< 10\text{MB}$ each),
  - *When* the seller clicks "Generate Listing with AI",
  - *Then* the system returns a proposed Title, Markdown Description, Suggested Category (`Electronics > Mobile Phones`), and Price Range within 3.5 seconds.
  - *And* the seller can edit all fields before saving.
  - *And* the system prevents publishing if any required field is cleared.

### US-02: Counter-Offer Negotiation Flow (Buyer & Seller)
> **As a** frugal buyer,  
> **I want to** submit a counter-offer directly inside the product chat,  
> **So that** the seller can accept or counter without leaving the conversation.

- **Acceptance Criteria:**
  - *Given* an active listing with price 5,000 THB,
  - *When* the buyer submits an offer of 4,200 THB in chat,
  - *Then* a structured Offer Card is rendered for both users in real-time.
  - *When* the seller clicks "Accept Offer",
  - *Then* an order reservation is locked for the buyer at 4,200 THB for 24 hours, preventing other buyers from checking out the item.

### US-03: Fraudulent Image Detection (Moderator & System)
> **As a** platform moderator,  
> **I want** the system to detect when a new listing is reusing photos from existing active listings or known scam catalogs,  
> **So that** we can prevent stock image scams and identity theft.

- **Acceptance Criteria:**
  - *Given* a seller uploads an image with a perceptual hash Hamming distance $\le 5$ compared to an active listing owned by a different user,
  - *When* the listing is submitted,
  - *Then* the listing status transitions to `Pending Review`,
  - *And* an incident is logged in the `ai_moderation_logs` table with reason `DUPLICATE_IMAGE_DETECTED` and reference listing IDs,
  - *And* the moderator queue displays side-by-side visual comparison with similarity score.

---

## 7. MVP vs. Future Scope

```
+---------------------------------------------------------------------------------+
|                                 RELEASE HORIZON                                 |
+---------------------------------------+-----------------------------------------+
| [MVP] PHASE 1 & 2 (CORE MARKETPLACE)  | [FUTURE] PHASE 3+ (ADVANCED AI & EXT)   |
+---------------------------------------+-----------------------------------------+
| - Modular Monolith FastAPI Backend    | - Independent Microservices Splitting   |
| - Next.js 14 App Router + Tailwind    | - Mobile Native App (React Native)      |
| - PostgreSQL FTS + Filter Facets      | - Dedicated OpenSearch Cluster          |
| - Redis Caching & WebSocket Chat      | - Video Generation / Product Reels      |
| - MinIO S3 Object Storage             | - Edge-deployed YOLOv8 Real-time Vision |
| - Mock Payment & Shipping Adapters    | - Multi-Currency Automated Forex Engine |
| - Heuristic & Pre-trained AI Models   | - Automated Escrow Smart Contracts      |
|   (CLIP Image Hash, TF-IDF / Qwen)    | - Seller Trust Graph Network Analysis   |
| - Standard RBAC + Moderation Queue    | - Dynamic Marketplace Demand Forecasting|
+---------------------------------------+-----------------------------------------+
```

---

## 8. System Architecture

The architecture adheres strictly to the **Modular Monolith** pattern for core business logic, accompanied by an **Asynchronous Task & AI Engine** operating through dedicated adapters. This maximizes developer ergonomics, eliminates distributed transaction overhead during early growth, and cleanly isolates high-compute machine learning tasks.

### 8.1 Logical Component Breakdown
1. **Edge & Ingress Layer:** Nginx / Traefik reverse proxy handling SSL termination, CORS headers, gzip/brotli compression, and rate limiting.
2. **Frontend Tier (`apps/web` & `apps/admin`):** Next.js 14 with TypeScript, Tailwind CSS, shadcn/ui components, and TanStack React Query for declarative server state management.
3. **Core Marketplace Engine (`services/api`):** FastAPI application structured as cohesive domain packages (`auth`, `catalog`, `orders`, `chat`, `moderation`).
4. **AI Intelligence Engine (`services/ai-service`):** Python worker service running lightweight PyTorch, Transformers, and scikit-learn models, wrapped in a uniform `BaseAIProvider` interface.
5. **Persistence Tier:**
   - **PostgreSQL 16:** Relational source of truth, foreign key constraints, ACID compliance, GIN indexes for FTS.
   - **Redis 7:** Session storage, rate-limiting tokens, chat Pub/Sub, and short-lived caching.
   - **MinIO / AWS S3:** Blob storage for product pictures, avatars, and encrypted KYC documents.
6. **Integration Adapters:** Plug-and-play drivers for Payment Gateways (Stripe, Omise, PromptPay QR) and Logistics (Thailand Post, Kerry Express).

---

## 9. Mermaid Architecture Diagram

```mermaid
flowchart TD
    subgraph Clients["Client Tier (Web & Mobile Responsive)"]
        WebUser["Buyer / Seller Web App<br/>(Next.js 14 + React Query)"]
        AdminUser["Admin / Moderator Portal<br/>(Next.js 14 + shadcn/ui)"]
    end

    subgraph Ingress["Ingress & Security Layer"]
        ReverseProxy["Reverse Proxy / API Gateway<br/>(Traefik / Nginx)"]
        RateLimiter["Rate Limiting & DDOS Shield<br/>(Redis Token Bucket)"]
    end

    subgraph CoreBackend["Core Marketplace Monolith (FastAPI)"]
        APIRouter["API Router & Pydantic Validation<br/>(/api/v1/*)"]
        
        subgraph Domains["Modular Domain Services"]
            AuthModule["Auth & RBAC Module<br/>(Argon2id + JWT)"]
            ProductModule["Product & Catalog Module<br/>(CRUD + Media Management)"]
            SearchModule["Search & Discovery Module<br/>(PostgreSQL FTS / Facets)"]
            OrderModule["Order & Checkout Module<br/>(State Machine)"]
            ChatModule["Real-Time Chat Engine<br/>(WebSocket + Events)"]
            TrustModule["Trust & Safety Module<br/>(Moderation & Reports)"]
        end

        PluginHost["Plugin Execution Host<br/>(Sandboxed Driver Interface)"]
    end

    subgraph WorkerTier["Async & AI Processing Layer"]
        TaskQueue["Task Queue & Broker<br/>(Redis + Celery / ARQ)"]
        
        subgraph AIService["AI Service Suite (Independent)"]
            VisionService["Vision Engine<br/>(pHash, Duplicate Check, CLIP)"]
            PricingService["Price Estimation Engine<br/>(Scikit-Learn Regression)"]
            DescriptionService["Description Generator<br/>(Qwen / Local LLM / Cloud API)"]
            FraudEngine["Fraud & Anomaly Detector<br/>(Rule Engine + Isolation Forest)"]
        end
    end

    subgraph DataStorage["Persistence & Infrastructure Tier"]
        PostgresDB[("Primary Database<br/>(PostgreSQL 16)")]
        RedisStore[("In-Memory Cache & Pub/Sub<br/>(Redis 7)")]
        ObjectStore[("S3 Object Storage<br/>(MinIO / AWS S3)")]
    end

    subgraph ExternalAdapters["External Services & Providers"]
        PaymentGateway["Payment Adapters<br/>(Stripe / Omise / PromptPay)"]
        ShippingLogistics["Logistics Adapters<br/>(Thailand Post / Kerry Express)"]
        ExternalLLM["Optional Cloud AI<br/>(Hugging Face / Gemini API)"]
    end

    %% Wiring
    Clients --> Ingress
    ReverseProxy --> APIRouter
    ReverseProxy -.-> RateLimiter
    APIRouter --> Domains
    Domains --> PostgresDB
    Domains --> RedisStore
    ProductModule --> ObjectStore
    ChatModule <--> RedisStore
    Domains --> TaskQueue
    TaskQueue --> AIService
    AIService --> PostgresDB
    AIService --> ObjectStore
    AIService -.-> ExternalLLM
    OrderModule --> PaymentGateway
    OrderModule --> ShippingLogistics
    PluginHost --> Domains
```

---

## 10. Database ER Diagram

```mermaid
erDiagram
    USERS ||--o{ USER_ROLES : has
    USERS ||--|| USER_PROFILES : owns
    USERS ||--o{ SELLER_VERIFICATIONS : submits
    USERS ||--o{ PRODUCTS : lists
    USERS ||--o{ ORDERS : buys
    USERS ||--o{ REVIEWS : writes
    USERS ||--o{ REPORTS : files
    USERS ||--o{ AUDIT_LOGS : triggers

    CATEGORIES ||--o{ CATEGORIES : parent_of
    CATEGORIES ||--o{ PRODUCTS : categorizes

    PRODUCT_CONDITIONS ||--o{ PRODUCTS : specifies

    PRODUCTS ||--|{ PRODUCT_IMAGES : contains
    PRODUCTS ||--o{ PRODUCT_ATTRIBUTES : has
    PRODUCTS ||--o{ WISHLIST_ITEMS : saved_in
    PRODUCTS ||--o{ CART_ITEMS : placed_in
    PRODUCTS ||--o{ ORDER_ITEMS : ordered_as
    PRODUCTS ||--o{ AI_PREDICTIONS : analyzed_by

    WISHLISTS ||--o{ WISHLIST_ITEMS : aggregates
    USERS ||--|| WISHLISTS : owns

    CARTS ||--o{ CART_ITEMS : aggregates
    USERS ||--|| CARTS : owns

    ORDERS ||--|{ ORDER_ITEMS : includes
    ORDERS ||--|| PAYMENTS : settles
    ORDERS ||--|| SHIPMENTS : delivers
    ORDERS ||--o{ DISPUTES : subject_of

    CONVERSATIONS ||--|{ MESSAGES : contains
    CONVERSATIONS ||--o{ OFFERS : negotiates
    USERS ||--o{ CONVERSATIONS : participates_in

    PRODUCTS ||--o{ OFFERS : targets

    REPORTS ||--o{ AI_MODERATION_LOGS : audited_by
    PLUGINS ||--o{ API_KEYS : authenticated_by

    USERS {
        uuid id PK
        string email UK
        string password_hash
        string phone
        string status
        boolean is_email_verified
        timestamp created_at
        timestamp updated_at
    }

    USER_PROFILES {
        uuid id PK
        uuid user_id FK
        string full_name
        string display_name
        string avatar_url
        string bio
        string province
        string district
        float rating_average
        int rating_count
    }

    PRODUCTS {
        uuid id PK
        uuid seller_id FK
        uuid category_id FK
        uuid condition_id FK
        string title
        text description
        numeric price
        numeric original_price
        string status
        string location_province
        string location_district
        boolean is_negotiable
        int view_count
        timestamp created_at
    }

    PRODUCT_IMAGES {
        uuid id PK
        uuid product_id FK
        string image_url
        string thumbnail_url
        string phash
        int display_order
        boolean is_primary
    }

    ORDERS {
        uuid id PK
        string order_number UK
        uuid buyer_id FK
        uuid seller_id FK
        numeric total_amount
        numeric shipping_fee
        string status
        timestamp created_at
    }

    PAYMENTS {
        uuid id PK
        uuid order_id FK
        string provider
        string transaction_ref
        numeric amount
        string status
        timestamp paid_at
    }

    MESSAGES {
        uuid id PK
        uuid conversation_id FK
        uuid sender_id FK
        text content
        string media_url
        boolean is_read
        timestamp created_at
    }

    AI_PREDICTIONS {
        uuid id PK
        uuid product_id FK
        string prediction_type
        jsonb input_payload
        jsonb output_payload
        float confidence_score
        timestamp created_at
    }
```

---

## 11. Database Table Specification (28 Core Entities)

### 11.1 Identity & Authorization
1. **`users`**
   - `id` (UUID, PK, `gen_random_uuid()`)
   - `email` (VARCHAR(255), UNIQUE, NOT NULL, Index)
   - `password_hash` (VARCHAR(255), NOT NULL)
   - `phone` (VARCHAR(32), NULL)
   - `status` (VARCHAR(32), NOT NULL, Default: `'PENDING_VERIFICATION'`)
   - `is_email_verified` (BOOLEAN, NOT NULL, Default: `FALSE`)
   - `pdpa_consent_at` (TIMESTAMPTZ, NOT NULL)
   - `last_login_at` (TIMESTAMPTZ, NULL)
   - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)
   - `updated_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)
   - *Indexes:* B-Tree on `email`, `status`.

2. **`user_roles`**
   - `id` (UUID, PK)
   - `user_id` (UUID, FK $\rightarrow$ `users.id`, ON DELETE CASCADE, Index)
   - `role_name` (VARCHAR(32), NOT NULL) — values: `GUEST`, `BUYER`, `SELLER`, `MODERATOR`, `ADMIN`
   - *Constraints:* UNIQUE(`user_id`, `role_name`).

3. **`user_profiles`**
   - `id` (UUID, PK)
   - `user_id` (UUID, FK $\rightarrow$ `users.id`, ON DELETE CASCADE, UNIQUE)
   - `display_name` (VARCHAR(64), NOT NULL)
   - `full_name` (VARCHAR(128), NULL) — Encrypted at rest
   - `avatar_url` (VARCHAR(512), NULL)
   - `bio` (TEXT, NULL)
   - `province` (VARCHAR(64), NOT NULL)
   - `district` (VARCHAR(64), NOT NULL)
   - `rating_average` (NUMERIC(3, 2), NOT NULL, Default: `0.00`)
   - `rating_count` (INTEGER, NOT NULL, Default: `0`)
   - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)

4. **`seller_verifications`**
   - `id` (UUID, PK)
   - `user_id` (UUID, FK $\rightarrow$ `users.id`, ON DELETE CASCADE, Index)
   - `id_card_encrypted_url` (VARCHAR(512), NOT NULL)
   - `selfie_encrypted_url` (VARCHAR(512), NOT NULL)
   - `verification_status` (VARCHAR(32), NOT NULL, Default: `'SUBMITTED'`) — `SUBMITTED`, `VERIFIED`, `REJECTED`
   - `rejection_reason` (TEXT, NULL)
   - `verified_by_user_id` (UUID, FK $\rightarrow$ `users.id`, NULL)
   - `verified_at` (TIMESTAMPTZ, NULL)
   - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)

### 11.2 Catalog & Product Management
5. **`categories`**
   - `id` (UUID, PK)
   - `parent_id` (UUID, FK $\rightarrow$ `categories.id`, NULL, Index)
   - `name_en` (VARCHAR(96), NOT NULL)
   - `name_th` (VARCHAR(96), NOT NULL)
   - `slug` (VARCHAR(128), UNIQUE, NOT NULL, Index)
   - `icon_url` (VARCHAR(512), NULL)
   - `display_order` (INT, NOT NULL, Default: `0`)
   - `is_active` (BOOLEAN, NOT NULL, Default: `TRUE`)

6. **`product_conditions`**
   - `id` (UUID, PK)
   - `code` (VARCHAR(32), UNIQUE, NOT NULL) — `NEW`, `LIKE_NEW`, `GOOD`, `FAIR`, `POOR`
   - `name_en` (VARCHAR(64), NOT NULL)
   - `name_th` (VARCHAR(64), NOT NULL)
   - `description_en` (TEXT, NOT NULL)
   - `description_th` (TEXT, NOT NULL)

7. **`products`**
   - `id` (UUID, PK)
   - `seller_id` (UUID, FK $\rightarrow$ `users.id`, ON DELETE RESTRICT, Index)
   - `category_id` (UUID, FK $\rightarrow$ `categories.id`, ON DELETE RESTRICT, Index)
   - `condition_id` (UUID, FK $\rightarrow$ `product_conditions.id`, NOT NULL, Index)
   - `title` (VARCHAR(160), NOT NULL)
   - `description` (TEXT, NOT NULL)
   - `price` (NUMERIC(12, 2), NOT NULL, Index)
   - `original_price` (NUMERIC(12, 2), NULL)
   - `status` (VARCHAR(32), NOT NULL, Default: `'PENDING_REVIEW'`) — `DRAFT`, `PENDING_REVIEW`, `ACTIVE`, `RESERVED`, `SOLD`, `REJECTED`, `ARCHIVED`
   - `location_province` (VARCHAR(64), NOT NULL, Index)
   - `location_district` (VARCHAR(64), NOT NULL)
   - `is_negotiable` (BOOLEAN, NOT NULL, Default: `TRUE`)
   - `view_count` (INT, NOT NULL, Default: `0`)
   - `search_vector` (TSVECTOR, NULL)
   - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`, Index)
   - `updated_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)
   - *Indexes:* GIN index on `search_vector`; Composite index on `(status, category_id, price)`.

8. **`product_images`**
   - `id` (UUID, PK)
   - `product_id` (UUID, FK $\rightarrow$ `products.id`, ON DELETE CASCADE, Index)
   - `image_url` (VARCHAR(512), NOT NULL)
   - `thumbnail_url` (VARCHAR(512), NOT NULL)
   - `phash` (VARCHAR(64), NULL, Index)
   - `file_size_bytes` (INT, NOT NULL)
   - `mime_type` (VARCHAR(32), NOT NULL)
   - `is_primary` (BOOLEAN, NOT NULL, Default: `FALSE`)
   - `display_order` (INT, NOT NULL, Default: `0`)
   - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)

9. **`product_attributes`**
   - `id` (UUID, PK)
   - `product_id` (UUID, FK $\rightarrow$ `products.id`, ON DELETE CASCADE, Index)
   - `attribute_key` (VARCHAR(64), NOT NULL)
   - `attribute_value` (VARCHAR(255), NOT NULL)
   - *Constraints:* UNIQUE(`product_id`, `attribute_key`).

### 11.3 Commerce & Transactions
10. **`wishlists`**
    - `id` (UUID, PK)
    - `user_id` (UUID, FK $\rightarrow$ `users.id`, ON DELETE CASCADE, UNIQUE)
    - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)

11. **`wishlist_items`**
    - `id` (UUID, PK)
    - `wishlist_id` (UUID, FK $\rightarrow$ `wishlists.id`, ON DELETE CASCADE, Index)
    - `product_id` (UUID, FK $\rightarrow$ `products.id`, ON DELETE CASCADE, Index)
    - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)
    - *Constraints:* UNIQUE(`wishlist_id`, `product_id`).

12. **`carts`**
    - `id` (UUID, PK)
    - `user_id` (UUID, FK $\rightarrow$ `users.id`, ON DELETE CASCADE, UNIQUE)
    - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)

13. **`cart_items`**
    - `id` (UUID, PK)
    - `cart_id` (UUID, FK $\rightarrow$ `carts.id`, ON DELETE CASCADE, Index)
    - `product_id` (UUID, FK $\rightarrow$ `products.id`, ON DELETE CASCADE, Index)
    - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)
    - *Constraints:* UNIQUE(`cart_id`, `product_id`).

14. **`orders`**
    - `id` (UUID, PK)
    - `order_number` (VARCHAR(32), UNIQUE, NOT NULL, Index)
    - `buyer_id` (UUID, FK $\rightarrow$ `users.id`, ON DELETE RESTRICT, Index)
    - `seller_id` (UUID, FK $\rightarrow$ `users.id`, ON DELETE RESTRICT, Index)
    - `subtotal` (NUMERIC(12, 2), NOT NULL)
    - `shipping_fee` (NUMERIC(12, 2), NOT NULL, Default: `0.00`)
    - `total_amount` (NUMERIC(12, 2), NOT NULL)
    - `status` (VARCHAR(32), NOT NULL, Default: `'PENDING_PAYMENT'`, Index) — `PENDING_PAYMENT`, `PAID`, `SHIPPED`, `DELIVERED`, `COMPLETED`, `DISPUTED`, `CANCELLED`
    - `shipping_address_json` (JSONB, NOT NULL)
    - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`, Index)
    - `updated_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)

15. **`order_items`**
    - `id` (UUID, PK)
    - `order_id` (UUID, FK $\rightarrow$ `orders.id`, ON DELETE CASCADE, Index)
    - `product_id` (UUID, FK $\rightarrow$ `products.id`, ON DELETE RESTRICT, Index)
    - `negotiated_price` (NUMERIC(12, 2), NOT NULL)
    - `product_snapshot_json` (JSONB, NOT NULL)

16. **`payments`**
    - `id` (UUID, PK)
    - `order_id` (UUID, FK $\rightarrow$ `orders.id`, ON DELETE RESTRICT, UNIQUE, Index)
    - `provider` (VARCHAR(32), NOT NULL) — `PROMPTPAY`, `STRIPE`, `OMISE`, `MOCK_SANDBOX`
    - `transaction_reference` (VARCHAR(128), NOT NULL, Index)
    - `amount` (NUMERIC(12, 2), NOT NULL)
    - `currency` (VARCHAR(3), NOT NULL, Default: `'THB'`)
    - `status` (VARCHAR(32), NOT NULL, Default: `'INITIALIZED'`) — `INITIALIZED`, `SUCCESSFUL`, `FAILED`, `REFUNDED`
    - `payload_response` (JSONB, NULL)
    - `paid_at` (TIMESTAMPTZ, NULL)

17. **`shipments`**
    - `id` (UUID, PK)
    - `order_id` (UUID, FK $\rightarrow$ `orders.id`, ON DELETE RESTRICT, UNIQUE, Index)
    - `carrier` (VARCHAR(48), NOT NULL) — `THAILAND_POST`, `KERRY_EXPRESS`, `FLASH_EXPRESS`, `SELF_PICKUP`
    - `tracking_number` (VARCHAR(64), NULL, Index)
    - `shipping_status` (VARCHAR(32), NOT NULL, Default: `'LABEL_CREATED'`)
    - `dispatched_at` (TIMESTAMPTZ, NULL)
    - `delivered_at` (TIMESTAMPTZ, NULL)

### 11.4 Real-Time Chat & Negotiations
18. **`conversations`**
    - `id` (UUID, PK)
    - `product_id` (UUID, FK $\rightarrow$ `products.id`, ON DELETE RESTRICT, Index)
    - `buyer_id` (UUID, FK $\rightarrow$ `users.id`, ON DELETE RESTRICT, Index)
    - `seller_id` (UUID, FK $\rightarrow$ `users.id`, ON DELETE RESTRICT, Index)
    - `last_message_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`, Index)
    - *Constraints:* UNIQUE(`product_id`, `buyer_id`, `seller_id`).

19. **`messages`**
    - `id` (UUID, PK)
    - `conversation_id` (UUID, FK $\rightarrow$ `conversations.id`, ON DELETE CASCADE, Index)
    - `sender_id` (UUID, FK $\rightarrow$ `users.id`, ON DELETE RESTRICT, Index)
    - `content` (TEXT, NOT NULL)
    - `media_url` (VARCHAR(512), NULL)
    - `is_read` (BOOLEAN, NOT NULL, Default: `FALSE`)
    - `is_flagged_scam` (BOOLEAN, NOT NULL, Default: `FALSE`)
    - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`, Index)

20. **`offers`**
    - `id` (UUID, PK)
    - `conversation_id` (UUID, FK $\rightarrow$ `conversations.id`, ON DELETE CASCADE, Index)
    - `product_id` (UUID, FK $\rightarrow$ `products.id`, ON DELETE RESTRICT, Index)
    - `buyer_id` (UUID, FK $\rightarrow$ `users.id`, ON DELETE RESTRICT)
    - `offered_price` (NUMERIC(12, 2), NOT NULL)
    - `status` (VARCHAR(32), NOT NULL, Default: `'PENDING'`) — `PENDING`, `ACCEPTED`, `REJECTED`, `EXPIRED`, `SUPERSEDED`
    - `expires_at` (TIMESTAMPTZ, NOT NULL)
    - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)

### 11.5 Reviews & Moderation
21. **`reviews`**
    - `id` (UUID, PK)
    - `order_id` (UUID, FK $\rightarrow$ `orders.id`, ON DELETE RESTRICT, UNIQUE, Index)
    - `reviewer_id` (UUID, FK $\rightarrow$ `users.id`, ON DELETE RESTRICT, Index)
    - `reviewee_id` (UUID, FK $\rightarrow$ `users.id`, ON DELETE RESTRICT, Index)
    - `rating` (SMALLINT, NOT NULL CHECK(`rating` BETWEEN 1 AND 5))
    - `comment` (TEXT, NULL)
    - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)

22. **`reports`**
    - `id` (UUID, PK)
    - `reporter_id` (UUID, FK $\rightarrow$ `users.id`, ON DELETE RESTRICT, Index)
    - `target_type` (VARCHAR(32), NOT NULL) — `PRODUCT`, `USER`, `CONVERSATION`
    - `target_id` (UUID, NOT NULL, Index)
    - `reason` (VARCHAR(64), NOT NULL)
    - `details` (TEXT, NULL)
    - `status` (VARCHAR(32), NOT NULL, Default: `'OPEN'`) — `OPEN`, `INVESTIGATING`, `RESOLVED`, `DISMISSED`
    - `moderator_id` (UUID, FK $\rightarrow$ `users.id`, NULL)
    - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)

23. **`disputes`**
    - `id` (UUID, PK)
    - `order_id` (UUID, FK $\rightarrow$ `orders.id`, ON DELETE RESTRICT, UNIQUE, Index)
    - `opened_by_user_id` (UUID, FK $\rightarrow$ `users.id`, NOT NULL)
    - `dispute_reason` (VARCHAR(64), NOT NULL)
    - `evidence_urls` (JSONB, NOT NULL, Default: `'[]'`)
    - `resolution_notes` (TEXT, NULL)
    - `status` (VARCHAR(32), NOT NULL, Default: `'OPEN'`)
    - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)

24. **`notifications`**
    - `id` (UUID, PK)
    - `user_id` (UUID, FK $\rightarrow$ `users.id`, ON DELETE CASCADE, Index)
    - `type` (VARCHAR(64), NOT NULL) — `ORDER_UPDATE`, `OFFER_RECEIVED`, `CHAT_MESSAGE`, `PRICE_DROP`, `SECURITY_ALERT`
    - `title` (VARCHAR(160), NOT NULL)
    - `body` (TEXT, NOT NULL)
    - `link_url` (VARCHAR(255), NULL)
    - `is_read` (BOOLEAN, NOT NULL, Default: `FALSE`)
    - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`, Index)

### 11.6 AI, Audit & Plugins
25. **`ai_predictions`**
    - `id` (UUID, PK)
    - `product_id` (UUID, FK $\rightarrow$ `products.id`, ON DELETE CASCADE, Index)
    - `prediction_type` (VARCHAR(48), NOT NULL, Index) — `PRICE_ESTIMATE`, `DESCRIPTION_GEN`, `CONDITION_GRADE`, `FRAUD_SCORE`
    - `input_payload` (JSONB, NOT NULL)
    - `output_payload` (JSONB, NOT NULL)
    - `model_version` (VARCHAR(64), NOT NULL)
    - `latency_ms` (INT, NOT NULL)
    - `confidence_score` (FLOAT, NULL)
    - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)

26. **`ai_moderation_logs`**
    - `id` (UUID, PK)
    - `target_type` (VARCHAR(32), NOT NULL) — `PRODUCT`, `IMAGE`, `MESSAGE`
    - `target_id` (UUID, NOT NULL, Index)
    - `risk_score` (FLOAT, NOT NULL)
    - `flagged_rules` (JSONB, NOT NULL)
    - `action_taken` (VARCHAR(32), NOT NULL) — `AUTO_APPROVE`, `FLAG_FOR_REVIEW`, `AUTO_REJECT`
    - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`)

27. **`audit_logs`**
    - `id` (UUID, PK)
    - `user_id` (UUID, FK $\rightarrow$ `users.id`, NULL, Index)
    - `action` (VARCHAR(64), NOT NULL, Index)
    - `entity_type` (VARCHAR(32), NOT NULL)
    - `entity_id` (UUID, NULL)
    - `ip_address` (VARCHAR(45), NULL)
    - `user_agent` (VARCHAR(255), NULL)
    - `changes_json` (JSONB, NULL)
    - `created_at` (TIMESTAMPTZ, NOT NULL, Default: `NOW()`, Index)

28. **`plugins` & `api_keys`**
    - **`plugins`:** `id` (UUID, PK), `name` (VARCHAR(96), UNIQUE), `version` (VARCHAR(24)), `is_enabled` (BOOL), `config_schema` (JSONB), `created_at` (TIMESTAMPTZ).
    - **`api_keys`:** `id` (UUID, PK), `user_id` (UUID, FK), `key_hash` (VARCHAR(255), UNIQUE), `scopes` (JSONB), `revoked_at` (TIMESTAMPTZ, NULL).

---

## 12. REST API Specification

### Global API Standards
- **Base URI:** `/api/v1`
- **Response Format:** Uniform JSON envelope:
  ```json
  {
    "success": true,
    "data": { ... },
    "error": null,
    "meta": { "page": 1, "limit": 20, "total": 125 }
  }
  ```
- **Error Format:** RFC 7807 compliant:
  ```json
  {
    "success": false,
    "data": null,
    "error": {
      "code": "VALIDATION_FAILED",
      "message": "Invalid input data provided.",
      "details": [{ "field": "price", "issue": "Must be greater than 0" }]
    }
  }
  ```

### Complete Route Endpoints Matrix

| Domain | Method | Endpoint | Auth / Role | Request Payload / Params | Response Summary | Status Codes |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Auth** | `POST` | `/auth/register` | Public | `{email, password, phone, pdpa_consent}` | Created User profile | 201, 400, 409 |
| **Auth** | `POST` | `/auth/login` | Public | `{email, password}` | Access Token + HttpOnly Refresh Cookie | 200, 401, 429 |
| **Auth** | `POST` | `/auth/refresh` | Public | *Cookie-based* | New Access Token | 200, 401 |
| **Auth** | `POST` | `/auth/logout` | Authenticated | *None* | Session invalidated | 200 |
| **Users** | `GET` | `/users/me` | Authenticated | *None* | Authenticated user profile & roles | 200, 401 |
| **Users** | `PUT` | `/users/me` | Authenticated | `{displayName, bio, province, district}` | Updated profile object | 200, 400 |
| **Users** | `POST` | `/users/me/verification`| Buyer/Seller | Multi-part: `id_card`, `selfie` | Verification submission status | 202, 400 |
| **Products**| `GET` | `/products` | Public | `page, limit, category, condition, minPrice, maxPrice, sort` | Paginated listing array | 200 |
| **Products**| `POST` | `/products` | Seller | `{title, description, price, categoryId, conditionId, images[]}` | Created Product draft/active | 201, 400, 422 |
| **Products**| `GET` | `/products/{id}` | Public | Path: `id` | Detailed Product with Seller stats | 200, 404 |
| **Products**| `PUT` | `/products/{id}` | Seller (Owner) | Updated product fields | Updated Product object | 200, 403, 404 |
| **Products**| `DELETE`| `/products/{id}` | Seller (Owner) | Path: `id` | Soft-deleted / Archived confirmation | 200, 403 |
| **Search** | `GET` | `/search` | Public | `q, category, province, sort, page` | FTS search results with facet aggregations | 200 |
| **Search** | `GET` | `/search/suggestions`| Public | `q` (prefix string) | Autocomplete keyword array | 200 |
| **Wishlist**| `GET` | `/wishlist` | Buyer/Seller | *None* | List of favorited products | 200, 401 |
| **Wishlist**| `POST` | `/wishlist/{productId}`| Buyer/Seller | Path: `productId` | Added to wishlist status | 201, 409 |
| **Wishlist**| `DELETE`| `/wishlist/{productId}`| Buyer/Seller | Path: `productId` | Removed from wishlist | 200 |
| **Cart** | `GET` | `/cart` | Buyer/Seller | *None* | Active cart with item prices | 200, 401 |
| **Cart** | `POST` | `/cart/items` | Buyer/Seller | `{productId}` | Added cart item | 201, 400 |
| **Cart** | `DELETE`| `/cart/items/{id}` | Buyer/Seller | Path: `id` | Removed cart item | 200 |
| **Orders** | `POST` | `/orders` | Buyer | `{productId, shippingAddress, paymentProvider}` | Created Order with initial payment ref | 201, 400, 409 |
| **Orders** | `GET` | `/orders/{id}` | Buyer/Seller | Path: `id` | Order details with tracking status | 200, 403, 404 |
| **Payments**| `POST` | `/payments/{orderId}/charge`| Buyer | `{provider, returnUrl}` | Payment intent / PromptPay QR code | 200, 400 |
| **Payments**| `POST` | `/payments/webhook/{provider}`| Webhook | Provider-signed payload | Acknowledged | 200, 400 |
| **Chat** | `GET` | `/chat/conversations`| Buyer/Seller | *None* | List of active conversations with unread | 200, 401 |
| **Chat** | `GET` | `/chat/{convId}/messages`| Participant | `page, limit` | Paginated historical messages | 200, 403 |
| **Offers** | `POST` | `/offers` | Buyer | `{productId, conversationId, offeredPrice}` | Created Offer object | 201, 400 |
| **Offers** | `POST` | `/offers/{id}/action` | Seller | `{action: 'ACCEPT' \| 'REJECT' \| 'COUNTER'}`| Transitioned Offer & order lock | 200, 400 |
| **Reviews** | `POST` | `/reviews` | Buyer/Seller | `{orderId, rating, comment}` | Created Review & updated seller score | 201, 400, 403 |
| **Reports** | `POST` | `/reports` | Authenticated | `{targetType, targetId, reason, details}` | Created Report ticket | 201, 400 |
| **AI** | `POST` | `/ai/describe` | Seller | Multi-part: `images[]`, `{brand, model, categoryId}`| Generated title, tags, description | 200, 422 |
| **AI** | `POST` | `/ai/estimate-price`| Seller | `{categoryId, conditionId, brand, model}` | Price distribution `{min, max, median}` | 200, 422 |
| **AI** | `POST` | `/ai/check-image` | Seller/Mod | Multi-part: `image` | Similarity match list & duplicate score | 200 |
| **Admin** | `GET` | `/admin/moderation/queue`| Moderator | `status, riskLevel, page` | Flagged listings & report tickets | 200, 403 |
| **Admin** | `POST` | `/admin/moderation/action`| Moderator | `{targetType, targetId, action, notes}` | Resolution recorded | 200, 403 |

---

## 13. Frontend and Backend Folder Structure (Monorepo)

```
2HandToYou/
├── .github/
│   ├── ISSUE_TEMPLATE/
│   │   ├── bug_report.md
│   │   └── feature_request.md
│   ├── PULL_REQUEST_TEMPLATE.md
│   └── workflows/
│       ├── ci.yml
│       ├── security-scan.yml
│       └── release.yml
├── apps/
│   ├── web/                         # Buyer & Seller Facing App
│   │   ├── app/                     # Next.js 14 App Router
│   │   │   ├── (auth)/
│   │   │   │   ├── login/page.tsx
│   │   │   │   └── register/page.tsx
│   │   │   ├── (marketplace)/
│   │   │   │   ├── browse/page.tsx
│   │   │   │   ├── products/[id]/page.tsx
│   │   │   └── search/page.tsx
│   │   │   ├── (user)/
│   │   │   │   ├── cart/page.tsx
│   │   │   │   ├── checkout/page.tsx
│   │   │   │   ├── messages/page.tsx
│   │   │   │   ├── profile/page.tsx
│   │   │   │   └── sell/page.tsx    # AI-assisted listing creation
│   │   │   ├── layout.tsx
│   │   │   └── page.tsx             # Landing Page
│   │   ├── components/
│   │   │   ├── ai/                  # AI Preview Cards, Price Slider
│   │   │   ├── chat/                # Real-time Chat & Offer Widgets
│   │   │   ├── common/              # Navbar, Footer, LanguageToggle
│   │   │   └── product/             # ProductCard, Gallery, ConditionBadge
│   │   ├── lib/                     # API client, React Query hooks, utils
│   │   ├── package.json
│   │   └── tailwind.config.ts
│   └── admin/                       # Moderator & Administrator Portal
│       ├── app/
│       │   ├── dashboard/page.tsx
│       │   ├── moderation/page.tsx   # AI Flagged Queue
│       │   ├── reports/page.tsx
│       │   └── users/page.tsx
│       └── package.json
├── services/
│   ├── api/                         # FastAPI Core Modular Monolith
│   │   ├── alembic/                 # Database Migrations
│   │   │   ├── versions/
│   │   │   └── env.py
│   │   ├── src/
│   │   │   ├── adapters/            # External integrations
│   │   │   │   ├── payment/         # Stripe, Omise, PromptPay drivers
│   │   │   │   └── shipping/        # Thailand Post, Kerry Express
│   │   │   ├── core/                # Cross-cutting concerns
│   │   │   │   ├── config.py        # Pydantic BaseSettings
│   │   │   │   ├── database.py      # SQLAlchemy AsyncEngine
│   │   │   │   ├── exceptions.py
│   │   │   │   ├── logging.py
│   │   │   │   └── security.py      # Argon2id, JWT handlers
│   │   │   ├── domains/             # Modular Monolith Domains
│   │   │   │   ├── auth/
│   │   │   │   ├── catalog/
│   │   │   │   ├── chat/
│   │   │   │   ├── moderation/
│   │   │   │   └── orders/
│   │   │   ├── middleware/          # RateLimit, AuditLog, PDPA headers
│   │   │   ├── plugins/             # Plugin loader & registry
│   │   │   └── main.py              # Application entrypoint
│   │   ├── tests/
│   │   ├── Dockerfile
│   │   └── pyproject.toml
│   └── ai-service/                  # AI Processing & Machine Learning
│       ├── src/
│       │   ├── models/
│       │   │   ├── duplicate_detector.py # pHash & CLIP embeddings
│       │   │   ├── fraud_detector.py     # Isolation Forest & heuristics
│       │   │   ├── price_estimator.py    # Gradient Boosting / Quantile Reg
│       │   │   └── text_generator.py     # Multimodal LLM prompts
│       │   ├── providers/           # Swappable AI Provider Adapters
│       │   │   ├── base.py          # Abstract Base Classes
│       │   │   ├── local_provider.py
│       │   │   └── cloud_provider.py
│       │   └── worker.py            # Celery / Redis Worker
│       ├── tests/
│       ├── Dockerfile
│       └── pyproject.toml
├── packages/
│   ├── ui/                          # Shared Design System (shadcn/ui)
│   ├── sdk/                         # Client TypeScript SDK
│   └── shared-types/                # Shared Pydantic / TypeScript Interfaces
├── infrastructure/
│   ├── docker/
│   │   ├── nginx.conf
│   │   └── postgres-init/
│   └── deployment/
│       └── helm/
├── docs/
│   ├── architecture/
│   ├── api/
│   └── contribution/
├── tests/
│   ├── e2e/                         # Playwright End-to-End Suite
│   └── integration/
├── docker-compose.yml
├── Makefile
├── README.md
├── CONTRIBUTING.md
├── CODE_OF_CONDUCT.md
├── SECURITY.md
├── LICENSE                          # Apache 2.0
└── .env.example
```

---

## 14. AI Service Architecture & Provider Abstraction

AI components are isolated behind a strict abstraction boundary (`BaseAIProvider`). Business logic in `services/api` interacts solely with abstract protocol interfaces, ensuring zero coupling to specific frameworks or cloud vendors.

```mermaid
classDiagram
    class BaseAIProvider {
        <<Interface>>
        +generate_description(images, metadata) GeneratedDescription
        +estimate_price(category, condition, attributes) PriceEstimate
        +detect_duplicates(image_bytes) List[DuplicateMatch]
        +evaluate_fraud_risk(user_data, listing_data) RiskScore
    }

    class LocalAIProvider {
        -clip_model
        -price_regressor
        -local_llm_pipeline
        +generate_description()
        +estimate_price()
        +detect_duplicates()
        +evaluate_fraud_risk()
    }

    class CloudAIProvider {
        -api_key
        -client_session
        +generate_description()
        +estimate_price()
        +detect_duplicates()
        +evaluate_fraud_risk()
    }

    class HybridAIOrchestrator {
        -local_provider: LocalAIProvider
        -cloud_provider: CloudAIProvider
        +dispatch_with_fallback()
    }

    BaseAIProvider <|.. LocalAIProvider
    BaseAIProvider <|.. CloudAIProvider
    BaseAIProvider <|.. HybridAIOrchestrator
```

### 14.1 Key AI Subsystems
1. **Duplicate Image Detection:** Computes 64-bit radial perceptual hash ($pHash$). Candidate matches with Hamming distance $\le 8$ are passed through a lightweight MobileNet/CLIP embedding cosine similarity check ($\text{cosine} \ge 0.92$).
2. **Automated Price Estimation:** Employs Quantile Regression (Gradient Boosting via Scikit-Learn / LightGBM) trained on historical closed transactions to output 10th percentile (bargain), 50th percentile (fair market), and 90th percentile (premium) bounds.
3. **Smart Listing Generator:** Accepts up to 3 image tensors and user-supplied brand/model keywords. In offline/local mode, executes a lightweight quantized vision-language model (e.g., Qwen-VL); in connected mode, uses configured API adapters with strict prompt guardrails.
4. **Fraud & Anomaly Shield:** Evaluates new listings across an ensemble: price deviation ($z\text{-score} > 3.0$), blacklisted scam phrase embeddings, user account age velocity, and contact detail scraping. Outputs a normalized Risk Score $[0.0, 1.0]$. Listings with score $\ge 0.70$ are quarantined in `PENDING_REVIEW`.

---

## 15. Open-Source Strategy & Governance

### 15.1 Licensing & Community Architecture
- **Primary License:** **Apache License 2.0** — Grants commercial use, modification, distribution, patent grant, and sublicensing while preserving copyright and liability disclaimers.
- **Contributor License Agreement (CLA):** Developer Certificate of Origin (DCO) enforced via automated GitHub Action (`commit -s`).
- **Community Governance:** Transparent roadmap managed via GitHub Projects, categorized by `good first issue`, `help wanted`, `ai-research`, and `security`.

### 15.2 Sandboxed Plugin System
External developers can register plugins without modifying core source code via Python entry-points and typed event hooks:
```python
# packages/plugins/interface.py
class MarketplacePlugin(ABC):
    @abstractmethod
    def on_listing_created(self, listing: ProductSchema) -> ListingActionResult:
        """Triggered before a listing transitions to ACTIVE."""
        pass

    @abstractmethod
    def on_payment_processed(self, payment: PaymentSchema) -> None:
        """Triggered on successful escrow payment."""
        pass
```
- **Security Sandboxing:** Plugins are executed in sub-interpreters with restricted I/O access and scoped API token permissions.

---

## 16. Security & Privacy Strategy (OWASP & PDPA Compliance)

### 16.1 Application Security
- **Authentication & Hashing:** Argon2id with minimum parameters: memory cost $65536\text{ KiB}$, time cost $3$, parallelism $4$.
- **Injection Prevention:** All SQL executed via SQLAlchemy 2.0 parameterized expressions. Pydantic v2 enforces strict input typing and sanitization.
- **Cross-Site Scripting (XSS):** React automatically escapes HTML; Markdown rendered in descriptions is parsed via `DOMPurify` with allowed-tag whitelists.
- **Cross-Site Request Forgery (CSRF):** SameSite=`Strict` flags on all auth cookies combined with double-submit CSRF headers on mutating requests.
- **Storage Hardening:** Direct public access to S3/MinIO buckets is blocked. Media is served via short-lived pre-signed URLs or an authenticated CDN reverse proxy with MIME-type verification (magic bytes inspection).

### 16.2 Thailand PDPA Compliance Framework
- **Lawful Basis:** Explicit consent collected at registration via versioned checkbox tracking (`pdpa_consent_at`).
- **Data Minimization:** Financial account details are never stored; transactions tokenize through regulated payment gateways.
- **Right to Access & Portability:** Automated endpoint `/api/v1/users/me/export` yields a complete JSON archive of user data, orders, and chats.
- **Right to Erasure (De-identification):** Account deactivation triggers deletion of personal credentials, phone numbers, and KYC records. Order records are cryptographically pseudonymized to preserve tax and accounting integrity.

---

## 17. Development Roadmap (5 Phases)

```mermaid
gantt
    title 2HandToYou Engineering Implementation Roadmap
    dateFormat  YYYY-MM-DD
    section Phase 1: Foundation
    Repo & Monorepo Scaffolding      :done,    p1_1, 2026-11-10, 5d
    Docker & PostgreSQL Setup        :done,    p1_2, after p1_1, 4d
    Auth Service & RBAC              :active,  p1_3, after p1_2, 6d
    Product Catalog & Search FTS     :         p1_4, after p1_3, 7d
    
    section Phase 2: Core Marketplace
    Cart & Direct Checkout           :         p2_1, after p1_4, 6d
    WebSocket Chat & In-Chat Offers  :         p2_2, after p2_1, 7d
    Order Pipeline & Reviews         :         p2_3, after p2_2, 6d
    
    section Phase 3: AI Intelligence
    Perceptual Hashing & Dup Check   :         p3_1, after p2_3, 5d
    Price Estimation Engine          :         p3_2, after p3_1, 6d
    Smart Description Generator      :         p3_3, after p3_2, 6d
    Fraud & Anomaly Shield           :         p3_4, after p3_3, 6d
    
    section Phase 4: Trust & Admin
    KYC Seller Verification Flow     :         p4_1, after p3_4, 5d
    Moderation & Dispute Dashboard   :         p4_2, after p4_1, 6d
    Security Hardening & PDPA Audit  :         p4_3, after p4_2, 5d
    
    section Phase 5: Open-Source Release
    Plugin Host & SDK Documentation  :         p5_1, after p4_3, 5d
    E2E Playwright Suite & CI/CD     :         p5_2, after p5_1, 5d
    Public Beta & Community Launch   :         p5_3, after p5_2, 3d
```

---

## 18. Testing & Quality Assurance Strategy

```
Testing Pyramid:
       / \
      / E2E \       --> Playwright (Critical Purchase Journeys)
     /-------\
    /  Integ  \     --> Pytest + Testcontainers (API, PostgreSQL, Redis)
   /-----------\
  /    Unit     \   --> Pytest & Jest (Domain Logic, Pydantic, Hooks)
 /---------------\
```

### 18.1 Testing Disciplines
1. **Unit Testing:** 
   - Backend: Pytest with 90%+ code coverage on domain services, state machines, and calculations.
   - Frontend: Vitest + React Testing Library for component isolation and state transforms.
2. **Integration Testing:**
   - Real PostgreSQL and Redis instances spun up via `testcontainers-python` for zero-mock persistence tests.
3. **End-to-End Testing:**
   - Playwright automated suites simulating full user journeys: registration, listing creation, search filtering, chat negotiation, checkout, and review submission.
4. **AI Quality Benchmarks:**
   - Duplicate Image Detection: Precision $\ge 98\%$, Recall $\ge 95\%$ on standard benchmark dataset.
   - Price Estimation: Mean Absolute Percentage Error (MAPE) $\le 12\%$ on closed historical listings.
   - Fraud Filter: False Positive Rate (FPR) $< 1.5\%$ to prevent seller disruption.

---

## 19. GitHub Repository Setup Plan

### 19.1 Branching Model & Protections
- **`main`:** Production-ready code. Direct pushes blocked. Requires 2 peer review approvals and passing CI status checks.
- **`develop`:** Active staging branch.
- **`feature/*`**, **`fix/*`**, **`ai/*`**: Transient working branches merged via squashed PRs.

### 19.2 Continuous Integration & Delivery Pipeline (`.github/workflows/ci.yml`)
1. **Lint & Static Analysis:** `ruff` and `mypy` for Python; `eslint` and `tsc --noEmit` for Next.js.
2. **Security Vulnerability Scan:** `trivy` container scanning and `pip-audit` / `npm audit` dependency checks.
3. **Test Matrix Execution:** Parallelized Pytest and Vitest test runners with codecov reporting.
4. **Docker Build & Cache:** Multi-stage Docker image builds with GitHub Actions buildx caching.

---

## 20. Immediate Implementation Next Steps

1. **Step 1 Completion:** All 19 deliverables formalized and approved.
2. **Step 2 (System Design Artifacts):** Scaffold the Monorepo repository directory layout and create core configuration manifests.
3. **Step 3 (Foundation Phase 1):** Execute database initialization, Docker Compose topology, and baseline FastAPI/Next.js scaffolds.

