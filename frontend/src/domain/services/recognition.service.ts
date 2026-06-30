import type { RecognitionResult, RecognitionStatus, RecognitionHistoryItem, ControlSuggestion } from '../types';
import { API_BASE_URL } from './config';
import * as ImageManipulator from 'expo-image-manipulator';

// 后端数据转换为前端格式
const convertResult = (item: any): RecognitionResult => {
  // 将 0.92 转换为 "92%"
  const confidenceStr = item.confidence != null
    ? `${Math.round(item.confidence * 100)}%`
    : '0%';

  // 根据置信度估算危险等级
  let dangerLevel: 'high' | 'medium' | 'low' = 'medium';
  if (item.confidence >= 0.9) {
    dangerLevel = 'high';
  } else if (item.confidence >= 0.75) {
    dangerLevel = 'medium';
  } else {
    dangerLevel = 'low';
  }

  return {
    id: item.id,
    userId: item.userId || 'user_001',
    imageUri: item.imageUrl || item.imageUri || '',
    status: item.status || 'completed',
    pestName: item.diseaseName || item.pestName || '未知病害',
    confidence: confidenceStr,
    dangerLevel,
    createdAt: item.createdAt,
  };
};

export interface RecognitionUploadResult {
  id: string;
  status: RecognitionStatus;
}

export const recognitionService = {
  uploadImage: async (imageUri: string, source: 'camera' | 'album' = 'camera'): Promise<RecognitionUploadResult> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/recognitions/mock`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ imageUri, source }),
      });
      const result = await response.json();
      if (result.code === 200 && result.data) {
        return { id: result.data.id, status: result.data.status };
      }
      throw new Error(result.message || '上传图片失败');
    } catch (error) {
      console.error('[recognitionService] request failed:', error);
      throw error;
    }
  },

  getResult: async (id: string): Promise<RecognitionResult> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/recognitions/${id}`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
      });
      const result = await response.json();
      if (result.code === 200 && result.data) {
        return convertResult(result.data);
      }
      throw new Error(result.message || '获取识别结果失败');
    } catch (error) {
      console.error('[recognitionService] request failed:', error);
      throw error;
    }
  },

  getSuggestion: async (recognitionId: string): Promise<ControlSuggestion> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/recognitions/${recognitionId}`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
      });
      const result = await response.json();
      if (result.code === 200 && result.data?.suggestion) {
        const sug = result.data.suggestion;
        return {
          id: sug.suggestionId || '',
          recognitionId,
          pestName: sug.diseaseName || '',
          measures: sug.preventionMethods || [],
          medication: {
            name: sug.chemicalControls?.[0] || '建议咨询',
            usage: '详见农业专家建议',
            dosage: '详见农业专家建议',
            notes: sug.precautions || '',
          },
          precautions: sug.precautions ? [sug.precautions] : [],
          createdAt: sug.createdAt || new Date().toISOString(),
        };
      }
      throw new Error(result.message || '获取防治建议失败');
    } catch (error) {
      console.error('[recognitionService] request failed:', error);
      throw error;
    }
  },

  getHistory: async (userId?: string): Promise<RecognitionHistoryItem[]> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/recognitions`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
      });
      const result = await response.json();
      if (result.code === 200 && Array.isArray(result.data)) {
        const converted = result.data.map(convertResult);
        return converted as RecognitionHistoryItem[];
      }
      throw new Error(result.message || '获取识别历史失败');
    } catch (error) {
      console.error('[recognitionService] request failed:', error);
      throw error;
    }
  },
};
