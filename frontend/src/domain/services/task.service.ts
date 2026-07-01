import type { Task, TaskMonthlySummary } from '../types';
import { apiClient } from './api-client';

export interface GetTasksParams {
  date?: string;
  status?: string;
}

export interface TaskCreateData {
  farmId?: string;
  plotId?: string;
  cropId?: string;
  title: string;
  taskType: string;
  description?: string;
  planDate: string;
  startTime?: string;
  endTime?: string;
  priority?: string;
}

export interface TaskUpdateData {
  farmId?: string;
  plotId?: string;
  cropId?: string;
  title?: string;
  taskType?: string;
  description?: string;
  planDate?: string;
  startTime?: string;
  endTime?: string;
  priority?: string;
  status?: string;
  actualDate?: string;
}

export const taskService = {
  getTasks: async (params?: GetTasksParams): Promise<Task[]> => {
    try {
      let endpoint = '/api/tasks';
      if (params) {
        const query = new URLSearchParams();
        if (params.date) query.append('date', params.date);
        if (params.status) query.append('status', params.status);
        if (query.toString()) endpoint += `?${query.toString()}`;
      }
      const result = await apiClient.get<Task[]>(endpoint);
      if (result.code === 200 && Array.isArray(result.data)) {
        return result.data as Task[];
      }
      throw new Error(result.message || '获取任务列表失败');
    } catch (error) {
      console.error('[taskService] request failed:', error);
      throw error;
    }
  },

  getMonthlySummary: async (year: number, month: number): Promise<TaskMonthlySummary[]> => {
    try {
      const endpoint = `/api/tasks/monthly?year=${year}&month=${month}`;
      const result = await apiClient.get<TaskMonthlySummary[]>(endpoint);
      if (result.code === 200 && Array.isArray(result.data)) {
        return result.data as TaskMonthlySummary[];
      }
      throw new Error(result.message || '获取月历摘要失败');
    } catch (error) {
      console.error('[taskService] request failed:', error);
      throw error;
    }
  },

  getTaskById: async (id: string): Promise<Task> => {
    try {
      const result = await apiClient.get<Task>(`/api/tasks/${id}`);
      if (result.code === 200 && result.data) {
        return result.data as Task;
      }
      throw new Error(result.message || '获取任务详情失败');
    } catch (error) {
      console.error('[taskService] request failed:', error);
      throw error;
    }
  },

  createTask: async (data: TaskCreateData): Promise<Task> => {
    try {
      const result = await apiClient.post<Task>('/api/tasks', data);
      if (result.code === 200 && result.data) {
        return result.data as Task;
      }
      throw new Error(result.message || '创建任务失败');
    } catch (error) {
      console.error('[taskService] request failed:', error);
      throw error;
    }
  },

  updateTask: async (id: string, data: TaskUpdateData): Promise<Task> => {
    try {
      const result = await apiClient.put<Task>(`/api/tasks/${id}`, data);
      if (result.code === 200 && result.data) {
        return result.data as Task;
      }
      throw new Error(result.message || '更新任务失败');
    } catch (error) {
      console.error('[taskService] request failed:', error);
      throw error;
    }
  },

  updateTaskStatus: async (id: string, status: string): Promise<Task> => {
    try {
      // PATCH 方法需要添加到 apiClient
      const result = await apiClient.request<Task>(`/api/tasks/${id}/status?status=${status}`, { method: 'PATCH' as any });
      if (result.code === 200 && result.data) {
        return result.data as Task;
      }
      throw new Error(result.message || '更新任务状态失败');
    } catch (error) {
      console.error('[taskService] request failed:', error);
      throw error;
    }
  },

  deleteTask: async (id: string): Promise<void> => {
    try {
      const result = await apiClient.delete<void>(`/api/tasks/${id}`);
      if (result.code === 200) {
        return;
      }
      throw new Error(result.message || '删除任务失败');
    } catch (error) {
      console.error('[taskService] request failed:', error);
      throw error;
    }
  },
};