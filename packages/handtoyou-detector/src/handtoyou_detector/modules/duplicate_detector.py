"""Feature 4: Duplicate Image Detection Module.

Implements IPO Specification #4:
- Input: Newly uploaded product image bytes
- Process: Difference Hashing (dHash), Average Hashing (aHash), Bitwise Hamming Distance
- Output: Duplicate status, similarity percentage, matching item IDs, anti-impersonation notice
"""

import io
from typing import List, Optional, Tuple
from PIL import Image
from handtoyou_detector.core.config import DetectorConfig, default_config
from handtoyou_detector.core.models import (
    DuplicateCheckInput,
    DuplicateCheckResult,
    ImageHashResult,
)
from handtoyou_detector.core.plugin import global_registry


class DuplicateDetector:
    """Perceptual hashing and duplicate image detection engine."""

    def __init__(self, config: Optional[DetectorConfig] = None):
        self.config = config or default_config

    @staticmethod
    def calculate_dhash(image_bytes: bytes, hash_size: int = 8) -> str:
        """Compute standard 64-bit difference hash (dHash) from image bytes."""
        try:
            image = Image.open(io.BytesIO(image_bytes)).convert("L")
            image = image.resize((hash_size + 1, hash_size), Image.Resampling.LANCZOS)
            if hasattr(image, "get_flattened_data"):
                pixels = list(image.get_flattened_data())
            else:
                pixels = list(image.getdata())

            difference = []
            for row in range(hash_size):
                for col in range(hash_size):
                    pixel_left = pixels[row * (hash_size + 1) + col]
                    pixel_right = pixels[row * (hash_size + 1) + col + 1]
                    difference.append(pixel_left > pixel_right)

            decimal_value = 0
            for index, value in enumerate(difference):
                if value:
                    decimal_value += 1 << index
            return f"{decimal_value:016x}"
        except Exception:
            return "0000000000000000"

    @staticmethod
    def calculate_ahash(image_bytes: bytes, hash_size: int = 8) -> str:
        """Compute 64-bit average hash (aHash) comparing pixel intensity against mean."""
        try:
            image = Image.open(io.BytesIO(image_bytes)).convert("L")
            image = image.resize((hash_size, hash_size), Image.Resampling.LANCZOS)
            if hasattr(image, "get_flattened_data"):
                pixels = list(image.get_flattened_data())
            else:
                pixels = list(image.getdata())

            avg_val = sum(pixels) / len(pixels)
            bits = [pixel >= avg_val for pixel in pixels]

            decimal_value = 0
            for index, bit in enumerate(bits):
                if bit:
                    decimal_value += 1 << index
            return f"{decimal_value:016x}"
        except Exception:
            return "0000000000000000"

    def compute_image_hashes(self, image_bytes: bytes) -> ImageHashResult:
        """Extract multi-hash representation and dimensions from an image."""
        try:
            with Image.open(io.BytesIO(image_bytes)) as img:
                w, h = img.size
        except Exception:
            w, h = (0, 0)

        dhash_val = self.calculate_dhash(image_bytes, self.config.dhash_size)
        ahash_val = self.calculate_ahash(image_bytes, self.config.dhash_size)

        return ImageHashResult(
            dhash=dhash_val,
            ahash=ahash_val,
            image_width=w,
            image_height=h,
        )

    @staticmethod
    def hamming_distance(hash1: str, hash2: str) -> int:
        """Calculate bitwise Hamming distance between two hex hashes (0 to 64)."""
        try:
            val1 = int(hash1, 16)
            val2 = int(hash2, 16)
            xor_val = val1 ^ val2
            return bin(xor_val).count("1")
        except Exception:
            return 64

    def check_duplicate(self, input_data: DuplicateCheckInput) -> DuplicateCheckResult:
        """Compare uploaded image hash against known gallery hashes for duplicate detection."""
        current_hash = self.calculate_dhash(input_data.image_bytes, self.config.dhash_size)
        matching_ids: List[str] = []
        min_distance = 64

        for item_id, existing_hash in input_data.gallery_hashes:
            if not existing_hash or len(existing_hash) < 16:
                continue
            dist = self.hamming_distance(current_hash, existing_hash)
            if dist < min_distance:
                min_distance = dist
            if dist <= self.config.duplicate_hamming_max_distance:
                matching_ids.append(item_id)

        similarity = max(0.0, 1.0 - (min_distance / 64.0))
        is_dup = (
            len(matching_ids) > 0
            and similarity >= input_data.similarity_threshold
        )

        warning_th = None
        if is_dup:
            warning_th = (
                f"ตรวจพบรูปภาพนี้ซ้ำกับสินค้าที่มีอยู่แล้วในระบบ (ความคล้ายคลึง {similarity * 100:.1f}%) "
                "กรุณาใช้รูปถ่ายจริงของสินค้าที่คุณครอบครองอยู่ เพื่อความโปร่งใสและสร้างความเชื่อมั่นต่อผู้ซื้อ"
            )

        details = (
            f"Image dHash: {current_hash} | Matches found: {len(matching_ids)} | "
            f"Highest similarity: {similarity * 100:.1f}% | Min distance: {min_distance} bits."
        )

        result = DuplicateCheckResult(
            is_duplicate=is_dup,
            computed_hash=current_hash,
            highest_similarity=round(similarity, 3),
            matching_item_ids=matching_ids,
            warning_message_th=warning_th,
            details=details,
        )

        # Apply any active community plugin hooks
        return global_registry.apply_duplicate_hooks(input_data.image_bytes, result)

