"""HandToYou Detector — Open-Source Local AI Detection & Intelligence Engine.

Provides modular, high-throughput, local CPU AI capabilities for second-hand marketplaces:
- Feature 1: RecommendationEngine (Collaborative Filtering & Affinity Scoring)
- Feature 2: PriceValuator (Econometric Condition Decay & Defect Appraisal)
- Feature 3: FraudShield (Prohibited Keywords, Scam Patterns & Price Anomalies)
- Feature 4: DuplicateDetector (Difference Hashing & Hamming Similarity)
- Feature 5: SmartDescriptionGenerator (NLP Listing Synthesis & SEO Tags)
- Feature 6: MarketplaceTranslator (Domain-adapted Commerce Translation)

Designed for zero cloud API costs, strict PDPA privacy, and extensible community contributions.
"""

__version__ = "1.0.0"

from handtoyou_detector.core.config import DetectorConfig, default_config
from handtoyou_detector.core.models import (
    ChatScanInput,
    ChatScanResult,
    DuplicateCheckInput,
    DuplicateCheckResult,
    FraudCheckInput,
    FraudCheckResult,
    ImageHashResult,
    ItemRecommendation,
    ModerationAction,
    PriceFactorBreakdown,
    PriceValuationInput,
    PriceValuationResult,
    ProductCondition,
    RecommendationInput,
    RecommendationResult,
    SeverityLevel,
    SmartDescriptionInput,
    SmartDescriptionResult,
    TranslationInput,
    TranslationResult,
    UserInteraction,
)
from handtoyou_detector.core.plugin import (
    BaseDetectorPlugin,
    PluginRegistry,
    global_registry,
)
from handtoyou_detector.modules.duplicate_detector import DuplicateDetector
from handtoyou_detector.modules.fraud_shield import FraudShield
from handtoyou_detector.modules.price_valuator import PriceValuator
from handtoyou_detector.modules.recommender import RecommendationEngine
from handtoyou_detector.modules.smart_describer import SmartDescriptionGenerator
from handtoyou_detector.modules.translator import MarketplaceTranslator

__all__ = [
    "__version__",
    # Core Modules
    "FraudShield",
    "DuplicateDetector",
    "PriceValuator",
    "RecommendationEngine",
    "SmartDescriptionGenerator",
    "MarketplaceTranslator",
    # Plugins
    "BaseDetectorPlugin",
    "PluginRegistry",
    "global_registry",
    # Configurations
    "DetectorConfig",
    "default_config",
    # Data Models
    "FraudCheckInput",
    "FraudCheckResult",
    "ChatScanInput",
    "ChatScanResult",
    "ImageHashResult",
    "DuplicateCheckInput",
    "DuplicateCheckResult",
    "PriceValuationInput",
    "PriceValuationResult",
    "PriceFactorBreakdown",
    "RecommendationInput",
    "RecommendationResult",
    "ItemRecommendation",
    "UserInteraction",
    "SmartDescriptionInput",
    "SmartDescriptionResult",
    "TranslationInput",
    "TranslationResult",
    "SeverityLevel",
    "ModerationAction",
    "ProductCondition",
]
