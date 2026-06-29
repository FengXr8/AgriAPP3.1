import type { RecognitionResult, RecognitionStatus, RecognitionHistoryItem, ControlSuggestion } from '../types';
import { API_BASE_URL } from './config';
import * as ImageManipulator from 'expo-image-manipulator';

const fallbackResults: RecognitionResult[] = [
  {
    id: 'rec_001',
    userId: 'user_001',
    imageUri: 'mock://fallback1',
    status: 'completed',
    pestName: 'Fallback-番茄晚疫病',
    confidence: '95%',
    dangerLevel: 'high',
    createdAt: '2026-06-15T10:00:00Z',
  },
  {
    id: 'rec_002',
    userId: 'user_001',
    imageUri: 'mock://fallback2',
    status: 'completed',
    pestName: 'Fallback-水稻稻瘟病',
    confidence: '87%',
    dangerLevel: 'medium',
    createdAt: '2026-06-14T15:00:00Z',
  },
  {
    id: 'rec_003',
    userId: 'user_001',
    imageUri: 'mock://fallback3',
    status: 'completed',
    pestName: 'Fallback-玉米螟虫',
    confidence: '92%',
    dangerLevel: 'high',
    createdAt: '2026-06-13T09:00:00Z',
  },
];

const fallbackSuggestion: ControlSuggestion = {
  id: 'sug_fallback',
  recognitionId: '',
  pestName: '未知病害',
  measures: ['请咨询当地农业专家', '定期观察作物生长情况', '保持良好的田间管理'],
  medication: {
    name: '建议咨询',
    usage: '请咨询专家',
    dosage: '请咨询专家',
    notes: '请咨询专家',
  },
  precautions: ['注意观察病情变化', '及时隔离病株', '做好记录'],
  createdAt: new Date().toISOString(),
};

/**
 * 转换识别结果（增强版，兼容各种数据格式）
 */
const convertResult = (item: any): RecognitionResult => {
  // 如果 item 为空，返回默认值
  if (!item) {
    console.warn('[recognitionService] convertResult: item is null/undefined');
    return {
      id: 'unknown',
      userId: 'unknown',
      imageUri: '',
      status: 'completed',
      pestName: '未知病害',
      confidence: '0%',
      dangerLevel: 'low',
      createdAt: new Date().toISOString(),
    };
  }

  // 日志：打印原始数据，便于调试
  console.log('[recognitionService] convertResult - raw item:', JSON.stringify(item, null, 2));

  // 计算置信度百分比
  let confidenceStr = '0%';
  if (item.confidence !== undefined && item.confidence !== null) {
    if (typeof item.confidence === 'number') {
      confidenceStr = `${Math.round(item.confidence * 100)}%`;
    } else if (typeof item.confidence === 'string') {
      if (item.confidence.includes('%')) {
        confidenceStr = item.confidence;
      } else {
        const num = parseFloat(item.confidence);
        if (!isNaN(num)) {
          confidenceStr = `${Math.round(num * 100)}%`;
        }
      }
    }
  }

  // 危险等级
  let dangerLevel: 'high' | 'medium' | 'low' = 'medium';
  const level = item.dangerLevel || item.level || '';
  if (level === 'high' || level === 'critical') {
    dangerLevel = 'high';
  } else if (level === 'low') {
    dangerLevel = 'low';
  } else if (item.confidence && typeof item.confidence === 'number') {
    if (item.confidence >= 0.9) {
      dangerLevel = 'high';
    } else if (item.confidence >= 0.75) {
      dangerLevel = 'medium';
    } else {
      dangerLevel = 'low';
    }
  }

  return {
    id: item.id || 'unknown',
    userId: item.userId || 'user_001',
    imageUri: item.imageUrl || item.imageUri || '',
    status: item.status || 'completed',
    pestName: item.diseaseName || item.pestName || '未知病害',
    confidence: confidenceStr,
    dangerLevel,
    createdAt: item.createdAt || new Date().toISOString(),
  };
};

export interface RecognitionUploadResult {
  id: string;
  status: RecognitionStatus;
}

/**
 * 压缩图片（解决 413 Payload Too Large 错误）
 * 使用 expo-image-manipulator
 */
const compressImage = async (imageUri: string): Promise<string> => {
  try {
    const manipResult = await ImageManipulator.manipulateAsync(
      imageUri,
      [{ resize: { width: 600 } }],
      { compress: 0.7, format: ImageManipulator.SaveFormat.JPEG }
    );
    console.log('[recognitionService] Image compressed successfully');
    return manipResult.uri;
  } catch (error) {
    console.warn('[recognitionService] Image compression failed, using original:', error);
    return imageUri;
  }
};

/**
 * 使用 XMLHttpRequest 上传（Expo 56.0 最可靠的方式）
 * FormData 直接传入 { uri, type, name } 对象
 */
const uploadWithXHR = (imageUri: string, userId: string = 'user_default'): Promise<any> => {
  return new Promise((resolve, reject) => {
    const xhr = new XMLHttpRequest();
    const url = `${API_BASE_URL}/api/recognitions/upload`;
    
    xhr.open('POST', url, true);
    
    xhr.onload = () => {
      console.log('[recognitionService] XHR status:', xhr.status);
      console.log('[recognitionService] XHR response:', xhr.responseText);
      
      if (xhr.status === 200 || xhr.status === 201) {
        try {
          const result = JSON.parse(xhr.responseText);
          console.log('[recognitionService] XHR parsed result:', JSON.stringify(result, null, 2));
          resolve(result);
        } catch (e) {
          console.error('[recognitionService] XHR JSON parse error:', e);
          reject(new Error('Invalid JSON response'));
        }
      } else {
        reject(new Error(`HTTP ${xhr.status}: ${xhr.statusText || xhr.responseText}`));
      }
    };
    
    xhr.onerror = () => {
      reject(new Error('Network request failed'));
    };
    
    xhr.ontimeout = () => {
      reject(new Error('Request timeout'));
    };
    
    xhr.timeout = 30000;

    // ⭐ Expo 56.0 支持的方式：直接在 FormData 中传入 uri 对象
    const formData = new FormData();
    formData.append('file', {
      uri: imageUri,
      type: 'image/jpeg',
      name: `recognition_${Date.now()}.jpg`,
    } as any);
    formData.append('userId', userId);

    xhr.send(formData);
  });
};

