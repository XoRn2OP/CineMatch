
import { useEffect, useState } from "react";
import { Link, useNavigate } from "react-router-dom";
import api from "../services/api";
import { useAuth } from "../context/AuthContext";

import "./HomeDiscovery.css";
import "../CineMatchGlass.css";
import MovieCarousel from "./MovieCarousel";
import FeaturedMovie from "./FeaturedMovie";
import MovieAutocomplete from "./MovieAutocomplete";
import getPosterUrl from "../services/posters";

// ==========================================
// FEATURED MOVIE SEARCHES
// ==========================================

const featuredTitles = [
  "Interstellar",
  "Inception",
  "The Dark Knight",
  "The Matrix",
  "Coco",
  "The Grand Budapest Hotel",
  "Get Out",
  "Mad Max: Fury Road"
];

// ==========================================
// MOOD DISCOVERY
// ==========================================

const moods = [
  { label: "Mind-bending", movie: "Inception", icon: "◈" },
  { label: "Feel-good", movie: "Coco", icon: "☀" },
  { label: "Dark & mysterious", movie: "The Dark Knight", icon: "◐" },
  { label: "Sci-fi worlds", movie: "Interstellar", icon: "✧" },
  { label: "Unexpected twists", movie: "The Matrix", icon: "⌘" },
  { label: "Edge of your seat", movie: "Get Out", icon: "◇" }
];

// ==========================================
// MOVIE POSTER
// ==========================================

function MoviePoster({ movie }) {
  const [failed, setFailed] = useState(false);

  const poster = getPosterUrl(movie?.poster_path);

  return (
    <div className="home-discovery-poster">
      {poster && !failed ? (
        <img
          src={poster}
          alt={`${movie.title} poster`}
          loading="lazy"
          onError={() => setFailed(true)}
        />
      ) : (
        <div className="home-discovery-placeholder">
          <span>CM</span>
          <small>{movie?.title || "CineMatch"}</small>
        </div>
      )}

      <span className="home-discovery-poster-overlay">
        VIEW FILM ↗
      </span>
    </div>
  );
}

// ==========================================
// SECTION HEADING
// ==========================================

function SectionTitle({
  kicker,
  title,
  description,
  action
}) {
  return (
    <div className="home-discovery-heading">
      <div>
        <p className="section-kicker">{kicker}</p>
        <h2>{title}</h2>

        {description && <p>{description}</p>}
      </div>

      {action}
    </div>
  );
}

// ==========================================
// HOME DISCOVERY PAGE
// ==========================================

