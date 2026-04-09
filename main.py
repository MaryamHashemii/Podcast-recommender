from src.data.generate_dataset import build_dataset
from src.data.preprocess import preprocess_all
from src.models.content_based import ContentBasedRecommender
from src.models.collaborative import CollaborativeRecommender
from src.models.hybrid import HybridRecommender


def main():
    print("=" * 60)
    print("Podcast Recommendation System — Demo")
    print("=" * 60)

    print("\n[1/4] Generating synthetic podcast dataset...")
    build_dataset(n_podcasts=200, n_users=500, seed=42)

    print("\n[2/4] Preprocessing data...")
    processed = preprocess_all()

    podcasts = processed["podcasts"]
    interactions = processed["interactions"]
    tfidf_matrix = processed["tfidf_matrix"]
    user_item_matrix = processed["user_item_matrix"]

    print("\n[3/4] Initializing recommendation models...")
    content_rec = ContentBasedRecommender(podcasts, tfidf_matrix.toarray())
    collab_rec = CollaborativeRecommender(user_item_matrix)
    hybrid_rec = HybridRecommender(content_rec, collab_rec, content_weight=0.4)

    print("\n[4/4] Generating sample recommendations...")
    demo_user_id = 42
    user_history = interactions[interactions["user_id"] == demo_user_id]

    print(f"\n--- User {demo_user_id} ---")
    print(f"Total interactions: {len(user_history)}")

    top_genres = (
        user_history.merge(podcasts[["podcast_id", "genre"]], on="podcast_id")
        ["genre"].value_counts().head(3)
    )
    print(f"Top genres: {', '.join(top_genres.index.tolist())}")

    print(f"\n--- Hybrid Recommendations ---")
    recs = hybrid_rec.recommend(demo_user_id, user_history, n_recommendations=10)
    for _, row in recs.iterrows():
        print(f"  {row['title']:30s} | {row['genre']:20s} | score: {row['hybrid_score']:.3f}")

    print("\n" + "=" * 60)
    print("Done! Check notebooks/01_exploration.ipynb for full analysis.")
    print("Run the API: uvicorn src.api.main:app --reload")
    print("=" * 60)


if __name__ == "__main__":
    main()
