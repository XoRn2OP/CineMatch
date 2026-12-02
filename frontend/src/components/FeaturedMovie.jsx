
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import "./FeaturedMovie.css";
import getPosterUrl from "../services/posters";

export default function FeaturedMovie({ movies = [] }) {
  const [selectedIndex, setSelectedIndex] = useState(null);
  const [imageFailed, setImageFailed] = useState(false);

  useEffect(() => {
    if (movies.length > 0 && selectedIndex === null) {
      setSelectedIndex(
        Math.floor(Math.random() * movies.length)
      );
    }
  }, [movies, selectedIndex]);

  if (!movies.length || selectedIndex === null) {
    return null;
  }

  const movie = movies[selectedIndex];

  const changeMovie = () => {
    if (movies.length <= 1) return;

    let nextIndex = selectedIndex;

    while (nextIndex === selectedIndex) {
      nextIndex = Math.floor(Math.random() * movies.length);
    }

    setImageFailed(false);
    setSelectedIndex(nextIndex);
  };

  const poster = getPosterUrl(movie.poster_path);

  const year = movie.release_date
    ? movie.release_date.substring(0, 4)
    : null;

  return (
    <section className="featured-movie-section">

      <div className="featured-movie-content">

        <div className="featured-movie-label">
          <span className="featured-pulse" />
          CINEMATCH SPOTLIGHT
        </div>

        <p className="section-kicker">
          A FILM WORTH DISCOVERING
        </p>

        <h2 key={movie.id} className="featured-movie-title">
          {movie.title}
        </h2>

        <div className="featured-movie-meta">
          {year && <span>{year}</span>}

          {movie.vote_average > 0 && (
            <span className="featured-rating">
              ★ {Number(movie.vote_average).toFixed(1)}
            </span>
          )}

          {movie.genres && (
            <span>{movie.genres}</span>
          )}
        </div>

        <p className="featured-movie-overview">
          {movie.overview ||
            "Discover this story and see where it takes you."}
        </p>

        <div className="featured-movie-actions">

          <Link
            to={`/movie/${movie.id}`}
            className="primary-link-button"
          >
            Discover this film ↗
          </Link>

          <button
            type="button"
            className="featured-another-button"
            onClick={changeMovie}
            disabled={movies.length <= 1}
          >
            <span>⟳</span>
            Discover another
          </button>

        </div>

        <div className="featured-movie-index">
          FILM {String(selectedIndex + 1).padStart(2, "0")}
          <span />
          FROM THE CINEMATCH COLLECTION
        </div>

      </div>

      <Link
        to={`/movie/${movie.id}`}
        className="featured-movie-visual"
        aria-label={`Discover ${movie.title}`}
      >

        <div className="featured-poster-glow" />

        <div className="featured-poster-frame">

          {poster && !imageFailed ? (
            <img
              key={movie.id}
              src={poster}
              alt={`${movie.title} poster`}
              onError={() => setImageFailed(true)}
            />
          ) : (
            <div className="featured-poster-placeholder">
              <span>CM</span>
              <small>{movie.title}</small>
            </div>
          )}

        </div>

        <div className="featured-poster-caption">
          <span>SELECTED FOR YOU</span>
          <span>✳</span>
        </div>

      </Link>

    </section>
  );
}
