import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";
import getPosterUrl from "../services/posters";
import "./MovieAutocomplete.css";

const getYear = (movie) => {
  const date = movie?.release_date || movie?.releaseDate || "";
  return date ? String(date).slice(0, 4) : "Release year unavailable";
};

const getGenres = (movie) => {
  const genres = movie?.genres;
  if (Array.isArray(genres)) {
    return genres.map((genre) => typeof genre === "string" ? genre : genre?.name)
      .filter(Boolean).slice(0, 2).join(" · ") || "Genre unavailable";
  }
  return String(genres || movie?.genre || "Genre unavailable");
};

export default function MovieAutocomplete({
  value, onChange, onSearch, placeholder = "Search any movie...",
  showSearchButton = false, searchButtonLabel = "Discover ↗", className = ""
}) {
  const navigate = useNavigate();
  const controlled = value !== undefined;
  const [localValue, setLocalValue] = useState("");
  const query = controlled ? value : localValue;
  const [movies, setMovies] = useState([]);
  const [activeIndex, setActiveIndex] = useState(-1);
  const [loading, setLoading] = useState(false);
  const [open, setOpen] = useState(false);
  const [requestError, setRequestError] = useState("");
  const rootRef = useRef(null);
  const requestId = useRef(0);

  const updateQuery = (nextValue) => {
    if (controlled) onChange?.(nextValue);
    else setLocalValue(nextValue);
    setActiveIndex(-1);
    setRequestError("");
    setOpen(nextValue.trim().length >= 2);
  };

  useEffect(() => {
    const term = String(query || "").trim();
    if (term.length < 2) {
      setMovies([]);
      setOpen(false);
      setLoading(false);
      setRequestError("");
      return undefined;
    }

    const currentRequest = ++requestId.current;
    const timer = window.setTimeout(async () => {
      setLoading(true);
      setRequestError("");
      setOpen(true);
      try {
        const response = await api.get("/api/movies/search", { params: { q: term } });
        if (currentRequest !== requestId.current) return;
        setMovies((response.data?.movies || []).slice(0, 6));
        setOpen(true);
      } catch (error) {
        if (currentRequest !== requestId.current) return;
        console.error("Autocomplete search failed:", error);
        setMovies([]);
        setRequestError("Suggestions are temporarily unavailable.");
        setOpen(true);
      } finally {
        if (currentRequest === requestId.current) setLoading(false);
      }
    }, 250);

    return () => window.clearTimeout(timer);
  }, [query]);

  useEffect(() => {
    const handleOutsidePointer = (event) => {
      if (!rootRef.current?.contains(event.target)) {
        setOpen(false);
        setActiveIndex(-1);
      }
    };
    document.addEventListener("pointerdown", handleOutsidePointer);
    return () => document.removeEventListener("pointerdown", handleOutsidePointer);
  }, []);

  const chooseMovie = (movie) => {
    setOpen(false);
    navigate(`/movie/${movie.id}`);
  };

  const submitSearch = () => {
    const term = String(query || "").trim();
    if (!term) return;
    setOpen(false);
    onSearch?.(term);
  };

  const handleKeyDown = (event) => {
    if (event.key === "ArrowDown" && movies.length > 0) {
      event.preventDefault();
      setOpen(true);
      setActiveIndex((index) => (index + 1) % movies.length);
    } else if (event.key === "ArrowUp" && movies.length > 0) {
      event.preventDefault();
      setOpen(true);
      setActiveIndex((index) => index <= 0 ? movies.length - 1 : index - 1);
    } else if (event.key === "Enter" && open && activeIndex >= 0) {
      event.preventDefault();
      chooseMovie(movies[activeIndex]);
    } else if (event.key === "Escape") {
      setOpen(false);
      setActiveIndex(-1);
    } else if (event.key === "Enter" && showSearchButton) {
      event.preventDefault();
      submitSearch();
    }
  };

  return (
    <div className={`movie-autocomplete ${className}`} ref={rootRef}>
      <div className="movie-autocomplete-control">
        <input
          type="search"
          value={query || ""}
          onChange={(event) => updateQuery(event.target.value)}
          onFocus={() => {
            if (String(query || "").trim().length >= 2) setOpen(true);
          }}
          onKeyDown={handleKeyDown}
          placeholder={placeholder}
          aria-label="Search movies"
          aria-autocomplete="list"
          aria-expanded={open}
          aria-controls="cinematch-autocomplete-list"
          role="combobox"
        />
        {showSearchButton && (
          <button
            type="button"
            className="movie-autocomplete-submit"
            onClick={submitSearch}
            disabled={!String(query || "").trim()}
          >
            {searchButtonLabel}
          </button>
        )}
      </div>

      {open && String(query || "").trim().length >= 2 && (
        <div className="movie-autocomplete-menu" id="cinematch-autocomplete-list" role="listbox">
          {loading ? (
            <div className="movie-autocomplete-status">
              <span className="movie-autocomplete-spinner" />
              Finding matching films...
            </div>
          ) : requestError ? (
            <div className="movie-autocomplete-status">{requestError}</div>
          ) : movies.length > 0 ? (
            movies.map((movie, index) => {
              const posterUrl = getPosterUrl(movie?.poster_path);
              return (
                <button
                  type="button"
                  className={`movie-autocomplete-option ${index === activeIndex ? "is-active" : ""}`}
                  key={movie.id}
                  role="option"
                  aria-selected={index === activeIndex}
                  onMouseEnter={() => setActiveIndex(index)}
                  onClick={() => chooseMovie(movie)}
                >
                  <span className="movie-autocomplete-poster">
                    {posterUrl ? (
                      <img
                        src={posterUrl}
                        alt=""
                        loading="lazy"
                        onError={(event) => {
                          event.currentTarget.style.display = "none";
                          const fallback = event.currentTarget.nextElementSibling;
                          if (fallback) fallback.style.display = "grid";
                        }}
                      />
                    ) : null}
                    <span
                      className="movie-autocomplete-poster-fallback"
                      style={{ display: posterUrl ? "none" : "grid" }}
                    >CM</span>
                  </span>
                  <span className="movie-autocomplete-copy">
                    <strong>{movie.title || "Untitled film"}</strong>
                    <small>{getYear(movie)}<span>·</span>{getGenres(movie)}</small>
                  </span>
                  <span className="movie-autocomplete-arrow">↗</span>
                </button>
              );
            })
          ) : (
            <div className="movie-autocomplete-status">No matching films found.</div>
          )}
        </div>
      )}
    </div>
  );
}
