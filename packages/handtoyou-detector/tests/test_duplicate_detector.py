import io
from PIL import Image, ImageDraw
import pytest
from handtoyou_detector import DuplicateCheckInput, DuplicateDetector


def _generate_test_image(text: str, bg_color: str = "white") -> bytes:
    img = Image.new("RGB", (200, 200), color=bg_color)
    draw = ImageDraw.Draw(img)
    draw.rectangle([30, 30, 170, 170], fill="blue")
    draw.text((60, 90), text, fill="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def test_dhash_calculation_and_identical_matching():
    detector = DuplicateDetector()
    img_bytes = _generate_test_image("Item A", "gray")

    hash1 = detector.calculate_dhash(img_bytes)
    hash2 = detector.calculate_dhash(img_bytes)

    assert hash1 == hash2
    assert len(hash1) == 16  # 64-bit hex is 16 chars
    assert detector.hamming_distance(hash1, hash2) == 0


def test_duplicate_check_triggers_on_close_match():
    detector = DuplicateDetector()
    img1 = _generate_test_image("Product 1", "green")
    
    # Create slightly re-scaled copy
    pil_img = Image.open(io.BytesIO(img1)).resize((180, 180))
    buf = io.BytesIO()
    pil_img.save(buf, format="JPEG", quality=90)
    img1_variant = buf.getvalue()

    hash1 = detector.calculate_dhash(img1)

    result = detector.check_duplicate(
        DuplicateCheckInput(
            image_bytes=img1_variant,
            gallery_hashes=[("item-existing-123", hash1)],
            similarity_threshold=0.85,
        )
    )

    assert result.is_duplicate is True
    assert result.highest_similarity >= 0.85
    assert "item-existing-123" in result.matching_item_ids
    assert result.warning_message_th is not None


def test_distinct_images_do_not_flag_duplicate():
    detector = DuplicateDetector()
    img_a = _generate_test_image("Audio System", "yellow")
    img_b = _generate_test_image("Winter Jacket", "purple")

    hash_b = detector.calculate_dhash(img_b)

    result = detector.check_duplicate(
        DuplicateCheckInput(
            image_bytes=img_a,
            gallery_hashes=[("item-other-999", hash_b)],
            similarity_threshold=0.88,
        )
    )

    assert result.is_duplicate is False
    assert len(result.matching_item_ids) == 0

