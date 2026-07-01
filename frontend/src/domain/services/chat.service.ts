import type {
  AiStructuredContent,
  ChatImageAsset,
  DialogMessage,
  DialogRole,
  IntelligentDialog,
  MessageType,
  SendMessageParams,
} from '../types';
import { apiClient } from './api-client';

export class ChatServiceError extends Error {
  errorCode: string;

  constructor(errorCode: string, message?: string) {
    super(message || errorCode);
    this.name = 'ChatServiceError';
    this.errorCode = errorCode;
  }
}

const convertMessage = (item: any): DialogMessage => ({
  id: item.id,
  dialogId: item.dialogId,
  sender: item.sender,
  content: item.content,
  type: (item.type || 'text') as MessageType,
  provider: item.provider,
  model: item.model,
  clientRequestId: item.clientRequestId,
  structuredContent: item.structuredContent as AiStructuredContent | undefined,
  createdAt: item.createdAt,
});

const convertDialog = (item: any): IntelligentDialog => ({
  id: item.id,
  userId: item.userId || 'user_001',
  roleType: (item.roleType || 'expert') as DialogRole,
  status: item.status || 'active',
  startTime: item.startTime || item.createdAt,
  createdAt: item.createdAt,
});

const validateImages = (images: ChatImageAsset[] = []) => {
  if (images.length > 3) {
    throw new ChatServiceError('AI_IMAGE_TOO_MANY', '最多选择 3 张图片');
  }
  const allowed = new Set(['image/jpeg', 'image/png', 'image/webp']);
  const totalSize = images.reduce((sum, image) => sum + (image.fileSize || 0), 0);
  if (totalSize > 20 * 1024 * 1024) {
    throw new ChatServiceError('AI_IMAGE_TOO_LARGE', '图片总大小不能超过 20 MB');
  }
  images.forEach((image) => {
    if (image.fileSize && image.fileSize > 8 * 1024 * 1024) {
      throw new ChatServiceError('AI_IMAGE_TOO_LARGE', '单张图片不能超过 8 MB');
    }
    if (image.mimeType && !allowed.has(image.mimeType)) {
      throw new ChatServiceError('AI_IMAGE_INVALID_TYPE', '仅支持 JPG、PNG 或 WebP 图片');
    }
  });
};

const toMultipartFile = (image: ChatImageAsset, index: number) => {
  const name = image.fileName || `diagnosis_${index + 1}.jpg`;
  const type = image.mimeType || 'image/jpeg';
  return {
    uri: image.uri,
    name,
    type,
  } as any;
};

export const chatService = {
  createDialog: async (roleType?: DialogRole): Promise<IntelligentDialog> => {
    const result = await apiClient.post<any>('/api/chat/dialogs', { roleType });
    if (result.code === 200 && result.data) {
      return convertDialog(result.data);
    }
    throw new ChatServiceError(result.message || 'CHAT_REQUEST_FAILED', '创建对话失败');
  },

  sendMessage: async (dialogId: string, params: SendMessageParams): Promise<DialogMessage> => {
    validateImages(params.images);
    if (params.images?.length) {
      return chatService.sendMultimodalMessage(dialogId, params);
    }

    const result = await apiClient.post<any>('/api/chat/messages', {
      dialogId,
      content: params.content,
      type: params.type || 'text',
      clientRequestId: params.clientRequestId,
      context: params.context,
      recognitionSnapshot: params.recognitionSnapshot,
    });
    if (result.code === 200 && result.data) {
      return convertMessage(result.data);
    }
    throw new ChatServiceError(result.message || 'CHAT_REQUEST_FAILED', '发送消息失败');
  },

  sendMultimodalMessage: async (dialogId: string, params: SendMessageParams): Promise<DialogMessage> => {
    const formData = new FormData();
    formData.append(
      'request',
      JSON.stringify({
        dialogId,
        content: params.content,
        type: params.type || 'text',
        clientRequestId: params.clientRequestId,
        context: params.context,
        recognitionSnapshot: params.recognitionSnapshot,
      }),
    );
    params.images?.forEach((image, index) => {
      formData.append('images', toMultipartFile(image, index));
    });

    const result = await apiClient.request<any>('/api/chat/messages/multimodal', {
      method: 'POST',
      body: formData as any,
      headers: {},
    });
    if (result.code === 200 && result.data) {
      return convertMessage(result.data);
    }
    throw new ChatServiceError(result.message || 'CHAT_REQUEST_FAILED', '发送图片消息失败');
  },

  getHistory: async (dialogId: string): Promise<DialogMessage[]> => {
    const result = await apiClient.get<any[]>(`/api/chat/dialogs/${dialogId}/messages`);
    if (result.code === 200 && Array.isArray(result.data)) {
      return result.data.map(convertMessage);
    }
    throw new ChatServiceError('CHAT_INVALID_RESPONSE', '历史消息格式异常');
  },

  getDefaultMessages: async (): Promise<DialogMessage[]> => chatService.getHistory('dialog_001'),
};