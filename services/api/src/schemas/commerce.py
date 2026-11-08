from datetime import datetime
from typing import List, Optional
from pydantic import BaseModel, Field


class CartItemAddRequest(BaseModel):
    product_id: str


class CartItemResponse(BaseModel):
    id: str
    product_id: str
    product_title: str
    product_price: float
    product_image_url: Optional[str] = None
    seller_id: str


class CartResponse(BaseModel):
    items: List[CartItemResponse] = Field(default_factory=list)
    total_amount: float = 0.0


class WishlistItemResponse(BaseModel):
    id: str
    product_id: str
    product_title: str
    product_price: float
    product_image_url: Optional[str] = None
    created_at: datetime


class ShippingAddressSchema(BaseModel):
    recipient_name: str
    phone_number: str
    street_address: str
    district: str
    province: str
    postal_code: str
    notes: Optional[str] = None


class OrderCreateRequest(BaseModel):
    product_id: str
    shipping_address: ShippingAddressSchema
    payment_provider: str = Field("MOCK_SANDBOX", description="MOCK_SANDBOX | PROMPTPAY | STRIPE")
    offered_price: Optional[float] = None


class OrderItemResponse(BaseModel):
    id: str
    product_id: str
    negotiated_price: float
    product_snapshot: dict


class PaymentResponse(BaseModel):
    id: str
    provider: str
    transaction_reference: str
    amount: float
    currency: str
    status: str
    paid_at: Optional[datetime] = None
    qr_code_url: Optional[str] = None


class SlipVerificationRequest(BaseModel):
    slip_image_url: Optional[str] = None
    slip_image_base64: Optional[str] = None
    transferred_amount: Optional[float] = None
    bank_name: Optional[str] = Field("KBANK", description="Recognized Thai bank (KBANK, SCB, KTB, BBL, TTB, GSB)")
    transaction_ref: Optional[str] = None


class SlipVerificationResponse(BaseModel):
    is_valid: bool
    verified_at: datetime
    order_id: str
    order_number: str
    transferred_amount: float
    expected_amount: float
    bank_name: str
    transaction_ref: str
    escrow_status: str
    message: str


class ShipmentResponse(BaseModel):
    id: str
    carrier: str
    tracking_number: Optional[str] = None
    shipping_status: str
    dispatched_at: Optional[datetime] = None
    delivered_at: Optional[datetime] = None


class OrderShipmentRequest(BaseModel):
    carrier: str = Field("THAILAND_POST", description="THAILAND_POST | KERRY_EXPRESS | FLASH_EXPRESS")
    tracking_number: str


class OrderDisputeRequest(BaseModel):
    reason: str
    evidence_image_url: Optional[str] = None
    description: Optional[str] = None


class OrderResponse(BaseModel):
    id: str
    order_number: str
    buyer_id: str
    seller_id: str
    subtotal: float
    shipping_fee: float
    total_amount: float
    status: str
    shipping_address: dict
    created_at: datetime
    items: List[OrderItemResponse] = Field(default_factory=list)
    payment: Optional[PaymentResponse] = None
    shipment: Optional[ShipmentResponse] = None
