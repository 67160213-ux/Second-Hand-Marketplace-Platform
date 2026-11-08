"""Example 4: Personalized Recommendation via Collaborative Filtering.

Demonstrates IPO Feature #1:
- Recommending relevant items using user interaction history and category affinity.
"""

from handtoyou_detector import (
    RecommendationEngine,
    RecommendationInput,
    UserInteraction,
)

engine = RecommendationEngine()

# Seed interaction dataset
interactions = [
    # User 1 (Target user): views camera and audio items
    UserInteraction(user_id="user_buyer_1", item_id="item_sony_lens", weight=2.0, category="cameras"),
    UserInteraction(user_id="user_buyer_1", item_id="item_fuji_x100", weight=4.0, category="cameras"),
    
    # User 2: similar taste (views camera and audio items)
    UserInteraction(user_id="user_similar_2", item_id="item_sony_lens", weight=2.0, category="cameras"),
    UserInteraction(user_id="user_similar_2", item_id="item_fuji_x100", weight=3.0, category="cameras"),
    UserInteraction(user_id="user_similar_2", item_id="item_canon_r6", weight=5.0, category="cameras"),
    UserInteraction(user_id="user_similar_2", item_id="item_bose_nc700", weight=3.0, category="audio"),
    
    # User 3: interested in fashion
    UserInteraction(user_id="user_other_3", item_id="item_nike_dunk", weight=5.0, category="fashion"),
]

# Available marketplace items
catalog = [
    {"id": "item_canon_r6", "category": "cameras", "view_count": 45},
    {"id": "item_bose_nc700", "category": "audio", "view_count": 30},
    {"id": "item_nike_dunk", "category": "fashion", "view_count": 80},
    {"id": "item_ipad_mini", "category": "tablets", "view_count": 25},
]

inp = RecommendationInput(
    target_user_id="user_buyer_1",
    interactions=interactions,
    available_items=catalog,
    top_k=3,
)

res = engine.recommend(inp)

print("=" * 60)
print(f"Personalized Recommendations for {res.target_user_id}:")
print("=" * 60)
for rec in res.recommendations:
    print(f"Item: {rec.item_id:18} | Score: {rec.score:.2f} | Reason: {rec.reason}")

