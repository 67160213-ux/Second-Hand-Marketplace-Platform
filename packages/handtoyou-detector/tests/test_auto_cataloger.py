import pytest
from handtoyou_detector import AutoCatalogInput, AutoCataloger


def test_auto_catalog_smartphone_extraction():
    cataloger = AutoCataloger()
    inp = AutoCatalogInput(title_hint="ขาย iPhone 15 Pro Max 256GB สี Titanium สภาพสวย")
    res = cataloger.extract_specs(inp)

    assert res.predicted_brand == "Apple"
    assert "iPhone 15 Pro Max" in res.predicted_model
    assert res.predicted_category == "Electronics"
    assert res.predicted_subcategory == "Smartphones"
    assert res.extracted_specs.get("storage_capacity") == "256GB"
    assert "Titanium" in res.extracted_specs.get("color", "")
    assert res.confidence >= 0.85


def test_auto_catalog_audio_extraction():
    cataloger = AutoCataloger()
    inp = AutoCatalogInput(title_hint="หูฟัง Sony WH-1000XM4 สี Black อุปกรณ์ครบ")
    res = cataloger.extract_specs(inp)

    assert res.predicted_brand == "Sony"
    assert "WH-1000XM4" in res.predicted_model.upper()
    assert res.predicted_category == "Audio & Hi-Fi"
    assert "Black" in res.extracted_specs.get("color", "")

