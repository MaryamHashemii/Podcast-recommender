import numpy as np
import pandas as pd


def precision_at_k(recommended: list[int], relevant: set[int], k: int) -> float:
    top_k = recommended[:k]
    if not top_k:
        return 0.0
    hits = sum(1 for item in top_k if item in relevant)
    return hits / k


def recall_at_k(recommended: list[int], relevant: set[int], k: int) -> float:
    if not relevant:
        return 0.0
    top_k = recommended[:k]
    hits = sum(1 for item in top_k if item in relevant)
    return hits / len(relevant)


def ndcg_at_k(recommended: list[int], relevant: set[int], k: int) -> float:
    top_k = recommended[:k]
    dcg = sum(
        1.0 / np.log2(i + 2) for i, item in enumerate(top_k) if item in relevant
    )
    ideal_k = min(k, len(relevant))
    idcg = sum(1.0 / np.log2(i + 2) for i in range(ideal_k))

    return dcg / idcg if idcg > 0 else 0.0


def evaluate_recommender(
    recommender,
    test_interactions: pd.DataFrame,
    train_interactions: pd.DataFrame,
    podcasts: pd.DataFrame,
    k: int = 10,
) -> dict[str, float]:
    precisions = []
    recalls = []
    ndcgs = []

    test_users = test_interactions["user_id"].unique()

    for user_id in test_users:
        user_test = test_interactions[
            (test_interactions["user_id"] == user_id) &
            (test_interactions["engagement_score"] > 0.5)
        ]
        relevant = set(user_test["podcast_id"].values)

        if not relevant:
            continue

        user_train = train_interactions[
            train_interactions["user_id"] == user_id
        ]

        if hasattr(recommender, "recommend"):
            try:
                recs = recommender.recommend(user_id, user_train, k * 2)
            except TypeError:
                try:
                    recs = recommender.recommend(user_id, k * 2)
                except (TypeError, KeyError, AttributeError):
                    recs = recommender.recommend(user_train, k * 2)

        if recs.empty:
            continue

        recommended_ids = recs["podcast_id"].tolist()

        precisions.append(precision_at_k(recommended_ids, relevant, k))
        recalls.append(recall_at_k(recommended_ids, relevant, k))
        ndcgs.append(ndcg_at_k(recommended_ids, relevant, k))

    return {
        "precision@k": round(np.mean(precisions), 4) if precisions else 0.0,
        "recall@k": round(np.mean(recalls), 4) if recalls else 0.0,
        "ndcg@k": round(np.mean(ndcgs), 4) if ndcgs else 0.0,
        "n_users_evaluated": len(precisions),
    }
