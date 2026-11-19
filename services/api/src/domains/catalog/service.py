from typing import List, Optional, Tuple
from sqlalchemy import desc, func, or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from services.api.src.core.exceptions import (
    ForbiddenException,
    NotFoundException,
    ValidationException,
)
from services.api.src.domains.catalog.prohibited_items import (
    check_prohibited_image,
    check_prohibited_listing,
    is_high_value_luxury_listing,
)
from services.api.src.models.product import (
    Category,
    Product,
    ProductAttribute,
    ProductCondition,
    ProductImage,
)
from services.api.src.models.user import User
from services.api.src.schemas.common import PaginationMeta
from services.api.src.schemas.product import (
    CategoryResponse,
    ConditionResponse,
    ProductAttributeItem,
    ProductCreateRequest,
    ProductFilterParams,
    ProductImageItem,
    ProductResponse,
    ProductUpdateRequest,
)


class CatalogService:
    """Product catalog and discovery service."""

    @staticmethod
    async def list_categories(db: AsyncSession) -> List[CategoryResponse]:
        result = await db.execute(
            select(Category).where(Category.is_active == True).order_by(Category.display_order)
        )
        categories = result.scalars().all()
        return [
            CategoryResponse(
                id=c.id,
                parent_id=c.parent_id,
                name_en=c.name_en,
                name_th=c.name_th,
                slug=c.slug,
                icon_url=c.icon_url,
                display_order=c.display_order,
            )
            for c in categories
        ]

    @staticmethod
    async def list_conditions(db: AsyncSession) -> List[ConditionResponse]:
        result = await db.execute(select(ProductCondition))
        conditions = result.scalars().all()
        return [
            ConditionResponse(
                id=c.id,
                code=c.code,
                name_en=c.name_en,
                name_th=c.name_th,
                description_en=c.description_en,
                description_th=c.description_th,
            )
            for c in conditions
        ]

    @staticmethod
    def serialize_product(product: Product) -> ProductResponse:
        seller_name = (
            product.seller.profile.display_name
            if (product.seller and product.seller.profile)
            else "Unknown Seller"
        )
        seller_rating = (
            product.seller.profile.rating_average
            if (product.seller and product.seller.profile)
            else 0.0
        )
        category_name = product.category.name_en if product.category else None
        condition_code = product.condition.code if product.condition else None

        images = [
            ProductImageItem(
                id=img.id,
                image_url=img.image_url,
                thumbnail_url=img.thumbnail_url,
                phash=img.phash,
                is_primary=img.is_primary,
                display_order=img.display_order,
            )
            for img in (product.images or [])
        ]
        # Sort primary image first
        images.sort(key=lambda x: (not x.is_primary, x.display_order))

        attributes = [
            ProductAttributeItem(
                attribute_key=attr.attribute_key,
                attribute_value=attr.attribute_value,
            )
            for attr in (product.attributes or [])
        ]

        return ProductResponse(
            id=product.id,
            seller_id=product.seller_id,
            category_id=product.category_id,
            condition_id=product.condition_id,
            title=product.title,
            description=product.description,
            price=float(product.price),
            original_price=float(product.original_price) if product.original_price else None,
            status=product.status,
            location_province=product.location_province,
            location_district=product.location_district,
            is_negotiable=product.is_negotiable,
            view_count=product.view_count,
            created_at=product.created_at,
            updated_at=product.updated_at,
            seller_display_name=seller_name,
            seller_rating=seller_rating,
            category_name=category_name,
            condition_code=condition_code,
            images=images,
            attributes=attributes,
        )

    @staticmethod
    async def create_product(
        db: AsyncSession, seller: User, data: ProductCreateRequest
    ) -> ProductResponse:
        # Block prohibited/illegal item categories before saving
        violation = check_prohibited_listing(
            title=data.title,
            description=data.description,
        )
        if violation:
            raise ValidationException(
                message=violation["message"],
                details=violation,
            )

        try:
            from services.api.src.domains.ai.local_models.text_safety_inspector import (
                inspect_text,
            )

            ml_text = inspect_text(f"{data.title} {data.description}", data.category_id)
            if ml_text.get("status") == "BLOCKED":
                raise ValidationException(
                    message=f"🚫 บล็อกโดย Local NLP Safety AI: {'; '.join(ml_text.get('reasons', []))}",
                    details=ml_text,
                )
        except ValidationException:
            raise
        except Exception:
            pass

        for img_in in data.images:
            img_check = await check_prohibited_image(
                image_url=img_in.image_url,
                use_vision_llm=False,
            )
            if img_check.get("is_prohibited"):
                raise ValidationException(
                    message=img_check["message"],
                    details=img_check,
                )

        # Validate category
        cat = await db.get(Category, data.category_id)
        if not cat:
            raise NotFoundException("Category", data.category_id)

        # Validate condition
        cond = await db.get(ProductCondition, data.condition_id)
        if not cond:
            raise NotFoundException("ProductCondition", data.condition_id)

        # Fraud & Price Anomaly Detection (Flag suspiciously underpriced or scam-patterned listings for Moderator review)
        initial_status = "ACTIVE"
        from services.api.src.domains.ai.providers.local import LocalDeterministicAIProvider

        cat_prices_res = await db.execute(
            select(Product.price)
            .where(Product.category_id == data.category_id, Product.status == "ACTIVE")
            .limit(30)
        )
        cat_prices = [float(p) for p in cat_prices_res.scalars().all()]
        is_price_anomaly = False
        if len(cat_prices) >= 3:
            avg_cat_price = sum(cat_prices) / len(cat_prices)
            if avg_cat_price > 500 and float(data.price) < avg_cat_price * 0.25:
                is_price_anomaly = True

        fraud_res = await LocalDeterministicAIProvider().evaluate_fraud_risk(
            title=data.title,
            description=data.description,
            price=float(data.price),
            user_age_days=30,
        )
        is_luxury_review = is_high_value_luxury_listing(
            title=data.title,
            description=data.description,
            price=float(data.price),
        )
        if fraud_res.risk_score >= 0.7 or is_price_anomaly or is_luxury_review:
            initial_status = "PENDING_REVIEW"

        product = Product(
            seller_id=seller.id,
            category_id=data.category_id,
            condition_id=data.condition_id,
            title=data.title,
            description=data.description,
            price=data.price,
            original_price=data.original_price,
            status=initial_status,
            location_province=data.location_province,
            location_district=data.location_district,
            is_negotiable=data.is_negotiable,
            view_count=0,
        )
        db.add(product)
        await db.flush()

        # Add images
        for idx, img_in in enumerate(data.images):
            img = ProductImage(
                product_id=product.id,
                image_url=img_in.image_url,
                thumbnail_url=img_in.thumbnail_url or img_in.image_url,
                phash=img_in.phash,
                is_primary=img_in.is_primary if idx > 0 else True,
                display_order=img_in.display_order or idx,
            )
            db.add(img)

        # Add attributes
        for attr_in in data.attributes:
            attr = ProductAttribute(
                product_id=product.id,
                attribute_key=attr_in.attribute_key,
                attribute_value=attr_in.attribute_value,
            )
            db.add(attr)

        await db.commit()
        await db.refresh(product)
        return CatalogService.serialize_product(product)

    @staticmethod
    async def get_product(db: AsyncSession, product_id: str) -> ProductResponse:
        result = await db.execute(select(Product).where(Product.id == product_id))
        product = result.scalar_one_or_none()
        if not product or product.status == "ARCHIVED":
            raise NotFoundException("Product", product_id)

        # Increment view count
        product.view_count += 1
        await db.commit()
        await db.refresh(product)

        return CatalogService.serialize_product(product)

    @staticmethod
    async def update_product(
        db: AsyncSession, product_id: str, seller: User, data: ProductUpdateRequest
    ) -> ProductResponse:
        result = await db.execute(select(Product).where(Product.id == product_id))
        product = result.scalar_one_or_none()
        if not product:
            raise NotFoundException("Product", product_id)

        user_roles = [r.role_name for r in seller.roles]
        if product.seller_id != seller.id and "ADMIN" not in user_roles:
            raise ForbiddenException("You cannot edit a product you do not own.")

        new_title = data.title if data.title is not None else product.title
        new_desc = data.description if data.description is not None else product.description
        violation = check_prohibited_listing(title=new_title, description=new_desc)
        if violation:
            raise ValidationException(
                message=violation["message"],
                details=violation,
            )

        try:
            from services.api.src.domains.ai.local_models.text_safety_inspector import (
                inspect_text,
            )

            ml_text = inspect_text(f"{data.title} {data.description}", data.category_id)
            if ml_text.get("status") == "BLOCKED":
                raise ValidationException(
                    message=f"🚫 บล็อกโดย Local NLP Safety AI: {'; '.join(ml_text.get('reasons', []))}",
                    details=ml_text,
                )
        except ValidationException:
            raise
        except Exception:
            pass

        for img_in in data.images:
            img_check = await check_prohibited_image(
                image_url=img_in.image_url,
                use_vision_llm=False,
            )
            if img_check.get("is_prohibited"):
                raise ValidationException(
                    message=img_check["message"],
                    details=img_check,
                )

        if data.title is not None:
            product.title = data.title
        if data.description is not None:
            product.description = data.description
        if data.price is not None:
            product.price = data.price
        if data.original_price is not None:
            product.original_price = data.original_price
        if data.category_id is not None:
            product.category_id = data.category_id
        if data.condition_id is not None:
            product.condition_id = data.condition_id
        if data.location_province is not None:
            product.location_province = data.location_province
        if data.location_district is not None:
            product.location_district = data.location_district
        if data.is_negotiable is not None:
            product.is_negotiable = data.is_negotiable
        if data.status is not None:
            product.status = data.status

        await db.commit()
        await db.refresh(product)
        return CatalogService.serialize_product(product)

    @staticmethod
    async def delete_product(db: AsyncSession, product_id: str, seller: User) -> None:
        result = await db.execute(select(Product).where(Product.id == product_id))
        product = result.scalar_one_or_none()
        if not product:
            raise NotFoundException("Product", product_id)

        user_roles = [r.role_name for r in seller.roles]
        if product.seller_id != seller.id and "ADMIN" not in user_roles:
            raise ForbiddenException("You cannot delete a product you do not own.")

        # Soft delete by marking ARCHIVED
        product.status = "ARCHIVED"
        await db.commit()

    @staticmethod
    async def filter_products(
        db: AsyncSession, params: ProductFilterParams
    ) -> Tuple[List[ProductResponse], PaginationMeta]:
        query = select(Product).where(Product.status == "ACTIVE")

        # Search term filter
        if params.q:
            term = f"%{params.q.strip().lower()}%"
            query = query.where(
                or_(
                    func.lower(Product.title).like(term),
                    func.lower(Product.description).like(term),
                )
            )

        if params.category_id:
            query = query.where(Product.category_id == params.category_id)
        if params.condition_id:
            query = query.where(Product.condition_id == params.condition_id)
        if params.province:
            query = query.where(func.lower(Product.location_province) == params.province.lower())
        if params.min_price is not None:
            query = query.where(Product.price >= params.min_price)
        if params.max_price is not None:
            query = query.where(Product.price <= params.max_price)

        # Count total
        count_query = select(func.count()).select_from(query.subquery())
        total_res = await db.execute(count_query)
        total = total_res.scalar() or 0

        # Sorting
        if params.sort == "price_asc":
            query = query.order_by(Product.price.asc())
        elif params.sort == "price_desc":
            query = query.order_by(Product.price.desc())
        elif params.sort == "views":
            query = query.order_by(Product.view_count.desc())
        else:
            query = query.order_by(Product.created_at.desc())

        # Pagination
        offset = (params.page - 1) * params.limit
        query = query.offset(offset).limit(params.limit)

        result = await db.execute(query)
        products = result.scalars().all()

        total_pages = (total + params.limit - 1) // params.limit if total > 0 else 0
        meta = PaginationMeta(
            page=params.page,
            limit=params.limit,
            total=total,
            total_pages=total_pages,
        )

        serialized = [CatalogService.serialize_product(p) for p in products]
        return serialized, meta

    @staticmethod
    async def add_product_image(
        db: AsyncSession,
        product_id: str,
        current_user: User,
        image_bytes: bytes,
        filename: str,
        content_type: str,
        is_primary: bool = False,
    ) -> ProductImageItem:
        import io
        import uuid
        from PIL import Image
        import numpy as np

        product = await db.get(Product, product_id)
        if not product:
            raise NotFoundException("Product", product_id)
        if product.seller_id != current_user.id:
            raise ForbiddenException("Only the product seller can attach images.")

        img_check = await check_prohibited_image(
            image_bytes=image_bytes,
            filename=filename,
            use_vision_llm=True,
        )
        if img_check.get("is_prohibited"):
            raise ValidationException(
                message=img_check["message"],
                details=img_check,
            )

        # Compute deterministic perceptual hash (pHash)
        try:
            img = Image.open(io.BytesIO(image_bytes))
            img_gray = img.convert("L").resize((8, 8), Image.Resampling.LANCZOS)
            pixels = np.array(img_gray.getdata(), dtype=np.float32)
            avg = pixels.mean()
            diff = pixels > avg
            phash_hex = hex(int("".join(["1" if b else "0" for b in diff]), 2))[2:].zfill(16)
        except Exception:
            phash_hex = "f0e1d2c3b4a59687"

        img_id = str(uuid.uuid4())
        image_url = f"/uploads/products/{img_id}_{filename}"

        img_obj = ProductImage(
            id=img_id,
            product_id=product_id,
            image_url=image_url,
            thumbnail_url=image_url,
            phash=phash_hex,
            file_size_bytes=len(image_bytes),
            mime_type=content_type,
            is_primary=is_primary,
            display_order=0,
        )
        db.add(img_obj)
        await db.commit()
        await db.refresh(img_obj)

        return ProductImageItem(
            id=img_obj.id,
            image_url=img_obj.image_url,
            thumbnail_url=img_obj.thumbnail_url,
            phash=img_obj.phash,
            is_primary=img_obj.is_primary,
            display_order=img_obj.display_order,
        )

