import axios from "axios";
import { parseCookies } from "nookies";

const getApiBaseUrl = () => {
  if (typeof window !== "undefined") {
    return "/api";
  }
  
  const rawApiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
  const normalizedApiBaseUrl = rawApiBaseUrl.replace(/\/$/, "");
  return normalizedApiBaseUrl.endsWith("/api") ? normalizedApiBaseUrl : `${normalizedApiBaseUrl}/api`;
};

const apiBaseUrl = getApiBaseUrl();

export const api = axios.create({
  baseURL: apiBaseUrl,
});

api.interceptors.request.use((config) => {
  const cookies = parseCookies();
  const token = cookies.admin_token;
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

export const apiEnvironmentLabel = apiBaseUrl.includes("localhost") && typeof window === "undefined" ? "Local API" : "Online API";
