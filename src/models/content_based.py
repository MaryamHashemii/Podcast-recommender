"""
Content-Based Filtering Recommender.

Recommends podcasts similar to what a user already enjoys,
based on text similarity (TF-IDF) of podcast descriptions and genres.

This approach works well for:
- New users with few interactions (cold start)
- Explaining WHY something was recommended
"""

import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity


class ContentBasedRecommender:
    """
    Recommends podcasts based on content similarity.
    
    Uses TF-IDF vectors of podcast descriptions to find
    items similar to a user's previously enjoyed podcasts.
    """

    def __init__(self, podcasts: pd.DataFrame, tfidf_matrix: np.ndarray):
        self.podcasts = podcasts.copy()
        self.tfidf_matrix = tfidf_matrix
        self.similarity_matrix = cosine_similarity(tfidf_matrix)
        self._podcast_id_to_idx = {
            pid: idx for idx, pid in enumerate(podcasts["podcast_id"])
        }

    def recommend(
        self,
        user_history: pd.DataFrame,
        n_recommendations: int = 10,
    ) -> pd.DataFrame:
        if user_history.empty:
            return self._popular_fallback(n_recommendations)

        already_listened = set(user_history["podcast_id"].values)
        scores = np.zeros(len(self.podcasts))

        for _, row in user_history.iterrows():
            pid = row["podcast_id"]
            if pid not in self._podcast_id_to_idx:
                continue
            idx = self._podcast_id_to_idx[pid]
            weight = row.get("engagement_score", 1.0)
            scores += self.similarity_matrix[idx] * weight

        scores /= len(user_history)

        recommendations = []
        sorted_indices = np.argsort(scores)[::-1]

        for idx in sorted_indices:
            pid = self.podcasts.iloc[idx]["podcast_id"]
            if pid in already_listened:
                continue
            recommendations.append({
                "podcast_id": pid,
                "title": self.podcasts.iloc[idx]["title"],
                "genre": self.podcasts.iloc[idx]["genre"],
                "similarity_score": round(float(scores[idx]), 4),
            })
            if len(recommendations) >= n_recommendations:
                break

        return pd.DataFrame(recommendations)

    def get_similar_podcasts(self, podcast_id: int, n: int = 5) -> pd.DataFrame:
        if podcast_id not in self._podcast_id_to_idx:
            return pd.DataFrame()

        idx = self._podcast_id_to_idx[podcast_id]
        similarities = self.similarity_matrix[idx]
        similar_indices = np.argsort(similarities)[::-1][1:n + 1]

        results = []
        for sim_idx in similar_indices:
            results.append({
                "podcast_id": self.podcasts.iloc[sim_idx]["podcast_id"],
                "title": self.podcasts.iloc[sim_idx]["title"],
                "genre": self.podcasts.iloc[sim_idx]["genre"],
                "similarity": round(float(similarities[sim_idx]), 4),
            })

        return pd.DataFrame(results)

    def _popular_fallback(self, n: int) -> pd.DataFrame:
        top = self.podcasts.nlargest(n, "subscribers")
        return top[["podcast_id", "title", "genre"]].assign(similarity_score=0.0)
