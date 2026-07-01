import { storageService } from './storage.service';
import { API_BASE_URL } from './config';
import type { ApiResponse } from '../types/auth.types';

const TOKEN_KEY = 'auth_token';

export class ApiClient {
  private static instance: ApiClient;

  private constructor() {}

  static getInstance(): ApiClient {
    if (!ApiClient.instance) {
      ApiClient.instance = new ApiClient();
    }
    return ApiClient.instance;
  }

  async getToken(): Promise<string | null> {
    try {
      return await storageService.getItem(TOKEN_KEY);
    } catch (error) {
      console.error('Failed to get token from storage:', error);
      return null;
    }
  }

  async setToken(token: string): Promise<void> {
    try {
      await storageService.setItem(TOKEN_KEY, token);
    } catch (error) {
      console.error('Failed to save token to storage:', error);
    }
  }

  async removeToken(): Promise<void> {
    try {
      await storageService.removeItem(TOKEN_KEY);
    } catch (error) {
      console.error('Failed to remove token from storage:', error);
    }
  }

  async request<T>(
    endpoint: string,
    options: {
      method?: 'GET' | 'POST' | 'PUT' | 'DELETE' | 'PATCH';
      body?: any;
      headers?: Record<string, string>;
      signal?: AbortSignal;
      skipAuth?: boolean; // 是否跳过添加 Authorization header
    } = {}
  ): Promise<ApiResponse<T>> {
    const { method = 'GET', body, headers = {}, signal, skipAuth = false } = options;

    const token = await this.getToken();

    const defaultHeaders: Record<string, string> = {
      'Content-Type': 'application/json',
      ...headers,
    };

    if (token && !skipAuth) {
      defaultHeaders['Authorization'] = `Bearer ${token}`;
    }

    const config: RequestInit = {
      method,
      headers: defaultHeaders,
      signal,
    };

    if (body) {
      config.body = JSON.stringify(body);
    }

    try {
      console.log(`[apiClient] Request: ${method} ${API_BASE_URL}${endpoint}`);
      console.log(`[apiClient] Token present: ${!!token}`);
      
      const response = await fetch(`${API_BASE_URL}${endpoint}`, config);

      if (response.status === 401) {
        await this.removeToken();
        throw new Error('UNAUTHORIZED');
      }

      const data: ApiResponse<T> = await response.json();

      if (!response.ok) {
        console.error(`[apiClient] Response error: ${response.status} - ${JSON.stringify(data)}`);
        throw new Error(data.message || 'Request failed');
      }

      return data;
    } catch (error) {
      console.error(`[apiClient] Fetch error:`, error);
      if (error instanceof Error) {
        if (error.message === 'UNAUTHORIZED') {
          throw error;
        }
        if (error.message === 'Failed to fetch') {
          throw new Error('网络连接失败，请检查网络');
        }
      }
      throw error;
    }
  }

  async get<T>(endpoint: string, signal?: AbortSignal): Promise<ApiResponse<T>> {
    return this.request<T>(endpoint, { method: 'GET', signal });
  }

  async post<T>(endpoint: string, body: any, signal?: AbortSignal, skipAuth?: boolean): Promise<ApiResponse<T>> {
    return this.request<T>(endpoint, { method: 'POST', body, signal, skipAuth });
  }

  async put<T>(endpoint: string, body: any, signal?: AbortSignal): Promise<ApiResponse<T>> {
    return this.request<T>(endpoint, { method: 'PUT', body, signal });
  }

  async delete<T>(endpoint: string, signal?: AbortSignal): Promise<ApiResponse<T>> {
    return this.request<T>(endpoint, { method: 'DELETE', signal });
  }
}

export const apiClient = ApiClient.getInstance();