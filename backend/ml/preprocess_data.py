
from pathlib import Path
import ast
import json

import pandas as pd


# ==========================================
# 1. PROJECT PATHS
# ==========================================

ROOT = Path(__file__).resolve().parents[2]

TMDB_MOVIES_PATH = (
    ROOT / "datasets/raw/tmdb/tmdb_5000_movies.csv"
)

TMDB_CREDITS_PATH = (
    ROOT / "datasets/raw/tmdb/tmdb_5000_credits.csv"
)

MOVIELENS_RATINGS_PATH = (
    ROOT / "datasets/raw/movielens/ratings.csv"
)

MOVIELENS_LINKS_PATH = (
    ROOT / "datasets/raw/movielens/links.csv"
)

OUTPUT_DIR = ROOT / "datasets/processed"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. HELPER FUNCTIONS
# ==========================================

def parse_json(value):
    """Convert JSON-like CSV values into Python objects."""

    if pd.isna(value) or value == "":
        return []

    try:
        return json.loads(value)
    except (json.JSONDecodeError, TypeError):
        try:
            return ast.literal_eval(value)
        except (ValueError, SyntaxError):
            return []


def extract_names(value):
    """Extract names from TMDB JSON columns."""

    data = parse_json(value)

    if not isinstance(data, list):
        return []

    return [
        item.get("name", "")
        for item in data
        if isinstance(item, dict) and item.get("name")
    ]


def extract_cast(value, limit=5):
    """Extract top cast members."""

    data = parse_json(value)

    if not isinstance(data, list):
        return []

    return [
        item.get("name", "")
        for item in data[:limit]
        if isinstance(item, dict) and item.get("name")
    ]


def extract_director(value):
    """Extract director names from crew data."""

    data = parse_json(value)

    if not isinstance(data, list):
        return []

    return [
        item.get("name", "")
        for item in data
        if isinstance(item, dict)
        and item.get("job") == "Director"
        and item.get("name")
    ]


def combine_features(row):
    """Combine movie information for content-based recommendations."""

    features = [
        row["genres"],
        row["keywords"],
        row["cast"],
        row["director"],
        row["overview"]
    ]

    return " ".join(
        str(value) for value in features if pd.notna(value)
    )


# ==========================================
# 3. LOAD DATASETS
# ==========================================

print("\nLoading datasets...")

movies = pd.read_csv(TMDB_MOVIES_PATH)
credits = pd.read_csv(TMDB_CREDITS_PATH)

ratings = pd.read_csv(MOVIELENS_RATINGS_PATH)
links = pd.read_csv(MOVIELENS_LINKS_PATH)

print("TMDB movies:", len(movies))
print("TMDB credits:", len(credits))
print("MovieLens ratings:", len(ratings))
print("MovieLens links:", len(links))


# ==========================================
# 4. VALIDATE REQUIRED COLUMNS
# ==========================================

required_movie_columns = [
    "id",
    "title",
    "genres",
    "keywords",
    "overview",
    "release_date",
    "runtime",
    "vote_average",
    "vote_count",
    "popularity",
    "original_language",
    "tagline"
]

required_credit_columns = [
    "movie_id",
    "cast",
    "crew"
]

for column in required_movie_columns:
    if column not in movies.columns:
        raise ValueError(
            f"Missing TMDB movie column: {column}"
        )

for column in required_credit_columns:
    if column not in credits.columns:
        raise ValueError(
            f"Missing TMDB credit column: {column}"
        )


# ==========================================
# 5. EXTRACT MOVIE INFORMATION
# ==========================================

print("\nProcessing movie information...")

movies["genres"] = movies["genres"].apply(
    lambda x: ", ".join(extract_names(x))
)

movies["keywords"] = movies["keywords"].apply(
    lambda x: " ".join(extract_names(x))
)

credits["cast"] = credits["cast"].apply(
    lambda x: " ".join(extract_cast(x))
)

credits["director"] = credits["crew"].apply(
    lambda x: " ".join(extract_director(x))
)


# ==========================================
# 6. MERGE MOVIES AND CREDITS
# ==========================================

print("\nMerging movie and credit information...")

movies["id"] = pd.to_numeric(
    movies["id"], errors="coerce"
)

credits["movie_id"] = pd.to_numeric(
    credits["movie_id"], errors="coerce"
)

