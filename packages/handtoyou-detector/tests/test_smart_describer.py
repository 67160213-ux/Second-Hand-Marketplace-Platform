import pytest
from handtoyou_detector import (
    ProductCondition,
    SmartDescriptionGenerator,
    SmartDescriptionInput,
)


def test_smart_description_synthesis():
    generator = SmartDescriptionGenerator()
    inp = SmartDescriptionInput(
        title_short="AirPods Pro 2",
        brand="Apple",
        model="AirPods Pro (2nd Gen)",
        category_name="Audio & Headphones",
        condition=ProductCondition.LIKE_NEW,
        seller_notes="ใช้งานน้อย แบตเตอรี่อึด อุปกรณ์ครบกล่อง",
    )
    result = generator.generate(inp)

    assert "Apple AirPods Pro (2nd Gen)" in result.generated_title
    assert "Like New Condition" in result.generated_title
    assert "Escrow" in result.generated_description_markdown
    assert len(result.key_selling_points) >= 3
    assert any("#Apple" in tag or "#AirPods" in tag for tag in result.seo_hashtags)

