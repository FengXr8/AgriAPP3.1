import type { TaskReminder, TaskStatus } from '../types';
import { apiClient } from './api-client';

const convertTask = (item: any): TaskReminder => {
  return {
    id: item.id,
    userId: item.userId,
    cropId: item.relatedCropId,
    cropName: item.relatedCropName,
    title: item.title,
    description: item.content,
    reminderTime: item.reminderTime,
    status: (item.status || 'pending') as TaskStatus,
    createdAt: item.createdAt,
    updatedAt: item.updatedAt,
  };
};

export const taskReminderService = {
  getTasks: async (userId?: string): Promise<TaskReminder[]> => {
    try {
      const result = await apiClient.get<any[]>('/api/tasks');
      if (result.code === 200 && Array.isArray(result.data)) {
        const tasks: TaskReminder[] = (result.data as unknown[]).map(convertTask);
        if (userId) {
          return tasks.filter(task => task.userId === userId);
        }
        return tasks;
      }
      throw new Error(result.message || '获取任务列表失败');
    } catch (error) {
      console.error('[taskReminderService] request failed:', error);
      throw error;
    }
  },

  getTaskById: async (id: string): Promise<TaskReminder> => {
    try {
      const result = await apiClient.get<any>(`/api/tasks/${id}`);
      if (result.code === 200 && result.data) {
        return convertTask(result.data);
      }
      throw new Error(result.message || '获取任务详情失败');
    } catch (error) {
      console.error('[taskReminderService] request failed:', error);
      throw error;
    }
  },

  updateTaskStatus: async (id: string, status: TaskStatus): Promise<TaskReminder> => {
    try {
      // 后端期望 status 作为 query parameter，不是 JSON body
      const result = await apiClient.request<any>(`/api/tasks/${id}/status?status=${status}`, { method: 'PATCH' as any });
      if (result.code === 200 && result.data) {
        return convertTask(result.data);
      }
      throw new Error(result.message || '更新任务状态失败');
    } catch (error) {
      console.error('[taskReminderService] request failed:', error);
      throw error;
    }
  },
};