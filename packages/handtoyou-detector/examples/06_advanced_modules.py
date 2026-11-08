"""Example 6: Advanced Second-Hand Intelligence Modules.

Demonstrates:
- Feature 7: Proof-of-Possession & Stock Photo Detector (PhotoAuthenticator)
- Feature 8: Visual Defect Scanning & Condition Grading (VisualDefectGrader)
- Feature 9: Auto-Cataloging & Spec Extraction (AutoCataloger)
- Feature 10: Dispute Resolution Evidence Comparator (DisputeEvidenceComparator)
"""

import io
from PIL import Image, ImageDraw
from handtoyou_detector import (
    AutoCatalogInput,
    AutoCataloger,
    DisputeEvidenceComparator,
    DisputeEvidenceInput,
    PhotoAuthenticityInput,
    PhotoAuthenticator,
    VisualDefectGrader,
    VisualDefectInput,
)

print("=" * 65)
print("1. Proof-of-Possession & Stock Photo Detection")
print("=" * 65)

# Simulate white commercial studio shot
studio_img = Image.new("RGB", (300, 300), color=(255, 255, 255))
draw = ImageDraw.Draw(studio_img)
draw.rectangle([70, 70, 230, 230], fill=(40, 100, 200))
buf = io.BytesIO()
studio_img.save(buf, format="JPEG")
studio_bytes = buf.getvalue()

authenticator = PhotoAuthenticator()
auth_res = authenticator.analyze(PhotoAuthenticityInput(image_bytes=studio_bytes))
print(f"Is Stock Photo:     {auth_res.is_stock_photo} (Confidence: {auth_res.stock_photo_confidence * 100:.1f}%)")
print(f"Trust Badge:        {auth_res.badge}")
print(f"Audit Details:      {auth_res.details}")

print("\n" + "=" * 65)
print("2. Visual Defect Scanning & Condition Grading (A/B/C/D)")
print("=" * 65)

# Simulate surface with scratches
scratched_img = Image.new("RGB", (300, 300), color=(60, 60, 60))
draw = ImageDraw.Draw(scratched_img)
draw.line([(30, 50), (120, 150), (250, 220)], fill=(255, 255, 255), width=3)
draw.line([(80, 200), (200, 120)], fill=(240, 240, 240), width=2)
buf = io.BytesIO()
scratched_img.save(buf, format="JPEG")

grader = VisualDefectGrader()
defect_res = grader.inspect_defects(VisualDefectInput(image_bytes=buf.getvalue()))
print(f"Condition Grade:    {defect_res.grade.value}")
print(f"Defect Severity:    {defect_res.defect_severity.value}")
print(f"Defect Count:       ~{defect_res.defect_count} flaw points detected")
print(f"Fair Discount:      -{defect_res.suggested_condition_discount_pct:.1f}% deduction recommended")
print(f"Summary:            {defect_res.defect_summary_th}")

print("\n" + "=" * 65)
print("3. Auto-Cataloging & Spec Extraction (Post in 3 Seconds)")
print("=" * 65)

cataloger = AutoCataloger()
hint = "ขาย iPhone 15 Pro Max 256GB สี Titanium สภาพเหมือนใหม่"
catalog_res = cataloger.extract_specs(AutoCatalogInput(title_hint=hint))
print(f"Predicted Category:    {catalog_res.predicted_category} > {catalog_res.predicted_subcategory}")
print(f"Detected Brand:        {catalog_res.predicted_brand}")
print(f"Detected Model:        {catalog_res.predicted_model}")
print(f"Extracted Specs:       {catalog_res.extracted_specs}")
print(f"Confidence:            {catalog_res.confidence * 100:.1f}%")
print(f"Suggested Tags:        {catalog_res.suggested_tags}")

print("\n" + "=" * 65)
print("4. Dispute Resolution Evidence Comparator")
print("=" * 65)

# Simulate pre-shipment vs post-delivery damaged item
pre_img = Image.new("RGB", (200, 200), color=(80, 80, 80))
draw = ImageDraw.Draw(pre_img)
draw.rectangle([40, 40, 160, 160], fill=(20, 120, 40))
buf_pre = io.BytesIO()
pre_img.save(buf_pre, format="JPEG")

post_img = Image.new("RGB", (200, 200), color=(80, 80, 80))
draw = ImageDraw.Draw(post_img)
draw.rectangle([40, 40, 160, 160], fill=(20, 120, 40))
draw.line([(50, 50), (150, 150)], fill=(255, 255, 255), width=6)  # Transit cracked glass
buf_post = io.BytesIO()
post_img.save(buf_post, format="JPEG")

comparator = DisputeEvidenceComparator()
dispute_res = comparator.compare_evidence(
    DisputeEvidenceInput(
        dispute_id="CLAIM-8821",
        claimed_defect_description="Screen arrived cracked in parcel",
        pre_shipment_image_bytes=buf_pre.getvalue(),
        post_delivery_image_bytes=buf_post.getvalue(),
    )
)
print(f"Evidence Match Score:  {dispute_res.evidence_match_score * 100:.1f}%")
print(f"Flaw Introduced in Transit: {dispute_res.defect_newly_introduced_in_transit}")
print(f"Recommendation:        {dispute_res.recommendation.value}")
print(f"Moderator Report:      {dispute_res.rationale_th}")

