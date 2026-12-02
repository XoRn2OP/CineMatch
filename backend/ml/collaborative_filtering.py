
import pandas as pd
import numpy as np
import joblib

from pathlib import Path
from scipy.sparse import csr_matrix
from sklearn.metrics.pairwise import cosine_similarity


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_DIR = BASE_DIR / "datasets" / "raw" / "movielens"

ARTIFACT_DIR = BASE_DIR / "backend" / "ml" / "artifacts"
ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = ARTIFACT_DIR / "collaborative_model.joblib"


# ==========================================
# 2. LOAD DATASETS
# ==========================================

print("Loading MovieLens datasets...")

movies = pd.read_csv(DATA_DIR / "movies.csv")
ratings = pd.read_csv(DATA_DIR / "ratings.csv")

print("Movies loaded:", len(movies))
print("Ratings loaded:", len(ratings))


# ==========================================
# 3. DATA VALIDATION
# ==========================================

required_movie_columns = {"movieId", "title"}
required_rating_columns = {"userId", "movieId", "rating"}

if not required_movie_columns.issubset(movies.columns):
    raise ValueError("Required movie columns are missing.")

if not required_rating_columns.issubset(ratings.columns):
    raise ValueError("Required rating columns are missing.")

ratings = ratings.dropna(
    subset=["userId", "movieId", "rating"]
).copy()

ratings = ratings.drop_duplicates(
    subset=["userId", "movieId"],
    keep="last"
)

ratings["rating"] = pd.to_numeric(
    ratings["rating"], errors="coerce"
)

ratings = ratings.dropna(subset=["rating"])

ratings = ratings[
    ratings["rating"].between(0.5, 5.0)
].copy()


# ==========================================
# 4. CREATE ID MAPPINGS
# ==========================================

movies = movies.drop_duplicates(
    subset=["movieId"]
).reset_index(drop=True)

movies["title"] = movies["title"].fillna("Unknown")

movie_to_index = {
    movie_id: index
    for index, movie_id in enumerate(movies["movieId"])
}

user_ids = ratings["userId"].unique()

user_to_index = {
    user_id: index
    for index, user_id in enumerate(user_ids)
}

# Remove ratings whose movie IDs are absent
ratings = ratings[
    ratings["movieId"].isin(movie_to_index)
].copy()

ratings["movie_index"] = ratings["movieId"].map(movie_to_index)
ratings["user_index"] = ratings["userId"].map(user_to_index)


# ==========================================
# 5. BUILD USER-ITEM MATRIX
# ==========================================

print("\nBuilding user-item matrix...")

user_item_matrix = csr_matrix(
    (
        ratings["rating"].to_numpy(),
        (
            ratings["movie_index"].to_numpy(),
            ratings["user_index"].to_numpy()
        )
    ),
    shape=(len(movies), len(user_to_index))
)

print("Matrix shape:", user_item_matrix.shape)
print("Movies:", user_item_matrix.shape[0])
print("Users:", user_item_matrix.shape[1])


# ==========================================
# 6. RECOMMENDATION FUNCTION
# ==========================================

def recommend_for_user(user_id, number_of_recommendations=10):

    if user_id not in user_to_index:
        print(f"User ID {user_id} was not found.")
        return pd.DataFrame()

    user_index = user_to_index[user_id]

    # Get the ratings of this user
    user_ratings = ratings[
        ratings["userId"] == user_id
    ]

    # Find movies rated 4 or higher
    liked_movies = user_ratings[
        user_ratings["rating"] >= 4.0
    ]

    if liked_movies.empty:
        print("User has no highly rated movies.")
        return pd.DataFrame()

    liked_indices = liked_movies[
        "movie_index"
    ].to_numpy()

    liked_weights = (
        liked_movies["rating"].to_numpy() - 3.5
    )

    # Compare all movies against the user's liked movies
    similarity_matrix = cosine_similarity(
        user_item_matrix,
        user_item_matrix[liked_indices]
    )

    # Weighted recommendation scores
    weighted_scores = similarity_matrix @ liked_weights

    similarity_totals = similarity_matrix.sum(axis=1)

    recommendation_scores = np.divide(
        weighted_scores,
        similarity_totals,
        out=np.zeros_like(weighted_scores),
        where=similarity_totals != 0
    )

    # Exclude movies already rated by the user
    rated_indices = set(
        user_ratings["movie_index"].tolist()
    )

    candidates = [
        index
        for index in range(len(movies))
        if index not in rated_indices
    ]

    # Sort candidates by score
    ranked_candidates = sorted(
        candidates,
        key=lambda index: recommendation_scores[index],
        reverse=True
    )

    top_indices = ranked_candidates[
        :number_of_recommendations
    ]

    results = movies.iloc[top_indices][
        ["movieId", "title", "genres"]
    ].copy()

    results["recommendation_score"] = [
        recommendation_scores[index]
        for index in top_indices
    ]

    return results


# ==========================================
# 7. SAVE MODEL
# ==========================================

model_data = {
    "movies": movies,
    "ratings": ratings,
    "user_item_matrix": user_item_matrix,
    "movie_to_index": movie_to_index,
    "user_to_index": user_to_index
}

joblib.dump(model_data, MODEL_PATH)

print("\nCollaborative model saved!")
print("Location:", MODEL_PATH)


# ==========================================
# 8. TEST RECOMMENDATIONS
# ==========================================

if __name__ == "__main__":

    print("\n" + "=" * 55)
    print("CINEMATCH COLLABORATIVE FILTERING")
    print("=" * 55)

    print("\nAvailable user IDs (sample):")
    print(list(user_to_index.keys())[:10])

    try:
        user_id = int(input("\nEnter a MovieLens user ID: "))

        results = recommend_for_user(user_id, 10)

        if not results.empty:
            print("\nRecommended movies:")
            print(results.to_string(index=False))

    except ValueError:
        print("Please enter a valid numeric user ID.")

    print("\nRecommendation process completed!")
