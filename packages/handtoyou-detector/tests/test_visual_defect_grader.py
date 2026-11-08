import io
from PIL import Image, ImageDraw
import pytest
from handtoyou_detector import (
    ConditionGrade,
    VisualDefectGrader,
    VisualDefectInput,
)


def _create_smooth_image() -> bytes:
    """Simulates a like-new smooth pristine screen."""
    img = Image.new("RGB", (250, 250), color=(50, 50, 50))
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _create_scratched_image() -> bytes:
    """Simulates a screen with noticeable cracks/scratches."""
    img = Image.new("RGB", (250, 250), color=(50, 50, 50))
    draw = ImageDraw.Draw(img)
    # Draw high-contrast sharp jagged scratch lines
    draw.line([(30, 40), (80, 110), (120, 160), (200, 220)], fill=(250, 250, 250), width=3)
    draw.line([(70, 100), (160, 90), (220, 140)], fill=(240, 240, 240), width=2)
    draw.line([(100, 180), (170, 195)], fill=(255, 255, 255), width=2)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_flawless_image_graded_as_grade_a():
    grader = VisualDefectGrader()
    img_bytes = _create_smooth_image()
    res = grader.inspect_defects(VisualDefectInput(image_bytes=img_bytes))

    assert res.grade == ConditionGrade.GRADE_A
    assert res.suggested_condition_discount_pct == 0.0
    assert "เกรด A" in res.defect_summary_th


def test_scratched_image_graded_with_penalties():
    grader = VisualDefectGrader()
    img_bytes = _create_scratched_image()
    res = grader.inspect_defects(VisualDefectInput(image_bytes=img_bytes))

    assert res.grade in [ConditionGrade.GRADE_B, ConditionGrade.GRADE_C, ConditionGrade.GRADE_D]
    assert res.defect_count > 0
    assert res.suggested_condition_discount_pct > 0.0

