from typing import Any, Generic, List, Optional, TypeVar
from pydantic import BaseModel, Field

DataT = TypeVar("DataT")


class PaginationMeta(BaseModel):
    page: int = Field(1, ge=1, description="Current page number")
    limit: int = Field(120, ge=1, le=300, description="Items per page")
    total: int = Field(0, ge=0, description="Total matching items")
    total_pages: int = Field(0, ge=0, description="Total calculated pages")


class ResponseEnvelope(BaseModel, Generic[DataT]):
    success: bool = True
    data: Optional[DataT] = None
    error: Optional[dict] = None
    meta: Optional[PaginationMeta] = None


class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Optional[List[dict]] = None

