
import pandas as pd
from pathlib import Path

# Find the project root directory
BASE_DIR = Path(__file__).resolve().parents[2]

# Dataset locations
TMDB_PATH = BASE_DIR / "datasets" / "raw" / "tmdb"
MOVIELENS_PATH = BASE_DIR / "datasets" / "raw" / "movielens"

# Load TMDB datasets
tmdb_movies = pd.read_csv(
    TMDB_PATH / "tmdb_5000_movies.csv"
)

tmdb_credits = pd.read_csv(
    TMDB_PATH / "tmdb_5000_credits.csv"
)

# Load MovieLens datasets
movies = pd.read_csv(
    MOVIELENS_PATH / "movies.csv"
)

ratings = pd.read_csv(
    MOVIELENS_PATH / "ratings.csv"
)

links = pd.read_csv(
    MOVIELENS_PATH / "links.csv"
)

tags = pd.read_csv(
    MOVIELENS_PATH / "tags.csv"
)


def inspect_dataset(name, dataframe):
    print("\n" + "=" * 60)
    print(f"DATASET: {name}")
    print("=" * 60)

    # Dataset dimensions
    print("\nShape (rows, columns):")
    print(dataframe.shape)

    # Column names
    print("\nColumns:")
    print(dataframe.columns.tolist())

    # First five records
    print("\nFirst five records:")
    print(dataframe.head())

    # Data types and non-null counts
    print("\nDataset information:")
    dataframe.info()

    # Missing values
    print("\nMissing values:")
    print(dataframe.isnull().sum())

    # Duplicate rows
    print("\nDuplicate rows:")
    print(dataframe.duplicated().sum())


# Explore all six datasets
datasets = {
    "TMDB Movies": tmdb_movies,
    "TMDB Credits": tmdb_credits,
    "MovieLens Movies": movies,
    "MovieLens Ratings": ratings,
    "MovieLens Links": links,
    "MovieLens Tags": tags
}

for name, dataframe in datasets.items():
    inspect_dataset(name, dataframe)


# Additional MovieLens statistics
print("\n" + "=" * 60)
print("MOVIELENS STATISTICS")
print("=" * 60)

print("Total users:", ratings["userId"].nunique())
print("Total rated movies:", ratings["movieId"].nunique())
print("Total ratings:", len(ratings))

print("\nRating distribution:")
print(ratings["rating"].value_counts().sort_index())

print("\nAverage rating:", ratings["rating"].mean())

# Check duplicate movie IDs
print("\nDuplicate TMDB movie IDs:")
print(tmdb_movies["id"].duplicated().sum())

print("\nDuplicate MovieLens movie IDs:")
print(movies["movieId"].duplicated().sum())

print("\nData exploration completed!")
