
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix
from sklearn.metrics.pairwise import cosine_similarity


# Project paths
ROOT = Path(__file__).resolve().parents[2]

MOVIES_PATH = ROOT / "datasets" / "raw" / "movielens" / "movies.csv"
RATINGS_PATH = ROOT / "datasets" / "raw" / "movielens" / "ratings.csv"


# Load datasets
movies = pd.read_csv(MOVIES_PATH)
ratings = pd.read_csv(RATINGS_PATH)

# Keep valid and unique ratings
ratings = ratings.dropna(subset=["userId", "movieId", "rating"])
ratings = ratings.drop_duplicates(
    subset=["userId", "movieId"],
    keep="last"
)

# Split each user's ratings:
# 80% training data, 20% testing data
test_ratings = ratings.groupby(
    "userId", group_keys=False
).sample(frac=0.2, random_state=42)

train_ratings = ratings.drop(test_ratings.index)

print("Training ratings:", len(train_ratings))
print("Testing ratings:", len(test_ratings))


# Create movie and user index mappings
movie_ids = movies["movieId"].drop_duplicates().tolist()
user_ids = ratings["userId"].drop_duplicates().tolist()

movie_to_index = {
    movie_id: index
    for index, movie_id in enumerate(movie_ids)
}

user_to_index = {
    user_id: index
    for index, user_id in enumerate(user_ids)
}


# Build the training matrix.
# Rows = movies, columns = users
train_data = train_ratings[
    train_ratings["movieId"].isin(movie_to_index)
].copy()

row_indices = train_data["movieId"].map(movie_to_index).to_numpy()
column_indices = train_data["userId"].map(user_to_index).to_numpy()
values = train_data["rating"].to_numpy(dtype=float)

user_item_matrix = csr_matrix(
    (values, (row_indices, column_indices)),
    shape=(len(movie_ids), len(user_ids))
)


# Store each user's training ratings and test-liked movies
train_by_user = {
    user_id: group
    for user_id, group in train_ratings.groupby("userId")
}

test_relevant = (
    test_ratings[test_ratings["rating"] >= 4.0]
    .groupby("userId")["movieId"]
    .apply(set)
    .to_dict()
)


# Evaluate top-10 recommendations
K = 10
precision_scores = []
recall_scores = []
evaluated_users = 0

for user_id, relevant_movies in test_relevant.items():

    if user_id not in train_by_user:
        continue

    user_train = train_by_user[user_id]
    user_index = user_to_index[user_id]

    # Movies the user liked in the training data
    liked = user_train[user_train["rating"] >= 4.0]

    if liked.empty:
        continue

    liked_indices = liked["movieId"].map(movie_to_index).dropna().astype(int).to_numpy()
    liked_ratings = liked["rating"].to_numpy(dtype=float)

    if len(liked_indices) == 0:
        continue

    # Calculate similarity between all movies and liked movies
    similarities = cosine_similarity(
        user_item_matrix,
        user_item_matrix[liked_indices]
    )

    weights = liked_ratings - 3.5

    numerator = similarities @ weights
    denominator = similarities.sum(axis=1)

    scores = np.divide(
        numerator,
        denominator,
        out=np.zeros_like(numerator),
        where=denominator != 0
    )

    # Exclude movies already rated by this user
    rated_movie_ids = set(user_train["movieId"])

    for movie_id in rated_movie_ids:
        if movie_id in movie_to_index:
            scores[movie_to_index[movie_id]] = -np.inf

    # Get the top K movie recommendations
    top_indices = np.argsort(scores)[::-1][:K]

    recommended_movie_ids = {
        movie_ids[index]
        for index in top_indices
        if np.isfinite(scores[index])
    }

    # Compare recommendations with held-out liked movies
    hits = len(recommended_movie_ids & relevant_movies)

    precision = hits / K
    recall = hits / len(relevant_movies)

    precision_scores.append(precision)
    recall_scores.append(recall)

    evaluated_users += 1


# Display final evaluation
if evaluated_users == 0:
    print("No users could be evaluated. Check the dataset.")
else:
    print("\n===== CineMatch Evaluation =====")
    print("Evaluated users:", evaluated_users)
    print(f"Precision@{K}: {np.mean(precision_scores):.4f}")
    print(f"Recall@{K}:    {np.mean(recall_scores):.4f}")
