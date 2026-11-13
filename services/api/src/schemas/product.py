from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class CategoryResponse(BaseModel):
    id: str
    parent_id: Optional[str] = None
    name_en: str
    name_th: str
    slug: str
    icon_url: Optional[str] = None
    display_order: int


class ConditionResponse(BaseModel):
    id: str
    code: str
    name_en: str
    name_th: str
    description_en: str
    description_th: str


class ProductImageItem(BaseModel):
    id: Optional[str] = None
    image_url: str
    thumbnail_url: str
    phash: Optional[str] = None
    is_primary: bool = False
    display_order: int = 0


class ProductAttributeItem(BaseModel):
    attribute_key: str
    attribute_value: str


class ProductCreateRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=160)
    description: str = Field(..., min_length=10)
    price: float = Field(..., gt=0)
    original_price: Optional[float] = Field(None, gt=0)
    category_id: str
    condition_id: str
    location_province: str = Field("Bangkok", max_length=64)
    location_district: str = Field("Pathum Wan", max_length=64)
    is_negotiable: bool = True
    images: List[ProductImageItem] = Field(default_factory=list)
    attributes: List[ProductAttributeItem] = Field(default_factory=list)


class ProductUpdateRequest(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=160)
    description: Optional[str] = Field(None, min_length=10)
    price: Optional[float] = Field(None, gt=0)
    original_price: Optional[float] = Field(None, gt=0)
    category_id: Optional[str] = None
    condition_id: Optional[str] = None
    location_province: Optional[str] = None
    location_district: Optional[str] = None
    is_negotiable: Optional[bool] = None
    status: Optional[str] = None


class ProductResponse(BaseModel):
    id: str
    seller_id: str
    category_id: str
    condition_id: str
    title: str
    description: str
    price: float
    original_price: Optional[float] = None
    status: str
    location_province: str
    location_district: str
    is_negotiable: bool
    view_count: int
    created_at: datetime
    updated_at: datetime
    seller_display_name: Optional[str] = None
    seller_rating: Optional[float] = None
    category_name: Optional[str] = None
    condition_code: Optional[str] = None
    images: List[ProductImageItem] = Field(default_factory=list)
    attributes: List[ProductAttributeItem] = Field(default_factory=list)


class ProductFilterParams(BaseModel):
    q: Optional[str] = None
    category_id: Optional[str] = None
    condition_id: Optional[str] = None
    province: Optional[str] = None
    min_price: Optional[float] = None
    max_price: Optional[float] = None
    sort: str = Field("newest", description="newest | price_asc | price_desc | views")
    page: int = Field(1, ge=1)
    limit: int = Field(120, ge=1, le=300)

