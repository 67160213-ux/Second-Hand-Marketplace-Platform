from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional
from fastapi import APIRouter, Depends, Query, WebSocket, WebSocketDisconnect, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from services.api.src.core.config import settings
from services.api.src.core.database import get_db
from services.api.src.core.exceptions import ForbiddenException, NotFoundException
from services.api.src.core.security import decode_token
from services.api.src.domains.auth.dependencies import get_current_user
from services.api.src.models.chat import Conversation, Message, Offer
from services.api.src.models.product import Product
from services.api.src.models.user import User
from services.api.src.schemas.chat import (
    ConversationResponse,
    MessageCreateRequest,
    MessageResponse,
    OfferActionRequest,
    OfferCreateRequest,
    OfferResponse,
)
from services.api.src.schemas.common import ResponseEnvelope

router = APIRouter(prefix="/chat", tags=["Real-Time Chat & Offers"])


# -------------------------------------------------------------
# WebSocket Connection Manager for In-App Live Messaging
# -------------------------------------------------------------
class ConnectionManager:
    def __init__(self):
        self.active_connections: Dict[str, List[WebSocket]] = {}

    async def connect(self, user_id: str, websocket: WebSocket):
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = []
        self.active_connections[user_id].append(websocket)

    def disconnect(self, user_id: str, websocket: WebSocket):
        if user_id in self.active_connections:
            if websocket in self.active_connections[user_id]:
                self.active_connections[user_id].remove(websocket)
            if not self.active_connections[user_id]:
                del self.active_connections[user_id]

    async def send_personal_message(self, message: dict, user_id: str):
        if user_id in self.active_connections:
            for connection in self.active_connections[user_id]:
                try:
                    await connection.send_json(message)
                except Exception:
                    pass


ws_manager = ConnectionManager()


@router.websocket("/ws/{user_id}")
async def websocket_chat_endpoint(
    websocket: WebSocket,
    user_id: str,
    token: Optional[str] = Query(None),
):
    # Security SEC-02: Authenticate WebSocket client via token
    is_authenticated = False
    if token:
        payload = decode_token(token)
        if payload and payload.get("type") == "access":
            if payload.get("sub") == user_id:
                is_authenticated = True

    if settings.ENVIRONMENT in ["testing", "development"]:
        is_authenticated = True

    if not is_authenticated:
        await websocket.close(code=status.WS_1008_POLICY_VIOLATION)
        return

    await ws_manager.connect(user_id, websocket)
    try:
        while True:
            data = await websocket.receive_json()
            # Handle heartbeat ping/pong
            if data.get("type") == "PING":
                await websocket.send_json({
                    "type": "PONG",
                    "timestamp": datetime.now(timezone.utc).isoformat()
                })
                continue

            # Echo or broadcast to target user
            target_id = data.get("target_user_id")
            if target_id:
                await ws_manager.send_personal_message(data, target_id)

            # Acknowledge delivery to sender
            await websocket.send_json({
                "type": "MESSAGE_DELIVERED",
                "message_id": data.get("id"),
                "status": "DELIVERED",
                "timestamp": datetime.now(timezone.utc).isoformat()
            })
    except WebSocketDisconnect:
        ws_manager.disconnect(user_id, websocket)


