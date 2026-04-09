import pandas as pd
import numpy as np
from pathlib import Path
from sklearn.preprocessing import MinMaxScaler
from sklearn.feature_extraction.text import TfidfVectorizer


def load_raw_data(data_dir: str = "data/raw") -> dict[str, pd.DataFrame]:
    path = Path(data_dir)
    return {
        "podcasts": pd.read_csv(path / "podcasts.csv"),
        "users": pd.read_csv(path / "users.csv"),
        "interactions": pd.read_csv(path / "interactions.csv"),
    }


def clean_interactions(interactions: pd.DataFrame) -> pd.DataFrame:
    df = interactions.copy()
    df = df.drop_duplicates(subset=["user_id", "podcast_id"], keep="last")
    df["rating"] = df["rating"].clip(1.0, 5.0)
    df = df.dropna()
    return df.reset_index(drop=True)


def build_user_item_matrix(interactions: pd.DataFrame) -> pd.DataFrame:
    matrix = interactions.pivot_table(
        index="user_id",
        columns="podcast_id",
        values="rating",
        fill_value=0,
    )
    return matrix


def compute_engagement_score(interactions: pd.DataFrame) -> pd.DataFrame:
    df = interactions.copy()

    scaler = MinMaxScaler()

    df["norm_rating"] = scaler.fit_transform(df[["rating"]])
    df["norm_listen_pct"] = scaler.fit_transform(df[["listen_percentage"]])
    df["norm_episodes"] = scaler.fit_transform(df[["episodes_listened"]])

    # Weighted: rating 50%, completion 30%, depth 20%
    df["engagement_score"] = (
        0.5 * df["norm_rating"]
        + 0.3 * df["norm_listen_pct"]
        + 0.2 * df["norm_episodes"]
    )

    return df


def build_podcast_features(podcasts: pd.DataFrame) -> tuple[np.ndarray, TfidfVectorizer]:
    podcasts = podcasts.copy()
    podcasts["combined_text"] = podcasts["genre"] + " " + podcasts["description"]

    vectorizer = TfidfVectorizer(
        max_features=500,
        stop_words="english",
        ngram_range=(1, 2),
    )

    tfidf_matrix = vectorizer.fit_transform(podcasts["combined_text"])
    return tfidf_matrix, vectorizer


def preprocess_all(
    raw_dir: str = "data/raw",
    processed_dir: str = "data/processed",
) -> dict:
    output_path = Path(processed_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    data = load_raw_data(raw_dir)
    podcasts = data["podcasts"]
    interactions = data["interactions"]

    interactions_clean = clean_interactions(interactions)
    print(f"Cleaned interactions: {len(interactions)} -> {len(interactions_clean)} rows")

    interactions_scored = compute_engagement_score(interactions_clean)
    user_item_matrix = build_user_item_matrix(interactions_scored[["user_id", "podcast_id", "engagement_score"]].rename(
        columns={"engagement_score": "rating"}
    ))
    tfidf_matrix, _ = build_podcast_features(podcasts)

    interactions_scored.to_csv(output_path / "interactions_processed.csv", index=False)
    user_item_matrix.to_csv(output_path / "user_item_matrix.csv")
    np.save(output_path / "tfidf_matrix.npy", tfidf_matrix.toarray())
    podcasts.to_csv(output_path / "podcasts_enriched.csv", index=False)

    print(f"User-item matrix shape: {user_item_matrix.shape}")
    print(f"TF-IDF matrix shape: {tfidf_matrix.shape}")
    print(f"Artifacts saved to {output_path.resolve()}")

    return {
        "interactions": interactions_scored,
        "user_item_matrix": user_item_matrix,
        "tfidf_matrix": tfidf_matrix,
        "podcasts": podcasts,
    }


if __name__ == "__main__":
    preprocess_all()
