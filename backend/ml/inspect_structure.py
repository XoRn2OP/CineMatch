
import pandas as pd
import json
from pathlib import Path

# Project root
BASE_DIR = Path(__file__).resolve().parents[2]

TMDB_PATH = BASE_DIR / "datasets" / "raw" / "tmdb"
MOVIELENS_PATH = BASE_DIR / "datasets" / "raw" / "movielens"

# Load datasets
tmdb_movies = pd.read_csv(
    TMDB_PATH / "tmdb_5000_movies.csv"
)

tmdb_credits = pd.read_csv(
    TMDB_PATH / "tmdb_5000_credits.csv"
)

ml_movies = pd.read_csv(
    MOVIELENS_PATH / "movies.csv"
)

ml_links = pd.read_csv(
    MOVIELENS_PATH / "links.csv"
)


# 1. Inspect important TMDB columns
print("\n========== TMDB COLUMN INSPECTION ==========")

important_columns = [
    "title",
    "genres",
    "keywords",
    "overview",
    "vote_average",
    "popularity"
]

for column in important_columns:
    if column in tmdb_movies.columns:
        print(f"\nColumn: {column}")
        print("Data type:", tmdb_movies[column].dtype)
        print("Sample value:")
        print(tmdb_movies[column].iloc[0])


# 2. Inspect JSON-formatted columns
print("\n========== JSON STRUCTURE ==========")

json_columns = ["genres", "keywords"]

for column in json_columns:
    if column in tmdb_movies.columns:
        sample = tmdb_movies[column].dropna()

        if not sample.empty:
            parsed = json.loads(sample.iloc[0])

            print(f"\n{column}:")
            print(parsed)


# 3. Inspect cast and crew
print("\n========== CAST AND CREW ==========")

for column in ["cast", "crew"]:
    if column in tmdb_credits.columns:
        print(f"\nColumn: {column}")
        print(tmdb_credits[column].iloc[0][:500])


# 4. Inspect MovieLens
print("\n========== MOVIELENS INSPECTION ==========")

print("\nMovieLens movies:")
print(ml_movies.head())

print("\nMovieLens links:")
print(ml_links.head())


# 5. Check TMDB ID matching
print("\n========== DATASET ID MATCHING ==========")

tmdb_ids = pd.to_numeric(
    tmdb_movies["id"], errors="coerce"
).dropna().astype("int64")

movielens_tmdb_ids = pd.to_numeric(
    ml_links["tmdbId"], errors="coerce"
).dropna().astype("int64")

matched_ids = set(tmdb_ids) & set(movielens_tmdb_ids)

print("Total TMDB movies:", len(tmdb_ids))
print("MovieLens records with TMDB IDs:", len(movielens_tmdb_ids))
print("Matching TMDB IDs:", len(matched_ids))

print("\nInspection completed!")
