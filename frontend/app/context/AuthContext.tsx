import React, { createContext, useContext, useEffect, useMemo, useState } from "react";
import { clearTokens, setTokens } from "../../services/storage";
import { getMe, login as loginApi, register as registerApi } from "../../services/api";
import { User } from "../types";

type AuthContextValue = {
  user: User | null;
  loading: boolean;
  login: (email: string, password: string) => Promise<void>;
  register: (email: string, password: string) => Promise<void>;
  logout: () => Promise<void>;
};

const AuthContext = createContext<AuthContextValue | undefined>(undefined);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<User | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const bootstrap = async () => {
      try {
        const me = await getMe();
        setUser(me);
      } catch {
        await clearTokens();
        setUser(null);
      } finally {
        setLoading(false);
      }
    };
    bootstrap();
  }, []);

  const value = useMemo<AuthContextValue>(
    () => ({
      user,
      loading,
      login: async (email: string, password: string) => {
        const authResponse = await loginApi({ email, password });
        await setTokens(authResponse.access_token, authResponse.refresh_token);
        setUser(authResponse.user);
      },
      register: async (email: string, password: string) => {
        const authResponse = await registerApi({ email, password });
        await setTokens(authResponse.access_token, authResponse.refresh_token);
        setUser(authResponse.user);
      },
      logout: async () => {
        await clearTokens();
        setUser(null);
      },
    }),
    [user, loading]
  );

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used inside AuthProvider");
  }
  return context;
}

