import type { Crop, CropStatus, GrowthStage } from '../types';
import { API_BASE_URL } from './config';

export interface CropCreateData {
  name: string;
  variety?: string;
  plantingArea?: number;
  plantDate: string;
  harvestDate?: string;
  stage: GrowthStage;
  status?: CropStatus;
  icon?: string;
}

export interface CropUpdateData {
  name?: string;
  variety?: string;
  plantingArea?: number;
  plantDate?: string;
  harvestDate?: string;
  stage?: GrowthStage;
  status?: CropStatus;
}

export const cropService = {
  getCrops: async (userId?: string): Promise<Crop[]> => {
    const timestamp = Date.now();
    try {
      const response = await fetch(`${API_BASE_URL}/api/crops?_t=${timestamp}`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
        cache: 'no-cache',
      });
      const result = await response.json();
      if (result.code === 200 && Array.isArray(result.data)) {
        return result.data as Crop[];
      }
      throw new Error(result.message || '获取作物列表失败');
    } catch (error) {
      console.error('[cropService] request failed:', error);
      throw error;
    }
  },

  getCropById: async (id: string): Promise<Crop> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/crops/${id}`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
      });
      const result = await response.json();
      if (result.code === 200 && result.data) {
        return result.data as Crop;
      }
      throw new Error(result.message || '获取作物详情失败');
    } catch (error) {
      console.error('[cropService] request failed:', error);
      throw error;
    }
  },

  addCrop: async (data: CropCreateData): Promise<Crop> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/crops`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });
      const result = await response.json();
      if (result.code === 200 && result.data) {
        return result.data as Crop;
      }
      throw new Error(result.message || '添加作物失败');
    } catch (error) {
      console.error('[cropService] request failed:', error);
      throw error;
    }
  },

  updateCrop: async (id: string, data: CropUpdateData): Promise<Crop> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/crops/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });
      const result = await response.json();
      if (result.code === 200 && result.data) {
        return result.data as Crop;
      }
      throw new Error(result.message || '更新作物失败');
    } catch (error) {
      console.error('[cropService] request failed:', error);
      throw error;
    }
  },

  deleteCrop: async (id: string): Promise<void> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/crops/${id}`, {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json' },
      });
      const result = await response.json();
      if (result.code === 200) {
        return;
      }
      throw new Error(result.message || '删除作物失败');
    } catch (error) {
      console.error('[cropService] request failed:', error);
      throw error;
    }
  },
};