import React from 'react';
import { View, Text, TouchableOpacity, StyleSheet, ScrollView } from 'react-native';
import type { TaskType, TaskStatus } from '../types/calendar.types';
import { TASK_TYPE_LABELS, TASK_STATUS_LABELS } from '../types/calendar.types';

interface TaskFilterBarProps {
  filterStatus: string;
  filterType: string;
  onFilterChange: (status: string, type: string) => void;
}

const STATUS_OPTIONS: { value: string; label: string }[] = [
  { value: 'all', label: '全部' },
  { value: 'pending', label: '待执行' },
  { value: 'in_progress', label: '进行中' },
  { value: 'completed', label: '已完成' },
  { value: 'cancelled', label: '已取消' },
];

const TYPE_OPTIONS: { value: string; label: string }[] = [
  { value: 'all', label: '全部' },
  { value: 'sowing', label: '播种' },
  { value: 'fertilize', label: '施肥' },
  { value: 'irrigate', label: '灌溉' },
  { value: 'harvest', label: '收获' },
  { value: 'spray', label: '打药' },
  { value: 'prune', label: '修剪' },
  { value: 'other', label: '其他' },
];

export default function TaskFilterBar({ filterStatus, filterType, onFilterChange }: TaskFilterBarProps) {
  const handleStatusChange = (status: string) => {
    onFilterChange(status, filterType);
  };

  const handleTypeChange = (type: string) => {
    onFilterChange(filterStatus, type);
  };

  return (
    <View style={styles.filterBar}>
      <View style={styles.filterSection}>
        <Text style={styles.filterLabel}>状态</Text>
        <ScrollView
          horizontal
          showsHorizontalScrollIndicator={false}
          style={styles.filterScroll}
        >
          <View style={styles.filterChipRow}>
            {STATUS_OPTIONS.map(option => (
              <TouchableOpacity
                key={option.value}
                style={[
                  styles.statusChip,
                  filterStatus === option.value && styles.statusChipActive,
                ]}
                onPress={() => handleStatusChange(option.value)}
                activeOpacity={0.7}
              >
                <Text
                  style={[
                    styles.statusChipText,
                    filterStatus === option.value && styles.statusChipTextActive,
                  ]}
                >
                  {option.label}
                </Text>
              </TouchableOpacity>
            ))}
          </View>
        </ScrollView>
      </View>

      <View style={styles.filterSection}>
        <Text style={styles.filterLabel}>类型</Text>
        <ScrollView
          horizontal
          showsHorizontalScrollIndicator={false}
          style={styles.filterScroll}
        >
          <View style={styles.filterChipRow}>
            {TYPE_OPTIONS.map(option => (
              <TouchableOpacity
                key={option.value}
                style={[
                  styles.typeChip,
                  filterType === option.value && styles.typeChipActive,
                ]}
                onPress={() => handleTypeChange(option.value)}
                activeOpacity={0.7}
              >
                <Text
                  style={[
                    styles.typeChipText,
                    filterType === option.value && styles.typeChipTextActive,
                  ]}
                >
                  {option.label}
                </Text>
              </TouchableOpacity>
            ))}
          </View>
        </ScrollView>
      </View>
    </View>
  );
}

const styles = StyleSheet.create({
  filterBar: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 14,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.06,
    shadowRadius: 8,
    elevation: 3,
  },
  filterSection: {
    marginBottom: 12,
  },
  filterSectionLast: {
    marginBottom: 0,
  },
  filterLabel: {
    fontSize: 13,
    fontWeight: '600',
    color: '#666',
    marginBottom: 8,
  },
  filterScroll: {
    flex: 1,
  },
  filterChipRow: {
    flexDirection: 'row',
    gap: 8,
    paddingRight: 8,
  },
  statusChip: {
    paddingHorizontal: 14,
    paddingVertical: 6,
    borderRadius: 20,
    backgroundColor: '#f5f5f5',
    borderWidth: 1,
    borderColor: 'transparent',
  },
  statusChipActive: {
    backgroundColor: '#E8F5E9',
    borderColor: '#4CAF50',
  },
  statusChipText: {
    fontSize: 13,
    color: '#666',
    fontWeight: '500',
  },
  statusChipTextActive: {
    color: '#4CAF50',
    fontWeight: '600',
  },
  typeChip: {
    paddingHorizontal: 12,
    paddingVertical: 5,
    borderRadius: 8,
    backgroundColor: '#f8f9fa',
    borderWidth: 1,
    borderColor: '#e0e0e0',
  },
  typeChipActive: {
    backgroundColor: '#4CAF50',
    borderColor: '#4CAF50',
  },
  typeChipText: {
    fontSize: 12,
    color: '#666',
    fontWeight: '500',
  },
  typeChipTextActive: {
    color: '#fff',
    fontWeight: '600',
  },
});
