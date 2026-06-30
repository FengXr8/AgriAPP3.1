import type { Farm, FieldPlot } from '../types';
import { API_BASE_URL } from './config';

export const farmService = {
  getFarms: async (): Promise<Farm[]> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/farms`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
      });
      const result = await response.json();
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
      const response = await fetch(`${API_BASE_URL}/api/farms`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });
      const result = await response.json();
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
      const response = await fetch(`${API_BASE_URL}/api/farms/${farmId}/plots`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
      });
      const result = await response.json();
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
      const response = await fetch(`${API_BASE_URL}/api/farms/${farmId}/plots`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });
      const result = await response.json();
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
