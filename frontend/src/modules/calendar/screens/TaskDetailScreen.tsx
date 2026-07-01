import { useState, useEffect } from 'react';
import { View, Text, TouchableOpacity, ScrollView, StyleSheet, Alert } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useNavigation, useRoute } from '@react-navigation/native';
import type { Task } from '../types/calendar.types';
import { TASK_TYPE_LABELS, TASK_TYPE_COLORS, TASK_PRIORITY_LABELS, TASK_PRIORITY_COLORS, TASK_STATUS_LABELS } from '../types/calendar.types';
import { taskService } from '../../../domain/services/task.service';
import TaskFormModal from '../components/TaskFormModal';

type TaskDetailRouteParams = {
  taskId: string;
};

function getStatusColor(status: string): string {
  switch (status) {
    case 'completed':
      return '#4CAF50';
    case 'in_progress':
      return '#FF9800';
    case 'cancelled':
      return '#9E9E9E';
    default:
      return '#2196F3';
  }
}

function getStatusBgColor(status: string): string {
  switch (status) {
    case 'completed':
      return '#E8F5E9';
    case 'in_progress':
      return '#FFF3E0';
    case 'cancelled':
      return '#F5F5F5';
    default:
      return '#E3F2FD';
  }
}

function formatDateTime(dateTime?: string): string {
  if (!dateTime) return '未知';
  return dateTime.replace('T', ' ').substring(0, 19);
}

