from datetime import datetime, timezone
from typing import List, Optional
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession
from services.api.src.core.database import get_db
from services.api.src.core.exceptions import ConflictException, ForbiddenException, NotFoundException
from services.api.src.domains.auth.dependencies import get_current_user, require_role
from services.api.src.models.commerce import Order
from services.api.src.models.moderation import AIModerationLog, AuditLog, Dispute, Notification, Report, Review
from services.api.src.models.product import Product
from services.api.src.models.user import SellerVerification, User, UserProfile
from services.api.src.schemas.common import ResponseEnvelope

router = APIRouter(tags=["Reviews, Reports & Trust"])


class ReviewCreateRequest(BaseModel):
    order_id: str
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = Field(None, max_length=1000)


class ReportCreateRequest(BaseModel):
    target_type: str = Field(..., description="PRODUCT | USER | CONVERSATION")
    target_id: str
    reason: str = Field(..., max_length=64)
    details: Optional[str] = Field(None, max_length=1000)


class ModerationActionRequest(BaseModel):
    action: str = Field(..., description="APPROVE | REJECT | SUSPEND")
    notes: Optional[str] = None


@router.post(
    "/reviews",
    response_model=ResponseEnvelope[dict],
    status_code=status.HTTP_201_CREATED,
    summary="Submit a verified purchase review post-transaction",
)
async def create_review(
    data: ReviewCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    order = await db.get(Order, data.order_id)
    if not order:
        raise NotFoundException("Order", data.order_id)

    if current_user.id not in [order.buyer_id, order.seller_id]:
        raise ForbiddenException("Only transaction participants can review this order.")

    # Determine reviewer and reviewee
    reviewee_id = order.seller_id if current_user.id == order.buyer_id else order.buyer_id

    # Check for existing review
    existing = await db.execute(
        select(Review).where(
            Review.order_id == order.id,
            Review.reviewer_id == current_user.id,
        )
    )
    if existing.scalar_one_or_none():
        raise ConflictException("You have already reviewed this transaction.")

    review = Review(
        order_id=order.id,
        reviewer_id=current_user.id,
        reviewee_id=reviewee_id,
        rating=data.rating,
        comment=data.comment,
    )
    db.add(review)

    # Update seller reputation Bayesian rating
    prof_res = await db.execute(select(UserProfile).where(UserProfile.user_id == reviewee_id))
    profile = prof_res.scalar_one_or_none()
    if profile:
        new_count = profile.rating_count + 1
        new_avg = ((profile.rating_average * profile.rating_count) + data.rating) / new_count
        profile.rating_average = round(new_avg, 2)
        profile.rating_count = new_count

    await db.commit()
    return ResponseEnvelope(
        success=True, data={"message": "Review submitted successfully and seller rating updated."}
    )


@router.post(
    "/reports",
    response_model=ResponseEnvelope[dict],
    status_code=status.HTTP_201_CREATED,
    summary="Report a suspicious product, user, or conversation",
)
async def create_report(
    data: ReportCreateRequest,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    report = Report(
        reporter_id=current_user.id,
        target_type=data.target_type.upper(),
        target_id=data.target_id,
        reason=data.reason,
        details=data.details,
        status="OPEN",
    )
    db.add(report)
    await db.commit()
    return ResponseEnvelope(
        success=True,
        data={"message": "Report submitted for human moderator inspection.", "report_id": report.id},
    )


@router.get(
    "/admin/reports",
    response_model=ResponseEnvelope[list],
    summary="List active moderation reports (Moderator/Admin only)",
)
async def list_reports(
    current_user: User = Depends(require_role("MODERATOR")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(Report).where(Report.status == "OPEN").order_by(Report.created_at.desc()))
    reports = res.scalars().all()
    data = [
        {
            "id": r.id,
            "reporter_id": r.reporter_id,
            "target_type": r.target_type,
            "target_id": r.target_id,
            "reason": r.reason,
            "details": r.details,
            "created_at": r.created_at.isoformat(),
        }
        for r in reports
    ]
    return ResponseEnvelope(success=True, data=data)


@router.post(
    "/admin/reports/{report_id}/action",
    response_model=ResponseEnvelope[dict],
    summary="Resolve moderation report (Moderator/Admin only)",
)
async def resolve_report(
    report_id: str,
    action_data: ModerationActionRequest,
    current_user: User = Depends(require_role("MODERATOR")),
    db: AsyncSession = Depends(get_db),
):
    report = await db.get(Report, report_id)
    if not report:
        raise NotFoundException("Report", report_id)

    report.status = "RESOLVED"
    report.moderator_id = current_user.id

    # If action is REJECT or SUSPEND, act on the target
    if action_data.action == "REJECT" and report.target_type == "PRODUCT":
        prod = await db.get(Product, report.target_id)
        if prod:
            prod.status = "REJECTED"
    elif action_data.action == "SUSPEND" and report.target_type == "USER":
        usr = await db.get(User, report.target_id)
        if usr:
            usr.status = "SUSPENDED"

    # Log action to audit log
    audit = AuditLog(
        user_id=current_user.id,
        action=f"MODERATION_{action_data.action}",
        entity_type=report.target_type,
        entity_id=report.target_id,
        changes_json={"notes": action_data.notes},
    )
    db.add(audit)

    await db.commit()
    return ResponseEnvelope(success=True, data={"message": "Moderation resolution applied."})


@router.get(
    "/admin/flagged-products",
    response_model=ResponseEnvelope[list],
    summary="List products flagged as PENDING_REVIEW by AI Fraud/Vision Guard (Admin only)",
)
async def list_flagged_products(
    current_user: User = Depends(require_role("ADMIN")),
    db: AsyncSession = Depends(get_db),
):
    from services.api.src.domains.ai.providers.local import LocalDeterministicAIProvider
    from services.api.src.domains.catalog.prohibited_items import is_high_value_luxury_listing

    res = await db.execute(
        select(Product)
        .where(Product.status == "PENDING_REVIEW")
        .order_by(Product.created_at.desc())
        .limit(50)
    )
    products = res.scalars().all()
    ai_eval = LocalDeterministicAIProvider()

    items = []
    for p in products:
        fraud = await ai_eval.evaluate_fraud_risk(
            title=p.title,
            description=p.description,
            price=float(p.price),
            user_age_days=30,
        )
        is_luxury = is_high_value_luxury_listing(p.title, p.description, float(p.price))
        review_category = "LUXURY_AUTHENTICITY" if is_luxury else "PRICE_SCAM_ANOMALY"
        reasons = list(fraud.flagged_reasons or [])
        if is_luxury:
            reasons.insert(
                0,
                f"💎 Human-in-the-Loop: สินค้าแบรนด์เนม/มูลค่าสูง (฿{float(p.price):,.0f}) — ส่งต่อให้ Moderator ตรวจความแท้เพิ่มเติมจาก moondream (1.8B)",
            )
        if not reasons:
            reasons = [
                "🛡️ Flagged by AI Price/Anomaly Guard (PENDING_REVIEW) — requires human moderator review"
            ]
        thumb = (
            p.images[0].thumbnail_url or p.images[0].image_url
            if p.images
            else "https://images.unsplash.com/photo-1510557880182-3d4d3cba35a5?w=300&auto=format&fit=crop"
        )
        seller_name = (
            p.seller.profile.display_name
            if p.seller and p.seller.profile and p.seller.profile.display_name
            else (p.seller.email if p.seller else "Seller")
        )
        items.append(
            {
                "id": p.id,
                "product_title": p.title,
                "seller_name": seller_name,
                "price": float(p.price),
                "risk_score": max(0.75, fraud.risk_score),
                "review_category": review_category,
                "flagged_reasons": reasons,
                "image_url": thumb,
                "is_resolved": False,
                "is_real_db": True,
                "created_at": p.created_at.isoformat(),
            }
        )
    return ResponseEnvelope(success=True, data=items)


@router.post(
    "/admin/flagged-products/{product_id}/action",
    response_model=ResponseEnvelope[dict],
    summary="Approve or Reject a flagged PENDING_REVIEW product (Admin only)",
)
async def resolve_flagged_product(
    product_id: str,
    action_data: ModerationActionRequest,
    current_user: User = Depends(require_role("ADMIN")),
    db: AsyncSession = Depends(get_db),
):
    prod = await db.get(Product, product_id)
    if not prod:
        raise NotFoundException("Product", product_id)

    action_upper = action_data.action.upper()
    if action_upper == "APPROVE":
        prod.status = "ACTIVE"
    elif action_upper in ("REJECT", "SUSPEND"):
        prod.status = "REJECTED"

    audit = AuditLog(
        user_id=current_user.id,
        action=f"MODERATION_{action_upper}",
        entity_type="PRODUCT",
        entity_id=product_id,
        changes_json={"new_status": prod.status, "notes": action_data.notes},
    )
    db.add(audit)
    await db.commit()
    return ResponseEnvelope(
        success=True,
        data={"message": f"Product {action_upper}ED", "status": prod.status},
    )


@router.get(
    "/admin/kyc-requests",
    response_model=ResponseEnvelope[list],
    summary="List seller KYC verification submissions from PostgreSQL (Admin only)",
)
async def list_kyc_requests(
    current_user: User = Depends(require_role("ADMIN")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(SellerVerification).order_by(SellerVerification.created_at.desc()).limit(50)
    )
    rows = res.scalars().all()
    items = []
    for sv in rows:
        usr = await db.get(User, sv.user_id)
        prof = usr.profile if usr else None
        items.append(
            {
                "id": sv.id,
                "user_id": sv.user_id,
                "user_name": prof.display_name if prof else (usr.email if usr else "Seller"),
                "email": usr.email if usr else "",
                "province": prof.province if prof else "Bangkok",
                "submitted_at": sv.created_at.strftime("%Y-%m-%d %H:%M"),
                "status": sv.verification_status,
                "id_card_url": sv.id_card_encrypted_url,
                "selfie_url": sv.selfie_encrypted_url,
                "is_real_db": True,
            }
        )
    return ResponseEnvelope(success=True, data=items)


@router.post(
    "/admin/kyc-requests/{kyc_id}/action",
    response_model=ResponseEnvelope[dict],
    summary="Approve or Reject seller KYC submission (Admin only)",
)
async def resolve_kyc_request(
    kyc_id: str,
    action_data: ModerationActionRequest,
    current_user: User = Depends(require_role("ADMIN")),
    db: AsyncSession = Depends(get_db),
):
    sv = await db.get(SellerVerification, kyc_id)
    if not sv:
        raise NotFoundException("SellerVerification", kyc_id)

    action_upper = action_data.action.upper()
    new_status = "VERIFIED" if action_upper in ("APPROVE", "VERIFIED") else "REJECTED"
    sv.verification_status = new_status
    sv.verified_by_user_id = current_user.id
    sv.verified_at = datetime.now(timezone.utc)
    if new_status == "REJECTED" and action_data.notes:
        sv.rejection_reason = action_data.notes

    db.add(
        AuditLog(
            user_id=current_user.id,
            action=f"KYC_{new_status}",
            entity_type="SELLER_VERIFICATION",
            entity_id=kyc_id,
            changes_json={"status": new_status},
        )
    )
    await db.commit()
    return ResponseEnvelope(success=True, data={"id": kyc_id, "status": new_status})


@router.get(
    "/admin/disputes",
    response_model=ResponseEnvelope[list],
    summary="List active Escrow disputes (Admin only)",
)
async def list_disputes(
    current_user: User = Depends(require_role("ADMIN")),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(select(Dispute).order_by(Dispute.created_at.desc()).limit(50))
    rows = res.scalars().all()
    items = []
    for d in rows:
        order = await db.get(Order, d.order_id)
        items.append(
            {
                "id": d.id,
                "order_id": d.order_id,
                "order_number": order.order_number if order else d.order_id[:8],
                "total_amount": float(order.total_amount) if order else 0.0,
                "dispute_reason": d.dispute_reason,
                "evidence_urls": d.evidence_urls or [],
                "status": d.status,
                "created_at": d.created_at.strftime("%Y-%m-%d %H:%M"),
            }
        )
    return ResponseEnvelope(success=True, data=items)


@router.post(
    "/admin/disputes/{dispute_id}/resolve",
    response_model=ResponseEnvelope[dict],
    summary="Resolve Escrow dispute by refunding buyer or releasing funds to seller (Admin only)",
)
async def resolve_dispute(
    dispute_id: str,
    action_data: ModerationActionRequest,
    current_user: User = Depends(require_role("ADMIN")),
    db: AsyncSession = Depends(get_db),
):
    dispute = await db.get(Dispute, dispute_id)
    if not dispute:
        raise NotFoundException("Dispute", dispute_id)

    order = await db.get(Order, dispute.order_id)
    action_upper = action_data.action.upper()
    if action_upper in ("REFUND", "REFUND_BUYER", "APPROVE"):
        dispute.status = "REFUNDED"
        if order:
            order.status = "REFUNDED"
    else:
        dispute.status = "RESOLVED"
        if order:
            order.status = "COMPLETED"

    dispute.resolution_notes = action_data.notes or f"Resolved by Admin ({dispute.status})"
    db.add(
        AuditLog(
            user_id=current_user.id,
            action=f"DISPUTE_{dispute.status}",
            entity_type="DISPUTE",
            entity_id=dispute_id,
            changes_json={"order_id": dispute.order_id, "status": dispute.status},
        )
    )
    await db.commit()
    return ResponseEnvelope(success=True, data={"id": dispute_id, "status": dispute.status})


@router.get(
    "/notifications/me",
    response_model=ResponseEnvelope[list],
    summary="Get real DB notifications and recent order/listing alerts for current user",
)
async def get_my_notifications(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    res = await db.execute(
        select(Notification)
        .where(Notification.user_id == current_user.id)
        .order_by(Notification.created_at.desc())
        .limit(15)
    )
    db_notifs = res.scalars().all()
    items = [
        {
            "id": n.id,
            "title": n.title,
            "body": n.body,
            "href": n.link_url or "/orders",
            "time": n.created_at.strftime("%H:%M"),
            "unread": not n.is_read,
        }
        for n in db_notifs
    ]

    # Also surface recent real order status updates from PostgreSQL
    order_res = await db.execute(
        select(Order)
        .where(or_(Order.buyer_id == current_user.id, Order.seller_id == current_user.id))
        .order_by(Order.updated_at.desc())
        .limit(5)
    )
    for o in order_res.scalars().all():
        items.append(
            {
                "id": f"ord-{o.id}",
                "title": f"📦 ออเดอร์ {o.order_number} — {o.status}",
                "body": f"ยอดรวม ฿{float(o.total_amount):,.0f} (Escrow Protected)",
                "href": "/orders",
                "time": o.updated_at.strftime("%d/%m %H:%M"),
                "unread": o.status in ("PAID_ESCROW", "SHIPPED", "DISPUTED"),
            }
        )

    return ResponseEnvelope(success=True, data=items[:15])


@router.get(
    "/admin/payouts",
    response_model=ResponseEnvelope[list],
    summary="List seller Escrow withdrawal/payout requests (Admin only)",
)
async def list_payout_requests(
    current_user: User = Depends(require_role("ADMIN")),
    db: AsyncSession = Depends(get_db),
):
    from services.api.src.models.commerce import PayoutRequest

    res = await db.execute(
        select(PayoutRequest).order_by(PayoutRequest.created_at.desc()).limit(50)
    )
    rows = res.scalars().all()
    items = []
    for p in rows:
        seller = await db.get(User, p.seller_id)
        prof = seller.profile if seller else None
        items.append(
            {
                "id": p.id,
                "seller_id": p.seller_id,
                "seller_name": prof.display_name if prof else (seller.email if seller else "Seller"),
                "gross_amount": float(p.gross_amount),
                "net_amount": float(p.net_amount),
                "bank_name": p.bank_name,
                "account_number": p.account_number,
                "account_name": p.account_name,
                "status": p.status,
                "created_at": p.created_at.strftime("%Y-%m-%d %H:%M"),
            }
        )
    return ResponseEnvelope(success=True, data=items)


@router.post(
    "/admin/payouts/{payout_id}/mark-paid",
    response_model=ResponseEnvelope[dict],
    summary="Confirm bank transfer completed for seller payout request (Admin only)",
)
async def mark_payout_paid(
    payout_id: str,
    current_user: User = Depends(require_role("ADMIN")),
    db: AsyncSession = Depends(get_db),
):
    from services.api.src.models.commerce import PayoutRequest

    payout = await db.get(PayoutRequest, payout_id)
    if not payout:
        raise NotFoundException("PayoutRequest", payout_id)

    payout.status = "PAID"
    payout.paid_by_admin_id = current_user.id
    payout.paid_at = datetime.now(timezone.utc)

    db.add(
        AuditLog(
            user_id=current_user.id,
            action="PAYOUT_MARKED_PAID",
            entity_type="PAYOUT_REQUEST",
            entity_id=payout.id,
            changes_json={"net_amount": float(payout.net_amount), "status": "PAID"},
        )
    )
    db.add(
        Notification(
            user_id=payout.seller_id,
            type="PAYOUT_PAID",
            title="💸 โอนเงิน Escrow เข้าบัญชีเรียบร้อยแล้ว",
            body=f"ยอดสุทธิ ฿{float(payout.net_amount):,.2f} โอนเข้า {payout.bank_name} ({payout.account_number}) แล้ว",
            link_url="/orders",
        )
    )
    await db.commit()
    return ResponseEnvelope(success=True, data={"id": payout.id, "status": payout.status})

