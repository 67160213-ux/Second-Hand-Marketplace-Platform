from typing import List, Optional
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from services.api.src.core.database import get_db
from services.api.src.domains.auth.dependencies import get_current_user, require_role
from services.api.src.domains.catalog.service import CatalogService
from services.api.src.models.user import User
from services.api.src.schemas.common import PaginationMeta, ResponseEnvelope
from services.api.src.schemas.product import (
    CategoryResponse,
    ConditionResponse,
    ProductCreateRequest,
    ProductFilterParams,
    ProductResponse,
    ProductUpdateRequest,
)

router = APIRouter(tags=["Catalog & Products"])


@router.get(
    "/categories",
    response_model=ResponseEnvelope[List[CategoryResponse]],
    summary="List all product categories",
)
async def get_categories(db: AsyncSession = Depends(get_db)):
    categories = await CatalogService.list_categories(db)
    return ResponseEnvelope(success=True, data=categories)


@router.get(
    "/conditions",
    response_model=ResponseEnvelope[List[ConditionResponse]],
    summary="List standard product condition grades",
)
async def get_conditions(db: AsyncSession = Depends(get_db)):
    conditions = await CatalogService.list_conditions(db)
    return ResponseEnvelope(success=True, data=conditions)


@router.get(
    "/products",
    response_model=ResponseEnvelope[List[ProductResponse]],
    summary="Search, filter, and discover active marketplace listings",
)
async def list_products(
    q: Optional[str] = Query(None, description="Search query string"),
    category_id: Optional[str] = Query(None),
    condition_id: Optional[str] = Query(None),
    province: Optional[str] = Query(None),
    min_price: Optional[float] = Query(None, ge=0),
    max_price: Optional[float] = Query(None, ge=0),
    sort: str = Query("newest", description="newest | price_asc | price_desc | views"),
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
):
    params = ProductFilterParams(
        q=q,
        category_id=category_id,
        condition_id=condition_id,
        province=province,
        min_price=min_price,
        max_price=max_price,
        sort=sort,
        page=page,
        limit=limit,
    )
    products, meta = await CatalogService.filter_products(db, params)
    return ResponseEnvelope(success=True, data=products, meta=meta)


@router.post(
    "/products",
    response_model=ResponseEnvelope[ProductResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create a new marketplace product listing",
)
async def create_product(
    data: ProductCreateRequest,
    current_user: User = Depends(require_role("SELLER")),
    db: AsyncSession = Depends(get_db),
):
    product = await CatalogService.create_product(db, current_user, data)
    return ResponseEnvelope(success=True, data=product)


@router.get(
    "/products/{product_id}",
    response_model=ResponseEnvelope[ProductResponse],
    summary="Get single product details by ID",
)
async def get_product(
    product_id: str,
    db: AsyncSession = Depends(get_db),
):
    product = await CatalogService.get_product(db, product_id)
    return ResponseEnvelope(success=True, data=product)


@router.put(
    "/products/{product_id}",
    response_model=ResponseEnvelope[ProductResponse],
    summary="Update product listing (Owner or Admin only)",
)
async def update_product(
    product_id: str,
    data: ProductUpdateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    product = await CatalogService.update_product(db, product_id, current_user, data)
    return ResponseEnvelope(success=True, data=product)


@router.delete(
    "/products/{product_id}",
    response_model=ResponseEnvelope[dict],
    summary="Archive product listing (Owner or Admin only)",
)
async def delete_product(
    product_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    await CatalogService.delete_product(db, product_id, current_user)
    return ResponseEnvelope(success=True, data={"message": "Product listing archived successfully"})

