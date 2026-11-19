from typing import List, Optional
from fastapi import APIRouter, Depends, File, Form, Query, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession
from services.api.src.core.database import get_db
from services.api.src.core.exceptions import ValidationException
from services.api.src.domains.auth.dependencies import get_current_user, require_role
from services.api.src.domains.catalog.service import CatalogService
from services.api.src.models.user import User
from services.api.src.schemas.common import PaginationMeta, ResponseEnvelope
from services.api.src.schemas.product import (
    CategoryResponse,
    ConditionResponse,
    ProductCreateRequest,
    ProductFilterParams,
    ProductImageItem,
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
    limit: int = Query(120, ge=1, le=300),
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


@router.post(
    "/products/{product_id}/images",
    response_model=ResponseEnvelope[ProductImageItem],
    summary="Upload product image with perceptual hashing (pHash) analysis",
)
async def upload_product_image(
    product_id: str,
    file: UploadFile = File(...),
    is_primary: bool = Form(False),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if file.content_type not in ["image/jpeg", "image/png", "image/webp"]:
        raise ValidationException("Invalid image format. Allowed formats: JPEG, PNG, WebP.")
    contents = await file.read()
    if len(contents) > 10 * 1024 * 1024:
        raise ValidationException("Image file size exceeds maximum limit of 10MB.")
    img_item = await CatalogService.add_product_image(
        db, product_id, current_user, contents, file.filename or "upload.webp", file.content_type, is_primary
    )
    return ResponseEnvelope(success=True, data=img_item)


@router.post(
    "/products/upload-image",
    response_model=ResponseEnvelope[dict],
    summary="Upload product image to local/object storage with prohibited item screening",
)
async def upload_standalone_product_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
):
    import os
    import uuid
    from services.api.src.domains.catalog.prohibited_items import check_prohibited_image

    if file.content_type not in ["image/jpeg", "image/png", "image/webp", "image/jpg"]:
        raise ValidationException("Invalid image format. Allowed: JPEG, PNG, WebP.")
    contents = await file.read()
    if len(contents) > 10 * 1024 * 1024:
        raise ValidationException("Image file size exceeds maximum limit of 10MB.")

    check = await check_prohibited_image(
        image_bytes=contents,
        filename=file.filename or "",
        use_vision_llm=True,
    )
    if check.get("is_prohibited"):
        raise ValidationException(message=check["message"], details=check)

    ext = os.path.splitext(file.filename or "img.jpg")[1].lower() or ".jpg"
    if ext not in [".jpg", ".jpeg", ".png", ".webp"]:
        ext = ".jpg"
    fname = f"{uuid.uuid4().hex}{ext}"

    from services.api.src.core.config import settings

    if settings.S3_BUCKET and settings.S3_ACCESS_KEY and settings.S3_SECRET_KEY:
        import boto3

        s3 = boto3.client(
            "s3",
            endpoint_url=settings.S3_ENDPOINT_URL or None,
            aws_access_key_id=settings.S3_ACCESS_KEY,
            aws_secret_access_key=settings.S3_SECRET_KEY,
        )
        key = f"products/{fname}"
        s3.put_object(
            Bucket=settings.S3_BUCKET,
            Key=key,
            Body=contents,
            ContentType=file.content_type or "image/jpeg",
        )
        base = settings.S3_PUBLIC_BASE_URL.rstrip("/") if settings.S3_PUBLIC_BASE_URL else f"https://{settings.S3_BUCKET}.s3.amazonaws.com"
        return ResponseEnvelope(
            success=True,
            data={
                "image_url": f"{base}/{key}",
                "relative_url": f"/{key}",
                "filename": fname,
                "storage": "S3_CLOUD_STORAGE",
            },
        )

    os.makedirs("uploads/products", exist_ok=True)
    fpath = os.path.join("uploads", "products", fname)
    with open(fpath, "wb") as f:
        f.write(contents)

    return ResponseEnvelope(
        success=True,
        data={
            "image_url": f"{settings.PUBLIC_API_URL.rstrip('/')}/uploads/products/{fname}",
            "relative_url": f"/uploads/products/{fname}",
            "filename": fname,
            "storage": "LOCAL_DISK",
        },
    )