export const recognitionService = {
  /**
   * 上传图片进行识别
   * - 自动压缩图片（解决 413 错误）
   * - 使用 XMLHttpRequest + FormData（Expo 56.0 原生支持）
   */
  uploadImage: async (imageUri: string, source: 'camera' | 'album' = 'camera'): Promise<RecognitionResult> => {
    try {
      const compressedUri = await compressImage(imageUri);
      console.log('[recognitionService] Using compressed image');

      const result = await uploadWithXHR(compressedUri);
      
      if (result.code === 200 && result.data) {
        console.log('[recognitionService] Upload success, converting full result');
        return convertResult(result.data);
      }
      
      console.warn('[recognitionService] upload failed, falling back to mock');
      return await recognitionService.mockUpload(source);
    } catch (error) {
      console.warn('[recognitionService] upload request failed, using mock fallback:', error);
      return await recognitionService.mockUpload(source);
    }
  },

  mockUpload: async (source: 'camera' | 'album' = 'camera'): Promise<RecognitionResult> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/recognitions/mock`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ source }),
      });
      const result = await response.json();
      if (result.code === 200 && result.data) {
        return convertResult(result.data);
      }
      console.warn('[recognitionService] mock upload unexpected response');
      return fallbackResults[0];
    } catch (error) {
      console.warn('[recognitionService] mock upload failed:', error);
      return fallbackResults[0];
    }
  },

  getResult: async (id: string): Promise<RecognitionResult | null> => {
    try {
      console.log('[recognitionService] getResult - fetching id:', id);
      const response = await fetch(`${API_BASE_URL}/api/recognitions/${id}`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
      });
      
      console.log(`[recognitionService] getResult - status: ${response.status}`);
      
      const result = await response.json();
      console.log('[recognitionService] getResult - raw response:', JSON.stringify(result, null, 2));
      
      if (result.code === 200 && result.data) {
        const converted = convertResult(result.data);
        console.log('[recognitionService] getResult - converted:', JSON.stringify(converted, null, 2));
        return converted;
      }
      
      console.warn('[recognitionService] getResult - unexpected response format:', result);
      return null;
    } catch (error) {
      console.warn('[recognitionService] getResult - request failed:', error);
      return null;
    }
  },

  getSuggestion: async (recognitionId: string): Promise<ControlSuggestion> => {
    try {
      console.log('[recognitionService] getSuggestion - fetching for id:', recognitionId);
      const response = await fetch(`${API_BASE_URL}/api/recognitions/${recognitionId}`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
      });
      
      const result = await response.json();
      console.log('[recognitionService] getSuggestion - raw:', JSON.stringify(result, null, 2));
      
      if (result.code === 200 && result.data) {
        const data = result.data;
        
        // 如果 data 本身包含了 suggestion 字段
        let sug = data.suggestion;
        
        // 如果 data 本身就是 suggestion 数据
        if (!sug && data.suggestionId) {
          sug = data;
        }
        
        if (sug) {
          const suggestion: ControlSuggestion = {
            id: sug.suggestionId || sug.id || '',
            recognitionId,
            pestName: sug.diseaseName || data.diseaseName || '',
            measures: sug.preventionMethods || sug.measures || [],
            medication: {
              name: sug.chemicalControls?.[0] || '建议咨询',
              usage: '详见农业专家建议',
              dosage: '详见农业专家建议',
              notes: sug.precautions || '',
            },
            precautions: sug.precautions ? [sug.precautions] : [],
            createdAt: sug.createdAt || new Date().toISOString(),
          };
          console.log('[recognitionService] getSuggestion - converted:', JSON.stringify(suggestion, null, 2));
          return suggestion;
        }
      }
      
      console.warn('[recognitionService] getSuggestion - no suggestion found, using fallback');
      return { ...fallbackSuggestion, recognitionId };
    } catch (error) {
      console.warn('[recognitionService] getSuggestion - request failed:', error);
      return { ...fallbackSuggestion, recognitionId };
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
      console.warn('[recognitionService] unexpected response, using fallback');
      return fallbackResults as RecognitionHistoryItem[];
    } catch (error) {
      console.warn('[recognitionService] request failed, using fallback:', error);
      return fallbackResults as RecognitionHistoryItem[];
    }
  },
  /**
 * 上传图片并直接返回完整识别结果（不需要二次查询）
 */
uploadImageFull: async (imageUri: string, source: 'camera' | 'album' = 'camera'): Promise<RecognitionResult | null> => {
  try {
    const compressedUri = await compressImage(imageUri);
    console.log('[recognitionService] Using compressed image');

    const result = await uploadWithXHR(compressedUri);
    
    if (result.code === 200 && result.data) {
      console.log('[recognitionService] Upload success, converting result');
      return convertResult(result.data);
    }
    
    console.warn('[recognitionService] upload failed, returning null');
    return null;
  } catch (error) {
    console.warn('[recognitionService] upload request failed:', error);
    return null;
  }
},

};

