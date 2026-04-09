import pytest
import pandas as pd
import numpy as np
from src.data.generate_dataset import build_dataset
from src.data.preprocess import clean_interactions, compute_engagement_score, build_podcast_features
from src.models.content_based import ContentBasedRecommender
from src.models.collaborative import CollaborativeRecommender
from src.models.evaluation import precision_at_k, recall_at_k, ndcg_at_k


@pytest.fixture
def sample_data(tmp_path):
    data = build_dataset(n_podcasts=50, n_users=20, seed=123, output_dir=str(tmp_path))
    return data


@pytest.fixture
def processed_interactions(sample_data):
    interactions = clean_interactions(sample_data["interactions"])
    return compute_engagement_score(interactions)


class TestDataGeneration:
    def test_generates_correct_number_of_podcasts(self, sample_data):
        assert len(sample_data["podcasts"]) == 50

    def test_generates_correct_number_of_users(self, sample_data):
        assert len(sample_data["users"]) == 20

    def test_interactions_reference_valid_ids(self, sample_data):
        valid_podcasts = set(sample_data["podcasts"]["podcast_id"])
        valid_users = set(sample_data["users"]["user_id"])
        assert sample_data["interactions"]["podcast_id"].isin(valid_podcasts).all()
        assert sample_data["interactions"]["user_id"].isin(valid_users).all()

    def test_ratings_in_valid_range(self, sample_data):
        ratings = sample_data["interactions"]["rating"]
        assert ratings.min() >= 1.0
        assert ratings.max() <= 5.0


class TestPreprocessing:
    def test_clean_removes_duplicates(self, sample_data):
        interactions = sample_data["interactions"]
        cleaned = clean_interactions(interactions)
        dupes = cleaned.duplicated(subset=["user_id", "podcast_id"])
        assert not dupes.any()

    def test_engagement_score_bounded(self, processed_interactions):
        scores = processed_interactions["engagement_score"]
        assert scores.min() >= 0.0
        assert scores.max() <= 1.0

    def test_tfidf_produces_features(self, sample_data):
        matrix, vectorizer = build_podcast_features(sample_data["podcasts"])
        assert matrix.shape[0] == len(sample_data["podcasts"])
        assert matrix.shape[1] > 0


class TestContentBasedRecommender:
    def test_returns_correct_number_of_recommendations(self, sample_data):
        podcasts = sample_data["podcasts"]
        matrix, _ = build_podcast_features(podcasts)
        rec = ContentBasedRecommender(podcasts, matrix.toarray())

        # Fake user history
        history = pd.DataFrame({
            "podcast_id": podcasts["podcast_id"].head(3).values,
            "engagement_score": [0.8, 0.6, 0.9],
        })
        recs = rec.recommend(history, n_recommendations=5)
        assert len(recs) <= 5

    def test_does_not_recommend_already_listened(self, sample_data):
        podcasts = sample_data["podcasts"]
        matrix, _ = build_podcast_features(podcasts)
        rec = ContentBasedRecommender(podcasts, matrix.toarray())

        listened_ids = set(podcasts["podcast_id"].head(3).values)
        history = pd.DataFrame({
            "podcast_id": list(listened_ids),
            "engagement_score": [0.8, 0.6, 0.9],
        })
        recs = rec.recommend(history, n_recommendations=5)
        recommended_ids = set(recs["podcast_id"].values)
        assert listened_ids.isdisjoint(recommended_ids)


class TestEvaluationMetrics:
    def test_perfect_precision(self):
        recommended = [1, 2, 3, 4, 5]
        relevant = {1, 2, 3, 4, 5}
        assert precision_at_k(recommended, relevant, 5) == 1.0

    def test_zero_precision(self):
        recommended = [10, 20, 30]
        relevant = {1, 2, 3}
        assert precision_at_k(recommended, relevant, 3) == 0.0

    def test_recall_partial(self):
        recommended = [1, 2, 10]
        relevant = {1, 2, 3, 4}
        assert recall_at_k(recommended, relevant, 3) == 0.5

    def test_ndcg_order_matters(self):
        relevant = {1, 2}
        good_order = [1, 2, 3, 4, 5]
        bad_order = [3, 4, 1, 2, 5]
        assert ndcg_at_k(good_order, relevant, 5) > ndcg_at_k(bad_order, relevant, 5)
