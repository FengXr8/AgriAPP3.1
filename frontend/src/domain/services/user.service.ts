import type { User, UserStats } from '../types';
import { apiClient } from './api-client';

export interface UserService {
  getCurrentUser: () => Promise<User>;
  getUserStats: () => Promise<UserStats>;
}

export const getCurrentUser = async (): Promise<User> => {
  try {
    const result = await apiClient.get<User>('/api/profile');
    if (result.code === 200 && result.data) {
      return result.data as User;
    }
    throw new Error(result.message || '获取用户信息失败');
  } catch (error) {
    console.error('[userService] request failed:', error);
    throw error;
  }
};

export const getUserStats = async (): Promise<UserStats> => {
  try {
    const result = await apiClient.get<UserStats>('/api/profile/stats');
    if (result.code === 200 && result.data) {
      return result.data as UserStats;
    }
    throw new Error(result.message || '获取用户统计数据失败');
  } catch (error) {
    console.error('[userService] request failed:', error);
    throw error;
  }
};

export const userService: UserService = {
  getCurrentUser,
  getUserStats,
};
