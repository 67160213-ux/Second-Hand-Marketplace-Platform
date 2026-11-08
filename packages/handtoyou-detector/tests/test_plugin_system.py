from typing import Optional
import pytest
from handtoyou_detector import (
    BaseDetectorPlugin,
    FraudCheckInput,
    FraudCheckResult,
    FraudShield,
    ModerationAction,
    PluginRegistry,
    SeverityLevel,
)


class SampleCustomPlugin(BaseDetectorPlugin):
    @property
    def name(self) -> str:
        return "sample-test-plugin"

    @property
    def version(self) -> str:
        return "0.1.0"

    def on_fraud_check(
        self, input_data: FraudCheckInput, current_result: FraudCheckResult
    ) -> Optional[FraudCheckResult]:
        if "test_flag" in input_data.title.lower():
            return FraudCheckResult(
                risk_score=0.99,
                severity=SeverityLevel.CRITICAL,
                recommended_action=ModerationAction.SUSPEND_LISTING,
                is_suspended=True,
                flagged_reasons=["Flagged by sample test plugin"],
                price_anomaly_detected=False,
            )
        return None


def test_custom_plugin_registration_and_hook():
    registry = PluginRegistry()
    plugin = SampleCustomPlugin()
    registry.register(plugin)

    assert len(registry.list_plugins()) == 1
    assert registry.get("sample-test-plugin") is not None

    inp = FraudCheckInput(title="Test_Flag Item", description="Normal", price=500.0)
    base_res = FraudCheckResult(
        risk_score=0.1,
        severity=SeverityLevel.LOW,
        recommended_action=ModerationAction.APPROVE,
        is_suspended=False,
    )

    hooked = registry.apply_fraud_hooks(inp, base_res)
    assert hooked.risk_score == 0.99
    assert hooked.is_suspended is True

    # Test unregister
    registry.unregister("sample-test-plugin")
    assert len(registry.list_plugins()) == 0

