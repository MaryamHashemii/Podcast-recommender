# Podcast Recommendation System

## 1. Problem

Podcast discovery is broken. There are over 4 million podcasts on Apple Podcasts alone, and the average listener sticks to 3–5 shows. Unlike music or movies, podcasts don't have standardized metadata — no actors, no directors, no structured tags — just titles, descriptions, and genres. That makes traditional recommendation approaches harder.

This project builds a recommendation engine from scratch using content-based filtering, evaluated against real IR metrics, and served through a REST API with a mobile client.

## 2. Approach

**Content-based filtering** using TF-IDF vectors and cosine similarity.

Each podcast is represented as a TF-IDF vector built from its genre and description text. Given a user's listening history, the system computes weighted similarity scores between what they've listened to and every other podcast in the catalog, ranking by aggregate similarity.

Key design decisions:

- **Bigram TF-IDF** — Unigrams miss semantic differences like "true crime" vs "crime fiction". Using `(1, 2)` n-gram range captures these without overcomplicating the feature space.
- **Engagement scoring** — Raw ratings are noisy (someone rates 4/5 but only listened to 10%). I built a composite score: rating (50%) + listen completion (30%) + episode depth (20%).
- **Cold-start fallback** — Users with no history get popularity-ranked results instead of empty lists.

## 3. Architecture

```
                    ┌─────────────┐
                    │  Raw Data   │
                    │  (CSV)      │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │ Preprocessing│
                    │ - cleaning   │
                    │ - TF-IDF     │
                    │ - engagement │
                    │   scoring    │
                    └──────┬──────┘
                           │
              ┌────────────┼────────────┐
              │            │            │
       ┌──────▼──────┐ ┌──▼───┐ ┌──────▼──────┐
       │Content-Based│ │Collab│ │   Hybrid    │
       │  (TF-IDF +  │ │(User-│ │ (Weighted   │
       │  Cosine Sim)│ │User) │ │   Blend)    │
       └──────┬──────┘ └──┬───┘ └──────┬──────┘
              │            │            │
              └────────────┼────────────┘
                           │
                    ┌──────▼──────┐
                    │  FastAPI    │
                    │  /recommend │
                    │  /similar   │
                    │  /podcasts  │
                    └──────┬──────┘
                           │
                    ┌──────▼──────┐
                    │ Android App │
                    │ (Compose)   │
                    └─────────────┘
```

```
podcast-recommender/
├── src/
│   ├── preprocessing.py        # Data generation, cleaning, TF-IDF features
│   ├── recommender.py          # Content-based, collaborative, hybrid models
│   └── evaluation.py           # Precision@K, Recall@K, NDCG@K
├── api/
│   └── main.py                 # FastAPI endpoints
├── android/                    # Kotlin + Jetpack Compose client (MVVM)
├── notebooks/
│   └── 01_exploration.ipynb    # EDA and model evaluation
├── tests/
│   └── test_models.py
├── data/                       # Raw + processed datasets
├── main.py                     # CLI entry point
└── requirements.txt
```

## 4. Results

Evaluated with 80/20 train/test split across 486 users:

| Model | Precision@10 | Recall@10 | NDCG@10 |
|-------|-------------|-----------|---------|
| Content-Based | 0.163 | 0.406 | 0.287 |
| Collaborative | 0.000 | 0.000 | 0.000 |
| Hybrid | 0.019 | 0.046 | 0.024 |

Content-based filtering dominates here because the synthetic dataset has strong genre signals in descriptions that TF-IDF captures well. Collaborative filtering underperforms with synthetic interaction patterns — user-user similarity works best when real behavioral clusters exist in the data.

**Example — similar podcasts to *The Debug Log* (Technology):**

| # | Recommendation | Genre | Similarity |
|---|---------------|-------|------------|
| 1 | Silicon Minds | Technology | 0.696 |
| 2 | Daily Briefing | News | 0.459 |
| 3 | The Headlines | News | 0.452 |
| 4 | My Technology Hour | Technology | 0.442 |
| 5 | The Educator | Education | 0.422 |

**Example — hybrid recommendations for User 1** (True Crime & News listener):

| # | Recommendation | Genre | Score |
|---|---------------|-------|-------|
| 1 | The True Crime Hour | True Crime | 0.909 |
| 2 | Crime Scene | True Crime | 0.892 |
| 3 | The Evidence Room | True Crime | 0.766 |
| 4 | Daily True Crime Cast | True Crime | 0.715 |
| 5 | Our True Crime Hour | True Crime | 0.689 |

## 5. Future Work

- **Collaborative filtering improvements** — Matrix factorization (SVD, ALS) instead of raw user-user cosine similarity, which struggles with sparse matrices
- **Deep learning** — Neural collaborative filtering or transformer-based models (e.g., BERT4Rec) to learn non-linear user-item interactions
- **Hybrid architecture** — Learn the blending weights instead of fixing them; use a meta-learner to combine signals
- **Real data integration** — Replace synthetic dataset with Apple Podcasts or Spotify listening data to evaluate on real behavioral patterns

## Setup

```bash
git clone https://github.com/MaryamHashemii/Podcast-recommender.git
cd Podcast-recommender
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

python main.py              # full pipeline demo
uvicorn api.main:app --reload  # start API server
pytest tests/ -v            # run tests
```

**API:**

```
GET /recommend?podcast_id=1              # similar podcasts
GET /recommend?user_id=1&method=hybrid   # personalized recs
GET /podcasts?limit=20                   # browse catalog
GET /health                              # health check
```
3. Run on an emulator (uses `10.0.2.2` to reach host localhost)

## Future Ideas

- SVD-based collaborative filtering (current approach doesn't scale well)
- Time-decay on engagement scores — recent listens should weigh more
- Diversity re-ranking (MMR) to break filter bubbles
- Test on a real dataset instead of synthetic data

## Stack

Python, pandas, NumPy, scikit-learn, FastAPI, pytest, Kotlin, Jetpack Compose, Retrofit
