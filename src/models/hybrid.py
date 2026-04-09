import pandas as pd
from src.models.content_based import ContentBasedRecommender
from src.models.collaborative import CollaborativeRecommender


class HybridRecommender:
    """Blends content-based and collaborative scores with configurable weights."""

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