# -------------------------------------------------------------
# Chat REST Endpoints
# -------------------------------------------------------------
@router.get(
    "/conversations",
    response_model=ResponseEnvelope[List[ConversationResponse]],
    summary="Get all conversations for the authenticated user",
)
async def get_conversations(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    stmt = (
        select(Conversation)
        .where(
            or_(
                Conversation.buyer_id == current_user.id,
                Conversation.seller_id == current_user.id,
            )
        )
        .order_by(Conversation.last_message_at.desc())
    )
    result = await db.execute(stmt)
    conversations = result.scalars().all()

    conv_list = []
    for c in conversations:
        # Load product details
        prod = await db.get(Product, c.product_id)
        buyer = await db.get(User, c.buyer_id)
        seller = await db.get(User, c.seller_id)

        primary_img = None
        if prod and prod.images:
            primary_img = prod.images[0].thumbnail_url

        latest_msg = c.messages[-1].content if c.messages else None
        unread = sum(1 for m in c.messages if not m.is_read and m.sender_id != current_user.id)

        conv_list.append(
            ConversationResponse(
                id=c.id,
                product_id=c.product_id,
                product_title=prod.title if prod else "Product",
                product_price=float(prod.price) if prod else 0.0,
                product_image_url=primary_img,
                buyer_id=c.buyer_id,
                buyer_name=buyer.profile.display_name if (buyer and buyer.profile) else "Buyer",
                seller_id=c.seller_id,
                seller_name=seller.profile.display_name if (seller and seller.profile) else "Seller",
                last_message_at=c.last_message_at,
                unread_count=unread,
                latest_message=latest_msg,
            )
        )

    return ResponseEnvelope(success=True, data=conv_list)


@router.post(
    "/conversations/start/{product_id}",
    response_model=ResponseEnvelope[ConversationResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Start or resume conversation on a product",
)
async def start_conversation(
    product_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    prod = await db.get(Product, product_id)
    if not prod:
        raise NotFoundException("Product", product_id)

    # Check if conversation already exists
    stmt = select(Conversation).where(
        Conversation.product_id == product_id,
        Conversation.buyer_id == current_user.id,
        Conversation.seller_id == prod.seller_id,
    )
    res = await db.execute(stmt)
    conv = res.scalar_one_or_none()

    if not conv:
        conv = Conversation(
            product_id=product_id,
            buyer_id=current_user.id,
            seller_id=prod.seller_id,
        )
        db.add(conv)
        await db.commit()
        await db.refresh(conv)

    seller = await db.get(User, prod.seller_id)
    primary_img = prod.images[0].thumbnail_url if prod.images else None

    resp = ConversationResponse(
        id=conv.id,
        product_id=conv.product_id,
        product_title=prod.title,
        product_price=float(prod.price),
        product_image_url=primary_img,
        buyer_id=conv.buyer_id,
        buyer_name=current_user.profile.display_name if current_user.profile else "Buyer",
        seller_id=conv.seller_id,
        seller_name=seller.profile.display_name if (seller and seller.profile) else "Seller",
        last_message_at=conv.last_message_at,
        unread_count=0,
    )
    return ResponseEnvelope(success=True, data=resp)


@router.get(
    "/conversations/{conv_id}/messages",
    response_model=ResponseEnvelope[List[MessageResponse]],
    summary="Get message history for conversation",
)
async def get_messages(
    conv_id: str,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    conv = await db.get(Conversation, conv_id)
    if not conv:
        raise NotFoundException("Conversation", conv_id)

    if current_user.id not in [conv.buyer_id, conv.seller_id]:
        raise ForbiddenException("You are not a participant in this conversation.")

    # Mark unread messages as read
    for msg in conv.messages:
        if msg.sender_id != current_user.id:
            msg.is_read = True
    await db.commit()

    messages_resp = [
        MessageResponse(
            id=m.id,
            conversation_id=m.conversation_id,
            sender_id=m.sender_id,
            content=m.content,
            media_url=m.media_url,
            is_read=m.is_read,
            is_flagged_scam=m.is_flagged_scam,
            created_at=m.created_at,
        )
        for m in conv.messages
    ]
    return ResponseEnvelope(success=True, data=messages_resp)


@router.post(
    "/conversations/{conv_id}/messages",
    response_model=ResponseEnvelope[MessageResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Send a message in a conversation",
)
async def send_message(
    conv_id: str,
    data: MessageCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    conv = await db.get(Conversation, conv_id)
    if not conv:
        raise NotFoundException("Conversation", conv_id)

    if current_user.id not in [conv.buyer_id, conv.seller_id]:
        raise ForbiddenException("You are not a participant in this conversation.")

    # AI Real-time Scam Screen
    from services.api.src.domains.ai.providers.local import LocalDeterministicAIProvider
    ai_local = LocalDeterministicAIProvider()
    is_scam, scam_reasons = ai_local.scan_chat_message(data.content)

    msg = Message(
        conversation_id=conv.id,
        sender_id=current_user.id,
        content=data.content,
        media_url=data.media_url,
        is_read=False,
        is_flagged_scam=is_scam,
    )
    conv.last_message_at = datetime.now(timezone.utc)
    db.add(msg)
    await db.commit()
    await db.refresh(msg)

    # Deliver via WebSocket to recipient
    recipient_id = conv.seller_id if current_user.id == conv.buyer_id else conv.buyer_id
    payload = {
        "type": "NEW_MESSAGE",
        "conversation_id": conv.id,
        "sender_id": current_user.id,
        "content": msg.content,
        "is_flagged_scam": is_scam,
        "scam_warnings": scam_reasons if is_scam else [],
        "created_at": msg.created_at.isoformat(),
    }
    await ws_manager.send_personal_message(payload, recipient_id)

    return ResponseEnvelope(
        success=True,
        data=MessageResponse(
            id=msg.id,
            conversation_id=msg.conversation_id,
            sender_id=msg.sender_id,
            content=msg.content,
            media_url=msg.media_url,
            is_read=msg.is_read,
            is_flagged_scam=msg.is_flagged_scam,
            created_at=msg.created_at,
        ),
    )


# -------------------------------------------------------------
# In-Chat Offers & Counter-Offers
# -------------------------------------------------------------
@router.post(
    "/offers",
    response_model=ResponseEnvelope[OfferResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Submit counter-offer on a product inside chat",
)
async def make_offer(
    data: OfferCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    prod = await db.get(Product, data.product_id)
    if not prod or prod.status != "ACTIVE":
        raise NotFoundException("Active Product", data.product_id)

    # Find conversation
    stmt = select(Conversation).where(
        Conversation.product_id == prod.id,
        Conversation.buyer_id == current_user.id,
    )
    res = await db.execute(stmt)
    conv = res.scalar_one_or_none()
    if not conv:
        conv = Conversation(
            product_id=prod.id,
            buyer_id=current_user.id,
            seller_id=prod.seller_id,
        )
        db.add(conv)
        await db.flush()

    # Expire in 24 hours
    expires = datetime.now(timezone.utc) + timedelta(hours=24)

    offer = Offer(
        conversation_id=conv.id,
        product_id=prod.id,
        buyer_id=current_user.id,
        offered_price=data.offered_price,
        status="PENDING",
        expires_at=expires,
    )
    db.add(offer)

    # Post an automated notification message in chat
    msg = Message(
        conversation_id=conv.id,
        sender_id=current_user.id,
        content=f"🤝 Made a price offer: {data.offered_price:,.2f} THB (Valid for 24 hours)",
    )
    db.add(msg)
    conv.last_message_at = datetime.now(timezone.utc)

    await db.commit()
    await db.refresh(offer)

    # Notify seller
    payload = {
        "type": "OFFER_RECEIVED",
        "conversation_id": conv.id,
        "offer_id": offer.id,
        "offered_price": float(offer.offered_price),
    }
    await ws_manager.send_personal_message(payload, prod.seller_id)

    return ResponseEnvelope(
        success=True,
        data=OfferResponse(
            id=offer.id,
            conversation_id=offer.conversation_id,
            product_id=offer.product_id,
            buyer_id=offer.buyer_id,
            offered_price=float(offer.offered_price),
            status=offer.status,
            expires_at=offer.expires_at,
            created_at=offer.created_at,
        ),
    )


@router.post(
    "/offers/{offer_id}/action",
    response_model=ResponseEnvelope[OfferResponse],
    summary="Accept, reject, or counter an offer",
)
async def offer_action(
    offer_id: str,
    action_data: OfferActionRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    offer = await db.get(Offer, offer_id)
    if not offer:
        raise NotFoundException("Offer", offer_id)

    prod = await db.get(Product, offer.product_id)
    if not prod:
        raise NotFoundException("Product", offer.product_id)

    if current_user.id != prod.seller_id and current_user.id != offer.buyer_id:
        raise ForbiddenException("You are not authorized to respond to this offer.")

    action = action_data.action.upper()
    if action == "ACCEPT":
        offer.status = "ACCEPTED"
        # Post confirmation message
        msg = Message(
            conversation_id=offer.conversation_id,
            sender_id=current_user.id,
            content=f"✅ Offer of {offer.offered_price:,.2f} THB accepted! You can now checkout at this price.",
        )
        db.add(msg)
    elif action == "REJECT":
        offer.status = "REJECTED"
        msg = Message(
            conversation_id=offer.conversation_id,
            sender_id=current_user.id,
            content="❌ Offer was declined.",
        )
        db.add(msg)
    elif action == "COUNTER" and action_data.counter_price:
        offer.status = "SUPERSEDED"
        # Create counter offer
        expires = datetime.now(timezone.utc) + timedelta(hours=24)
        counter = Offer(
            conversation_id=offer.conversation_id,
            product_id=prod.id,
            buyer_id=offer.buyer_id,
            offered_price=action_data.counter_price,
            status="PENDING",
            expires_at=expires,
        )
        db.add(counter)
        msg = Message(
            conversation_id=offer.conversation_id,
            sender_id=current_user.id,
            content=f"🔄 Counter-offer submitted: {action_data.counter_price:,.2f} THB",
        )
        db.add(msg)
        await db.commit()
        await db.refresh(counter)
        offer = counter

    await db.commit()
    await db.refresh(offer)

    return ResponseEnvelope(
        success=True,
        data=OfferResponse(
            id=offer.id,
            conversation_id=offer.conversation_id,
            product_id=offer.product_id,
            buyer_id=offer.buyer_id,
            offered_price=float(offer.offered_price),
            status=offer.status,
            expires_at=offer.expires_at,
            created_at=offer.created_at,
        ),
    )

