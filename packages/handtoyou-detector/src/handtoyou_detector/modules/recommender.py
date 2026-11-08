"""Feature 1: Personalized Recommendation Module.

Implements IPO Specification #1:
- Input: User search/click history, category interests, past interactions
- Process: Collaborative Filtering, User behavior similarity vector scoring, category affinity
- Output: Ranked recommended items list for Homepage / Personalized feed with explanations
"""

from collections import defaultdict
from typing import Dict, List, Set
import numpy as np
from handtoyou_detector.core.models import (
    ItemRecommendation,
    RecommendationInput,
    RecommendationResult,
)


class RecommendationEngine:
    """Collaborative filtering and affinity-based recommendation engine."""

    def recommend(self, input_data: RecommendationInput) -> RecommendationResult:
        """Generate personalized item recommendations for the target user."""
        target_uid = input_data.target_user_id
        interactions = input_data.interactions
        available_items = input_data.available_items
        top_k = input_data.top_k

        # 1. Build User-Item and User-Category interaction profiles
        user_item_matrix: Dict[str, Dict[str, float]] = defaultdict(lambda: defaultdict(float))
        user_category_affinity: Dict[str, Dict[str, float]] = defaultdict(lambda: defaultdict(float))
        interacted_item_ids: Set[str] = set()

        for interaction in interactions:
            user_item_matrix[interaction.user_id][interaction.item_id] += interaction.weight
            user_category_affinity[interaction.user_id][interaction.category] += interaction.weight
            if interaction.user_id == target_uid:
                interacted_item_ids.add(interaction.item_id)

        target_items = user_item_matrix[target_uid]
        target_categories = user_category_affinity[target_uid]

        # Candidate item scoring map
        item_scores: Dict[str, float] = defaultdict(float)
        reasons: Dict[str, str] = {}

        # 2. Collaborative Filtering (User-User Cosine Similarity)
        if target_items:
            for other_uid, other_items in user_item_matrix.items():
                if other_uid == target_uid:
                    continue

                # Compute Cosine Similarity between user item vectors
                common_items = set(target_items.keys()).intersection(set(other_items.keys()))
                if not common_items:
                    continue

                vec_target = [target_items[i] for i in common_items]
                vec_other = [other_items[i] for i in common_items]

                norm_t = np.linalg.norm(list(target_items.values()))
                norm_o = np.linalg.norm(list(other_items.values()))

                if norm_t > 0 and norm_o > 0:
                    sim = float(np.dot(vec_target, vec_other) / (norm_t * norm_o))
                    # Propagate score to items other user interacted with
                    for item_id, weight in other_items.items():
                        if item_id not in interacted_item_ids:
                            item_scores[item_id] += sim * weight
                            if item_id not in reasons:
                                reasons[item_id] = "Recommended based on similar buyer tastes"

        # 3. Category Affinity Boost
        top_cat = None
        if target_categories:
            top_cat = max(target_categories.items(), key=lambda x: x[1])[0]

        for item in available_items:
            item_id = str(item.get("id") or item.get("item_id"))
            if item_id in interacted_item_ids:
                continue

            item_cat = str(item.get("category_id") or item.get("category") or "general")
            cat_weight = target_categories.get(item_cat, 0.0)

            if cat_weight > 0:
                item_scores[item_id] += cat_weight * 0.5
                if item_id not in reasons:
                    reasons[item_id] = f"Recommended because you frequently view '{item_cat}'"

            # Base popular baseline score
            if item_id not in item_scores:
                item_scores[item_id] = float(item.get("view_count", 1)) * 0.05
                reasons[item_id] = "Popular trending item in marketplace"

        # 4. Rank candidates by score
        ranked_items = sorted(item_scores.items(), key=lambda x: x[1], reverse=True)[:top_k]

        recommendations = [
            ItemRecommendation(
                item_id=iid,
                score=round(score, 3),
                reason=reasons.get(iid, "Personalized match for your profile"),
            )
            for iid, score in ranked_items
        ]

        return RecommendationResult(
            target_user_id=target_uid,
            recommendations=recommendations,
            total_recommendations=len(recommendations),
        )

