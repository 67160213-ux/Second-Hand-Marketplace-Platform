"""Feature 8: Visual Defect & Condition Grading Module.

Inspects product surface photos for micro-scratches, edge chipping, glass cracks,
and sharpness using local spatial Laplacian 2nd-derivative convolution.
Produces objective condition grades (A/B/C/D) and fair discount suggestions.
"""

import io
from typing import Dict, Tuple
import numpy as np
from PIL import Image
from handtoyou_detector.core.models import (
    ConditionGrade,
    SeverityLevel,
    VisualDefectInput,
    VisualDefectResult,
)


class VisualDefectGrader:
    """Computer vision surface defect and condition grading engine."""

    @staticmethod
    def _compute_laplacian(gray: np.ndarray) -> np.ndarray:
        """Compute discrete 2nd derivative Laplacian operator using pure NumPy."""
        # 3x3 standard discrete Laplacian kernel
        laplacian = (
            gray[:-2, 1:-1]
            + gray[2:, 1:-1]
            + gray[1:-1, :-2]
            + gray[1:-1, 2:]
            - 4.0 * gray[1:-1, 1:-1]
        )
        return laplacian

    def inspect_defects(self, input_data: VisualDefectInput) -> VisualDefectResult:
        """Scan photo for surface irregularities, scratches, cracks, and blur."""
        try:
            pil_img = Image.open(io.BytesIO(input_data.image_bytes)).convert("L")
            pil_img.thumbnail((450, 450), Image.Resampling.LANCZOS)
            gray = np.array(pil_img, dtype=np.float32)
        except Exception:
            return VisualDefectResult(
                grade=ConditionGrade.GRADE_C,
                clarity_score=0.5,
                defect_count=0,
                defect_severity=SeverityLevel.LOW,
                suggested_condition_discount_pct=10.0,
                defect_summary_th="ไม่สามารถประมวลผลไฟล์ภาพถ่ายได้",
                technical_metrics={"error": 1.0},
            )

        h, w = gray.shape
        if h < 10 or w < 10:
            return VisualDefectResult(
                grade=ConditionGrade.GRADE_C,
                clarity_score=0.5,
                defect_count=0,
                defect_severity=SeverityLevel.LOW,
                suggested_condition_discount_pct=10.0,
                defect_summary_th="ขนาดรูปภาพเล็กเกินกว่าจะตรวจสอบตำหนิ",
            )

        # 1. Compute Laplacian gradient map
        lap = self._compute_laplacian(gray)
        lap_var = float(np.var(lap))
        clarity_score = min(1.0, max(0.1, lap_var / 500.0))

        # 2. Defect / Scratch Detection
        # Scratches and cracks appear as localized high-frequency magnitude spikes
        abs_lap = np.abs(lap)
        # Dynamic threshold based on local variance
        threshold = max(25.0, np.mean(abs_lap) + 2.5 * np.std(abs_lap))
        defect_pixels = abs_lap > threshold
        defect_count = int(np.sum(defect_pixels) // 6)  # Group adjacent pixels into defect marks

        # 3. Grade Mapping
        if defect_count < 15:
            grade = ConditionGrade.GRADE_A
            severity = SeverityLevel.LOW
            discount_pct = 0.0
            summary_th = "สภาพยอดเยี่ยม (เกรด A): ไร้รอยขีดข่วน พื้นผิวเรียบเนียนคมชัดระดับพรีเมียม"
        elif defect_count < 55:
            grade = ConditionGrade.GRADE_B
            severity = SeverityLevel.LOW
            discount_pct = 8.0
            summary_th = f"สภาพดีมาก (เกรด B): พบรอยขนแมวหรือรอยจากการใช้งานทั่วไปเล็กน้อย ({defect_count} จุด)"
        elif defect_count < 140:
            grade = ConditionGrade.GRADE_C
            severity = SeverityLevel.MEDIUM
            discount_pct = 22.0
            summary_th = f"สภาพพอใช้ (เกรด C): มีรอยขีดข่วนหรือตำหนิที่สังเกตเห็นได้ชัดเจน ({defect_count} จุด) ควรตรวจสอบภาพถ่ายใกล้เคียง"
        else:
            grade = ConditionGrade.GRADE_D
            severity = SeverityLevel.HIGH
            discount_pct = 45.0
            summary_th = f"สภาพตำหนิหนัก (เกรด D): พบร่องรอยแตกร้าวหรือตำหนิลึกชัดเจน ({defect_count} จุด) เหมาะสำหรับนำไปเป็นอะไหล่หรือซ่อมแซม"

        metrics = {
            "laplacian_variance": round(lap_var, 2),
            "defect_pixel_density": round(float(np.mean(defect_pixels)), 4),
            "clarity_score": round(clarity_score, 3),
        }

        return VisualDefectResult(
            grade=grade,
            clarity_score=round(clarity_score, 2),
            defect_count=defect_count,
            defect_severity=severity,
            suggested_condition_discount_pct=discount_pct,
            defect_summary_th=summary_th,
            technical_metrics=metrics,
        )

