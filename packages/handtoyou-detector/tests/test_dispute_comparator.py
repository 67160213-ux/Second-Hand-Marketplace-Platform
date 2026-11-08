import io
from PIL import Image, ImageDraw
import pytest
from handtoyou_detector import (
    DisputeEvidenceComparator,
    DisputeEvidenceInput,
    DisputeResolutionRecommendation,
)


def _generate_clean_item() -> bytes:
    img = Image.new("RGB", (200, 200), color=(100, 100, 100))
    draw = ImageDraw.Draw(img)
    draw.rectangle([50, 50, 150, 150], fill=(20, 20, 180))
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def _generate_damaged_item() -> bytes:
    img = Image.new("RGB", (200, 200), color=(100, 100, 100))
    draw = ImageDraw.Draw(img)
    draw.rectangle([50, 50, 150, 150], fill=(20, 20, 180))
    # Brand new transit cracked glass flaw
    draw.line([(60, 60), (140, 140)], fill=(255, 255, 255), width=5)
    draw.line([(60, 140), (140, 60)], fill=(255, 255, 255), width=5)
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


def test_dispute_detects_newly_introduced_transit_flaw():
    comparator = DisputeEvidenceComparator()
    img_pre = _generate_clean_item()
    img_post = _generate_damaged_item()

    inp = DisputeEvidenceInput(
        dispute_id="DISPUTE-9001",
        claimed_defect_description="Screen cracked during shipping",
        pre_shipment_image_bytes=img_pre,
        post_delivery_image_bytes=img_post,
    )
    res = comparator.compare_evidence(inp)

    assert res.evidence_match_score >= 0.60
    assert res.defect_newly_introduced_in_transit is True
    assert res.recommendation == DisputeResolutionRecommendation.REFUND_BUYER
    assert "ขนส่ง" in res.rationale_th


def test_dispute_mismatch_different_items():
    comparator = DisputeEvidenceComparator()
    img_a = _generate_clean_item()
    img_unrelated = Image.new("RGB", (200, 200), color=(255, 255, 0))
    buf = io.BytesIO()
    img_unrelated.save(buf, format="JPEG")

    inp = DisputeEvidenceInput(
        dispute_id="DISPUTE-9002",
        claimed_defect_description="Wrong item entirely",
        pre_shipment_image_bytes=img_a,
        post_delivery_image_bytes=buf.getvalue(),
    )
    res = comparator.compare_evidence(inp)

    assert res.evidence_match_score < 0.70
    assert res.recommendation == DisputeResolutionRecommendation.REQUIRE_MORE_EVIDENCE
