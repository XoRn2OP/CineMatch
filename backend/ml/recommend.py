
import pandas as pd
import joblib

from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


# ==========================================
# 1. PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parents[2]

DATA_PATH = BASE_DIR / "datasets" / "processed" / "movies_processed.csv"

ARTIFACT_DIR = BASE_DIR / "backend" / "ml" / "artifacts"
ARTIFACT_DIR.mkdir(parents=True, exist_ok=True)

MODEL_PATH = ARTIFACT_DIR / "content_model.joblib"


# ==========================================
# 2. LOAD PROCESSED DATA
# ==========================================

print("Loading processed movie dataset...")

movies = pd.read_csv(DATA_PATH)

movies["title"] = movies["title"].fillna("").astype(str)
movies["combined_features"] = (
    movies["combined_features"].fillna("").astype(str)
)

movies = movies.reset_index(drop=True)

print("Total movies loaded:", len(movies))


# ==========================================
# 3. TF-IDF VECTORIZATION
# ==========================================

print("\nApplying TF-IDF vectorization...")

tfidf = TfidfVectorizer(
    stop_words="english",
    max_features=5000,
    ngram_range=(1, 2)
)

tfidf_matrix = tfidf.fit_transform(
    movies["combined_features"]
)

print("TF-IDF matrix shape:", tfidf_matrix.shape)


# ==========================================
# 4. SAVE MODEL ARTIFACTS
# ==========================================

model_data = {
    "vectorizer": tfidf,
    "tfidf_matrix": tfidf_matrix,
    "movies": movies
}

joblib.dump(model_data, MODEL_PATH)

print("\nModel saved successfully!")
print("Model location:", MODEL_PATH)


# ==========================================
# 5. RECOMMENDATION FUNCTION
# ==========================================

def recommend_movies(movie_title, number_of_recommendations=10):

    # Find movie by title (case-insensitive)
    matches = movies.index[
        movies["title"].str.casefold() ==
        movie_title.strip().casefold()
    ].tolist()

    if not matches:
        print(f"\nMovie '{movie_title}' not found.")
        return pd.DataFrame()

    movie_index = matches[0]

    # Calculate similarity against all movies
    similarity_scores = cosine_similarity(
        tfidf_matrix[movie_index],
        tfidf_matrix
    ).flatten()

    # Sort movie indices by similarity
    similar_indices = similarity_scores.argsort()[::-1]

    # Exclude the selected movie itself
    similar_indices = [
        index for index in similar_indices
        if index != movie_index
    ]

    # Get top recommendations
    top_indices = similar_indices[:number_of_recommendations]

    recommendations = movies.iloc[top_indices][
        ["id", "title", "genres", "vote_average", "popularity"]
    ].copy()

    recommendations["similarity_score"] = [
        similarity_scores[index]
        for index in top_indices
    ]

    return recommendations


# ==========================================
# 6. TEST OUR MODEL
# ==========================================

if __name__ == "__main__":

    print("\n" + "=" * 55)
    print("CINEMATCH MOVIE RECOMMENDATION ENGINE")
    print("=" * 55)

    movie_name = input(
        "\nEnter a movie title: "
    )

    results = recommend_movies(movie_name, 10)

    if not results.empty:

        print("\nRecommended Movies:")
        print("=" * 55)

        for rank, (_, movie) in enumerate(
            results.iterrows(), start=1
        ):
            print(
                f"{rank}. {movie['title']} "
                f"| Similarity: {movie['similarity_score']:.4f} "
                f"| Rating: {movie['vote_average']}"
            )

    print("\nRecommendation process completed!")