movies = movies.dropna(subset=["id"])
credits = credits.dropna(subset=["movie_id"])

movies["id"] = movies["id"].astype(int)
credits["movie_id"] = credits["movie_id"].astype(int)

movies = movies.merge(
    credits[["movie_id", "cast", "director"]],
    left_on="id",
    right_on="movie_id",
    how="left"
)


# ==========================================
# 7. CLEAN MISSING VALUES
# ==========================================

text_columns = [
    "title",
    "genres",
    "keywords",
    "overview",
    "release_date",
    "original_language",
    "tagline",
    "cast",
    "director"
]

for column in text_columns:
    movies[column] = movies[column].fillna("")

numeric_columns = [
    "runtime",
    "vote_average",
    "vote_count",
    "popularity"
]

for column in numeric_columns:
    movies[column] = pd.to_numeric(
        movies[column], errors="coerce"
    )


# ==========================================
# 8. POSTER AND BACKDROP FIELDS
# ==========================================

# The standard TMDB 5000 dataset does not
# provide poster_path or backdrop_path.
# Preserve these columns if another source
# has already supplied them.

for column in ["poster_path", "backdrop_path"]:
    if column not in movies.columns:
        movies[column] = ""


# ==========================================
# 9. CREATE RECOMMENDATION FEATURES
# ==========================================

print("\nCreating recommendation features...")

movies["combined_features"] = movies.apply(
    combine_features,
    axis=1
)


# ==========================================
# 10. SELECT FINAL MOVIE COLUMNS
# ==========================================

final_columns = [
    "id",
    "title",
    "overview",
    "genres",
    "keywords",
    "cast",
    "director",
    "release_date",
    "runtime",
    "tagline",
    "original_language",
    "vote_average",
    "vote_count",
    "popularity",
    "poster_path",
    "backdrop_path",
    "combined_features"
]

processed_movies = movies[final_columns].copy()

processed_movies = processed_movies.drop_duplicates(
    subset=["id"]
)

processed_movies = processed_movies.sort_values(
    by="popularity",
    ascending=False
)


# ==========================================
# 11. MAP MOVIELENS RATINGS TO TMDB IDS
# ==========================================

print("\nMapping MovieLens ratings...")

ratings["movieId"] = pd.to_numeric(
    ratings["movieId"], errors="coerce"
)

links["movieId"] = pd.to_numeric(
    links["movieId"], errors="coerce"
)

links["tmdbId"] = pd.to_numeric(
    links["tmdbId"], errors="coerce"
)

ratings = ratings.dropna(
    subset=["movieId", "userId", "rating"]
)

links = links.dropna(
    subset=["movieId", "tmdbId"]
)

ratings["movieId"] = ratings["movieId"].astype(int)
links["movieId"] = links["movieId"].astype(int)
links["tmdbId"] = links["tmdbId"].astype(int)

ratings_mapped = ratings.merge(
    links[["movieId", "tmdbId"]],
    on="movieId",
    how="inner"
)

ratings_mapped = ratings_mapped.rename(
    columns={"tmdbId": "tmdb_id"}
)


# ==========================================
# 12. SAVE PROCESSED DATASETS
# ==========================================

movies_output = OUTPUT_DIR / "movies_processed.csv"
ratings_output = OUTPUT_DIR / "ratings_mapped.csv"

processed_movies.to_csv(
    movies_output,
    index=False
)

ratings_mapped.to_csv(
    ratings_output,
    index=False
)


# ==========================================
# 13. DISPLAY FINAL REPORT
# ==========================================

print("\n====================================")
print("       CINEMATCH DATA REPORT")
print("====================================")

print("Processed movies:", len(processed_movies))
print("Mapped ratings:", len(ratings_mapped))

print("\nAvailable movie columns:")

for column in final_columns:
    print("-", column)

print("\nPoster paths available:",
      (processed_movies["poster_path"] != "").sum())

print("Backdrop paths available:",
      (processed_movies["backdrop_path"] != "").sum())

print("\nSample processed movies:")

print(
    processed_movies[
        ["id", "title", "genres", "release_date"]
    ].head(5).to_string(index=False)
)

print("\nSaved files:")
print(movies_output)
print(ratings_output)

print("\nCineMatch preprocessing completed successfully!")
