"""
Collaborative Filtering Recommender.

Recommends podcasts based on what similar users have enjoyed.
Uses user-item interaction patterns rather than content features.

This approach works well for:
- Discovering podcasts outside a user's usual genres
- Leveraging crowd wisdom / behavioral patterns
"""

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity


class CollaborativeRecommender:
    """
    User-based collaborative filtering.
    
    Finds users with similar listening patterns and recommends
    podcasts that similar users enjoyed but the target user hasn't heard.
    """

    def __init__(self, user_item_matrix: pd.DataFrame):
        self.matrix = user_item_matrix
        self.user_ids = list(user_item_matrix.index)
        self.podcast_ids = list(user_item_matrix.columns)

        self.user_similarity = cosine_similarity(user_item_matrix.values)

    def recommend(
        self,
        user_id: int,
        n_recommendations: int = 10,
        n_similar_users: int = 20,
    ) -> pd.DataFrame:
        if user_id not in self.user_ids:
            return pd.DataFrame(columns=["podcast_id", "predicted_score"])

        user_idx = self.user_ids.index(user_id)
        user_ratings = self.matrix.iloc[user_idx].values

        similarities = self.user_similarity[user_idx]
        similar_indices = np.argsort(similarities)[::-1][1:n_similar_users + 1]
        similar_weights = similarities[similar_indices]

        predicted_scores = np.zeros(len(self.podcast_ids))

        weight_sum = similar_weights.sum()
        if weight_sum > 0:
            for neighbor_idx, weight in zip(similar_indices, similar_weights):
                neighbor_ratings = self.matrix.iloc[neighbor_idx].values
                predicted_scores += weight * neighbor_ratings
            predicted_scores /= weight_sum

        unrated_mask = user_ratings == 0
        predicted_scores[~unrated_mask] = -1

        top_indices = np.argsort(predicted_scores)[::-1][:n_recommendations]

        recommendations = []
        for idx in top_indices:
            if predicted_scores[idx] <= 0:
                break
            recommendations.append({
                "podcast_id": self.podcast_ids[idx],
                "predicted_score": round(float(predicted_scores[idx]), 4),
            })

        return pd.DataFrame(recommendations)

    def find_similar_users(self, user_id: int, n: int = 5) -> list[dict]:
        if user_id not in self.user_ids:
            return []

        user_idx = self.user_ids.index(user_id)
        similarities = self.user_similarity[user_idx]
        top_indices = np.argsort(similarities)[::-1][1:n + 1]

        return [
            {
                "user_id": self.user_ids[idx],
                "similarity": round(float(similarities[idx]), 4),
            }
            for idx in top_indices
        ]
