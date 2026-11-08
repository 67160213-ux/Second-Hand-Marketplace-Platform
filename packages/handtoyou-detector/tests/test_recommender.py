import pytest
from handtoyou_detector import (
    RecommendationEngine,
    RecommendationInput,
    UserInteraction,
)


def test_collaborative_filtering_recommendation():
    engine = RecommendationEngine()

    interactions = [
        UserInteraction(user_id="target_user", item_id="item_camera_1", weight=2.0, category="cameras"),
        UserInteraction(user_id="other_user", item_id="item_camera_1", weight=2.0, category="cameras"),
        UserInteraction(user_id="other_user", item_id="item_camera_lens", weight=4.0, category="cameras"),
    ]

    catalog = [
        {"id": "item_camera_lens", "category": "cameras", "view_count": 50},
        {"id": "item_guitar", "category": "instruments", "view_count": 10},
    ]

    result = engine.recommend(
        RecommendationInput(
            target_user_id="target_user",
            interactions=interactions,
            available_items=catalog,
            top_k=2,
        )
    )

    assert result.total_recommendations >= 1
    assert result.recommendations[0].item_id == "item_camera_lens"
    assert "buyer tastes" in result.recommendations[0].reason or "frequently view" in result.recommendations[0].reason

