"""Feature 9: Auto-Cataloging & Spec Extraction Module.

Extracts structured product specifications, brand, model, and category hierarchies
from short title hints or user prompts, enabling sellers to publish listings in 3 seconds.
"""

import re
from typing import Any, Dict, List, Optional
from handtoyou_detector.core.models import AutoCatalogInput, AutoCatalogResult


class AutoCataloger:
    """Intelligent parsing engine for automated product categorizing and spec extraction."""

    BRAND_CATALOG = {
        "apple": ["iphone", "ipad", "macbook", "airpods", "apple watch", "imac", "m1", "m2", "m3"],
        "samsung": ["galaxy", "s24", "s23", "z fold", "z flip", "tab"],
        "sony": ["wh-1000xm", "wf-1000xm", "playstation", "ps5", "ps4", "alpha", "a7", "fx3"],
        "nintendo": ["switch", "switch oled", "switch lite", "3ds"],
        "canon": ["eos", "rebel", "powershot"],
        "nikon": ["z6", "z7", "d850", "d7500"],
        "fujifilm": ["x-t", "x100", "x-e", "gfx"],
        "asus": ["rog", "zenbook", "vivobook", "tuf"],
        "lenovo": ["thinkpad", "legion", "ideapad"],
        "dell": ["xps", "alienware", "inspiron", "latitude"],
        "nike": ["dunk", "jordan", "air force", "air max"],
        "rolex": ["submariner", "daytona", "datejust", "oyster"],
    }

    CATEGORY_RULES = [
        (r"(iphone|galaxy\s*s|smartphone|มือถือ|โทรศัพท์|xiaomi|oppo|vivo)", "Electronics", "Smartphones"),
        (r"(macbook|thinkpad|zenbook|laptop|โน๊ตบุ๊ค|คอมพิวเตอร์|desktop|pc)", "Electronics", "Laptops & Computers"),
        (r"(ipad|galaxy\s*tab|แท็บเล็ต|surface)", "Electronics", "Tablets"),
        (r"(wh-1000xm|airpods|หูฟัง|ลำโพง|headphone|earbuds|bose|marshall)", "Audio & Hi-Fi", "Headphones & Audio"),
        (r"(canon|nikon|fujifilm|กล้อง|เลนส์|lens|sony\s*a7)", "Cameras & Optics", "Digital Cameras"),
        (r"(ps5|ps4|playstation|switch|nintendo|xbox|คอนโซล|เกม)", "Gaming & Consoles", "Video Games & Consoles"),
        (r"(nike|jordan|adidas|รองเท้า|sneaker)", "Fashion & Apparel", "Shoes & Sneakers"),
        (r"(rolex|seiko|นาฬิกา|watch)", "Fashion & Apparel", "Watches & Jewelry"),
    ]

    STORAGE_PATTERN = r"(\b16gb|\b32gb|\b64gb|\b128gb|\b256gb|\b512gb|\b1tb|\b2tb)"
    RAM_PATTERN = r"(\b4gb\s*ram|\b8gb\s*ram|\b16gb\s*ram|\b32gb\s*ram|\bram\s*\d+\s*gb)"
    COLOR_PATTERN = r"(space\s*gray|titanium|midnight|starlight|silver|black|white|gold|blue|green|purple|สีดำ|สีขาว|สีเทา|สีเงิน|สีทอง)"

    def extract_specs(self, input_data: AutoCatalogInput) -> AutoCatalogResult:
        """Parse title hint to infer categories, brand, model, and itemized specs."""
        text = input_data.title_hint.strip()
        text_lower = text.lower()

        # 1. Category Classification
        category = "General Goods"
        subcategory = "Miscellaneous"
        cat_confidence = 0.50

        for pattern, cat, subcat in self.CATEGORY_RULES:
            if re.search(pattern, text_lower, re.IGNORECASE):
                category = cat
                subcategory = subcat
                cat_confidence = 0.90
                break

        # 2. Brand Detection
        detected_brand: Optional[str] = None
        for brand, keywords in self.BRAND_CATALOG.items():
            if brand in text_lower or any(kw in text_lower for kw in keywords):
                detected_brand = brand.title()
                break

        # 3. Model Detection
        detected_model: Optional[str] = None
        model_patterns = [
            r"(iphone\s*(?:1[1-6]|se|x|xs|xr)(?:\s*(?:pro\s*max|pro|plus))?)",
            r"(macbook\s*(?:air|pro)(?:\s*m[1-3](?:\s*pro|\s*max)?)?)",
            r"(ipad\s*(?:pro|air|mini)?(?:\s*(?:1[1-3]|m[1-2]))?)",
            r"(galaxy\s*s\d{2}(?:\s*ultra|\s*\+)?)",
            r"(wh-1000xm[3-5])",
            r"(switch\s*(?:oled|lite)?)",
            r"(playstation\s*5|ps5(?:\s*slim)?)",
        ]
        for m_pat in model_patterns:
            m = re.search(m_pat, text_lower, re.IGNORECASE)
            if m:
                detected_model = m.group(1).title()
                break

        if not detected_model:
            detected_model = text

        # Format proper tech casing (iPhone, iPad, MacBook, etc.)
        detected_model = (
            detected_model.title()
            .replace("Iphone", "iPhone")
            .replace("Ipad", "iPad")
            .replace("Imac", "iMac")
            .replace("Macbook", "MacBook")
            .replace("Playstation", "PlayStation")
        )

        # 4. Specification Extraction
        specs: Dict[str, Any] = {}

        # Storage
        storage_match = re.search(self.STORAGE_PATTERN, text_lower)
        if storage_match:
            specs["storage_capacity"] = storage_match.group(1).upper()

        # RAM
        ram_match = re.search(self.RAM_PATTERN, text_lower)
        if ram_match:
            specs["memory_ram"] = ram_match.group(1).upper()

        # Color
        color_match = re.search(self.COLOR_PATTERN, text_lower)
        if color_match:
            specs["color"] = color_match.group(1).title()

        # Year/Generation
        year_match = re.search(r"\b(201[8-9]|202[0-6])\b", text)
        if year_match:
            specs["release_year"] = int(year_match.group(1))

        # 5. Suggested Tags
        tags: List[str] = []
        if detected_brand:
            tags.append(f"#{detected_brand.replace(' ', '')}")
        if detected_model:
            tags.append(f"#{detected_model.replace(' ', '')}")
        tags.extend(["#SecondHand", "#VerifiedListing"])

        confidence = 0.95 if detected_brand and category != "General Goods" else 0.70

        return AutoCatalogResult(
            predicted_category=category,
            predicted_subcategory=subcategory,
            predicted_brand=detected_brand,
            predicted_model=detected_model,
            extracted_specs=specs,
            confidence=round(confidence, 2),
            suggested_tags=tags,
        )
