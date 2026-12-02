
import { useRef, useState } from "react";
import { Link } from "react-router-dom";
import "./MovieCarousel.css";
import getPosterUrl from "../services/posters";

function CarouselPoster({ movie }) {
  const [imageFailed, setImageFailed] = useState(false);

  const poster = getPosterUrl(movie?.poster_path);

  return (
    <div className="cinema-carousel-poster">
      {poster && !imageFailed ? (
        <img
          src={poster}
          alt={`${movie.title} poster`}
          loading="lazy"
          onError={() => setImageFailed(true)}
        />
      ) : (
        <div className="cinema-carousel-placeholder">
          <span>CM</span>
          <small>{movie.title}</small>
        </div>
      )}

      <div className="cinema-carousel-overlay">
        <span>DISCOVER FILM ↗</span>
      </div>

      <span className="cinema-carousel-number">
        {String(movie.position).padStart(2, "0")}
      </span>
    </div>
  );
}

export default function MovieCarousel({ movies = [] }) {
  const trackRef = useRef(null);
  const [canScrollLeft, setCanScrollLeft] = useState(false);
  const [canScrollRight, setCanScrollRight] = useState(true);

  const updateButtons = () => {
    const track = trackRef.current;
    if (!track) return;

    setCanScrollLeft(track.scrollLeft > 5);

    setCanScrollRight(
      track.scrollLeft + track.clientWidth < track.scrollWidth - 5
    );
  };

  const scroll = (direction) => {
    const track = trackRef.current;
    if (!track) return;

    track.scrollBy({
      left: direction * track.clientWidth * 0.75,
      behavior: "smooth"
    });

    window.setTimeout(updateButtons, 450);
  };

  if (!movies.length) return null;

  return (
    <section className="cinema-carousel">
      <div className="cinema-carousel-controls">
        <span>EXPLORE THE COLLECTION</span>

        <div>
          <button
            type="button"
            aria-label="Scroll movies left"
            onClick={() => scroll(-1)}
            disabled={!canScrollLeft}
          >
            ←
          </button>

          <button
            type="button"
            aria-label="Scroll movies right"
            onClick={() => scroll(1)}
            disabled={!canScrollRight}
          >
            →
          </button>
        </div>
      </div>

      <div
        className="cinema-carousel-track"
        ref={trackRef}
        onScroll={updateButtons}
      >
        {movies.map((movie, index) => (
          <article
            className="cinema-carousel-card"
            key={movie.id}
          >
            <Link
              to={`/movie/${movie.id}`}
              className="cinema-carousel-link"
            >
              <CarouselPoster
                movie={{ ...movie, position: index + 1 }}
              />

              <div className="cinema-carousel-info">
                <div className="cinema-carousel-title-row">
                  <h3>{movie.title}</h3>
                  <span>★ {movie.vote_average || "N/A"}</span>
                </div>

                <p>{movie.genres || "Discover this film"}</p>
              </div>
            </Link>
          </article>
        ))}
      </div>

      <div className="cinema-carousel-progress">
        <span />
      </div>
    </section>
  );
}
