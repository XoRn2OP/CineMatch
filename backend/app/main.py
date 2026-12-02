
from pathlib import Path

import pandas as pd

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from app.database import initialize_database
from app.auth import router as auth_router

from ml.hybrid_recommender import (
    recommend_content,
    recommend_hybrid
)


# ==========================================
# 1. INITIALIZE FASTAPI
# ==========================================

app = FastAPI(
    title="CineMatch API",
    description="CineMatch Movie Discovery and Recommendation System",
    version="3.0.0"
)


# ==========================================
# 2. CORS CONFIGURATION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
    "http://localhost:5173",
    "http://127.0.0.1:5173",
    "https://cinematch.sunilhouse288.workers.dev"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# 3. REGISTER AUTHENTICATION ROUTES
# ==========================================

app.include_router(auth_router)


# ==========================================
# 4. PROJECT PATHS
# ==========================================

ROOT = Path(__file__).resolve().parents[2]

MOVIES_PATH = (
    ROOT / "datasets" / "processed" / "movies_processed.csv"
)


# ==========================================
# 5. DATABASE INITIALIZATION
# ==========================================

@app.on_event("startup")
def startup_event():
    initialize_database()
    print("CineMatch database initialized.")


# ==========================================
# 6. LOAD MOVIE DATASET
# ==========================================

def load_movies():

    if not MOVIES_PATH.exists():
        raise HTTPException(
            status_code=500,
            detail="Processed movie dataset not found."
        )

    try:
        movies = pd.read_csv(MOVIES_PATH)

    except Exception as error:
        raise HTTPException(
            status_code=500,
            detail=f"Unable to load movie dataset: {error}"
        )

    required_columns = [
        "id",
        "title",
        "genres",
        "vote_average",
        "popularity"
    ]

    missing = [
        column
        for column in required_columns
        if column not in movies.columns
    ]

    if missing:
        raise HTTPException(
            status_code=500,
            detail=f"Missing dataset columns: {missing}"
        )

    return movies


# ==========================================
# 7. HOME ENDPOINT
# ==========================================

@app.get("/")
def home():

    return {
        "message": "Welcome to CineMatch API",
        "status": "running",
        "version": "3.0.0"
    }


# ==========================================
# 8. HEALTH ENDPOINT
# ==========================================

@app.get("/api/health")
def health_check():

    return {
        "status": "healthy",
        "project": "CineMatch",
        "backend": "FastAPI",
        "recommendations": "enabled",
        "authentication": "enabled"
    }


# ==========================================
# 9. SEARCH MOVIES
# ==========================================

@app.get("/api/movies/search")
def search_movies(
    q: str = Query(..., min_length=1)
):

    movies = load_movies()

    results = movies[
        movies["title"].astype(str).str.contains(
            q,
            case=False,
            na=False,
            regex=False
        )
    ].head(20).copy()

    columns = [
        "id",
        "title",
        "genres",
        "vote_average",
        "popularity"
    ]

    # Include poster information when available
    if "poster_path" in results.columns:
        columns.append("poster_path")

    # Include release date for Explore page filters
    if "release_date" in results.columns:
        columns.append("release_date")

    # Support alternative year column names
    elif "release_year" in results.columns:
        results["release_date"] = (
            results["release_year"].astype(str)
        )
        columns.append("release_date")

    elif "year" in results.columns:
        results["release_date"] = (
            results["year"].astype(str)
        )
        columns.append("release_date")

    return {
        "query": q,
        "count": len(results),
        "movies": results[columns].fillna("").to_dict(
            orient="records"
        )
    }


# ==========================================
# 10. GET MOVIE DETAILS
# ==========================================

@app.get("/api/movies/{movie_id}")
def get_movie(movie_id: int):

    movies = load_movies()

    result = movies[
        movies["id"] == movie_id
    ]

    if result.empty:
        raise HTTPException(
            status_code=404,
            detail="Movie not found."
        )

    return result.iloc[0].fillna("").to_dict()


# ==========================================
# 11. CONTENT-BASED RECOMMENDATIONS
# ==========================================

@app.get("/api/recommendations/content")
def content_recommendations(
    movie_title: str = Query(..., min_length=1),
    limit: int = Query(10, ge=1, le=30)
):

    try:

        recommendations = recommend_content(
            movie_title=movie_title,
            number_of_recommendations=limit
        )

        if recommendations.empty:
            return {
                "movie": movie_title,
                "count": 0,
                "recommendations": []
            }

        return {
            "movie": movie_title,
            "count": len(recommendations),
            "recommendations": recommendations.to_dict(
                orient="records"
            )
        }

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    except Exception as error:

        print("Content recommendation error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to generate content recommendations."
        )


# ==========================================
# 12. HYBRID RECOMMENDATIONS
# ==========================================

@app.get("/api/recommendations/hybrid")
def hybrid_recommendations(
    user_id: int = Query(..., ge=1),
    movie_title: str = Query(..., min_length=1),
    limit: int = Query(10, ge=1, le=30),
    alpha: float = Query(0.4, ge=0, le=1)
):

    try:

        recommendations = recommend_hybrid(
            user_id=user_id,
            movie_title=movie_title,
            number_of_recommendations=limit,
            alpha=alpha
        )

        if recommendations.empty:
            return {
                "user_id": user_id,
                "movie": movie_title,
                "count": 0,
                "recommendations": []
            }

        movie_data = load_movies()

        if "poster_path" in movie_data.columns:

            poster_columns = movie_data[
                ["id", "poster_path"]
            ].drop_duplicates(
                subset=["id"]
            )

            recommendations = recommendations.merge(
                poster_columns,
                on="id",
                how="left"
            )

        else:
            recommendations["poster_path"] = ""

        recommendations = recommendations.fillna("")

        return {
            "user_id": user_id,
            "movie": movie_title,
            "alpha": alpha,
            "count": len(recommendations),
            "recommendations": recommendations.to_dict(
                orient="records"
            )
        }

    except ValueError as error:

        raise HTTPException(
            status_code=404,
            detail=str(error)
        )

    except FileNotFoundError as error:

        raise HTTPException(
            status_code=500,
            detail=str(error)
        )

    except Exception as error:

        print("Hybrid recommendation error:", error)

        raise HTTPException(
            status_code=500,
            detail="Unable to generate hybrid recommendations."
        )
