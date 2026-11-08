import pytest
from handtoyou_detector import MarketplaceTranslator, TranslationInput


def test_thai_to_english_translation():
    translator = MarketplaceTranslator()
    inp = TranslationInput(
        text="สินค้าสภาพเหมือนใหม่ มีประกันศูนย์ อุปกรณ์ครบกล่อง พร้อมส่ง",
        target_lang="en",
    )
    result = translator.translate(inp)

    assert "Like New Condition" in result.translated_text
    assert "Official Center Warranty" in result.translated_text
    assert "Complete with Original Box" in result.translated_text
    assert result.target_lang == "en"


def test_english_to_thai_translation():
    translator = MarketplaceTranslator()
    inp = TranslationInput(
        text="Item in good condition with complete box. Free shipping.",
        target_lang="th",
    )
    result = translator.translate(inp)

    assert "สภาพดี" in result.translated_text
    assert "อุปกรณ์ครบกล่อง" in result.translated_text
    assert "ส่งฟรี" in result.translated_text
    assert result.target_lang == "th"

