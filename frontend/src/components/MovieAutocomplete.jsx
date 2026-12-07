import { useEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import api from "../services/api";
import "./MovieAutocomplete.css";

const yearOf = (movie) => {
  const date = movie?.release_date || movie?.releaseDate || "";
  return date ? String(date).slice(0, 4) : "Year unavailable";
};

const genreOf = (movie) => {
  if (Array.isArray(movie?.genres)) {
    return movie.genres.map((item) => typeof item === "string" ? item : item?.name)
      .filter(Boolean).slice(0, 2).join(" · ") || "Genre unavailable";
  }
  return movie?.genres || movie?.genre || "Genre unavailable";
};

export default function MovieAutocomplete({
  value, onChange, onSearch, placeholder = "Search for a film...",
  showSearchButton = false, searchButtonLabel = "Discover ↗", className = ""
}) {
  const navigate = useNavigate();
  const controlled = value !== undefined;
  const [localValue, setLocalValue] = useState("");
  const query = controlled ? value : localValue;
  const [items, setItems] = useState([]);
  const [active, setActive] = useState(-1);
  const [loading, setLoading] = useState(false);
  const [open, setOpen] = useState(false);
  const rootRef = useRef(null);
  const requestId = useRef(0);

  const update = (next) => {
    controlled ? onChange?.(next) : setLocalValue(next);
    setActive(-1);
  };

  useEffect(() => {
    const term = (query || "").trim();
    if (term.length < 2) {
      setItems([]);
      setOpen(false);
      setLoading(false);
      return undefined;
    }
    const id = ++requestId.current;
    const timer = window.setTimeout(async () => {
      try {
        setLoading(true);
        const response = await api.get("/api/movies/search", { params: { q: term } });
        if (id !== requestId.current) return;
        setItems((response.data?.movies || []).slice(0, 6));
        setOpen(true);
      } catch {
        if (id === requestId.current) {
          setItems([]);
          setOpen(false);
        }
      } finally {
        if (id === requestId.current) setLoading(false);
      }
    }, 280);
    return () => window.clearTimeout(timer);
  }, [query]);

  useEffect(() => {
    const outside = (event) => {
      if (!rootRef.current?.contains(event.target)) setOpen(false);
    };
    document.addEventListener("mousedown", outside);
    return () => document.removeEventListener("mousedown", outside);
  }, []);

  const choose = (movie) => {
    setOpen(false);
    navigate(`/movie/${movie.id}`);
  };

  const submit = () => {
    const term = (query || "").trim();
    if (!term) return;
    setOpen(false);
    onSearch?.(term);
  };

  const keyDown = (event) => {
    if (event.key === "ArrowDown" && items.length) {
      event.preventDefault();
      setOpen(true);
      setActive((current) => (current + 1) % items.length);
    } else if (event.key === "ArrowUp" && items.length) {
      event.preventDefault();
      setOpen(true);
      setActive((current) => current <= 0 ? items.length - 1 : current - 1);
    } else if (event.key === "Enter" && open && active >= 0) {
      event.preventDefault();
      choose(items[active]);
    } else if (event.key === "Escape") {
      setOpen(false);
      setActive(-1);
    } else if (event.key === "Enter" && showSearchButton) {
      event.preventDefault();
      submit();
    }
  };

  return (
    <div className={`movie-autocomplete ${className}`} ref={rootRef}>
      <div className="movie-autocomplete-control">
        <input
          type="search"
          value={query}
          onChange={(event) => { update(event.target.value); setOpen(true); }}
          onFocus={() => { if (items.length) setOpen(true); }}
          onKeyDown={keyDown}
          placeholder={placeholder}
          aria-label="Search movies"
          aria-autocomplete="list"
          aria-expanded={open && items.length > 0}
          role="combobox"
        />
        {showSearchButton && (
          <button type="button" onClick={submit} disabled={!(query || "").trim()}>
            {searchButtonLabel}
          </button>
        )}
      </div>
      {open && (query || "").trim().length >= 2 && (
        <div className="movie-autocomplete-menu" role="listbox">
          {loading ? (
            <div className="movie-autocomplete-status">Finding matching films...</div>
          ) : items.length ? items.map((movie, index) => (
            <button
              type="button"
              className={`movie-autocomplete-option ${index === active ? "is-active" : ""}`}
              key={movie.id}
              role="option"
              aria-selected={index === active}
              onMouseEnter={() => setActive(index)}
              onClick={() => choose(movie)}
            >
              <span className="movie-autocomplete-poster">
                {movie.poster_path?.startsWith("/posters/") ?
                  <img src={movie.poster_path} alt="" loading="lazy" /> : <span>CM</span>}
              </span>
              <span className="movie-autocomplete-copy">
                <strong>{movie.title || "Untitled film"}</strong>
                <small>{yearOf(movie)} <span>·</span> {genreOf(movie)}</small>
              </span>
              <span className="movie-autocomplete-arrow">↗</span>
            </button>
          )) : (
            <div className="movie-autocomplete-status">No matching films found.</div>
          )}
        </div>
      )}
    </div>
  );
}
