
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import os
import time

import pandas as pd
import requests
from dotenv import load_dotenv


# --------------------------------------------------
# PATHS AND CONFIGURATION
# --------------------------------------------------

ROOT = Path(__file__).resolve().parents[2]

MOVIES_PATH = ROOT / "datasets" / "processed" / "movies_processed.csv"
ENV_PATH = ROOT / "backend" / ".env"
POSTER_DIR = ROOT / "frontend" / "public" / "posters"

API_BASE = "https://api.themoviedb.org/3"
IMAGE_BASE = "https://image.tmdb.org/t/p/w500"

MAX_WORKERS = 6
TIMEOUT = (5, 15)

load_dotenv(ENV_PATH)

TMDB_TOKEN = os.getenv("TMDB_READ_ACCESS_TOKEN")


# --------------------------------------------------
# API SESSION
# --------------------------------------------------

def create_session():
    session = requests.Session()

    session.headers.update({
        "Authorization": f"Bearer {TMDB_TOKEN}",
        "accept": "application/json"
    })

    return session


def validate_token():
    print("Checking TMDB API credentials...")

    try:
        response = requests.get(
            f"{API_BASE}/configuration",
            headers={
                "Authorization": f"Bearer {TMDB_TOKEN}",
                "accept": "application/json"
            },
            timeout=TIMEOUT
        )

        if response.status_code == 401:
            print("ERROR: Invalid TMDB Read Access Token.")
            return False

        response.raise_for_status()

        print("TMDB API authentication successful!\n")
        return True

    except requests.RequestException as error:
        print(f"ERROR: Could not connect to TMDB: {error}")
        return False


# --------------------------------------------------
# FETCH AND DOWNLOAD POSTER
# --------------------------------------------------

def process_movie(movie_id):
    poster_file = POSTER_DIR / f"{movie_id}.jpg"

    # Preserve posters already downloaded
    if poster_file.exists() and poster_file.stat().st_size > 0:
        return movie_id, "existing"

    session = create_session()

    try:
        # Get current movie details from TMDB
        response = session.get(
            f"{API_BASE}/movie/{movie_id}",
            params={"language": "en-US"},
            timeout=TIMEOUT
        )

        if response.status_code == 404:
            return movie_id, "not_found"

        if response.status_code == 429:
            return movie_id, "rate_limited"

        response.raise_for_status()

        data = response.json()
        poster_path = data.get("poster_path")

        if not poster_path:
            return movie_id, "no_poster"

        # Download the current poster
        image_response = session.get(
            IMAGE_BASE + poster_path,
            timeout=TIMEOUT
        )

        if image_response.status_code == 404:
            return movie_id, "image_missing"

        image_response.raise_for_status()

        content_type = image_response.headers.get("Content-Type", "")

        if not content_type.startswith("image/"):
            return movie_id, "invalid_image"

        poster_file.write_bytes(image_response.content)

        return movie_id, "downloaded"

    except requests.RequestException:
        return movie_id, "failed"

    except OSError:
        return movie_id, "failed"

    finally:
        session.close()


# --------------------------------------------------
# MAIN PROGRAM
# --------------------------------------------------

def main():
    print("\n========================================")
    print("       CineMatch TMDB Poster Recovery")
    print("========================================\n")

    if not TMDB_TOKEN:
        print("ERROR: TMDB_READ_ACCESS_TOKEN not found.")
        print(f"Check your environment file: {ENV_PATH}")
        return

    if not MOVIES_PATH.exists():
        print(f"ERROR: Dataset not found: {MOVIES_PATH}")
        return

    POSTER_DIR.mkdir(parents=True, exist_ok=True)

    if not validate_token():
        return

    print("Reading processed movie dataset...")

    movies = pd.read_csv(MOVIES_PATH)

    if "id" not in movies.columns:
        print("ERROR: Movie ID column is missing.")
        return

    movies["id"] = pd.to_numeric(movies["id"], errors="coerce")
    movies = movies.dropna(subset=["id"]).copy()
    movies["id"] = movies["id"].astype(int)

    if "poster_path" not in movies.columns:
        movies["poster_path"] = ""

    # Only process movies without an existing local poster
    tasks = []

    for movie_id in movies["id"].tolist():
        poster_file = POSTER_DIR / f"{movie_id}.jpg"

        if not poster_file.exists() or poster_file.stat().st_size == 0:
            tasks.append(movie_id)

    print(f"Total movies: {len(movies)}")
    print(f"Already available posters: {len(movies) - len(tasks)}")
    print(f"Movies requiring recovery: {len(tasks)}")
    print(f"Concurrent workers: {MAX_WORKERS}\n")

    if not tasks:
        print("All available posters are already downloaded.")
        return

    results = {
        "downloaded": 0,
        "existing": 0,
        "not_found": 0,
        "no_poster": 0,
        "image_missing": 0,
        "failed": 0,
        "invalid_image": 0,
        "rate_limited": 0
    }

    completed = 0
    total = len(tasks)

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {
            executor.submit(process_movie, movie_id): movie_id
            for movie_id in tasks
        }

        for future in as_completed(futures):
            try:
                movie_id, status = future.result()
                results[status] += 1

            except Exception:
                results["failed"] += 1

            completed += 1

            if completed % 25 == 0 or completed == total:
                print(
                    f"Progress: {completed}/{total} | "
                    f"Downloaded: {results['downloaded']} | "
                    f"Failed: {results['failed']} | "
                    f"No poster: {results['no_poster']}"
                )

            # Small pause between progress updates
            if completed % 100 == 0:
                time.sleep(0.2)

    # Update CSV with valid local poster paths
    local_paths = []

    for movie_id in movies["id"]:
        poster_file = POSTER_DIR / f"{int(movie_id)}.jpg"

        if poster_file.exists() and poster_file.stat().st_size > 0:
            local_paths.append(f"/posters/{int(movie_id)}.jpg")
        else:
            local_paths.append("")

    movies["poster_path"] = local_paths
    movies.to_csv(MOVIES_PATH, index=False)

    available = sum(bool(path) for path in local_paths)

    print("\n========================================")
    print("          POSTER RECOVERY REPORT")
    print("========================================")
    print(f"Total movies: {len(movies)}")
    print(f"Downloaded now: {results['downloaded']}")
    print(f"Already existed: {results['existing']}")
    print(f"Movie IDs not found: {results['not_found']}")
    print(f"No poster available: {results['no_poster']}")
    print(f"Image unavailable: {results['image_missing']}")
    print(f"Failed requests: {results['failed']}")
    print(f"Invalid images: {results['invalid_image']}")
    print(f"Rate limited: {results['rate_limited']}")
    print(f"Total local posters: {available}")
    print(f"\nPoster folder: {POSTER_DIR}")
    print("\nCineMatch poster recovery completed!")


if __name__ == "__main__":
    main()
