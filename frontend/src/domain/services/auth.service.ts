import { apiClient } from './api-client';
import type {
  LoginRequest,
  RegisterRequest,
  AuthUser,
  AuthResponse,
  ApiResponse,
} from '../types/auth.types';

export class AuthService {
  /**
   * 用户登录
   * @param phone 手机号
   * @param password 密码
   * @returns 认证响应（含 token 和用户信息）
   */
  async login(phone: string, password: string): Promise<AuthResponse> {
    const request: LoginRequest = { phone, password };
    const response: ApiResponse<AuthResponse> = await apiClient.post<AuthResponse>(
      '/api/auth/login',
      request,
      undefined,
      true // 跳过 Authorization header，因为登录请求不需要认证
    );

    if (response.code !== 200 || !response.data) {
      throw new Error(response.message || '登录失败');
    }

    return response.data;
  }

  /**
   * 用户注册
   * @param data 注册数据
   * @returns 注册成功的用户信息
   */
  async register(data: RegisterRequest): Promise<AuthUser> {
    const response: ApiResponse<AuthUser> = await apiClient.post<AuthUser>(
      '/api/auth/register',
      data
    );

    if (response.code !== 200 || !response.data) {
      throw new Error(response.message || '注册失败');
    }

    return response.data;
  }

  /**
   * 用户登出
   * @param refreshToken Refresh Token（可选）
   * @returns 成功响应
   */
  async logout(refreshToken?: string): Promise<void> {
    try {
      const response: ApiResponse<void> = await apiClient.post<void>(
        '/api/auth/logout',
        refreshToken ? { refreshToken } : {}
      );

      if (response.code !== 200) {
        throw new Error(response.message || '登出失败');
      }
    } catch (error) {
      // 登出失败不抛出错误，避免阻塞清除本地状态
      console.error('Logout API call failed:', error);
    }
  }

  /**
   * 刷新 Access Token
   * @param refreshToken Refresh Token
   * @returns 新的认证响应
   */
  async refresh(refreshToken: string): Promise<AuthResponse> {
    const response: ApiResponse<AuthResponse> = await apiClient.post<AuthResponse>(
      '/api/auth/refresh',
      { refreshToken }
    );

    if (response.code !== 200 || !response.data) {
      throw new Error(response.message || 'Token 刷新失败');
    }

    return response.data;
  }

  /**
   * 获取当前用户信息
   * @returns 当前登录用户信息
   */
  async getCurrentUser(): Promise<AuthUser> {
    const response: ApiResponse<AuthUser> = await apiClient.get<AuthUser>('/api/auth/me');

    if (response.code !== 200 || !response.data) {
      throw new Error(response.message || '获取用户信息失败');
    }

    return response.data;
  }
}

export const authService = new AuthService();