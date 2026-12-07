
import { useEffect, useRef, useState } from "react";

import {
  Routes,
  Route,
  NavLink,
  Link,
  useNavigate,
  useParams,
  useSearchParams,
  Navigate,
  useLocation
} from "react-router-dom";

import api from "./services/api";
import { AuthProvider, useAuth } from "./context/AuthContext";
import AuthPage from "./pages/AuthPage";
import MovieAutocomplete from "./components/MovieAutocomplete";

import "./App.css";
import "./CineMatchPolish.css";
import "./CineMatchGlass.css";
import "./ExploreExperience.css";
import "./ExploreDropdown.css";
import HomeDiscovery from "./components/HomeDiscovery";
import getPosterUrl from "./services/posters";




// ==========================================
// BRAND
// ==========================================

function Brand() {
  return (
    <Link to="/" className="brand" aria-label="CineMatch home">
      cine<span>match</span><i>.</i>
    </Link>
  );
}


// ==========================================
// HEADER
// ==========================================

function Header() {
  const { user, logout, isAuthenticated } = useAuth();
  const navigate = useNavigate();

  const handleLogout = () => {
    logout();
    navigate("/");
  };

  return (
    <header className="site-header">
      <Brand />

      <nav className="main-nav">
        <NavLink to="/" end>Home</NavLink>
        <NavLink to="/explore">Explore</NavLink>
        <NavLink to="/recommendations">For you</NavLink>
        <NavLink to="/watchlist">Watchlist</NavLink>
      </nav>

      <div className="header-account">
        {isAuthenticated ? (
          <>
            <span className="account-greeting">
              <span className="status-dot" />
              HI, {user.name.split(" ")[0].toUpperCase()}
            </span>

            <button
              className="account-action"
              onClick={handleLogout}
            >
              LOG OUT
            </button>
          </>
        ) : (
          <>
            <Link to="/login" className="account-action">
              SIGN IN
            </Link>
            <Link to="/register" className="account-register">
              JOIN ↗
            </Link>
          </>
        )}
      </div>
    </header>
  );
}


// ==========================================
// FOOTER
// ==========================================

function Footer() {
  return (
    <footer className="site-footer">
      <Brand />
      <p>A little more magic in every movie night.</p>
      <span>© 2026 CINEMATCH</span>
    </footer>
  );
}


// ==========================================
// POSTER
// ==========================================

function Poster({ movie, className = "" }) {
  const poster = getPosterUrl(movie?.poster_path);

  return (
    <div className={`poster-frame ${className}`}>
      {poster && (
        <img
          src={poster}
          alt={`${movie.title} poster`}
          loading="lazy"
          onError={(event) => {
            event.currentTarget.style.display = "none";
            const fallback = event.currentTarget.nextElementSibling;
            if (fallback) fallback.style.display = "flex";
          }}
        />
      )}

      <div
        className="poster-placeholder"
        style={{ display: poster ? "none" : "flex" }}
      >
        <span>CM</span>
        <span className="placeholder-icon">✦</span>
        <small>{movie?.title || "CineMatch"}</small>
      </div>
    </div>
  );
}


// ==========================================
// MOVIE CARD
// ==========================================

function MovieCard({ movie, index = 0, recommendation = false }) {
  return (
    <article className="movie-card" key={`${movie.id}-${index}`}>
      <Link
        to={`/movie/${movie.id}`}
        className="movie-card-button"
        aria-label={`View ${movie.title}`}
      >
        <div className="movie-poster">
          <Poster movie={movie} />

          <span className="poster-number">
            {String(index + 1).padStart(2, "0")}
          </span>

          {recommendation && (
            <span className="recommendation-match">
              {Math.round((Number(movie.hybrid_score) || 0) * 100)}% MATCH
            </span>
          )}

          <span className="poster-view">VIEW FILM ↗</span>
        </div>

        <div className="movie-info">
          <div className="movie-title-row">
            <h3>{movie.title}</h3>
            <span className="movie-rating">
              ★ {movie.vote_average || "N/A"}
            </span>
          </div>

          <p>{movie.genres || "Genre unavailable"}</p>
        </div>
      </Link>
    </article>
  );
}


