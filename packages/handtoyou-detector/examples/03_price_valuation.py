"""Example 3: Automated Second-Hand Price Estimation & Factor Analysis.

Demonstrates IPO Feature #2:
- Estimating fair selling price bounds based on brand, age, condition, and defects.
- Generating transparent price factor reports.
"""

from handtoyou_detector import (
    PriceValuationInput,
    PriceValuator,
    ProductCondition,
)

valuator = PriceValuator()

print("=" * 60)
print("Valuation Case: Sony WH-1000XM4 (Age: 14 Months, Good Condition)")
print("=" * 60)

inp = PriceValuationInput(
    brand="Sony",
    model="WH-1000XM4",
    condition=ProductCondition.GOOD,
    original_price=11990.0,
    age_months=14,
    detected_defects_count=1,  # 1 minor cosmetic scratch found
)

result = valuator.estimate_price(inp)

print(f"Suggested Selling Price: {result.suggested_price:,.2f} {result.currency}")
print(f"Fair Price Range:        {result.min_suggested_price:,.2f} - {result.max_suggested_price:,.2f} {result.currency}")
print(f"Confidence Score:        {result.confidence_score * 100:.1f}%")
print("\nFactor Breakdown:")
print(f" - Baseline Retail MSRP:      {result.factor_breakdown.baseline_retail:,.2f} THB")
print(f" - Condition Grade Factor:    {result.factor_breakdown.condition_multiplier * 100:.1f}%")
print(f" - Age Depreciation Factor:   {result.factor_breakdown.age_depreciation_multiplier * 100:.1f}%")
print(f" - Visual Defect Penalty:     -{result.factor_breakdown.defect_deduction:.1f}%")
print(f" - Overall Value Retained:    {100 - result.factor_breakdown.estimated_depreciation_pct:.1f}%")

