"""Feature 5: Smart Listing Description & Hashtag Generator Module.

Implements IPO Specification #5:
- Input: Short product name, category, condition grade, seller notes
- Process: NLP synthesis, structured marketplace Markdown formatting, key selling point extraction, SEO hashtags
- Output: Optimized listing title, formatted description, bullet points, hashtags
"""

from typing import List
from handtoyou_detector.core.models import (
    ProductCondition,
    SmartDescriptionInput,
    SmartDescriptionResult,
)


class SmartDescriptionGenerator:
    """Natural language synthesis engine for second-hand product listings."""

    def generate(self, input_data: SmartDescriptionInput) -> SmartDescriptionResult:
        """Synthesize attractive, buyer-reassuring listing copy and SEO metadata."""
        brand = (input_data.brand or "Genuine").strip()
        model = (input_data.model or input_data.title_short).strip()
        cond_str = (
            input_data.condition.value
            if isinstance(input_data.condition, ProductCondition)
            else str(input_data.condition)
        ).replace("_", " ").title()

        category = input_data.category_name or "General Goods"

        # Generate optimized title
        title = f"{brand} {model} ({cond_str} Condition) - Verified Second-Hand"

        # Generate structured description Markdown
        description_lines = [
            f"### {brand} {model}",
            f"**Category:** {category}  ",
            f"**Condition Grade:** {cond_str}  ",
            "",
            "#### ✨ Product Highlights & Quality",
            f"- Authentic {brand} {model} in verified {cond_str.lower()} condition.",
            "- Tested for core functionality, cleaned, and carefully stored.",
            "- Available for immediate domestic shipping with tracking or local pickup.",
            "",
            "#### 📝 Seller Notes",
            f"{input_data.seller_notes or 'Gently used and well maintained. Clean exterior with normal cosmetic wear appropriate for its condition grade.'}",
            "",
            "#### 🛡️ Buyer Protection Guarantee",
            "- Protected by 2HandToYou Escrow: Payment is held securely until you inspect and accept the item.",
            "- Quick seller dispatch with traceable parcel tracking number.",
        ]
        markdown_desc = "\n".join(description_lines)

        # Key selling points
        selling_points = [
            f"100% Genuine {brand}",
            f"Condition verified: {cond_str}",
            "Protected by Escrow buyer safety policy",
            "Fast dispatch with verified tracking",
        ]

        # SEO keywords
        keywords = [
            brand.lower(),
            model.lower(),
            "secondhand",
            "used",
            cond_str.lower(),
            category.lower(),
            "preowned",
        ]

        # Hashtags
        clean_brand = "".join(filter(str.isalnum, brand))
        clean_model = "".join(filter(str.isalnum, model))
        clean_cat = "".join(filter(str.isalnum, category))

        hashtags = [
            f"#{clean_brand}" if clean_brand else "#Authentic",
            f"#{clean_model}" if clean_model else "#SecondHand",
            f"#{clean_cat}" if clean_cat else "#Marketplace",
            "#2HandToYou",
            "#GoodCondition",
            "#SmartShopping",
        ]

        return SmartDescriptionResult(
            generated_title=title,
            generated_description_markdown=markdown_desc,
            key_selling_points=selling_points,
            search_keywords=keywords,
            seo_hashtags=hashtags,
        )

