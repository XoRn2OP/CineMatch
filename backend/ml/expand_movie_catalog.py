
import os
import time
import shutil
from datetime import datetime
from pathlib import Path

import pandas as pd
import requests
from dotenv import load_dotenv


# --------------------------------------------------
# PATHS AND SETTINGS
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / "backend" / ".env"

PROCESSED_FILE = (
    PROJECT_ROOT / "datasets" / "processed" / "movies_processed.csv"
)

RAW_DIR = PROJECT_ROOT / "datasets" / "raw" / "tmdb"
BACKUP_DIR = PROJECT_ROOT / "datasets" / "processed" / "backups"

DISCOVER_FILE = RAW_DIR / "tmdb_discover_expansion.csv"

TARGET_MOVIES = 10000
MAX_PAGES = 500
REQUEST_DELAY = 0.15

API_BASE = "https://api.themoviedb.org/3"


# --------------------------------------------------
# LOAD CONFIGURATION
# --------------------------------------------------

load_dotenv(ENV_FILE)

TOKEN = os.getenv("TMDB_READ_ACCESS_TOKEN")

if not TOKEN:
    raise SystemExit(
        "ERROR: TMDB_READ_ACCESS_TOKEN was not found in backend/.env"
    )

if not PROCESSED_FILE.exists():
    raise SystemExit(
        f"ERROR: Processed dataset not found: {PROCESSED_FILE}"
    )

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "accept": "application/json",
}


# --------------------------------------------------
# API REQUEST FUNCTION
# --------------------------------------------------

session = requests.Session()
session.headers.update(HEADERS)


def tmdb_get(endpoint, params=None):
    url = f"{API_BASE}/{endpoint}"

    for attempt in range(5):
        try:
            response = session.get(
                url,
                params=params,
                timeout=30
            )

            if response.status_code == 429:
                wait_time = int(
                    response.headers.get("Retry-After", 5)
                )
                print(f"Rate limited. Waiting {wait_time} seconds...")
                time.sleep(wait_time)
                continue

            response.raise_for_status()
            return response.json()

        except requests.RequestException as error:
            if attempt == 4:
                raise RuntimeError(
                    f"TMDB request failed: {error}"
                ) from error

            wait_time = 2 ** attempt
            print(f"Request error. Retrying in {wait_time} seconds...")
            time.sleep(wait_time)

    raise RuntimeError("TMDB request failed after multiple attempts.")


# --------------------------------------------------
# LOAD EXISTING DATASET
# --------------------------------------------------

print("\nLoading existing CineMatch catalogue...")

existing_df = pd.read_csv(PROCESSED_FILE)

if "id" not in existing_df.columns:
    raise SystemExit("ERROR: Existing dataset has no 'id' column.")

existing_df["id"] = pd.to_numeric(
    existing_df["id"], errors="coerce"
)

existing_df = existing_df.dropna(subset=["id"]).copy()
existing_df["id"] = existing_df["id"].astype(int)

existing_ids = set(existing_df["id"].tolist())

print(f"Existing movies: {len(existing_df)}")


# --------------------------------------------------
# GET GENRE NAMES
# --------------------------------------------------

print("\nFetching TMDB genre list...")

genre_data = tmdb_get(
    "genre/movie/list",
    {"language": "en"}
)

genre_map = {
    genre["id"]: genre["name"]
    for genre in genre_data.get("genres", [])
}

print(f"Genres loaded: {len(genre_map)}")


# --------------------------------------------------
# DISCOVER MOVIES
# --------------------------------------------------

print("\nStarting TMDB movie discovery...")
print(f"Target discovery records: {TARGET_MOVIES}")
print("Sorting by popularity.\n")

discovered = []
total_pages = None

for page in range(1, MAX_PAGES + 1):

    params = {
        "language": "en-US",
        "sort_by": "popularity.desc",
        "include_adult": "false",
        "include_video": "false",
        "vote_count.gte": 10,
        "page": page,
    }

    data = tmdb_get("discover/movie", params)

    results = data.get("results", [])

    if total_pages is None:
        total_pages = min(
            int(data.get("total_pages", 1)),
            MAX_PAGES
        )
        print(f"TMDB reports {data.get('total_results', 0)} matching movies.")
        print(f"Pages available to this script: {total_pages}\n")

    discovered.extend(results)

    print(
        f"Page {page}/{total_pages} | "
        f"Records collected: {len(discovered)}"
    )

    # Save a recovery copy periodically.
    if page % 25 == 0:
        pd.DataFrame(discovered).to_csv(
            DISCOVER_FILE,
            index=False
        )
        print("Checkpoint saved.")

    if len(discovered) >= TARGET_MOVIES:
        break

    if page >= total_pages:
        break

    time.sleep(REQUEST_DELAY)


