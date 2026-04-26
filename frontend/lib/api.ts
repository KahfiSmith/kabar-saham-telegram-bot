import axios from "axios";

const rawApiBaseUrl = process.env.NEXT_PUBLIC_API_BASE_URL ?? "http://localhost:8000";
const normalizedApiBaseUrl = rawApiBaseUrl.replace(/\/$/, "");
const apiBaseUrl = normalizedApiBaseUrl.endsWith("/api") ? normalizedApiBaseUrl : `${normalizedApiBaseUrl}/api`;

export const api = axios.create({
  baseURL: apiBaseUrl,
});

export const apiEnvironmentLabel = apiBaseUrl.includes("localhost") ? "Local API" : "Online API";
