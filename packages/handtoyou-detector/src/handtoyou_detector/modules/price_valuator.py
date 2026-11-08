"""Feature 2: Automated Second-Hand Price Estimation Module.

Implements IPO Specification #2:
- Input: Brand, Model, Age, Condition grade, Original price, Visual defects count
- Process: Condition retention decay curves, age depreciation compounding, defect deduction
- Output: Suggested selling price, fair market bounds, itemized price factor report
"""

from typing import Optional
from handtoyou_detector.core.config import DetectorConfig, default_config
from handtoyou_detector.core.models import (
    PriceFactorBreakdown,
    PriceValuationInput,
    PriceValuationResult,
    ProductCondition,
)
from handtoyou_detector.core.plugin import global_registry


class PriceValuator:
    """Automated econometric price estimation engine for second-hand goods."""

    def __init__(self, config: Optional[DetectorConfig] = None):
        self.config = config or default_config

    def estimate_price(self, input_data: PriceValuationInput) -> PriceValuationResult:
        """Calculate fair market valuation and price factor breakdown."""
        # 1. Baseline Retail Price determination
        base_retail = input_data.original_price or 10000.0

        # 2. Condition retention ratio
        cond_str = (
            input_data.condition.value
            if isinstance(input_data.condition, ProductCondition)
            else str(input_data.condition).upper()
        )
        ratio_min, ratio_max = self.config.condition_decay_ratios.get(
            cond_str, (0.55, 0.70)
        )
        median_condition_multiplier = (ratio_min + ratio_max) / 2.0

        # 3. Age depreciation
        effective_age = min(max(input_data.age_months, 0), 48)  # Cap at 4 years
        age_multiplier = (1.0 - self.config.monthly_depreciation_rate) ** effective_age

        # 4. Defect penalty (Computer Vision or visual inspection findings)
        defect_deduction_pct = min(
            0.40, input_data.detected_defects_count * self.config.defect_penalty_pct
        )
        defect_multiplier = max(0.60, 1.0 - defect_deduction_pct)

        # 5. Composite suggested price calculation
        composite_multiplier = median_condition_multiplier * age_multiplier * defect_multiplier
        suggested_price = round(base_retail * composite_multiplier, 2)
        min_suggested = round(base_retail * ratio_min * age_multiplier * defect_multiplier, 2)
        max_suggested = round(base_retail * ratio_max * age_multiplier * defect_multiplier, 2)

        total_depreciation_pct = round((1.0 - (suggested_price / base_retail)) * 100.0, 1)

        # Confidence rating
        confidence = 0.88 if input_data.original_price else 0.68
        if input_data.brand and input_data.model:
            confidence = min(1.0, confidence + 0.07)

        factor_breakdown = PriceFactorBreakdown(
            baseline_retail=base_retail,
            condition_multiplier=round(median_condition_multiplier, 3),
            age_depreciation_multiplier=round(age_multiplier, 3),
            defect_deduction=round(defect_deduction_pct * 100.0, 1),
            estimated_depreciation_pct=total_depreciation_pct,
        )

        result = PriceValuationResult(
            suggested_price=suggested_price,
            min_suggested_price=min_suggested,
            max_suggested_price=max_suggested,
            confidence_score=round(confidence, 2),
            currency="THB",
            factor_breakdown=factor_breakdown,
        )

        return global_registry.apply_price_hooks(input_data, result)

