"""Extensible plugin architecture for community-driven AI model contributions."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional
from handtoyou_detector.core.models import (
    DuplicateCheckResult,
    FraudCheckInput,
    FraudCheckResult,
    PriceValuationInput,
    PriceValuationResult,
)


class BaseDetectorPlugin(ABC):
    """Abstract base class for third-party and community AI plugins."""

    @property
    @abstractmethod
    def name(self) -> str:
        """Unique plugin identifier (e.g., 'yolo-defect-detector', 'qwen-llm-describer')."""
        pass

    @property
    @abstractmethod
    def version(self) -> str:
        """Semantic version of the plugin."""
        pass

    @property
    def description(self) -> str:
        """Brief human-readable summary of what this plugin enhances."""
        return ""

    def on_fraud_check(
        self, input_data: FraudCheckInput, current_result: FraudCheckResult
    ) -> Optional[FraudCheckResult]:
        """Hook called during fraud risk evaluation. Can adjust score or add flag reasons."""
        return None

    def on_duplicate_check(
        self, image_bytes: bytes, current_result: DuplicateCheckResult
    ) -> Optional[DuplicateCheckResult]:
        """Hook called during duplicate image detection. Can apply deep feature embeddings (e.g., CLIP)."""
        return None

    def on_price_valuation(
        self, input_data: PriceValuationInput, current_result: PriceValuationResult
    ) -> Optional[PriceValuationResult]:
        """Hook called during price estimation. Can apply ML regression model outputs."""
        return None


class PluginRegistry:
    """Registry maintaining active AI plugins."""

    def __init__(self):
        self._plugins: Dict[str, BaseDetectorPlugin] = {}

    def register(self, plugin: BaseDetectorPlugin) -> None:
        """Register a community or custom plugin."""
        self._plugins[plugin.name] = plugin

    def unregister(self, plugin_name: str) -> None:
        """Remove a plugin from the active registry."""
        self._plugins.pop(plugin_name, None)

    def get(self, plugin_name: str) -> Optional[BaseDetectorPlugin]:
        """Retrieve a registered plugin by name."""
        return self._plugins.get(plugin_name)

    def list_plugins(self) -> List[Dict[str, str]]:
        """List all registered plugins."""
        return [
            {
                "name": p.name,
                "version": p.version,
                "description": p.description,
            }
            for p in self._plugins.values()
        ]

    def apply_fraud_hooks(
        self, input_data: FraudCheckInput, result: FraudCheckResult
    ) -> FraudCheckResult:
        current = result
        for p in self._plugins.values():
            try:
                modified = p.on_fraud_check(input_data, current)
                if modified is not None:
                    current = modified
            except Exception:
                # Shield execution so plugin bugs don't crash core pipeline
                continue
        return current

    def apply_duplicate_hooks(
        self, image_bytes: bytes, result: DuplicateCheckResult
    ) -> DuplicateCheckResult:
        current = result
        for p in self._plugins.values():
            try:
                modified = p.on_duplicate_check(image_bytes, current)
                if modified is not None:
                    current = modified
            except Exception:
                continue
        return current

    def apply_price_hooks(
        self, input_data: PriceValuationInput, result: PriceValuationResult
    ) -> PriceValuationResult:
        current = result
        for p in self._plugins.values():
            try:
                modified = p.on_price_valuation(input_data, current)
                if modified is not None:
                    current = modified
            except Exception:
                continue
        return current


global_registry = PluginRegistry()

