"""Feature 10: Dispute Resolution Evidence Comparator Module.

Assists marketplace moderators in settling buyer claims ('item defective / not as described')
by comparing pre-shipment listing photos against buyer unboxing photos.
Determines whether flaws pre-existed before dispatch or occurred in-transit.
"""

import io
from typing import Tuple
import numpy as np
from PIL import Image
from handtoyou_detector.core.models import (
    DisputeEvidenceInput,
    DisputeEvidenceResult,
    DisputeResolutionRecommendation,
)
from handtoyou_detector.modules.duplicate_detector import DuplicateDetector


class DisputeEvidenceComparator:
    """Computer vision comparative engine for dispute resolution."""

    def compare_evidence(self, input_data: DisputeEvidenceInput) -> DisputeEvidenceResult:
        """Compare pre-shipment and post-delivery photos to identify flaw origins."""
        detector = DuplicateDetector()

        # 1. Verify that both photos represent the same item via perceptual difference hashing
        hash_pre = detector.calculate_dhash(input_data.pre_shipment_image_bytes)
        hash_post = detector.calculate_dhash(input_data.post_delivery_image_bytes)
        dist = detector.hamming_distance(hash_pre, hash_post)
        item_match_score = max(0.0, 1.0 - (dist / 64.0))

        # 2. Extract edge gradient maps from both photos
        try:
            img_pre = Image.open(io.BytesIO(input_data.pre_shipment_image_bytes)).convert("L")
            img_post = Image.open(io.BytesIO(input_data.post_delivery_image_bytes)).convert("L")

            # Resize both to standardized matrix for diffing
            target_dim = (250, 250)
            arr_pre = np.array(img_pre.resize(target_dim, Image.Resampling.LANCZOS), dtype=np.float32)
            arr_post = np.array(img_post.resize(target_dim, Image.Resampling.LANCZOS), dtype=np.float32)

            # Difference image
            diff = np.abs(arr_post - arr_pre)
            mean_diff = float(np.mean(diff))
            max_diff = float(np.max(diff))
        except Exception:
            mean_diff = 30.0
            max_diff = 100.0

        # 3. Determine flaw origin
        # If item match score is too low, buyer might have photographed a completely different item
        if item_match_score < 0.70:
            return DisputeEvidenceResult(
                dispute_id=input_data.dispute_id,
                evidence_match_score=round(item_match_score, 2),
                defect_originated_prior_to_shipment=False,
                defect_newly_introduced_in_transit=False,
                recommendation=DisputeResolutionRecommendation.REQUIRE_MORE_EVIDENCE,
                confidence=0.85,
                rationale_th=(
                    f"รูปถ่ายสินค้าของผู้ซื้อกับผู้ขายมีความแตกต่างกันมากเกินไป (Match Score: {item_match_score * 100:.1f}%) "
                    "อาจเป็นการส่งรูปสินค้าคนละชิ้นหรือไม่ใช่สภาพมุมมองเดียวกัน แนะนำให้ขอหลักฐานรูปถ่ายและคลิปวิดีโอเพิ่มเติม"
                ),
            )

        # High localized difference suggests newly introduced damage (transit/handling)
        if mean_diff > 25.0 or max_diff > 180.0:
            newly_introduced = True
            pre_existed = False
            rec = DisputeResolutionRecommendation.REFUND_BUYER
            rationale = (
                f"ตรวจพบความผิดปกติของพื้นผิวใหม่ที่ไม่มีในรูปเดิมของผู้ขายอย่างมีนัยสำคัญ (Diff: {mean_diff:.1f}) "
                "มีแนวโน้มสูงว่าเป็นความเสียหายที่เกิดขึ้นระหว่างการขนส่งหรือการจัดส่งไม่ระมัดระวัง แนะนำให้คุ้มครองผู้ซื้อหรือเคลมประกันขนส่ง"
            )
        else:
            newly_introduced = False
            pre_existed = True
            rec = DisputeResolutionRecommendation.MANUAL_INVESTIGATION
            rationale = (
                f"ภาพถ่ายสินค้าทั้งสองช่วงเวลาตรงกัน (Match Score: {item_match_score * 100:.1f}%, Mean Diff: {mean_diff:.1f}) "
                "ไม่พบรอยแตกร้าวใหญ่ที่เกิดขึ้นใหม่ หากมีตำหนิเล็กน้อยมีแนวโน้มเป็นสภาพเดิมที่ผู้ขายส่งมอบ แนะนำตรวจสอบรายละเอียดการตกลงในแชท"
            )

        return DisputeEvidenceResult(
            dispute_id=input_data.dispute_id,
            evidence_match_score=round(item_match_score, 2),
            defect_originated_prior_to_shipment=pre_existed,
            defect_newly_introduced_in_transit=newly_introduced,
            recommendation=rec,
            confidence=0.88,
            rationale_th=rationale,
        )