export default function TaskDetailScreen() {
  const navigation = useNavigation();
  const route = useRoute();
  const taskId = (route.params as TaskDetailRouteParams)?.taskId;

  const [task, setTask] = useState<Task | null>(null);
  const [loading, setLoading] = useState(true);
  const [showEditModal, setShowEditModal] = useState(false);

  useEffect(() => {
    loadTask();
  }, [taskId]);

  const loadTask = async () => {
    if (!taskId) return;
    setLoading(true);
    try {
      const data = await taskService.getTaskById(taskId);
      setTask(data);
    } catch (error) {
      console.error('[TaskDetailScreen] 加载任务失败:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleStatusChange = async (status: string) => {
    if (!taskId) return;
    try {
      await taskService.updateTaskStatus(taskId, status);
      loadTask();
    } catch (error) {
      console.error('[TaskDetailScreen] 更新状态失败:', error);
    }
  };

  const handleDelete = () => {
    Alert.alert(
      '确认删除',
      '删除后无法恢复，确定要删除此任务吗？',
      [
        { text: '取消', style: 'cancel' },
        {
          text: '删除',
          style: 'destructive',
          onPress: async () => {
            if (!taskId) return;
            try {
              await taskService.deleteTask(taskId);
              navigation.goBack();
            } catch (error) {
              console.error('[TaskDetailScreen] 删除失败:', error);
            }
          },
        },
      ]
    );
  };

  const handleEditSuccess = () => {
    setShowEditModal(false);
    loadTask();
  };

  const getStatusAction = () => {
    if (!task) return null;
    switch (task.status) {
      case 'pending':
        return { label: '开始执行', status: 'in_progress', color: '#FF9800' };
      case 'in_progress':
        return { label: '完成任务', status: 'completed', color: '#4CAF50' };
      case 'completed':
        return { label: '重新打开', status: 'pending', color: '#2196F3' };
      case 'cancelled':
        return { label: '重新打开', status: 'pending', color: '#2196F3' };
      default:
        return null;
    }
  };

  const statusAction = getStatusAction();

  if (loading) {
    return (
      <View style={styles.loadingContainer}>
        <Text style={styles.loadingText}>加载中...</Text>
      </View>
    );
  }

  if (!task) {
    return (
      <View style={styles.page}>
        <View style={styles.header}>
          <TouchableOpacity style={styles.backButton} onPress={() => navigation.goBack()}>
            <Ionicons name="arrow-back" size={24} color="#333" />
          </TouchableOpacity>
          <Text style={styles.headerTitle}>任务详情</Text>
          <View style={styles.headerPlaceholder} />
        </View>
        <View style={styles.emptyState}>
          <Text style={styles.emptyText}>任务不存在</Text>
        </View>
      </View>
    );
  }

  return (
    <View style={styles.page}>
      <View style={styles.header}>
        <TouchableOpacity style={styles.backButton} onPress={() => navigation.goBack()}>
          <Ionicons name="arrow-back" size={24} color="#333" />
        </TouchableOpacity>
        <Text style={styles.headerTitle}>任务详情</Text>
        <TouchableOpacity style={styles.editButton} onPress={() => setShowEditModal(true)}>
          <Ionicons name="pencil-outline" size={22} color="#4CAF50" />
        </TouchableOpacity>
      </View>

      <ScrollView style={styles.content} showsVerticalScrollIndicator={false}>
        <View style={styles.titleCard}>
          <View style={[styles.typeBadge, { backgroundColor: `${TASK_TYPE_COLORS[task.taskType]}20` }]}>
            <Text style={{ color: TASK_TYPE_COLORS[task.taskType], fontSize: 12, fontWeight: '600' }}>
              {TASK_TYPE_LABELS[task.taskType]}
            </Text>
          </View>
          <Text style={styles.taskTitle}>{task.title}</Text>
          <View style={[styles.statusBadge, { backgroundColor: getStatusBgColor(task.status) }]}>
            <Text style={[styles.statusText, { color: getStatusColor(task.status) }]}>
              {TASK_STATUS_LABELS[task.status]}
            </Text>
          </View>
        </View>

        <View style={styles.infoCard}>
          <View style={styles.section}>
            <Text style={styles.sectionTitle}>基本信息</Text>
            
            <View style={styles.infoRow}>
              <Ionicons name="calendar" size={16} color="#999" />
              <Text style={styles.infoLabel}>计划日期</Text>
              <Text style={styles.infoValue}>{task.planDate}</Text>
            </View>

            <View style={styles.infoRow}>
              <Ionicons name="time-outline" size={16} color="#999" />
              <Text style={styles.infoLabel}>时间</Text>
              <Text style={styles.infoValue}>
                {task.startTime || '未设置'}
                {task.startTime && task.endTime && ` - ${task.endTime}`}
              </Text>
            </View>

            <View style={styles.infoRow}>
              <Ionicons name="flag" size={16} color="#999" />
              <Text style={styles.infoLabel}>优先级</Text>
              <View style={styles.priorityRow}>
                <View style={[styles.priorityDot, { backgroundColor: TASK_PRIORITY_COLORS[task.priority] }]} />
                <Text style={styles.infoValue}>{TASK_PRIORITY_LABELS[task.priority]}</Text>
              </View>
            </View>
          </View>

          {task.description && (
            <View style={styles.section}>
              <Text style={styles.sectionTitle}>任务描述</Text>
              <Text style={styles.description}>{task.description}</Text>
            </View>
          )}

          {(task.cropId || task.plotId || task.farmId) && (
            <View style={styles.section}>
              <Text style={styles.sectionTitle}>关联信息</Text>
              {task.farmId && (
                <View style={styles.infoRow}>
                  <Ionicons name="home" size={16} color="#999" />
                  <Text style={styles.infoLabel}>农场</Text>
                  <Text style={styles.infoValue}>农场 {task.farmId}</Text>
                </View>
              )}
              {task.plotId && (
                <View style={styles.infoRow}>
                  <Ionicons name="map" size={16} color="#999" />
                  <Text style={styles.infoLabel}>地块</Text>
                  <Text style={styles.infoValue}>地块 {task.plotId}</Text>
                </View>
              )}
              {task.cropId && (
                <View style={styles.infoRow}>
                  <Ionicons name="leaf" size={16} color="#999" />
                  <Text style={styles.infoLabel}>作物</Text>
                  <Text style={styles.infoValue}>作物 {task.cropId}</Text>
                </View>
              )}
            </View>
          )}

          <View style={styles.section}>
            <Text style={styles.sectionTitle}>时间记录</Text>
            <View style={styles.infoRow}>
              <Ionicons name="create" size={16} color="#999" />
              <Text style={styles.infoLabel}>创建时间</Text>
              <Text style={styles.infoValue}>{formatDateTime(task.createdAt)}</Text>
            </View>
            <View style={styles.infoRow}>
              <Ionicons name="refresh" size={16} color="#999" />
              <Text style={styles.infoLabel}>更新时间</Text>
              <Text style={styles.infoValue}>{formatDateTime(task.updatedAt)}</Text>
            </View>
            {task.actualDate && (
              <View style={styles.infoRow}>
                <Ionicons name="checkmark-circle" size={16} color="#4CAF50" />
                <Text style={styles.infoLabel}>完成时间</Text>
                <Text style={styles.infoValue}>{task.actualDate}</Text>
              </View>
            )}
          </View>
        </View>

        <View style={styles.footerSpace} />
      </ScrollView>

      <View style={styles.bottomBar}>
        {task.status !== 'cancelled' && task.status !== 'completed' && (
          <TouchableOpacity
            style={[styles.actionButton, { backgroundColor: statusAction?.color }]}
            onPress={() => statusAction && handleStatusChange(statusAction.status)}
          >
            <Ionicons name="play" size={18} color="#fff" />
            <Text style={styles.actionButtonText}>{statusAction?.label}</Text>
          </TouchableOpacity>
        )}
        {task.status !== 'completed' && task.status !== 'cancelled' && (
          <TouchableOpacity
            style={styles.cancelButton}
            onPress={() => handleStatusChange('cancelled')}
          >
            <Text style={styles.cancelButtonText}>取消</Text>
          </TouchableOpacity>
        )}
        <TouchableOpacity
          style={styles.deleteButton}
          onPress={handleDelete}
        >
          <Ionicons name="trash-outline" size={18} color="#999" />
          <Text style={styles.deleteButtonText}>删除</Text>
        </TouchableOpacity>
      </View>

      <TaskFormModal
        visible={showEditModal}
        onClose={() => setShowEditModal(false)}
        onSuccess={handleEditSuccess}
        initialData={task}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  page: {
    flex: 1,
    backgroundColor: '#f8f9fa',
  },
  loadingContainer: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#f8f9fa',
  },
  loadingText: {
    fontSize: 16,
    color: '#999',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 16,
    paddingTop: 40,
    backgroundColor: '#fff',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.06,
    shadowRadius: 8,
    elevation: 3,
  },
  backButton: {
    width: 40,
    height: 40,
    justifyContent: 'center',
    alignItems: 'center',
  },
  headerTitle: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
  },
  headerPlaceholder: {
    width: 40,
  },
  editButton: {
    width: 40,
    height: 40,
    justifyContent: 'center',
    alignItems: 'center',
  },
  content: {
    flex: 1,
    padding: 16,
  },
  titleCard: {
    backgroundColor: '#fff',
    borderRadius: 20,
    padding: 20,
    marginBottom: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.06,
    shadowRadius: 8,
    elevation: 3,
  },
  typeBadge: {
    alignSelf: 'flex-start',
    paddingHorizontal: 10,
    paddingVertical: 4,
    borderRadius: 8,
    marginBottom: 12,
  },
  taskTitle: {
    fontSize: 22,
    fontWeight: 'bold',
    color: '#333',
    marginBottom: 12,
  },
  statusBadge: {
    alignSelf: 'flex-start',
    paddingHorizontal: 12,
    paddingVertical: 4,
    borderRadius: 12,
  },
  statusText: {
    fontSize: 13,
    fontWeight: '600',
  },
  infoCard: {
    backgroundColor: '#fff',
    borderRadius: 16,
    padding: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.06,
    shadowRadius: 8,
    elevation: 3,
  },
  section: {
    marginBottom: 20,
  },
  sectionTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: '#4CAF50',
    marginBottom: 12,
  },
  infoRow: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingVertical: 8,
    borderBottomWidth: 1,
    borderBottomColor: '#f5f5f5',
  },
  infoLabel: {
    fontSize: 14,
    color: '#666',
    marginLeft: 8,
    width: 80,
  },
  infoValue: {
    flex: 1,
    fontSize: 14,
    color: '#333',
    textAlign: 'right',
  },
  priorityRow: {
    flex: 1,
    flexDirection: 'row',
    alignItems: 'center',
    justifyContent: 'flex-end',
    gap: 6,
  },
  priorityDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
  },
  description: {
    fontSize: 14,
    color: '#555',
    lineHeight: 20,
    padding: 12,
    backgroundColor: '#f9f9f9',
    borderRadius: 10,
  },
  footerSpace: {
    height: 100,
  },
  bottomBar: {
    flexDirection: 'row',
    gap: 12,
    padding: 16,
    paddingBottom: 32,
    backgroundColor: '#fff',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: -2 },
    shadowOpacity: 0.06,
    shadowRadius: 8,
    elevation: 3,
  },
  actionButton: {
    flex: 2,
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    gap: 6,
    paddingVertical: 14,
    borderRadius: 12,
  },
  actionButtonText: {
    fontSize: 16,
    color: '#fff',
    fontWeight: '600',
  },
  cancelButton: {
    flex: 1,
    paddingVertical: 14,
    borderRadius: 12,
    backgroundColor: '#f5f5f5',
    alignItems: 'center',
  },
  cancelButtonText: {
    fontSize: 16,
    color: '#666',
    fontWeight: '500',
  },
  deleteButton: {
    flex: 1,
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    gap: 6,
    paddingVertical: 14,
    borderRadius: 12,
    backgroundColor: '#fff',
    borderWidth: 1,
    borderColor: '#eee',
  },
  deleteButtonText: {
    fontSize: 16,
    color: '#999',
    fontWeight: '500',
  },
  emptyState: {
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
  },
  emptyText: {
    fontSize: 16,
    color: '#999',
  },
});