# Podcast Recommendation System

Personalized podcast recommendations using content-based filtering, collaborative filtering, and a hybrid model.

## How It Works

Three strategies, each good at different things:

- **Content-Based** — TF-IDF on descriptions + genres, cosine similarity. Works well for cold-start users.
- **Collaborative** — User-user similarity on the interaction matrix. Surfaces stuff outside the user's usual genres.
- **Hybrid** — Weighted blend of both. Consistently performs best, especially with sparse data.

### Architecture

```
User Request → API (FastAPI)
                  ↓
         ┌───────┴────────┐
         │                 │
   Content-Based    Collaborative
   (TF-IDF +       (User-User
    Cosine Sim)      Similarity)
         │                 │
         └───────┬────────┘
                 ↓
          Hybrid Blending
          (weighted merge)
                 ↓
          Ranked Results
```

## Project Structure

```
podcast-recommender/
├── src/
│   ├── data/
│   │   ├── generate_dataset.py    # Synthetic data with realistic patterns
│   │   └── preprocess.py          # Cleaning, feature engineering, TF-IDF
│   ├── models/
│   │   ├── content_based.py       # TF-IDF + cosine similarity recommender
│   │   ├── collaborative.py       # User-based collaborative filtering
│   │   ├── hybrid.py              # Weighted blend of both approaches
│   │   └── evaluation.py          # Precision@K, Recall@K, NDCG@K
│   └── api/
│       └── main.py                # FastAPI REST endpoints
├── android/                       # Android client (Kotlin + Jetpack Compose)
│   └── app/src/main/java/com/podcast/recommender/
│       ├── MainActivity.kt
│       ├── data/                   # API clients, models, repository
│       ├── viewmodel/              # UI state management
│       └── ui/                     # Compose screens & components
├── notebooks/
│   └── 01_exploration.ipynb       # EDA, model training, visualizations
├── tests/
│   └── test_models.py
├── main.py
├── requirements.txt
└── README.md
```

## Getting Started

```bash
# Clone and setup
git clone https://github.com/MaryamHashemii/Podcast-recommender.git
cd Podcast-recommender
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Run the full demo pipeline
python main.py

# Or start the API
uvicorn src.api.main:app --reload

# Run tests
pytest tests/ -v
```

## API Usage

Once the server is running:

```bash
# Get recommendations for a user
curl -X POST http://localhost:8000/recommend \
  -H "Content-Type: application/json" \
  -d '{"user_id": 42, "n_recommendations": 5, "method": "hybrid"}'

# Find similar podcasts
curl -X POST http://localhost:8000/similar \
  -H "Content-Type: application/json" \
  -d '{"podcast_id": 1, "n": 5}'

# Health check
curl http://localhost:8000/health
```

## Design Notes

- **Engagement score** — Raw ratings aren't great on their own (someone can rate 4/5 but only listen to 10%). So I combine rating (50%), listen completion (30%), and episode depth (20%) into one score.
- **Hybrid blending** — Both signals get normalized to [0,1] before merging. Default is 40/60 content/collaborative split, tunable per use case.
- **Bigram TF-IDF** — Unigrams miss things like "true crime" vs "crime fiction". Bigrams fix that without making the model too complex.
- **Popular fallback** — New users with no history get popularity-ranked results instead of nothing.

## Evaluation Results

Tested with 80/20 train/test split across 500 users:

| Model | Precision@10 | Recall@10 | NDCG@10 |
|-------|-------------|-----------|---------|
| Content-Based | -- | -- | -- |
| Collaborative | -- | -- | -- |
| Hybrid | -- | -- | -- |

*(Run the notebook to see actual numbers — they vary with the random seed.)*

## Android App

The `android/` folder has a Kotlin + Jetpack Compose client with three tabs:

- **Browse** — Trending podcasts pulled from the iTunes Search API (real data)
- **Search** — Search the entire iTunes podcast catalog
- **For You** — Personalized recommendations from the FastAPI backend

To run it:
1. Start the backend: `uvicorn src.api.main:app --reload`
2. Open `android/` in Android Studio
3. Run on an emulator (uses `10.0.2.2` to reach host localhost)

## Future Ideas

- SVD-based collaborative filtering (current approach doesn't scale well)
- Time-decay on engagement scores — recent listens should weigh more
- Diversity re-ranking (MMR) to break filter bubbles
- Test on a real dataset instead of synthetic data

## Stack

Python, pandas, NumPy, scikit-learn, FastAPI, pytest, Kotlin, Jetpack Compose, Retrofit
