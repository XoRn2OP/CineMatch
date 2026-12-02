
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

from sklearn.metrics.pairwise import cosine_similarity


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

ARTIFACT_DIR = BASE_DIR / "backend" / "ml" / "artifacts"

CONTENT_MODEL_PATH = ARTIFACT_DIR / "content_model.joblib"
COLLAB_MODEL_PATH = ARTIFACT_DIR / "collaborative_model.joblib"

LINKS_PATH = (
    BASE_DIR / "datasets" / "raw" / "movielens" / "links.csv"
)


# ==========================================
# 2. LOAD MODELS
# ==========================================

@lru_cache(maxsize=1)
def load_recommendation_models():

    if not CONTENT_MODEL_PATH.exists():
        raise FileNotFoundError(
            "Content model not found. Run recommend.py first."
        )

    if not COLLAB_MODEL_PATH.exists():
        raise FileNotFoundError(
            "Collaborative model not found. "
            "Run collaborative_filtering.py first."
        )

    if not LINKS_PATH.exists():
        raise FileNotFoundError(
            "MovieLens links.csv was not found."
        )

    content_model = joblib.load(CONTENT_MODEL_PATH)
    collab_model = joblib.load(COLLAB_MODEL_PATH)

    content_movies = content_model["movies"].copy()
    tfidf_matrix = content_model["tfidf_matrix"]

    collab_movies = collab_model["movies"].copy()
    ratings = collab_model["ratings"].copy()
    user_item_matrix = collab_model["user_item_matrix"]
    user_to_index = collab_model["user_to_index"]

    # Normalize IDs for reliable matching
    content_movies["id"] = pd.to_numeric(
        content_movies["id"], errors="coerce"
    )

    content_movies = content_movies.dropna(
        subset=["id"]
    ).copy()

    content_movies["id"] = content_movies["id"].astype(int)

    links = pd.read_csv(LINKS_PATH)

    links["movieId"] = pd.to_numeric(
        links["movieId"], errors="coerce"
    )

    links["tmdbId"] = pd.to_numeric(
        links["tmdbId"], errors="coerce"
    )

    links = links.dropna(
        subset=["movieId", "tmdbId"]
    ).copy()

    links["movieId"] = links["movieId"].astype(int)
    links["tmdbId"] = links["tmdbId"].astype(int)

    movie_id_mapping = dict(
        zip(links["movieId"], links["tmdbId"])
    )

    tmdb_to_index = {
        int(movie_id): index
        for index, movie_id in enumerate(content_movies["id"])
    }

    return {
        "content_movies": content_movies,
        "tfidf_matrix": tfidf_matrix,
        "collab_movies": collab_movies,
        "ratings": ratings,
        "user_item_matrix": user_item_matrix,
        "user_to_index": user_to_index,
        "movie_id_mapping": movie_id_mapping,
        "tmdb_to_index": tmdb_to_index,
    }


# ==========================================
# 3. SCORE NORMALIZATION
# ==========================================

def normalize_scores(scores):

    scores = np.asarray(scores, dtype=float)

    if len(scores) == 0:
        return scores

    minimum = np.min(scores)
    maximum = np.max(scores)

    if maximum == minimum:
        return np.zeros_like(scores)

    return (scores - minimum) / (maximum - minimum)


# ==========================================
# 4. FIND MOVIE
# ==========================================

def find_movie(movie_title):

    models = load_recommendation_models()
    content_movies = models["content_movies"]

    title = movie_title.strip()

    matches = content_movies[
        content_movies["title"].astype(str).str.casefold()
        == title.casefold()
    ]

    if matches.empty:
        matches = content_movies[
            content_movies["title"].astype(str).str.contains(
                title,
                case=False,
                na=False,
                regex=False
            )
        ]

    if matches.empty:
        raise ValueError(
            f"Movie '{movie_title}' was not found."
        )

    return matches.iloc[0]


# ==========================================
# 5. CONTENT-BASED RECOMMENDATIONS
# ==========================================

def recommend_content(
    movie_title,
    number_of_recommendations=10
):

    models = load_recommendation_models()

    content_movies = models["content_movies"]
    tfidf_matrix = models["tfidf_matrix"]
    tmdb_to_index = models["tmdb_to_index"]

    selected_movie = find_movie(movie_title)

    selected_id = int(selected_movie["id"])

    if selected_id not in tmdb_to_index:
        raise ValueError(
            "Selected movie is missing from the content model."
        )

    selected_index = tmdb_to_index[selected_id]

    similarities = cosine_similarity(
        tfidf_matrix[selected_index],
        tfidf_matrix
    ).flatten()

    results = content_movies.copy()

    results["content_score"] = similarities

    results = results[
        results["id"] != selected_id
    ]

    results = results.sort_values(
        "content_score",
        ascending=False
    )

    return results.head(
        number_of_recommendations
    )[
        [
            "id",
            "title",
            "genres",
            "vote_average",
            "content_score"
        ]
    ].reset_index(drop=True)


# ==========================================
# 6. COLLABORATIVE RECOMMENDATION SCORES
# ==========================================

