import axios from "axios";

// Dirección de la API: se define con VITE_API_URL (ver Frontend/.env.example).
const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || "http://127.0.0.1:8000/api/",
  headers: {
    "Content-Type": "application/json",
  },
});

export default api;
