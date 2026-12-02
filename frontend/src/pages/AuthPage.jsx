
import { useState } from "react";
import { Link, useLocation, useNavigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

export default function AuthPage({ mode = "login" }) {
  const isRegister = mode === "register";

  const navigate = useNavigate();
  const location = useLocation();

  const { login, register } = useAuth();

  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [showPassword, setShowPassword] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const destination = location.state?.from || "/";

  const handleSubmit = async (event) => {
    event.preventDefault();

    setError("");
    setSuccess("");

    try {
      setLoading(true);

      if (isRegister) {
        await register(name.trim(), email.trim(), password);

        setSuccess("Account created! You can now sign in.");
        setPassword("");
      } else {
        await login(email.trim(), password);
        navigate(destination, { replace: true });
      }
    } catch (err) {
      setError(
        err.response?.data?.detail ||
        "Something went wrong. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <main className="auth-page">
      <div className="auth-decoration auth-decoration-one" />
      <div className="auth-decoration auth-decoration-two" />

      <section className="auth-card">
        <Link to="/" className="auth-brand">
          cine<span>match</span><i>.</i>
        </Link>

        <p className="auth-kicker">
          {isRegister ? "JOIN THE COLLECTION" : "WELCOME BACK"}
        </p>

        <h1>
          {isRegister
            ? "Your cinema awaits."
            : "Your next story awaits."}
        </h1>

        <p className="auth-description">
          {isRegister
            ? "Create your account and build a collection of films worth remembering."
            : "Sign in to return to your personal movie collection."}
        </p>

        <form className="auth-form" onSubmit={handleSubmit}>
          {isRegister && (
            <div className="auth-field">
              <label htmlFor="auth-name">YOUR NAME</label>
              <input
                id="auth-name"
                type="text"
                placeholder="Enter your name"
                value={name}
                onChange={(event) => setName(event.target.value)}
                minLength={2}
                maxLength={80}
                required
              />
            </div>
          )}

          <div className="auth-field">
            <label htmlFor="auth-email">EMAIL ADDRESS</label>
            <input
              id="auth-email"
              type="email"
              placeholder="you@example.com"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              autoComplete="email"
              required
            />
          </div>

          <div className="auth-field">
            <label htmlFor="auth-password">PASSWORD</label>

            <div className="auth-password-wrap">
              <input
                id="auth-password"
                type={showPassword ? "text" : "password"}
                placeholder="Enter your password"
                value={password}
                onChange={(event) => setPassword(event.target.value)}
                autoComplete={
                  isRegister ? "new-password" : "current-password"
                }
                minLength={8}
                maxLength={128}
                required
              />

              <button
                type="button"
                className="password-visibility"
                onClick={() => setShowPassword(!showPassword)}
              >
                {showPassword ? "HIDE" : "SHOW"}
              </button>
            </div>
          </div>

          {error && (
            <div className="auth-message auth-error" role="alert">
              {error}
            </div>
          )}

          {success && (
            <div className="auth-message auth-success" role="status">
              {success}
            </div>
          )}

          <button
            className="auth-submit"
            type="submit"
            disabled={loading}
          >
            {loading
              ? "PLEASE WAIT..."
              : isRegister
                ? "CREATE ACCOUNT ↗"
                : "SIGN IN ↗"}
          </button>
        </form>

        <div className="auth-switch">
          {isRegister ? (
            <>
              Already have an account?
              {" "}
              <Link to="/login">Sign in</Link>
            </>
          ) : (
            <>
              New to CineMatch?
              {" "}
              <Link to="/register">Create an account</Link>
            </>
          )}
        </div>

        <Link to="/" className="auth-back">
          ← BACK TO CINEMATCH
        </Link>
      </section>
    </main>
  );
}
