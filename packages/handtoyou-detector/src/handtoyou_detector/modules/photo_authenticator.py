"""Feature 7: Proof-of-Possession & Stock Photo Detector Module.

Analyzes uploaded photos to detect whether an image is a genuine physical photo
taken in a natural environment or a commercial white-studio catalog stock image scraped from the web.
Also checks for handwritten seller verification notes (paper cards) proving physical possession.
"""

import io
from typing import Optional, Tuple
import numpy as np
from PIL import Image
from handtoyou_detector.core.models import (
    PhotoAuthenticityInput,
    PhotoAuthenticityResult,
)


class PhotoAuthenticator:
    """Forensic analyzer for second-hand product photo authenticity."""

    def analyze(self, input_data: PhotoAuthenticityInput) -> PhotoAuthenticityResult:
        """Inspect image background, natural lighting gradients, and verification cards."""
        try:
            pil_img = Image.open(io.BytesIO(input_data.image_bytes)).convert("RGB")
            # Downsample for fast local CPU analysis
            pil_img.thumbnail((400, 400), Image.Resampling.LANCZOS)
            img_arr = np.array(pil_img, dtype=np.float32)
        except Exception:
            return PhotoAuthenticityResult(
                is_authentic_real_photo=False,
                is_stock_photo=False,
                stock_photo_confidence=0.0,
                has_verification_tag=False,
                badge="INVALID_IMAGE",
                details="Could not parse image bytes into valid pixel matrix.",
            )

        h, w, c = img_arr.shape
        if h < 20 or w < 20:
            return PhotoAuthenticityResult(
                is_authentic_real_photo=False,
                is_stock_photo=False,
                stock_photo_confidence=0.0,
                has_verification_tag=False,
                badge="INVALID_DIMENSIONS",
                details="Image dimensions too small for forensic analysis.",
            )

        # 1. Background Forensics: Check border margins for commercial pure-white studio background
        border_thickness_y = max(2, int(h * 0.08))
        border_thickness_x = max(2, int(w * 0.08))

        top_border = img_arr[:border_thickness_y, :, :]
        bottom_border = img_arr[-border_thickness_y:, :, :]
        left_border = img_arr[:, :border_thickness_x, :]
        right_border = img_arr[:, -border_thickness_x:, :]

        all_borders = np.concatenate([
            top_border.reshape(-1, 3),
            bottom_border.reshape(-1, 3),
            left_border.reshape(-1, 3),
            right_border.reshape(-1, 3),
        ], axis=0)

        # High luminance (> 242) and low saturation (max channel - min channel < 15) indicates studio pure white
        lum = np.mean(all_borders, axis=1)
        sat = np.max(all_borders, axis=1) - np.min(all_borders, axis=1)
        white_border_ratio = float(np.mean((lum >= 242) & (sat <= 15)))

        # Border color variance: natural photos have shadows and surface textures (variance > 80)
        border_variance = float(np.var(all_borders))

        is_stock = False
        stock_conf = 0.0

        if white_border_ratio >= 0.70 and border_variance < 150:
            is_stock = True
            stock_conf = min(0.98, white_border_ratio + 0.15)
        elif white_border_ratio >= 0.50:
            is_stock = True
            stock_conf = 0.65

        # 2. Handwritten Verification Tag / Card Detection
        # Check for localized bright rectangular paper patch with internal dark ink contrast
        gray = np.mean(img_arr, axis=2)
        has_tag = False
        
        # Grid scan for paper patches (bright area surrounded by darker/textured background)
        step_h = max(10, h // 5)
        step_w = max(10, w // 5)
        for y in range(0, h - step_h, step_h // 2):
            for x in range(0, w - step_w, step_w // 2):
                patch = gray[y:y + step_h, x:x + step_w]
                mean_lum = np.mean(patch)
                # Paper looks like high brightness (180 - 245) with strong internal text variance
                if 175 <= mean_lum <= 245:
                    patch_var = np.var(patch)
                    # Text/ink creates high local variance (250 < var < 1800)
                    if 250 <= patch_var <= 2200:
                        has_tag = True
                        break
            if has_tag:
                break

        # 3. Overall Authenticity Determination
        is_real = not is_stock or has_tag
        if has_tag:
            badge = "VERIFIED_REAL_PHOTO"
            details = (
                f"Handwritten verification card detected (Internal variance: OK). "
                f"Border white ratio: {white_border_ratio * 100:.1f}%."
            )
        elif is_stock:
            badge = "STOCK_SUSPECTED"
            details = (
                f"High probability of commercial studio stock / scraped photo "
                f"({white_border_ratio * 100:.1f}% pure-white border, variance: {border_variance:.1f})."
            )
        else:
            badge = "NATURAL_PHOTO"
            details = (
                f"Natural environment photo detected (Border variance: {border_variance:.1f}, "
                f"White border ratio: {white_border_ratio * 100:.1f}%)."
            )

        return PhotoAuthenticityResult(
            is_authentic_real_photo=is_real,
            is_stock_photo=is_stock,
            stock_photo_confidence=round(stock_conf, 2),
            has_verification_tag=has_tag,
            badge=badge,
            details=details,
        )