// ==========================================
// PAGE HEADING
// ==========================================

function PageHeading({ kicker, title, subtitle }) {
  return (
    <div className="section-heading">
      <div>
        <p className="section-kicker">{kicker}</p>
        <h2>{title}</h2>
        {subtitle && <p className="section-subtitle">{subtitle}</p>}
      </div>

      <span className="section-index">CINEMATCH</span>
    </div>
  );
}

// ==========================================
// CINEMATCH CUSTOM GLASS DROPDOWN
// ==========================================

function GlassDropdown({ value, options, onChange, label }) {
  const [isOpen, setIsOpen] = useState(false);
  const dropdownRef = useRef(null);

  useEffect(() => {
    const handleOutsideClick = (event) => {
      if (
        dropdownRef.current &&
        !dropdownRef.current.contains(event.target)
      ) {
        setIsOpen(false);
      }
    };

    const handleEscape = (event) => {
      if (event.key === "Escape") {
        setIsOpen(false);
      }
    };

    document.addEventListener("mousedown", handleOutsideClick);
    document.addEventListener("keydown", handleEscape);

    return () => {
      document.removeEventListener("mousedown", handleOutsideClick);
      document.removeEventListener("keydown", handleEscape);
    };
  }, []);

  const selectedOption =
    options.find((option) => option.value === value) || options[0];

  return (
    <div className="explore-filter-control">
      <span>{label}</span>

      <div className="glass-dropdown" ref={dropdownRef}>
        <button
          type="button"
          className={`glass-dropdown-trigger ${isOpen ? "is-open" : ""}`}
          onClick={() => setIsOpen((previous) => !previous)}
          aria-haspopup="listbox"
          aria-expanded={isOpen}
        >
          <span>{selectedOption.label}</span>

          <span className={`glass-dropdown-chevron ${isOpen ? "rotated" : ""}`}>
           ⌄
          </span>
        </button>

        {isOpen && (
          <div className="glass-dropdown-menu" role="listbox">
            {options.map((option) => (
              <button
                type="button"
                role="option"
                aria-selected={value === option.value}
                className={`glass-dropdown-option ${
                  value === option.value ? "selected" : ""
                }`}
                key={option.value}
                onClick={() => {
                  onChange(option.value);
                  setIsOpen(false);
                }}
              >
                <span>{option.label}</span>

                {value === option.value && (
                  <span className="glass-dropdown-check">✓</span>
                )}
              </button>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}


// ==========================================
// HOME PAGE
// ==========================================

function HomePage() {
  const navigate = useNavigate();

  return (
    <main className="home-page">
      <section className="hero-section" id="discover">
        <div className="hero-background-glow" />

        <div className="hero-copy">
          <p className="eyebrow">
            <span className="eyebrow-line" />
            A DIFFERENT WAY TO DISCOVER FILMS
          </p>

          <h1>
            Every film has
            <br />
            <span>a world to discover.</span>
          </h1>

          <p className="hero-description">
            Find stories that stay with you. Explore thousands of films
            and discover what deserves your next movie night.
          </p>

          <MovieAutocomplete
            className="home-movie-autocomplete"
            placeholder="Search any movie..."
            showSearchButton
            onSearch={(term) => navigate(`/explore?q=${encodeURIComponent(term)}`)}
          />
          <button
            className="primary-link-button"
            onClick={() => navigate("/explore")}
          >
            Explore the collection ↗
          </button>

          <div className="hero-footnote">
            <span>✳</span>
            YOUR NEXT FAVOURITE FILM IS OUT THERE
          </div>
        </div>

        <div className="hero-artwork">
          <div className="artwork-glow" />

          <div className="artwork-frame">
            <div className="artwork-topline">
              <span>CINEMATIC UNIVERSE</span>
              <span>01 / CM</span>
            </div>

            <div className="artwork-center">
              <span className="artwork-orbit orbit-one" />
              <span className="artwork-orbit orbit-two" />
              <span className="artwork-star">✳</span>
              <span className="artwork-letter">C</span>
            </div>

            <div className="artwork-bottomline">
              <span>STORIES WITHOUT LIMITS</span>
              <span>EST. 2026</span>
            </div>
          </div>

          <div className="floating-note">
            <span className="note-icon">✦</span>
            <div>
              <strong>Made for movie lovers</strong>
              <small>Explore beyond the ordinary</small>
            </div>
          </div>

          <div className="artwork-index">01 — DISCOVER</div>
        </div>

        <div className="hero-bottom">
          <span>01 / DISCOVER</span>
          <span className="hero-bottom-line" />
          <span>YOUR CINEMA STARTS HERE</span>
        </div>
      </section>

      <section className="discovery-section">
        <PageHeading
          kicker="A LITTLE INSPIRATION"
          title="Where should we begin?"
          subtitle="Jump into the collection with a few popular searches."
        />

        <div className="discovery-chips">
          {[
            "Interstellar",
            "The Dark Knight",
            "Inception",
            "The Matrix",
            "Avengers: Endgame"
          ].map((title) => (
            <button
              className="discovery-chip"
              key={title}
              onClick={() =>
                navigate(`/explore?q=${encodeURIComponent(title)}`)
              }
            >
              <span>✳</span>{title}<span className="chip-arrow">↗</span>
            </button>
          ))}
        </div>
      </section>

      <section className="recommendations-section home-feature">
        <PageHeading
          kicker="A LITTLE HELP FROM AI"
          title="Your next favourite film might be one click away."
          subtitle="Let CineMatch combine movie content and viewer preferences to suggest what to watch next."
        />

        <button
          className="primary-link-button"
          onClick={() => navigate("/recommendations")}
        >
          Discover recommendations ↗
        </button>
      </section>

      <section className="closing-section">
        <div className="closing-mark">✳</div>
        <p className="section-kicker">THE ART OF DISCOVERY</p>

        <h2>
          Good films stay.
          <br />
          <span>Great stories find you.</span>
        </h2>

        <p>
          CineMatch brings movie discovery and intelligent recommendations
          together, one story at a time.
        </p>

        <button
          className="closing-button"
          onClick={() => navigate("/explore")}
        >
          EXPLORE THE COLLECTION ↗
        </button>
      </section>
    </main>
  );
}


// ==========================================
// EXPLORE PAGE
// ==========================================


function ExplorePage() {
  const [searchParams, setSearchParams] = useSearchParams();

  const [query, setQuery] = useState(searchParams.get("q") || "");
  const [movies, setMovies] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [searched, setSearched] = useState(false);

  const [selectedGenre, setSelectedGenre] = useState("All genres");
  const [selectedYear, setSelectedYear] = useState("All years");
  const [minimumRating, setMinimumRating] = useState("0");
  const [sortBy, setSortBy] = useState("relevance");

  // SEARCH THE LOCAL MOVIE CATALOGUE
  const searchMoviesFor = async (term) => {
    try {
      setLoading(true);
      setError("");
      setSearched(true);

      const response = await api.get("/api/movies/search", {
        params: { q: term }
      });

      const results = response.data?.movies || [];
      setMovies(results);

      if (!results.length) {
        setError(`No movies found for "${term}".`);
      }
    } catch (err) {
      console.error("Movie search error:", err);
      setMovies([]);

      setError(
        err.response?.data?.detail ||
        "Unable to search movies. Check that the backend is running."
      );
    } finally {
      setLoading(false);
    }
  };

  // SUBMIT SEARCH
  const searchMovies = async (event) => {
    event.preventDefault();

    const term = query.trim();

    if (!term) {
      setError("Enter a movie title to search.");
      return;
    }

    setSelectedGenre("All genres");
    setSelectedYear("All years");
    setMinimumRating("0");
    setSortBy("relevance");

    setSearchParams({ q: term });
    await searchMoviesFor(term);
  };

  // RESTORE SEARCH FROM URL
  useEffect(() => {
    const initialQuery = searchParams.get("q");

    if (initialQuery) {
      setQuery(initialQuery);
      searchMoviesFor(initialQuery);
    }
  }, []);

  // AVAILABLE GENRES FROM SEARCH RESULTS
  const genres = [
    ...new Set(
      movies.flatMap((movie) =>
        (Array.isArray(movie.genres)
          ? movie.genres
          : String(movie.genres || "").split(",")
        )
          .map((genre) => genre.trim())
          .filter(Boolean)
      )
    )
  ].sort();

  // AVAILABLE RELEASE YEARS
  const years = [
    ...new Set(
      movies
        .map((movie) => movie.release_date?.substring(0, 4))
        .filter((year) => year && /^\d{4}$/.test(year))
    )
  ].sort((a, b) => Number(b) - Number(a));

  // APPLY FILTERS
  let filteredMovies = movies.filter((movie) => {
    const movieGenres = (
      Array.isArray(movie.genres)
        ? movie.genres
        : String(movie.genres || "").split(",")
    ).map((genre) => genre.trim().toLowerCase());

    const year = movie.release_date?.substring(0, 4);
    const rating = Number(movie.vote_average) || 0;

    const matchesGenre =
      selectedGenre === "All genres" ||
      movieGenres.includes(selectedGenre.toLowerCase());

    const matchesYear =
      selectedYear === "All years" ||
      year === selectedYear;

    const matchesRating =
      rating >= Number(minimumRating);

    return matchesGenre && matchesYear && matchesRating;
  });

  // SORT RESULTS
  filteredMovies = [...filteredMovies].sort((a, b) => {
    switch (sortBy) {
      case "rating":
        return (
          (Number(b.vote_average) || 0) -
          (Number(a.vote_average) || 0)
        );

      case "year":
        return (
          Number(b.release_date?.substring(0, 4) || 0) -
          Number(a.release_date?.substring(0, 4) || 0)
        );

      case "popularity":
        return (
          (Number(b.popularity) || 0) -
          (Number(a.popularity) || 0)
        );

      case "title":
        return a.title.localeCompare(b.title);

      default:
        return 0;
    }
  });

  // RESET FILTERS
  const resetFilters = () => {
    setSelectedGenre("All genres");
    setSelectedYear("All years");
    setMinimumRating("0");
    setSortBy("relevance");
  };

  const filtersActive =
    selectedGenre !== "All genres" ||
    selectedYear !== "All years" ||
    minimumRating !== "0" ||
    sortBy !== "relevance";

  return (
    <main className="inner-page explore-page">

      {/* PAGE INTRODUCTION */}
      <PageHeading
        kicker="THE CINEMATCH COLLECTION"
        title="Find your next film."
        subtitle="Search thousands of stories and discover something worth watching."
      />

      {/* SEARCH */}
      <form
        className="search-form page-search-form explore-search"
        onSubmit={searchMovies}
      >
        <span className="search-icon">⌕</span>

        <input
          type="search"
          placeholder="Search by movie title..."
          value={query}
          onChange={(event) => setQuery(event.target.value)}
          aria-label="Search movies"
        />

        {query && (
          <button
            type="button"
            className="explore-clear-search"
            onClick={() => setQuery("")}
            aria-label="Clear search"
          >
            ✕
          </button>
        )}

        <button type="submit" disabled={loading}>
          {loading ? "Searching..." : "Discover ↗"}
        </button>
      </form>

      {/* FILTERS */}
      {searched && movies.length > 0 && (
        <section className="explore-filter-panel">

          <div className="explore-filter-heading">
            <div>
              <span className="section-kicker">
                REFINE YOUR DISCOVERY
              </span>
              <h3>Find your kind of film.</h3>
            </div>

            {filtersActive && (
              <button
                type="button"
                className="explore-reset"
                onClick={resetFilters}
              >
                Reset filters ↺
              </button>
            )}
          </div>

          <div className="explore-filter-grid">

            <GlassDropdown
              label="GENRE"
              value={selectedGenre}
              onChange={setSelectedGenre}
              options={[
                { value: "All genres", label: "All genres" },
                ...genres.map((genre) => ({
                  value: genre,
                  label: genre
                }))
              ]}
            />

            <GlassDropdown
              label="RELEASE YEAR"
              value={selectedYear}
              onChange={setSelectedYear}
              options={[
                { value: "All years", label: "All years" },
                ...years.map((year) => ({
                  value: year,
                  label: year
                }))
              ]}
            />

            <GlassDropdown
              label="MINIMUM RATING"
              value={minimumRating}
              onChange={setMinimumRating}
              options={[
                { value: "0", label: "Any rating" },
                { value: "5", label: "5.0+" },
                { value: "6", label: "6.0+" },
                { value: "7", label: "7.0+" },
                { value: "8", label: "8.0+" },
                { value: "9", label: "9.0+" }
              ]}
            />

            <GlassDropdown
              label="SORT BY"
              value={sortBy}
              onChange={setSortBy}
              options={[
                { value: "relevance", label: "Search relevance" },
                { value: "popularity", label: "Most popular" },
                { value: "rating", label: "Highest rated" },
                { value: "year", label: "Newest first" },
                { value: "title", label: "A – Z" }
              ]}
            />

          </div>
        </section>
      )}

      {/* RESULT COUNT */}
      <div className="page-results-heading">
        <span>
          {!searched
            ? "START EXPLORING"
            : `${filteredMovies.length} OF ${movies.length} FILMS`}
        </span>

        <span>LOCAL MOVIE CATALOGUE</span>
      </div>

      {/* LOADING */}
      {loading && (
        <div className="loading-state">
          <span className="loading-orbit">✳</span>
          <p>Finding your films...</p>
        </div>
      )}

      {/* ERROR */}
      {!loading && error && (
        <div className="message-banner" role="alert">
          {error}
        </div>
      )}

      {/* MOVIE RESULTS */}
      {!loading && filteredMovies.length > 0 && (
        <div className="movie-grid">
          {filteredMovies.map((movie, index) => (
            <MovieCard
              movie={movie}
              index={index}
              key={movie.id}
            />
          ))}
        </div>
      )}

      {/* FILTERED EMPTY STATE */}
      {!loading &&
        searched &&
        movies.length > 0 &&
        filteredMovies.length === 0 && (
          <div className="explore-empty-state">
            <span>✳</span>
            <h3>No films match these filters.</h3>
            <p>
              Try changing your genre, year or rating.
            </p>

            <button
              type="button"
              className="primary-link-button"
              onClick={resetFilters}
            >
              Clear filters ↗
            </button>
          </div>
        )}

      {/* INITIAL STATE */}
      {!searched && (
        <div className="explore-empty-state explore-welcome">
          <span>✳</span>
          <h3>Your next favourite film is waiting.</h3>
          <p>
            Search for a title to explore matching films
            from the CineMatch catalogue.
          </p>
        </div>
      )}

    </main>
  );
}



// ==========================================
// RECOMMENDATIONS PAGE
// ==========================================

function RecommendationsPage() {
  const [title, setTitle] = useState("Interstellar");
  const [recommendations, setRecommendations] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const getRecommendations = async (event) => {
    event.preventDefault();

    if (!title.trim()) {
      setError("Enter a movie title first.");
      return;
    }

    try {
      setLoading(true);
      setError("");

      const response = await api.get("/api/recommendations/hybrid", {
        params: {
          user_id: 1,
          movie_title: title.trim(),
          limit: 10,
          alpha: 0.4
        }
      });

      const results = response.data?.recommendations || [];
      setRecommendations(results);

      if (!results.length) {
        setError(`No recommendations found for "${title}".`);
      }
    } catch (err) {
      setRecommendations([]);
      setError(
        err.response?.data?.detail ||
        "Unable to load recommendations."
      );
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    const initialLoad = async () => {
      try {
        setLoading(true);

        const response = await api.get("/api/recommendations/hybrid", {
          params: {
            user_id: 1,
            movie_title: "Interstellar",
            limit: 10,
            alpha: 0.4
          }
        });

        setRecommendations(response.data?.recommendations || []);
      } catch (err) {
        setError(
          err.response?.data?.detail ||
          "Unable to load recommendations."
        );
      } finally {
        setLoading(false);
      }
    };

    initialLoad();
  }, []);

  return (
    <main className="inner-page">
      <PageHeading
        kicker="YOUR PERSONAL CINEMA"
        title="Made for your next movie night."
        subtitle="Tell CineMatch a film you enjoy. The hybrid engine will find similar films using content and viewer preference signals."
      />

      <form className="recommendation-search" onSubmit={getRecommendations}>
        <label htmlFor="recommendation-title">FIND FILMS LIKE</label>

        <div className="recommendation-input-wrap">
          <input
            id="recommendation-title"
            value={title}
            onChange={(event) => setTitle(event.target.value)}
            placeholder="Enter a movie title..."
          />

          <button type="submit" disabled={loading}>
            {loading ? "Finding..." : "Find similar films ↗"}
          </button>
        </div>
      </form>

      <div className="recommendation-caption">
        <span className="recommendation-caption-mark">✳</span>
        <span>Inspired by {title || "your selected film"}</span>
        <span className="recommendation-caption-line" />
        <span className="recommendation-engine">HYBRID ENGINE</span>
      </div>

      {error && <div className="message-banner" role="alert">{error}</div>}

      {loading && (
        <div className="loading-state">
          <span className="loading-orbit">✳</span>
          <p>Finding films you might love...</p>
        </div>
      )}

      {!loading && recommendations.length > 0 && (
        <div className="movie-grid recommendation-grid">
          {recommendations.map((movie, index) => (
            <MovieCard
              movie={movie}
              index={index}
              recommendation
              key={movie.id}
            />
          ))}
        </div>
      )}

      <p className="recommendation-note">
        Recommendation scores are model-generated similarity estimates,
        not guaranteed ratings or probabilities. The current recommendation
        engine still uses MovieLens demo user ID 1.
      </p>
    </main>
  );
}


// ==========================================
// MOVIE DETAILS PAGE
// ==========================================

function MovieDetailsPage() {
  const { id } = useParams();
  const navigate = useNavigate();

  const { isAuthenticated } = useAuth();

  const [movie, setMovie] = useState(null);
  const [saved, setSaved] = useState(false);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    let active = true;

    const loadMovie = async () => {
      try {
        setLoading(true);
        setError("");

        const response = await api.get(`/api/movies/${id}`);

        if (active) setMovie(response.data);
      } catch (err) {
        if (active) {
          setError(
            err.response?.data?.detail || "Unable to load this movie."
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    };

    loadMovie();
    window.scrollTo({ top: 0, behavior: "instant" });

    return () => {
      active = false;
    };
  }, [id]);

  useEffect(() => {
    if (!isAuthenticated) {
      setSaved(false);
      return;
    }

    let active = true;

    api.get("/api/auth/watchlist")
      .then((response) => {
        const items = response.data?.watchlist || [];
        if (active) {
          setSaved(items.some((item) => String(item.movie_id) === String(id)));
        }
      })
      .catch(() => {
        if (active) setSaved(false);
      });

    return () => {
      active = false;
    };
  }, [id, isAuthenticated]);

  const toggleWatchlist = async () => {
    if (!isAuthenticated) {
      navigate("/login", { state: { from: `/movie/${id}` } });
      return;
    }

    try {
      setSaving(true);

      if (saved) {
        await api.delete(`/api/auth/watchlist/${id}`);
        setSaved(false);
      } else {
        await api.post("/api/auth/watchlist", {
          movie_id: Number(id)
        });
        setSaved(true);
      }
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to update your watchlist."
      );
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return (
      <main className="inner-page">
        <div className="loading-state">
          <span className="loading-orbit">✳</span>
          <p>Opening your film...</p>
        </div>
      </main>
    );
  }

  if (error || !movie) {
    return (
      <main className="inner-page">
        <div className="message-banner">{error || "Movie not found."}</div>
        <Link to="/explore" className="back-button">← Back to explore</Link>
      </main>
    );
  }

  return (
    <main className="details-page">
      <Link to="/explore" className="back-button">
        <span>←</span> Back to explore
      </Link>

      <section className="details-hero">
        <div className="details-art">
          <Poster movie={movie} className="details-poster" />
        </div>

        <div className="details-overlay" />

        <div className="details-content">
          <p className="eyebrow">
            <span className="eyebrow-line" />
            CINEMATCH FILM COLLECTION
          </p>

          <h1>{movie.title}</h1>

          {movie.tagline && (
            <p className="details-tagline">{movie.tagline}</p>
          )}

          <div className="details-meta">
            <span className="rating-pill">
              ★ {movie.vote_average || "N/A"}
            </span>

            {movie.release_date && <span>{movie.release_date}</span>}
            {movie.runtime > 0 && <span>{movie.runtime} min</span>}

            {movie.original_language && (
              <span>{movie.original_language.toUpperCase()}</span>
            )}
          </div>

          <div className="details-description">
            <p className="section-kicker">THE STORY</p>
            <p className="overview">
              {movie.overview || "No overview available for this film."}
            </p>
          </div>

          <div className="details-extra">
            <div>
              <span>GENRES</span>
              <p>{movie.genres || "Not available"}</p>
            </div>

            <div>
              <span>POPULARITY</span>
              <p>{movie.popularity ?? "Not available"}</p>
            </div>

            <div>
              <span>ORIGINAL LANGUAGE</span>
              <p>{movie.original_language || "Not available"}</p>
            </div>
          </div>

          {error && <div className="message-banner">{error}</div>}

          <button
            className="closing-button watchlist-toggle"
            onClick={toggleWatchlist}
            disabled={saving}
          >
            {saving
              ? "SAVING..."
              : saved
                ? "✓ REMOVE FROM WATCHLIST"
                : "+ ADD TO WATCHLIST"}
          </button>

          {!isAuthenticated && (
            <p className="auth-watchlist-hint">
              Sign in to save films to your personal collection.
            </p>
          )}

          <div className="details-footer">
            <span>DISCOVERED WITH CINEMATCH</span>
            <span className="footer-symbol">✳</span>
          </div>
        </div>
      </section>
    </main>
  );
}


// ==========================================
// WATCHLIST PAGE
// ==========================================

function WatchlistPage() {
  const { isAuthenticated, authLoading } = useAuth();
  const navigate = useNavigate();

  const [movies, setMovies] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (authLoading) return;

    if (!isAuthenticated) {
      setLoading(false);
      return;
    }

    let active = true;

    const loadWatchlist = async () => {
      try {
        setLoading(true);
        setError("");

        const response = await api.get("/api/auth/watchlist");
        const items = response.data?.watchlist || [];

        const movieResults = await Promise.all(
          items.map(async (item) => {
            try {
              const movieResponse = await api.get(
                `/api/movies/${item.movie_id}`
              );

              return movieResponse.data;
            } catch {
              return null;
            }
          })
        );

        if (active) {
          setMovies(movieResults.filter(Boolean));
        }
      } catch (err) {
        if (active) {
          setError(
            err.response?.data?.detail ||
            "Unable to load your watchlist."
          );
        }
      } finally {
        if (active) setLoading(false);
      }
    };

    loadWatchlist();

    return () => {
      active = false;
    };
  }, [isAuthenticated, authLoading]);

  const removeMovie = async (movieId) => {
    try {
      await api.delete(`/api/auth/watchlist/${movieId}`);

      setMovies((current) =>
        current.filter((movie) => String(movie.id) !== String(movieId))
      );
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Unable to remove this movie."
      );
    }
  };

  if (authLoading || loading) {
    return (
      <main className="inner-page">
        <div className="loading-state">
          <span className="loading-orbit">✳</span>
          <p>Opening your collection...</p>
        </div>
      </main>
    );
  }

  if (!isAuthenticated) {
    return (
      <main className="inner-page">
        <PageHeading
          kicker="YOUR COLLECTION"
          title="Your films, all in one place."
          subtitle="Sign in to build a personal collection of films you want to watch."
        />

        <div className="empty-watchlist">
          <span>✳</span>
          <h3>Your collection is waiting.</h3>
          <p>Sign in to access your personal watchlist.</p>

          <button
            className="primary-link-button"
            onClick={() => navigate("/login", { state: { from: "/watchlist" } })}
          >
            Sign in to continue ↗
          </button>
        </div>
      </main>
    );
  }

  return (
    <main className="inner-page">
      <PageHeading
        kicker="YOUR COLLECTION"
        title="Films to come back to."
        subtitle="Your saved movies are connected to your CineMatch account."
      />

      {error && <div className="message-banner">{error}</div>}

      {!movies.length ? (
        <div className="empty-watchlist">
          <span>✳</span>
          <h3>Your watchlist is waiting.</h3>
          <p>Explore the catalogue and save films you want to watch.</p>

          <Link to="/explore" className="primary-link-button">
            Explore movies ↗
          </Link>
        </div>
      ) : (
        <div className="movie-grid">
          {movies.map((movie, index) => (
            <article className="movie-card" key={movie.id}>
              <Link
                to={`/movie/${movie.id}`}
                className="movie-card-button"
              >
                <div className="movie-poster">
                  <Poster movie={movie} />
                  <span className="poster-view">VIEW FILM ↗</span>
                </div>

                <div className="movie-info">
                  <div className="movie-title-row">
                    <h3>{movie.title}</h3>
                    <span className="movie-rating">
                      ★ {movie.vote_average || "N/A"}
                    </span>
                  </div>

                  <p>{movie.genres || "Genre unavailable"}</p>
                </div>
              </Link>

              <button
                className="watchlist-remove"
                onClick={() => removeMovie(movie.id)}
              >
                Remove from watchlist
              </button>
            </article>
          ))}
        </div>
      )}
    </main>
  );
}


// ==========================================
// NOT FOUND PAGE
// ==========================================

function NotFoundPage() {
  return (
    <main className="inner-page not-found-page">
      <p className="section-kicker">404 — LOST IN THE CINEMA</p>
      <h1>This page isn't in the collection.</h1>
      <Link to="/" className="primary-link-button">
        Return home ↗
      </Link>
    </main>
  );
}


// ==========================================
// APPLICATION
// ==========================================

function AppContent() {
  const { authLoading } = useAuth();
  const location = useLocation();

  if (authLoading) {
    return (
      <div className="app">
        <div className="loading-state auth-loading">
          <span className="loading-orbit">✳</span>
          <p>Preparing your personal cinema...</p>
        </div>
      </div>
    );
  }

  return (
    <div className="app">
      <Header />

      <Routes>
        <Route path="/" element={<HomeDiscovery />} />
        <Route path="/explore" element={<ExplorePage />} />
        <Route path="/recommendations" element={<RecommendationsPage />} />
        <Route path="/movie/:id" element={<MovieDetailsPage />} />
        <Route path="/watchlist" element={<WatchlistPage />} />

        <Route
          path="/login"
          element={<AuthPage mode="login" key={location.pathname} />}
        />

        <Route
          path="/register"
          element={<AuthPage mode="register" key={location.pathname} />}
        />

        <Route path="*" element={<NotFoundPage />} />
      </Routes>

      <Footer />
    </div>
  );
}


function App() {
  return (
    <AuthProvider>
      <AppContent />
    </AuthProvider>
  );
}

export default App;
