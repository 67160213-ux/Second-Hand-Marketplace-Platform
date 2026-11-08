import pytest
from handtoyou_detector import (
    PriceValuationInput,
    PriceValuator,
    ProductCondition,
)


def test_condition_affects_valuation_ordering():
    valuator = PriceValuator()
    base_price = 20000.0

    res_new = valuator.estimate_price(
        PriceValuationInput(condition=ProductCondition.NEW, original_price=base_price, age_months=3)
    )
    res_good = valuator.estimate_price(
        PriceValuationInput(condition=ProductCondition.GOOD, original_price=base_price, age_months=3)
    )
    res_poor = valuator.estimate_price(
        PriceValuationInput(condition=ProductCondition.POOR, original_price=base_price, age_months=3)
    )

    assert res_new.suggested_price > res_good.suggested_price
    assert res_good.suggested_price > res_poor.suggested_price
    assert res_new.min_suggested_price <= res_new.suggested_price <= res_new.max_suggested_price


def test_age_and_defect_penalties():
    valuator = PriceValuator()
    base_price = 10000.0

    res_no_defects = valuator.estimate_price(
        PriceValuationInput(condition=ProductCondition.GOOD, original_price=base_price, age_months=6, detected_defects_count=0)
    )
    res_with_defects = valuator.estimate_price(
        PriceValuationInput(condition=ProductCondition.GOOD, original_price=base_price, age_months=6, detected_defects_count=2)
    )

    assert res_no_defects.suggested_price > res_with_defects.suggested_price
    assert res_with_defects.factor_breakdown.defect_deduction == 16.0  # 2 * 8%
    assert res_with_defects.factor_breakdown.estimated_depreciation_pct > 0

