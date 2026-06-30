import type { User, UserStats } from '../types';
import { API_BASE_URL } from './config';

export interface UserService {
  getCurrentUser: () => Promise<User>;
  getUserStats: () => Promise<UserStats>;
}

// 获取当前用户信息
export const getCurrentUser = async (): Promise<User> => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/profile`, {
      method: 'GET',
      headers: { 'Content-Type': 'application/json' },
    });
    const result = await response.json();
    if (result.code === 200 && result.data) {
      return result.data as User;
    }
    throw new Error(result.message || '获取用户信息失败');
  } catch (error) {
    console.error('[userService] request failed:', error);
    throw error;
  }
};

// 获取用户统计数据
export const getUserStats = async (): Promise<UserStats> => {
  try {
    const response = await fetch(`${API_BASE_URL}/api/profile/stats`, {
      method: 'GET',
      headers: { 'Content-Type': 'application/json' },
    });
    const result = await response.json();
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
