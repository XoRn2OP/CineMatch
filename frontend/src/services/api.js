
import axios from "axios";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || "https://cinematch-nozb.onrender.com",
  headers: {
    "Content-Type": "application/json"
  }
});

// Automatically attach the logged-in user's JWT.
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("cinematch-token");

  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }

  return config;
});

export default api;
