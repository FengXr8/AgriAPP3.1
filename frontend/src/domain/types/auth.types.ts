// 认证相关类型定义

export interface LoginRequest {
  phone: string;
  password: string;
}

export interface RegisterRequest {
  phone: string;
  password: string;
  name: string;
}

export interface AuthUser {
  id: string;
  phone: string;
  name: string;
  avatar: string | null;
  role: string;
  status: string;
  createdAt: string;
  updatedAt: string;
}

export interface AuthResponse {
  accessToken: string;
  refreshToken: string;
  tokenType: string;
  expiresAt: string;
  user: AuthUser;
}

export interface ApiResponse<T> {
  code: number;
  message: string;
  data: T | null;
}