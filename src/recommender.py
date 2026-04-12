import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity


# ---------------------------------------------------------------------------
# Content-Based Filtering
# ---------------------------------------------------------------------------

class ContentBasedRecommender:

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


# ---------------------------------------------------------------------------
# Collaborative Filtering
# ---------------------------------------------------------------------------

class CollaborativeRecommender:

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


# ---------------------------------------------------------------------------
# Hybrid
# ---------------------------------------------------------------------------

class HybridRecommender:

    def __init__(
        self,
        content_recommender: ContentBasedRecommender,
        collaborative_recommender: CollaborativeRecommender,
        content_weight: float = 0.4,
    ):
        self.content_rec = content_recommender
        self.collab_rec = collaborative_recommender
        self.podcasts = content_recommender.podcasts
        self.content_weight = content_weight
        self.collab_weight = 1.0 - content_weight

    def recommend(
        self,
        user_id: int,
        user_history: pd.DataFrame,
        n_recommendations: int = 10,
    ) -> pd.DataFrame:
        n_candidates = n_recommendations * 3

        content_recs = self.content_rec.recommend(user_history, n_candidates)
        content_recs = content_recs.rename(
            columns={"similarity_score": "content_score"}
        )

        collab_recs = self.collab_rec.recommend(user_id, n_candidates)
        collab_recs = collab_recs.rename(
            columns={"predicted_score": "collab_score"}
        )

        merged = pd.merge(
            content_recs[["podcast_id", "title", "genre", "content_score"]],
            collab_recs[["podcast_id", "collab_score"]],
            on="podcast_id",
            how="outer",
        )

        merged["content_score"] = merged["content_score"].fillna(0)
        merged["collab_score"] = merged["collab_score"].fillna(0)

        podcast_lookup = self.podcasts.set_index("podcast_id")
        merged["title"] = merged.apply(
            lambda r: r["title"] if pd.notna(r.get("title")) else podcast_lookup.loc[r["podcast_id"], "title"] if r["podcast_id"] in podcast_lookup.index else "Unknown",
            axis=1,
        )
        merged["genre"] = merged.apply(
            lambda r: r["genre"] if pd.notna(r.get("genre")) else podcast_lookup.loc[r["podcast_id"], "genre"] if r["podcast_id"] in podcast_lookup.index else "Unknown",
            axis=1,
        )

        for col in ["content_score", "collab_score"]:
            col_max = merged[col].max()
            if col_max > 0:
                merged[col] = merged[col] / col_max

        merged["hybrid_score"] = (
            self.content_weight * merged["content_score"]
            + self.collab_weight * merged["collab_score"]
        )

        result = (
            merged
            .sort_values("hybrid_score", ascending=False)
            .head(n_recommendations)
            .reset_index(drop=True)
        )

        return result[["podcast_id", "title", "genre", "content_score", "collab_score", "hybrid_score"]]
