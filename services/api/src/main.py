import os
from contextlib import asynccontextmanager
from typing import AsyncGenerator
from fastapi import FastAPI, Request, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy import select
from services.api.src.core.config import settings
from services.api.src.core.database import AsyncSessionLocal, Base, engine
from services.api.src.core.exceptions import MarketplaceException
from services.api.src.domains.ai.router import router as ai_router
from services.api.src.domains.auth.router import router as auth_router
from services.api.src.domains.catalog.router import router as catalog_router
from services.api.src.domains.chat.router import router as chat_router
from services.api.src.domains.commerce.router import router as commerce_router
from services.api.src.domains.moderation.router import router as moderation_router
from services.api.src.models.product import Category, ProductCondition


async def seed_initial_metadata():
    """Seed foundational categories and standard product conditions if empty."""
    async with AsyncSessionLocal() as session:
        # Seed Conditions
        cond_res = await session.execute(select(ProductCondition))
        if not cond_res.scalars().first():
            conditions = [
                ProductCondition(
                    code="NEW",
                    name_en="Brand New",
                    name_th="ของใหม่ มือหนึ่ง",
                    description_en="Unused, unopened item in original retail packaging with all accessories.",
                    description_th="สินค้าใหม่ ไม่ผ่านการใช้งาน บรรจุภัณฑ์เดิมครบถ้วน",
                ),
                ProductCondition(
                    code="LIKE_NEW",
                    name_en="Like New (Mint)",
                    name_th="สภาพเหมือนใหม่",
                    description_en="Barely used, zero scratches or cosmetic blemishes, perfect working order.",
                    description_th="ใช้งานน้อยมาก ไม่มีรอยขีดข่วน ทำงานสมบูรณ์ 100%",
                ),
                ProductCondition(
                    code="GOOD",
                    name_en="Good Condition",
                    name_th="สภาพดี",
                    description_en="Light cosmetic wear consistent with normal careful usage. Fully functional.",
                    description_th="มีร่องรอยการใช้งานตามปกติเล็กน้อย ทำงานได้ครบทุกฟังก์ชัน",
                ),
                ProductCondition(
                    code="FAIR",
                    name_en="Fair Condition",
                    name_th="สภาพพอใช้",
                    description_en="Noticeable wear, scratches or battery degradation, but functions as intended.",
                    description_th="มีรอยเห็นชัด หรือแบตเตอรี่เสื่อมตามกาลเวลา แต่ยังใช้งานได้",
                ),
                ProductCondition(
                    code="POOR",
                    name_en="For Parts / Repair",
                    name_th="ต้องซ่อม / สำหรับทำอะไหล่",
                    description_en="Significant defects or non-operational. Sold as-is for parts or refurbishment.",
                    description_th="เครื่องมีตำหนิหนัก หรือเปิดไม่ติด เหมาะสำหรับเป็นอะไหล่หรือช่างซ่อม",
                ),
            ]
            session.add_all(conditions)

        # Seed Categories
        cat_res = await session.execute(select(Category))
        if not cat_res.scalars().first():
            categories = [
                Category(
                    name_en="Electronics & Gadgets",
                    name_th="อิเล็กทรอนิกส์และอุปกรณ์ไอที",
                    slug="electronics",
                    icon_url="https://images.unsplash.com/photo-1519389950473-47ba0277781c",
                    display_order=1,
                ),
                Category(
                    name_en="Mobile Phones & Tablets",
                    name_th="โทรศัพท์มือถือและแท็บเล็ต",
                    slug="mobile-phones",
                    icon_url="https://images.unsplash.com/photo-1511707171634-5f897ff025a0",
                    display_order=2,
                ),
                Category(
                    name_en="Computers & Laptops",
                    name_th="คอมพิวเตอร์และโน้ตบุ๊ก",
                    slug="computers",
                    icon_url="https://images.unsplash.com/photo-1496181133206-80ce9b88a853",
                    display_order=3,
                ),
                Category(
                    name_en="Fashion & Apparel",
                    name_th="แฟชั่นและเสื้อผ้า",
                    slug="fashion",
                    icon_url="https://images.unsplash.com/photo-1489987707025-afc232f7ea0f",
                    display_order=4,
                ),
                Category(
                    name_en="Home & Living",
                    name_th="บ้านและของใช้ในบ้าน",
                    slug="home-living",
                    icon_url="https://images.unsplash.com/photo-1513694203232-719a280e022f",
                    display_order=5,
                ),
                Category(
                    name_en="Cameras & Photography",
                    name_th="กล้องและอุปกรณ์ถ่ายภาพ",
                    slug="cameras",
                    icon_url="https://images.unsplash.com/photo-1516035069371-29a1b244cc32",
                    display_order=6,
                ),
                Category(
                    name_en="Vehicles & Parts",
                    name_th="ยานยนต์และอะไหล่",
                    slug="vehicles",
                    icon_url="https://images.unsplash.com/photo-1503376780353-7e6692767b70",
                    display_order=7,
                ),
            ]
            session.add_all(categories)

        await session.commit()


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncGenerator[None, None]:
    """Application lifecycle hooks: initialize database schema and seed core taxonomy."""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    await seed_initial_metadata()
    yield
    await engine.dispose()


app = FastAPI(
    title=settings.PROJECT_NAME,
    version="1.0.0",
    description="Open-Source AI-Powered Second-Hand Marketplace Platform API",
    openapi_url=f"{settings.API_V1_PREFIX}/openapi.json",
    docs_url=f"{settings.API_V1_PREFIX}/docs",
    redoc_url=f"{settings.API_V1_PREFIX}/redoc",
    lifespan=lifespan,
)

# CORS Middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global Exception Handling
@app.exception_handler(MarketplaceException)
async def marketplace_exception_handler(request: Request, exc: MarketplaceException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "success": False,
            "data": None,
            "error": {
                "code": exc.code,
                "message": exc.message,
                "details": exc.details,
            },
        },
    )


@app.get("/health", tags=["System Health"])
async def health_check():
    return {
        "status": "healthy",
        "service": settings.PROJECT_NAME,
        "environment": settings.ENVIRONMENT,
        "ai_mode": settings.AI_PROVIDER_MODE,
    }


# Include Domain Routers
os.makedirs("uploads/products", exist_ok=True)
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")

app.include_router(auth_router, prefix=settings.API_V1_PREFIX)
app.include_router(catalog_router, prefix=settings.API_V1_PREFIX)
app.include_router(commerce_router, prefix=settings.API_V1_PREFIX)
app.include_router(chat_router, prefix=settings.API_V1_PREFIX)
app.include_router(ai_router, prefix=settings.API_V1_PREFIX)
app.include_router(moderation_router, prefix=settings.API_V1_PREFIX)

