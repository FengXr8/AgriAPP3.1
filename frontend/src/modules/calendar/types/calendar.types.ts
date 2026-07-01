export type TaskType = 'sowing' | 'fertilize' | 'irrigate' | 'harvest' | 'spray' | 'prune' | 'other';

export type TaskPriority = 'high' | 'medium' | 'low';

export type TaskStatus = 'pending' | 'in_progress' | 'completed' | 'cancelled';

export interface Task {
  id: string;
  userId: string;
  farmId?: string;
  plotId?: string;
  cropId?: string;
  title: string;
  taskType: TaskType;
  description?: string;
  planDate: string;
  startTime?: string;
  endTime?: string;
  priority: TaskPriority;
  status: TaskStatus;
  actualDate?: string;
  createdAt: string;
  updatedAt: string;
  deleted?: number;
}

export interface TaskMonthlySummary {
  date: string;
  count: number;
  solarTerm?: string;
}

export const TASK_TYPE_LABELS: Record<TaskType, string> = {
  sowing: '播种',
  fertilize: '施肥',
  irrigate: '灌溉',
  harvest: '收获',
  spray: '喷药',
  prune: '修剪',
  other: '其他',
};

export const TASK_TYPE_COLORS: Record<TaskType, string> = {
  sowing: '#4CAF50',
  fertilize: '#FF9800',
  irrigate: '#2196F3',
  harvest: '#8BC34A',
  spray: '#9C27B0',
  prune: '#FF5722',
  other: '#9E9E9E',
};

export const TASK_PRIORITY_LABELS: Record<TaskPriority, string> = {
  high: '高',
  medium: '中',
  low: '低',
};

export const TASK_PRIORITY_COLORS: Record<TaskPriority, string> = {
  high: '#F44336',
  medium: '#FF9800',
  low: '#4CAF50',
};

export const TASK_STATUS_LABELS: Record<TaskStatus, string> = {
  pending: '待执行',
  in_progress: '进行中',
  completed: '已完成',
  cancelled: '已取消',
};