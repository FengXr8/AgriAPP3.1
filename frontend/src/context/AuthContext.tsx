import React, { createContext, useContext, useState, useEffect, useCallback } from 'react';
import { apiClient } from '../domain/services/api-client';
import { authService } from '../domain/services/auth.service';
import { storageService } from '../domain/services/storage.service';
import type { RegisterRequest, AuthUser } from '../domain/types/auth.types';

interface AuthContextType {
  user: AuthUser | null;
  token: string | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  login: (phone: string, password: string) => Promise<void>;
  register: (data: RegisterRequest) => Promise<void>;
  logout: () => Promise<void>;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

const TOKEN_KEY = 'auth_token';
const REFRESH_TOKEN_KEY = 'refresh_token';
const USER_KEY = 'auth_user';

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<AuthUser | null>(null);
  const [token, setToken] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  const isAuthenticated = user !== null && token !== null;

  // 应用启动时从 AsyncStorage 恢复认证状态
  useEffect(() => {
    const loadAuthState = async () => {
      try {
        const savedToken = await storageService.getItem(TOKEN_KEY);
        const savedUser = await storageService.getItem(USER_KEY);

        if (savedToken && savedUser) {
          try {
            const parsedUser = JSON.parse(savedUser);
            setToken(savedToken);
            setUser(parsedUser);
            apiClient.setToken(savedToken);
          } catch {
            await storageService.removeItem(TOKEN_KEY);
            await storageService.removeItem(REFRESH_TOKEN_KEY);
            await storageService.removeItem(USER_KEY);
          }
        }
      } catch (error) {
        console.error('Failed to load auth state:', error);
      } finally {
        setIsLoading(false);
      }
    };

    loadAuthState();
  }, []);

  const login = useCallback(async (phone: string, password: string) => {
    try {
      setIsLoading(true);

      // 在登录前清除旧的认证状态，确保登录请求不带旧的 Authorization header
      await storageService.removeItem(TOKEN_KEY);
      await storageService.removeItem(REFRESH_TOKEN_KEY);
      await storageService.removeItem(USER_KEY);
      await apiClient.removeToken();
      setUser(null);
      setToken(null);

      const authResponse = await authService.login(phone, password);

      const { accessToken, refreshToken, user: authUser } = authResponse;

      await storageService.setItem(TOKEN_KEY, accessToken);
      await storageService.setItem(REFRESH_TOKEN_KEY, refreshToken);
      await storageService.setItem(USER_KEY, JSON.stringify(authUser));

      setToken(accessToken);
      setUser(authUser);
      apiClient.setToken(accessToken);
    } catch (error) {
      if (error instanceof Error) {
        throw error;
      }
      throw new Error('登录失败');
    } finally {
      setIsLoading(false);
    }
  }, []);

  const register = useCallback(async (data: RegisterRequest) => {
    try {
      setIsLoading(true);
      await authService.register(data);
      // 注册成功后不自动登录，返回登录页
    } catch (error) {
      if (error instanceof Error) {
        throw error;
      }
      throw new Error('注册失败');
    } finally {
      setIsLoading(false);
    }
  }, []);

  const logout = useCallback(async () => {
    try {
      setIsLoading(true);

      const refreshToken = await storageService.getItem(REFRESH_TOKEN_KEY);

      await authService.logout(refreshToken ?? undefined);

      await storageService.removeItem(TOKEN_KEY);
      await storageService.removeItem(REFRESH_TOKEN_KEY);
      await storageService.removeItem(USER_KEY);

      setUser(null);
      setToken(null);
      await apiClient.removeToken();
    } catch (error) {
      console.error('Logout failed:', error);
    } finally {
      setIsLoading(false);
    }
  }, []);

  return (
    <AuthContext.Provider
      value={{
        user,
        token,
        isAuthenticated,
        isLoading,
        login,
        register,
        logout,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
}