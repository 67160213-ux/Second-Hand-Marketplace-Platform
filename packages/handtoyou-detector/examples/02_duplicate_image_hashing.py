"""Example 2: Perceptual Image Hashing & Duplicate Detection.

Demonstrates IPO Feature #4:
- Generating 64-bit difference hashes (dHash) and average hashes (aHash) from images.
- Detecting duplicate and stolen images using bitwise Hamming distance.
"""

import io
from PIL import Image, ImageDraw
from handtoyou_detector import DuplicateCheckInput, DuplicateDetector

detector = DuplicateDetector()


def create_dummy_image(text: str, color: str = "blue") -> bytes:
    """Helper creating an in-memory sample image for testing."""
    img = Image.new("RGB", (300, 300), color=color)
    draw = ImageDraw.Draw(img)
    draw.rectangle([50, 50, 250, 250], fill="white")
    draw.text((100, 140), text, fill="black")
    buf = io.BytesIO()
    img.save(buf, format="JPEG")
    return buf.getvalue()


# 1. Generate two similar images (one original, one slightly resized/re-encoded)
original_bytes = create_dummy_image("Sony Headphone", color="navy")
re_encoded_img = Image.open(io.BytesIO(original_bytes)).resize((280, 280))
buf = io.BytesIO()
re_encoded_img.save(buf, format="JPEG", quality=85)
duplicate_bytes = buf.getvalue()

# Unrelated image
different_bytes = create_dummy_image("MacBook Air", color="red")

# 2. Extract perceptual hashes
original_hash = detector.calculate_dhash(original_bytes)
duplicate_hash = detector.calculate_dhash(duplicate_bytes)
different_hash = detector.calculate_dhash(different_bytes)

print(f"Original Image dHash:  {original_hash}")
print(f"Duplicate Image dHash: {duplicate_hash}")
print(f"Different Image dHash: {different_hash}")

# 3. Check for duplicates against existing catalog gallery
catalog_hashes = [
    ("listing-item-001", original_hash),
    ("listing-item-002", different_hash),
]

result = detector.check_duplicate(
    DuplicateCheckInput(
        image_bytes=duplicate_bytes,
        gallery_hashes=catalog_hashes,
        similarity_threshold=0.88,
    )
)

print("\n" + "=" * 60)
print("Duplicate Detection Result:")
print(f"Is Duplicate:       {result.is_duplicate}")
print(f"Highest Similarity: {result.highest_similarity * 100:.1f}%")
print(f"Matching Items:     {result.matching_item_ids}")
print(f"Audit Details:      {result.details}")
if result.warning_message_th:
    print(f"Notice:             {result.warning_message_th}")