def get_collaborative_scores(user_id):

    models = load_recommendation_models()

    if user_id not in models["user_to_index"]:
        raise ValueError(
            f"MovieLens user ID {user_id} was not found."
        )

    ratings = models["ratings"]
    collab_movies = models["collab_movies"]
    user_item_matrix = models["user_item_matrix"]

    movie_id_mapping = models["movie_id_mapping"]

    user_ratings = ratings[
        ratings["userId"] == user_id
    ]

    liked_movies = user_ratings[
        user_ratings["rating"] >= 4.0
    ]

    if liked_movies.empty:
        raise ValueError(
            "This user has no highly rated movies."
        )

    liked_indices = liked_movies[
        "movie_index"
    ].to_numpy(dtype=int)

    liked_weights = (
        liked_movies["rating"].to_numpy(dtype=float) - 3.5
    )

    similarities = cosine_similarity(
        user_item_matrix,
        user_item_matrix[liked_indices]
    )

    weighted_scores = similarities @ liked_weights

    similarity_totals = similarities.sum(axis=1)

    scores = np.divide(
        weighted_scores,
        similarity_totals,
        out=np.zeros_like(weighted_scores),
        where=similarity_totals != 0
    )

    rated_ids = set(
        user_ratings["movieId"].tolist()
    )

    results = {}

    for index, score in enumerate(scores):

        movie_id = int(
            collab_movies.iloc[index]["movieId"]
        )

        if movie_id in rated_ids:
            continue

        tmdb_id = movie_id_mapping.get(movie_id)

        if tmdb_id is None:
            continue

        results[int(tmdb_id)] = float(score)

    return results


# ==========================================
# 7. HYBRID RECOMMENDATIONS
# ==========================================

def recommend_hybrid(
    user_id,
    movie_title,
    number_of_recommendations=10,
    alpha=0.4
):

    if not 0 <= alpha <= 1:
        raise ValueError(
            "Alpha must be between 0 and 1."
        )

    if number_of_recommendations < 1:
        raise ValueError(
            "Number of recommendations must be positive."
        )

    models = load_recommendation_models()

    content_movies = models["content_movies"]

    selected_movie = find_movie(movie_title)
    selected_id = int(selected_movie["id"])

    # Get content recommendations from the complete catalogue
    content_recommendations = recommend_content(
        movie_title,
        number_of_recommendations=len(content_movies)
    )

    if content_recommendations.empty:
        return pd.DataFrame()

    # Content scores for every eligible movie
    content_scores = dict(
        zip(
            content_recommendations["id"].astype(int),
            content_recommendations["content_score"].astype(float)
        )
    )

    # Collaborative scores are optional.
    # A user without valid history can still receive content results.
    try:
        collaborative_scores = get_collaborative_scores(user_id)
    except ValueError:
        collaborative_scores = {}

    candidate_ids = list(content_scores.keys())

    if not candidate_ids:
        return pd.DataFrame()

    # Normalize content scores across all candidates
    content_values = np.array([
        content_scores[movie_id]
        for movie_id in candidate_ids
    ])

    normalized_content = normalize_scores(
        content_values
    )

    # Only normalize collaborative scores for candidates
    # that actually exist in the MovieLens mapping.
    collaborative_values = np.array([
        collaborative_scores[movie_id]
        for movie_id in candidate_ids
        if movie_id in collaborative_scores
    ])

    normalized_collaborative = normalize_scores(
        collaborative_values
    )

    collaborative_score_map = {}

    collaborative_index = 0

    for movie_id in candidate_ids:

        if movie_id in collaborative_scores:

            collaborative_score_map[movie_id] = float(
                normalized_collaborative[collaborative_index]
            )

            collaborative_index += 1

        else:
            collaborative_score_map[movie_id] = 0.0

    # Combine both approaches.
    # If collaborative data is unavailable for a movie,
    # use its content score instead of excluding it.
    hybrid_values = []

    for index, movie_id in enumerate(candidate_ids):

        content_score = float(normalized_content[index])

        if movie_id in collaborative_scores:

            collaborative_score = collaborative_score_map[
                movie_id
            ]

            hybrid_score = (
                alpha * content_score
                + (1 - alpha) * collaborative_score
            )

        else:
            collaborative_score = 0.0

            # Cold-start fallback
            hybrid_score = content_score

        hybrid_values.append({
            "id": movie_id,
            "content_score": content_score,
            "collaborative_score": collaborative_score,
            "hybrid_score": hybrid_score
        })

    results = pd.DataFrame(hybrid_values)

    results = results.merge(
        content_movies[
            ["id", "title", "vote_average", "genres"]
        ],
        on="id",
        how="left",
        validate="one_to_one"
    )

    results = results[
        results["id"] != selected_id
    ]

    results = results.sort_values(
        "hybrid_score",
        ascending=False
    )

    return results.head(
        number_of_recommendations
    )[
        [
            "id",
            "title",
            "genres",
            "vote_average",
            "content_score",
            "collaborative_score",
            "hybrid_score"
        ]
    ].reset_index(drop=True)
