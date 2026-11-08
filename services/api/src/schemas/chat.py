from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class MessageCreateRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=2000)
    media_url: Optional[str] = None


class MessageResponse(BaseModel):
    id: str
    conversation_id: str
    sender_id: str
    content: str
    media_url: Optional[str] = None
    is_read: bool
    is_flagged_scam: bool
    created_at: datetime


class OfferCreateRequest(BaseModel):
    product_id: str
    offered_price: float = Field(..., gt=0)


class OfferActionRequest(BaseModel):
    action: str = Field(..., description="ACCEPT | REJECT | COUNTER")
    counter_price: Optional[float] = Field(None, gt=0)


class OfferResponse(BaseModel):
    id: str
    conversation_id: str
    product_id: str
    buyer_id: str
    offered_price: float
    status: str
    expires_at: datetime
    created_at: datetime


class ConversationResponse(BaseModel):
    id: str
    product_id: str
    product_title: Optional[str] = None
    product_price: Optional[float] = None
    product_image_url: Optional[str] = None
    buyer_id: str
    buyer_name: Optional[str] = None
    seller_id: str
    seller_name: Optional[str] = None
    last_message_at: datetime
    unread_count: int = 0
    latest_message: Optional[str] = None

