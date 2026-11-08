"""HandToYou Detector — Open-Source Local AI Detection & Intelligence Engine.

Modular, high-throughput, local CPU AI capabilities for second-hand marketplaces:
- Feature 1: RecommendationEngine (Collaborative Filtering & Affinity Scoring)
- Feature 2: PriceValuator (Econometric Condition Decay & Defect Appraisal)
- Feature 3: FraudShield (Prohibited Keywords, Scam Patterns & Price Anomalies)
- Feature 4: DuplicateDetector (Difference Hashing & Hamming Similarity)
- Feature 5: SmartDescriptionGenerator (NLP Listing Synthesis & SEO Tags)
- Feature 6: MarketplaceTranslator (Domain-adapted Commerce Translation)

Advanced Recommended Modules:
- Feature 7: PhotoAuthenticator (Proof-of-Possession & Stock Photo Detector)
- Feature 8: VisualDefectGrader (Visual Defect Scanning & Objective Condition Grading A/B/C/D)
- Feature 9: AutoCataloger (Instant Auto-Cataloging & Spec Extraction)
- Feature 10: DisputeEvidenceComparator (Buyer-Seller Dispute Evidence Diffing)

Zero cloud API costs, strict PDPA privacy, and extensible community contributions.
"""

__version__ = "1.1.0"

from handtoyou_detector.core.config import DetectorConfig, default_config
from handtoyou_detector.core.models import (
    AutoCatalogInput,
    AutoCatalogResult,
    ChatScanInput,
    ChatScanResult,
    ConditionGrade,
    DisputeEvidenceInput,
    DisputeEvidenceResult,
    DisputeResolutionRecommendation,
    DuplicateCheckInput,
    DuplicateCheckResult,
    FraudCheckInput,
    FraudCheckResult,
    ImageHashResult,
    ItemRecommendation,
    ModerationAction,
    PhotoAuthenticityInput,
    PhotoAuthenticityResult,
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
    VisualDefectInput,
    VisualDefectResult,
)
from handtoyou_detector.core.plugin import (
    BaseDetectorPlugin,
    PluginRegistry,
    global_registry,
)
from handtoyou_detector.modules.auto_cataloger import AutoCataloger
from handtoyou_detector.modules.dispute_comparator import DisputeEvidenceComparator
from handtoyou_detector.modules.duplicate_detector import DuplicateDetector
from handtoyou_detector.modules.fraud_shield import FraudShield
from handtoyou_detector.modules.photo_authenticator import PhotoAuthenticator
from handtoyou_detector.modules.price_valuator import PriceValuator
from handtoyou_detector.modules.recommender import RecommendationEngine
from handtoyou_detector.modules.smart_describer import SmartDescriptionGenerator
from handtoyou_detector.modules.translator import MarketplaceTranslator
from handtoyou_detector.modules.visual_defect_grader import VisualDefectGrader

__all__ = [
    "__version__",
    # Core IPO Modules
    "FraudShield",
    "DuplicateDetector",
    "PriceValuator",
    "RecommendationEngine",
    "SmartDescriptionGenerator",
    "MarketplaceTranslator",
    # Advanced Extended Modules
    "PhotoAuthenticator",
    "VisualDefectGrader",
    "AutoCataloger",
    "DisputeEvidenceComparator",
    # Plugins
    "BaseDetectorPlugin",
    "PluginRegistry",
    "global_registry",
    # Configurations
    "DetectorConfig",
    "default_config",
    # Core Data Models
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
    # Extended Data Models
    "PhotoAuthenticityInput",
    "PhotoAuthenticityResult",
    "VisualDefectInput",
    "VisualDefectResult",
    "ConditionGrade",
    "AutoCatalogInput",
    "AutoCatalogResult",
    "DisputeEvidenceInput",
    "DisputeEvidenceResult",
    "DisputeResolutionRecommendation",
]
