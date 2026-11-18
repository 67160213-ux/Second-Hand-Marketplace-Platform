from typing import List, Optional
from pydantic import BaseModel, Field
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from services.api.src.core.database import get_db
from services.api.src.core.exceptions import ConflictException, ForbiddenException, NotFoundException
from services.api.src.domains.auth.dependencies import get_current_user, require_role
from services.api.src.models.commerce import Order
from services.api.src.models.moderation import AIModerationLog, AuditLog, Report, Review
from services.api.src.models.product import Product
from services.api.src.models.user import User, UserProfile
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
    summary="List products flagged as PENDING_REVIEW by AI Fraud/Vision Guard (Moderator/Admin only)",
)
async def list_flagged_products(
    current_user: User = Depends(require_role("MODERATOR")),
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
    summary="Approve or Reject a flagged PENDING_REVIEW product (Moderator/Admin only)",
)
async def resolve_flagged_product(
    product_id: str,
    action_data: ModerationActionRequest,
    current_user: User = Depends(require_role("MODERATOR")),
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

