
import time
from pathlib import Path

import pandas as pd
import requests


# --------------------------------------------------
# PATHS
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]

PROCESSED_FILE = (
    ROOT / "datasets" / "processed" / "movies_processed.csv"
)

DISCOVER_FILE = (
    ROOT / "datasets" / "raw" / "tmdb" / "tmdb_discover_expansion.csv"
)

POSTER_DIR = ROOT / "frontend" / "public" / "posters"

IMAGE_BASE = "https://image.tmdb.org/t/p/w500"

POSTER_DIR.mkdir(parents=True, exist_ok=True)


# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------

print("Loading CineMatch catalogue...")

movies = pd.read_csv(PROCESSED_FILE)
discovered = pd.read_csv(DISCOVER_FILE)

movies["id"] = pd.to_numeric(movies["id"], errors="coerce")
discovered["id"] = pd.to_numeric(
    discovered["id"], errors="coerce"
)

movies = movies.dropna(subset=["id"]).copy()
discovered = discovered.dropna(subset=["id"]).copy()

movies["id"] = movies["id"].astype(int)
discovered["id"] = discovered["id"].astype(int)

# Map each TMDB movie ID to its original poster path.
poster_map = (
    discovered.drop_duplicates("id")
    .set_index("id")["poster_path"]
    .to_dict()
)


# --------------------------------------------------
# DOWNLOAD MISSING POSTERS
# --------------------------------------------------

session = requests.Session()

downloaded = 0
already_present = 0
no_poster = 0
failed = 0

print("\nDownloading posters for new movies...\n")

for index, row in movies.iterrows():

    movie_id = int(row["id"])

    poster_file = POSTER_DIR / f"{movie_id}.jpg"

    # Preserve existing local poster files.
    if poster_file.exists() and poster_file.stat().st_size > 0:
        movies.at[index, "poster_path"] = f"/posters/{movie_id}.jpg"
        already_present += 1
        continue

    # Only use TMDB poster paths for newly discovered movies.
    tmdb_poster = poster_map.get(movie_id)

    if not isinstance(tmdb_poster, str) or not tmdb_poster.strip():
        no_poster += 1
        continue

    image_url = IMAGE_BASE + tmdb_poster

    try:
        response = session.get(image_url, timeout=20)
        response.raise_for_status()

        content_type = response.headers.get("Content-Type", "")

        if not content_type.startswith("image/"):
            failed += 1
            continue

        with open(poster_file, "wb") as image_file:
            image_file.write(response.content)

        movies.at[index, "poster_path"] = f"/posters/{movie_id}.jpg"
        downloaded += 1

    except requests.RequestException:
        failed += 1

    if downloaded > 0 and downloaded % 100 == 0:
        print(f"Downloaded {downloaded} new posters...")

    time.sleep(0.03)


# --------------------------------------------------
# SAVE UPDATED CATALOGUE
# --------------------------------------------------

movies.to_csv(PROCESSED_FILE, index=False)


# --------------------------------------------------
# REPORT
# --------------------------------------------------

print("\n" + "=" * 50)
print("CINEMATCH POSTER DOWNLOAD COMPLETED")
print("=" * 50)

print(f"New posters downloaded: {downloaded}")
print(f"Existing posters preserved: {already_present}")
print(f"Movies without poster: {no_poster}")
print(f"Failed downloads: {failed}")

print(
    "\nMovies with local posters:",
    int(movies["poster_path"].fillna("").str.startswith("/posters/").sum())
)

print(f"\nPoster folder: {POSTER_DIR}")
print(f"Updated catalogue: {PROCESSED_FILE}")
