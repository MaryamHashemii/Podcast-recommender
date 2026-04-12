from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
import numpy as np
from pathlib import Path

from src.recommender import ContentBasedRecommender, CollaborativeRecommender, HybridRecommender


app = FastAPI(
    title="Podcast Recommender API",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

_state = {}


class RecommendationRequest(BaseModel):
    user_id: int
    n_recommendations: int = 10
    method: str = "hybrid"


class SimilarPodcastRequest(BaseModel):
    podcast_id: int
    n: int = 5


def _load_models():
    if _state.get("loaded"):
        return

    data_dir = Path("data/processed")
    raw_dir = Path("data/raw")

    if not data_dir.exists():
        raise RuntimeError(
            "Processed data not found. Run preprocessing first: "
            "python -m src.preprocessing"
        )

    podcasts = pd.read_csv(raw_dir / "podcasts.csv")
    interactions = pd.read_csv(data_dir / "interactions_processed.csv")
    user_item_matrix = pd.read_csv(data_dir / "user_item_matrix.csv", index_col=0)
    tfidf_matrix = np.load(data_dir / "tfidf_matrix.npy")

    user_item_matrix.columns = user_item_matrix.columns.astype(int)
    user_item_matrix.index = user_item_matrix.index.astype(int)

    content_rec = ContentBasedRecommender(podcasts, tfidf_matrix)
    collab_rec = CollaborativeRecommender(user_item_matrix)
    hybrid_rec = HybridRecommender(content_rec, collab_rec)

    _state.update({
        "loaded": True,
        "podcasts": podcasts,
        "interactions": interactions,
        "content_rec": content_rec,
        "collab_rec": collab_rec,
        "hybrid_rec": hybrid_rec,
    })


@app.on_event("startup")
async def startup():
    _load_models()


@app.get("/")
async def root():
    return {
        "service": "Podcast Recommender API",
        "version": "1.0.0",
        "endpoints": [
            "GET  /recommend?podcast_id=1",
            "GET  /recommend?user_id=1&method=hybrid",
            "GET  /similar?podcast_id=1&n=5",
            "GET  /podcast/{id}",
            "GET  /podcasts?limit=20",
            "GET  /health",
            "POST /recommend",
            "POST /similar",
        ],
    }


@app.get("/recommend")
async def recommend(
    podcast_id: int = None,
    user_id: int = None,
    method: str = "hybrid",
    n: int = 10,
):
    if podcast_id is not None:
        result = _state["content_rec"].get_similar_podcasts(podcast_id, n)
        if result.empty:
            raise HTTPException(status_code=404, detail=f"Podcast {podcast_id} not found")
        return {"podcast_id": podcast_id, "recommendations": result.to_dict("records")}

    if user_id is not None:
        interactions = _state["interactions"]
        user_history = interactions[interactions["user_id"] == user_id]

        if user_history.empty and method != "content":
            raise HTTPException(status_code=404, detail=f"No history for user {user_id}")

        if method == "content":
            recs = _state["content_rec"].recommend(user_history, n)
        elif method == "collaborative":
            recs = _state["collab_rec"].recommend(user_id, n)
        elif method == "hybrid":
            recs = _state["hybrid_rec"].recommend(user_id, user_history, n)
        else:
            raise HTTPException(status_code=400, detail=f"Unknown method: {method}")

        return {"user_id": user_id, "method": method, "recommendations": recs.to_dict("records")}

    raise HTTPException(status_code=400, detail="Provide podcast_id or user_id")


@app.get("/similar")
async def get_similar_get(podcast_id: int, n: int = 5):
    result = _state["content_rec"].get_similar_podcasts(podcast_id, n)
    if result.empty:
        raise HTTPException(status_code=404, detail=f"Podcast {podcast_id} not found")
    return {"podcast_id": podcast_id, "similar_podcasts": result.to_dict("records")}


@app.get("/podcasts")
async def list_podcasts(limit: int = 20, offset: int = 0):
    podcasts = _state["podcasts"]
    page = podcasts.iloc[offset:offset + limit]
    return {
        "total": len(podcasts),
        "limit": limit,
        "offset": offset,
        "podcasts": page.to_dict("records"),
    }


@app.post("/recommend")
async def get_recommendations(request: RecommendationRequest):
    interactions = _state["interactions"]

    user_history = interactions[interactions["user_id"] == request.user_id]
    if user_history.empty and request.method != "content":
        raise HTTPException(
            status_code=404,
            detail=f"No listening history found for user {request.user_id}",
        )

    if request.method == "content":
        recs = _state["content_rec"].recommend(user_history, request.n_recommendations)
    elif request.method == "collaborative":
        recs = _state["collab_rec"].recommend(request.user_id, request.n_recommendations)
    elif request.method == "hybrid":
        recs = _state["hybrid_rec"].recommend(
            request.user_id, user_history, request.n_recommendations
        )
    else:
        raise HTTPException(status_code=400, detail=f"Unknown method: {request.method}")

    return {"user_id": request.user_id, "method": request.method, "recommendations": recs.to_dict("records")}


@app.post("/similar")
async def get_similar(request: SimilarPodcastRequest):
    result = _state["content_rec"].get_similar_podcasts(request.podcast_id, request.n)
    if result.empty:
        raise HTTPException(status_code=404, detail=f"Podcast {request.podcast_id} not found")
    return {"podcast_id": request.podcast_id, "similar_podcasts": result.to_dict("records")}


@app.get("/podcast/{podcast_id}")
async def get_podcast(podcast_id: int):
    podcasts = _state["podcasts"]
    podcast = podcasts[podcasts["podcast_id"] == podcast_id]
    if podcast.empty:
        raise HTTPException(status_code=404, detail=f"Podcast {podcast_id} not found")
    return podcast.iloc[0].to_dict()


@app.get("/health")
async def health():
    return {"status": "healthy", "models_loaded": _state.get("loaded", False)}