# Save all discovered TMDB records.
discover_df = pd.DataFrame(discovered)

if discover_df.empty:
    raise SystemExit("ERROR: TMDB returned no movies.")

discover_df = discover_df.drop_duplicates(
    subset=["id"]
)

discover_df.to_csv(
    DISCOVER_FILE,
    index=False
)

print(f"\nUnique TMDB discovery records: {len(discover_df)}")


# --------------------------------------------------
# CONVERT TMDB DATA TO CINEMATCH FORMAT
# --------------------------------------------------

print("\nPreparing new movie records...")

new_rows = []

for _, movie in discover_df.iterrows():

    movie_id = movie.get("id")

    if pd.isna(movie_id):
        continue

    movie_id = int(movie_id)

    # Do not duplicate existing movies.
    if movie_id in existing_ids:
        continue

    title = movie.get("title") or movie.get("original_title") or ""

    overview = movie.get("overview") or ""

    genre_ids = movie.get("genre_ids") or []

    if not isinstance(genre_ids, list):
        genre_ids = []

    genres = " ".join(
        genre_map.get(genre_id, "")
        for genre_id in genre_ids
        if genre_map.get(genre_id)
    )

    combined_features = " ".join(
        str(value)
        for value in [title, overview, genres]
        if value
    )

    release_date = movie.get("release_date") or ""

    row = {
        "id": movie_id,
        "title": title,
        "overview": overview,
        "genres": genres,
        "keywords": "",
        "cast": "",
        "director": "",
        "release_date": release_date,
        "runtime": None,
        "tagline": "",
        "original_language": movie.get("original_language", ""),
        "vote_average": movie.get("vote_average", 0),
        "vote_count": movie.get("vote_count", 0),
        "popularity": movie.get("popularity", 0),
        # New movies will receive local posters in a later step.
        "poster_path": "",
        "backdrop_path": "",
        "combined_features": combined_features,
    }

    new_rows.append(row)


new_df = pd.DataFrame(new_rows)

if new_df.empty:
    print("\nNo new movies found. Your existing dataset is unchanged.")
    raise SystemExit(0)

print(f"New movies to add: {len(new_df)}")


# --------------------------------------------------
# MERGE WITH EXISTING DATASET
# --------------------------------------------------

# Keep every original column and add any missing columns.
all_columns = list(existing_df.columns)

for column in new_df.columns:
    if column not in all_columns:
        all_columns.append(column)

existing_df = existing_df.reindex(columns=all_columns)
new_df = new_df.reindex(columns=all_columns)

expanded_df = pd.concat(
    [existing_df, new_df],
    ignore_index=True
)

expanded_df = expanded_df.drop_duplicates(
    subset=["id"],
    keep="first"
)

expanded_df["id"] = pd.to_numeric(
    expanded_df["id"], errors="coerce"
)

expanded_df = expanded_df.dropna(subset=["id"])
expanded_df["id"] = expanded_df["id"].astype(int)

expanded_df = expanded_df.sort_values(
    by="popularity",
    ascending=False,
    na_position="last"
).reset_index(drop=True)


# --------------------------------------------------
# BACKUP ORIGINAL DATASET
# --------------------------------------------------

BACKUP_DIR.mkdir(
    parents=True,
    exist_ok=True
)

timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

backup_file = (
    BACKUP_DIR /
    f"movies_processed_before_expansion_{timestamp}.csv"
)

shutil.copy2(
    PROCESSED_FILE,
    backup_file
)

print(f"\nOriginal dataset backed up to:\n{backup_file}")


# --------------------------------------------------
# SAVE EXPANDED DATASET
# --------------------------------------------------

expanded_df.to_csv(
    PROCESSED_FILE,
    index=False
)

print("\n" + "=" * 55)
print("CINEMATCH CATALOGUE EXPANSION COMPLETED")
print("=" * 55)

print(f"Original movies: {len(existing_df)}")
print(f"New movies added: {len(new_df)}")
print(f"Expanded catalogue: {len(expanded_df)}")

print(f"\nProcessed dataset:\n{PROCESSED_FILE}")
print(f"Raw discovery backup:\n{DISCOVER_FILE}")
print(f"Original dataset backup:\n{backup_file}")

print("\nImportant:")
print("- Existing local poster paths were preserved.")
print("- New movies currently have blank local poster paths.")
print("- New movies have basic metadata, not cast or director credits.")
print("- Retrain the recommendation model after checking this dataset.")