export default function HomeDiscovery() {
  const navigate = useNavigate();

  const { isAuthenticated } = useAuth();

  const [films, setFilms] = useState([]);
  const [watchlistCount, setWatchlistCount] = useState(null);
  const [loadingFilms, setLoadingFilms] = useState(true);

  // ========================================
  // LOAD MOVIES FROM LOCAL DATABASE
  // ========================================

  useEffect(() => {
    let active = true;

    const loadFeaturedFilms = async () => {
      try {
        const responses = await Promise.all(
          featuredTitles.map((title) =>
            api.get("/api/movies/search", {
              params: { q: title }
            }).catch(() => null)
          )
        );

        const uniqueMovies = new Map();

        responses.forEach((response) => {
          const results = response?.data?.movies || [];

          if (results.length) {
            const movie = results[0];

            if (
              movie?.id &&
              !uniqueMovies.has(String(movie.id))
            ) {
              uniqueMovies.set(String(movie.id), movie);
            }
          }
        });

        if (active) {
          setFilms(Array.from(uniqueMovies.values()));
        }
      } catch (error) {
        console.error(
          "Unable to load homepage movies:",
          error
        );

        if (active) {
          setFilms([]);
        }
      } finally {
        if (active) {
          setLoadingFilms(false);
        }
      }
    };

    loadFeaturedFilms();

    return () => {
      active = false;
    };
  }, []);

  // ========================================
  // LOAD USER WATCHLIST COUNT
  // ========================================

  useEffect(() => {
    let active = true;

    if (!isAuthenticated) {
      setWatchlistCount(null);
      return undefined;
    }

    api.get("/api/auth/watchlist")
      .then((response) => {
        if (active) {
          setWatchlistCount(
            (response.data?.watchlist || []).length
          );
        }
      })
      .catch((error) => {
        console.error(
          "Unable to load watchlist count:",
          error
        );

        if (active) {
          setWatchlistCount(null);
        }
      });

    return () => {
      active = false;
    };
  }, [isAuthenticated]);

  // ========================================
  // MOOD SEARCH NAVIGATION
  // ========================================

  const searchMovie = (title) => {
    navigate(
      `/explore?q=${encodeURIComponent(title)}`
    );
  };

  // ========================================
  // PAGE UI
  // ========================================

  return (
    <div className="home-discovery">

      {/* ==================================
          HERO SECTION
      ================================== */}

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
            Find stories that stay with you. Explore thousands
            of films and discover what deserves your next
            movie night.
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

          <div className="artwork-index">
            01 — DISCOVER
          </div>

        </div>

        <div className="hero-bottom">
          <span>01 / DISCOVER</span>
          <span className="hero-bottom-line" />
          <span>YOUR CINEMA STARTS HERE</span>
        </div>

      </section>

      {/* ==================================
          MOOD DISCOVERY
      ================================== */}

      <section className="home-mood-section">

        <SectionTitle
          kicker="WHAT ARE YOU IN THE MOOD FOR?"
          title="Choose your kind of story."
          description="A feeling, a genre, or a world you want to get lost in."
        />

        <div className="home-mood-grid">

          {moods.map((mood) => (
            <button
              key={mood.label}
              className="home-mood-card"
              onClick={() => searchMovie(mood.movie)}
            >
              <span className="home-mood-icon">
                {mood.icon}
              </span>

              <span>{mood.label}</span>

              <span className="home-mood-arrow">
                ↗
              </span>
            </button>
          ))}

        </div>

      </section>

      {/* ==================================
          MOVIE COLLECTION + CAROUSEL
      ================================== */}

      <section className="home-films-section">

        <SectionTitle
          kicker="THE CINEMATCH SELECTION"
          title="A few worlds worth exploring."
          description="A hand-picked starting collection, retrieved from your local movie catalogue."
          action={
            <Link
              to="/explore"
              className="home-section-link"
            >
              VIEW COLLECTION ↗
            </Link>
          }
        />

        {loadingFilms ? (

          <div className="home-films-loading">
            <span className="loading-orbit">✳</span>
            <p>Gathering stories for you...</p>
          </div>

        ) : films.length ? (

          <MovieCarousel
            movies={films.slice(0, 8)}
          />

        ) : (

          <div className="home-films-empty">
            <span>✳</span>

            <p>
              We couldn't load the collection right now.
            </p>

            <button
              className="primary-link-button"
              onClick={() => navigate("/explore")}
            >
              Explore movies ↗
            </button>
          </div>

        )}

      </section>

      {/* ==================================
          DYNAMIC FEATURED MOVIE
      ================================== */}

      {!loadingFilms && films.length > 0 && (
        <FeaturedMovie movies={films} />
      )}

      {/* ==================================
          PERSONAL WATCHLIST SNAPSHOT
      ================================== */}

      <section className="home-account-section">

        <div className="home-account-icon">
          ✳
        </div>

        <div className="home-account-copy">

          <p className="section-kicker">
            YOUR PERSONAL CINEMA
          </p>

          <h2>
            {isAuthenticated
              ? "Your collection is taking shape."
              : "Make every movie night yours."}
          </h2>

          <p>
            {isAuthenticated
              ? "Keep the films you want to watch close at hand."
              : "Sign in to save films and build your own watchlist."}
          </p>

        </div>

        <div className="home-account-action">

          {isAuthenticated ? (

            <>
              <strong>
                {watchlistCount === null
                  ? "—"
                  : watchlistCount}
              </strong>

              <span>FILMS SAVED</span>

              <Link to="/watchlist">
                OPEN WATCHLIST ↗
              </Link>
            </>

          ) : (

            <Link
              to="/register"
              className="primary-link-button"
            >
              Create your account ↗
            </Link>

          )}

        </div>

      </section>

      {/* ==================================
          AI RECOMMENDATIONS
      ================================== */}

      <section className="recommendations-section home-feature">

        <SectionTitle
          kicker="A LITTLE HELP FROM AI"
          title="Your next favourite film might be one click away."
          description="Let CineMatch combine movie content and viewer preference signals to suggest what to watch next."
        />

        <Link
          to="/recommendations"
          className="primary-link-button"
        >
          Discover recommendations ↗
        </Link>

      </section>

      {/* ==================================
          CLOSING SECTION
      ================================== */}

      <section className="closing-section">

        <div className="closing-mark">
          ✳
        </div>

        <p className="section-kicker">
          THE ART OF DISCOVERY
        </p>

        <h2>
          Good films stay.
          <br />
          <span>Great stories find you.</span>
        </h2>

        <p>
          CineMatch brings movie discovery and intelligent
          recommendations together, one story at a time.
        </p>

        <button
          className="closing-button"
          onClick={() => navigate("/explore")}
        >
          EXPLORE THE COLLECTION ↗
        </button>

      </section>

    </div>
  );
}
