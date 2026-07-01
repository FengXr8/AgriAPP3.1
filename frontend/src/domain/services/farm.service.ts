import type { Farm, FieldPlot } from '../types';
import { apiClient } from './api-client';

export const farmService = {
  getFarms: async (): Promise<Farm[]> => {
    try {
      const result = await apiClient.get<Farm[]>('/api/farms');
      if (result.code === 200 && Array.isArray(result.data)) {
        return result.data;
      }
      throw new Error(result.message || '获取农场列表失败');
    } catch (error) {
      console.error('[farmService] request failed:', error);
      throw error;
    }
  },

  createFarm: async (data: Partial<Farm> & { name: string }): Promise<Farm> => {
    try {
      const result = await apiClient.post<Farm>('/api/farms', data);
      if (result.code === 200 && result.data) {
        return result.data;
      }
      throw new Error(result.message || '创建农场失败');
    } catch (error) {
      console.error('[farmService] request failed:', error);
      throw error;
    }
  },

  getPlots: async (farmId: string): Promise<FieldPlot[]> => {
    try {
      const result = await apiClient.get<FieldPlot[]>(`/api/farms/${farmId}/plots`);
      if (result.code === 200 && Array.isArray(result.data)) {
        return result.data;
      }
      throw new Error(result.message || '获取地块列表失败');
    } catch (error) {
      console.error('[farmService] request failed:', error);
      throw error;
    }
  },

  createPlot: async (farmId: string, data: Partial<FieldPlot> & { name: string }): Promise<FieldPlot> => {
    try {
      const result = await apiClient.post<FieldPlot>(`/api/farms/${farmId}/plots`, data);
      if (result.code === 200 && result.data) {
        return result.data;
      }
      throw new Error(result.message || '创建地块失败');
    } catch (error) {
      console.error('[farmService] request failed:', error);
      throw error;
    }
  },
};