import axios from "axios";
import { API_BASE_URL } from "./config";
import { getAccessToken, getRefreshToken, setTokens, clearTokens } from "./storage";
import { AuthResponse, Question, Recommendation, RecentCheckIn, ThemeTrendPoint } from "../app/types";

export const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: 15000,
});

apiClient.interceptors.request.use(async (config) => {
  const token = await getAccessToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config as any;
    if (!originalRequest || error?.response?.status !== 401 || originalRequest._retry) {
      return Promise.reject(error);
    }

    originalRequest._retry = true;
    const refreshToken = await getRefreshToken();
    if (!refreshToken) {
      await clearTokens();
      return Promise.reject(error);
    }

    try {
      const refreshResponse = await axios.post<AuthResponse>(`${API_BASE_URL}/auth/refresh`, {
        refresh_token: refreshToken,
      });
      await setTokens(refreshResponse.data.access_token, refreshResponse.data.refresh_token);
      originalRequest.headers.Authorization = `Bearer ${refreshResponse.data.access_token}`;
      return apiClient(originalRequest);
    } catch (refreshError) {
      await clearTokens();
      return Promise.reject(refreshError);
    }
  }
);

export async function register(payload: {
  email: string;
  password: string;
  mode_preference?: string;
  frequency?: "biweekly" | "monthly" | "quarterly";
}): Promise<AuthResponse> {
  const response = await apiClient.post<AuthResponse>("/auth/register", payload);
  return response.data;
}

export async function login(payload: { email: string; password: string }): Promise<AuthResponse> {
  const response = await apiClient.post<AuthResponse>("/auth/login", payload);
  return response.data;
}

export async function getMe() {
  const response = await apiClient.get("/auth/me");
  return response.data;
}

export async function fetchQuestions(): Promise<Question[]> {
  const response = await apiClient.get<Question[]>("/questions");
  return response.data;
}

export async function submitCheckIn(payload: {
  responses: { question_id: number; answer: string }[];
}): Promise<{ checkin: unknown; recommendations: Recommendation[] }> {
  const response = await apiClient.post<{ checkin: unknown; recommendations: Recommendation[] }>("/checkin", payload);
  return response.data;
}

export async function fetchRecommendations(checkinId?: number): Promise<Recommendation[]> {
  const path = checkinId ? `/recommendations?checkin_id=${checkinId}` : "/recommendations";
  const response = await apiClient.get<Recommendation[]>(path);
  return response.data;
}

export async function fetchThemeTrends(): Promise<ThemeTrendPoint[]> {
  const response = await apiClient.get<{ items: ThemeTrendPoint[] }>("/dashboard/themes-trend");
  return response.data.items;
}

export async function fetchRecentCheckins(): Promise<RecentCheckIn[]> {
  const response = await apiClient.get<{ items: RecentCheckIn[] }>("/dashboard/recent-checkins");
  return response.data.items;
}

export async function getSettings() {
  const response = await apiClient.get("/settings/me");
  return response.data;
}

export async function updateSettings(payload: {
  mode_preference?: string;
  frequency?: "biweekly" | "monthly" | "quarterly";
  silent_mode?: boolean;
  expo_push_token?: string | null;
  timezone?: string;
}) {
  const response = await apiClient.patch("/settings/me", payload);
  return response.data;
}
