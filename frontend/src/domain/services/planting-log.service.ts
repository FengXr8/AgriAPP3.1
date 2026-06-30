import type { PlantingLog, LogType } from '../types';
import { API_BASE_URL } from './config';

export interface PlantingLogCreateData {
  cropId: string;
  cropName: string;
  logType: LogType;
  recordDate: string;
  content: string;
  images?: string[];
}

export interface PlantingLogUpdateData {
  logType: LogType;
  recordDate: string;
  content: string;
  images?: string[];
}

const convertLogType = (backendType: string): LogType => {
  const typeMap: Record<string, LogType> = {
    'growth': 'growth',
    'farming': 'farming',
    'disease': 'disease',
    'weather': 'weather',
    'harvest': 'growth',
    'watering': 'farming',
    'fertilizing': 'farming',
    'pest_control': 'disease',
    'observation': 'growth',
  };
  return typeMap[backendType] || 'growth';
};

const convertLog = (item: any): PlantingLog => {
  return {
    id: item.id,
    userId: item.userId,
    cropId: item.cropId,
    cropName: item.cropName,
    logType: convertLogType(item.logType),
    recordDate: item.recordDate ?? item.logDate,
    content: item.content,
    images: item.images ?? (item.imageUrl ? [item.imageUrl] : []),
    createdAt: item.createdAt,
  };
};

export const plantingLogService = {
  getLogsByCrop: async (cropId: string): Promise<PlantingLog[]> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/planting-logs/crop/${cropId}`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
      });
      const result = await response.json();
      if (result.code === 200 && Array.isArray(result.data)) {
        const logs = result.data.map(convertLog);
        return logs;
      }
      throw new Error(result.message || '获取种植日志失败');
    } catch (error) {
      console.error('[plantingLogService] request failed:', error);
      throw error;
    }
  },

  addLog: async (data: PlantingLogCreateData): Promise<PlantingLog> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/planting-logs`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });
      const result = await response.json();
      if (result.code === 200 && result.data) {
        return convertLog(result.data);
      }
      throw new Error(result.message || '添加种植日志失败');
    } catch (error) {
      console.error('[plantingLogService] request failed:', error);
      throw error;
    }
  },

  updateLog: async (id: string, data: PlantingLogUpdateData): Promise<PlantingLog> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/planting-logs/${id}`, {
        method: 'PUT',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(data),
      });
      const result = await response.json();
      if (result.code === 200 && result.data) {
        return convertLog(result.data);
      }
      throw new Error(result.message || '更新种植日志失败');
    } catch (error) {
      console.error('[plantingLogService] request failed:', error);
      throw error;
    }
  },

  deleteLog: async (id: string): Promise<void> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/planting-logs/${id}`, {
        method: 'DELETE',
        headers: { 'Content-Type': 'application/json' },
      });
      const result = await response.json();
      if (result.code === 200) {
        return;
      }
      throw new Error(result.message || '删除种植日志失败');
    } catch (error) {
      console.error('[plantingLogService] request failed:', error);
      throw error;
    }
  },
};