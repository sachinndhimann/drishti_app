export type User = {
  id: number;
  email: string;
  created_at: string;
  mode_preference: string;
  frequency: "biweekly" | "monthly" | "quarterly";
  silent_mode: boolean;
  role: string;
  expo_push_token?: string | null;
  timezone: string;
};

export type AuthResponse = {
  access_token: string;
  refresh_token: string;
  token_type: string;
  user: User;
};

export type Question = {
  id: number;
  text: string;
  category: string;
  is_active: boolean;
};

export type Recommendation = {
  id: number;
  theme: string;
  type: string;
  content: string;
};

export type ThemeTrendPoint = {
  theme: string;
  count: number;
};

export type RecentCheckIn = {
  id: number;
  timestamp: string;
  detected_themes: string[];
};

