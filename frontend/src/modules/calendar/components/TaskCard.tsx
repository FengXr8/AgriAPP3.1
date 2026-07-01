import { View, Text, TouchableOpacity, StyleSheet } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import type { Task } from '../types/calendar.types';
import { TASK_TYPE_LABELS, TASK_TYPE_COLORS, TASK_PRIORITY_COLORS, TASK_STATUS_LABELS } from '../types/calendar.types';

interface Props {
  task: Task;
  onPress: () => void;
}

export default function TaskCard({ task, onPress }: Props) {
  return (
    <TouchableOpacity style={styles.card} onPress={onPress}>
      <View style={[styles.typeIcon, { backgroundColor: `${TASK_TYPE_COLORS[task.taskType]}20` }]}>
        <Text style={{ color: TASK_TYPE_COLORS[task.taskType], fontSize: 14, fontWeight: 'bold' }}>
          {TASK_TYPE_LABELS[task.taskType][0]}
        </Text>
      </View>

      <View style={styles.info}>
        <View style={styles.header}>
          <Text style={styles.title} numberOfLines={1}>{task.title}</Text>
          <View style={[styles.priorityDot, { backgroundColor: TASK_PRIORITY_COLORS[task.priority] }]} />
        </View>

        <View style={styles.metaRow}>
          <Text style={styles.typeLabel}>{TASK_TYPE_LABELS[task.taskType]}</Text>
          <Text style={styles.dateLabel}>{task.planDate}</Text>
        </View>

        <View style={styles.statusRow}>
          <View style={[styles.statusBadge, { backgroundColor: getStatusBgColor(task.status) }]}>
            <Text style={[styles.statusText, { color: getStatusColor(task.status) }]}>
              {TASK_STATUS_LABELS[task.status]}
            </Text>
          </View>
          {task.startTime && (
            <Text style={styles.timeLabel}>
              <Ionicons name="time-outline" size={12} color="#999" />
              {task.startTime}
              {task.endTime && ` - ${task.endTime}`}
            </Text>
          )}
        </View>
      </View>

      <Ionicons name="chevron-forward" size={18} color="#ccc" />
    </TouchableOpacity>
  );
}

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

const styles = StyleSheet.create({
  card: {
    flexDirection: 'row',
    alignItems: 'center',
    backgroundColor: '#fff',
    borderRadius: 14,
    padding: 14,
    marginBottom: 10,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.05,
    shadowRadius: 8,
    elevation: 2,
  },
  typeIcon: {
    width: 40,
    height: 40,
    borderRadius: 12,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  info: {
    flex: 1,
  },
  header: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 4,
  },
  title: {
    flex: 1,
    fontSize: 15,
    fontWeight: '600',
    color: '#333',
  },
  priorityDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    marginLeft: 8,
  },
  metaRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
    marginBottom: 4,
  },
  typeLabel: {
    fontSize: 12,
    color: '#666',
  },
  dateLabel: {
    fontSize: 12,
    color: '#999',
  },
  statusRow: {
    flexDirection: 'row',
    alignItems: 'center',
    gap: 8,
  },
  statusBadge: {
    paddingHorizontal: 8,
    paddingVertical: 2,
    borderRadius: 6,
  },
  statusText: {
    fontSize: 11,
    fontWeight: '500',
  },
  timeLabel: {
    fontSize: 11,
    color: '#999',
    flexDirection: 'row',
    alignItems: 'center',
    gap: 2,
  },
});