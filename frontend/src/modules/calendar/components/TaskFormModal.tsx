import { useState, useEffect } from 'react';
import { View, Text, TouchableOpacity, Modal, StyleSheet, ScrollView, TextInput, TouchableWithoutFeedback, Alert } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import type { Task, TaskType, TaskPriority } from '../types/calendar.types';
import { TASK_TYPE_LABELS, TASK_PRIORITY_LABELS } from '../types/calendar.types';
import { taskService } from '../../../domain/services/task.service';
import CalendarDatePicker from '../../crop/components/CalendarDatePicker';
import TimePicker from './TimePicker';

interface Props {
  visible: boolean;
  onClose: () => void;
  onSuccess: () => void;
  initialData?: Task | null;
  selectedDate?: string;
}

const TASK_TYPE_OPTIONS: { value: TaskType; label: string }[] = [
  { value: 'sowing', label: '播种' },
  { value: 'fertilize', label: '施肥' },
  { value: 'irrigate', label: '灌溉' },
  { value: 'harvest', label: '收获' },
  { value: 'spray', label: '打药' },
  { value: 'prune', label: '修剪' },
  { value: 'other', label: '其他' },
];

const PRIORITY_OPTIONS: { value: TaskPriority; label: string }[] = [
  { value: 'high', label: '高' },
  { value: 'medium', label: '中' },
  { value: 'low', label: '低' },
];

function FormField({
  label,
  required,
  children,
  error,
}: {
  label: string;
  required?: boolean;
  children: React.ReactNode;
  error?: string;
}) {
  return (
    <View style={styles.formField}>
      <Text style={styles.formLabel}>
        {label}
        {required && <Text style={styles.requiredMark}> *</Text>}
      </Text>
      {children}
      {error && <Text style={styles.errorText}>{error}</Text>}
    </View>
  );
}

function RadioGroup<T extends string>({
  options,
  selected,
  onSelect,
}: {
  options: { value: T; label: string }[];
  selected: T;
  onSelect: (value: T) => void;
}) {
  return (
    <View style={styles.radioGroup}>
      {options.map((option) => (
        <TouchableOpacity
          key={option.value}
          style={[
            styles.radioOption,
            selected === option.value && styles.radioOptionSelected,
          ]}
          onPress={() => onSelect(option.value)}
        >
          <View style={[styles.radioDot, selected === option.value && styles.radioDotSelected]} />
          <Text
            style={[
              styles.radioOptionText,
              selected === option.value && styles.radioOptionTextSelected,
            ]}
          >
            {option.label}
          </Text>
        </TouchableOpacity>
      ))}
    </View>
  );
}



export default function TaskFormModal({ visible, onClose, onSuccess, initialData, selectedDate }: Props) {
  const isEdit = !!initialData;

  const [formData, setFormData] = useState({
    title: '',
    taskType: 'other' as TaskType,
    planDate: '',
    priority: 'medium' as TaskPriority,
    description: '',
    startTime: '',
    endTime: '',
    cropId: '',
    plotId: '',
    farmId: '',
  });

  const [errors, setErrors] = useState<Record<string, string>>({});
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    if (visible) {
      if (initialData) {
        setFormData({
          title: initialData.title,
          taskType: initialData.taskType,
          planDate: initialData.planDate,
          priority: initialData.priority,
          description: initialData.description || '',
          startTime: initialData.startTime || '',
          endTime: initialData.endTime || '',
          cropId: initialData.cropId || '',
          plotId: initialData.plotId || '',
          farmId: initialData.farmId || '',
        });
      } else {
        setFormData({
          title: '',
          taskType: 'other',
          planDate: selectedDate || '',
          priority: 'medium',
          description: '',
          startTime: '',
          endTime: '',
          cropId: '',
          plotId: '',
          farmId: '',
        });
      }
      setErrors({});
    }
  }, [visible, initialData, selectedDate]);

  const validate = () => {
    const newErrors: Record<string, string> = {};
    if (!formData.title.trim()) {
      newErrors.title = '请输入任务标题';
    }
    if (!formData.taskType) {
      newErrors.taskType = '请选择任务类型';
    }
    if (!formData.planDate) {
      newErrors.planDate = '请选择计划日期';
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleSubmit = async () => {
    if (!validate()) {
      Alert.alert('提示', '请填写必填字段');
      return;
    }

    setLoading(true);
    try {
      if (isEdit && initialData) {
        await taskService.updateTask(initialData.id, {
          title: formData.title,
          taskType: formData.taskType,
          planDate: formData.planDate,
          priority: formData.priority,
          description: formData.description,
          startTime: formData.startTime,
          endTime: formData.endTime,
          cropId: formData.cropId || undefined,
          plotId: formData.plotId || undefined,
          farmId: formData.farmId || undefined,
        });
        Alert.alert('成功', '任务已更新');
      } else {
        await taskService.createTask({
          title: formData.title,
          taskType: formData.taskType,
          planDate: formData.planDate,
          priority: formData.priority,
          description: formData.description || undefined,
          startTime: formData.startTime || undefined,
          endTime: formData.endTime || undefined,
          cropId: formData.cropId || undefined,
          plotId: formData.plotId || undefined,
          farmId: formData.farmId || undefined,
        });
        Alert.alert('成功', '任务已创建');
      }
      onSuccess();
      onClose();
    } catch (error) {
      console.error('[TaskFormModal] 提交失败:', error);
      Alert.alert('错误', '提交失败，请检查网络连接');
    } finally {
      setLoading(false);
    }
  };

  return (
    <Modal
      visible={visible}
      transparent
      animationType="slide"
      onRequestClose={onClose}
    >
      <TouchableWithoutFeedback onPress={onClose}>
        <View style={styles.overlay}>
          <TouchableWithoutFeedback onPress={() => {}}>
            <View style={styles.content}>
              <View style={styles.header}>
                <Text style={styles.title}>
                  {isEdit ? '编辑任务' : '新建任务'}
                </Text>
                <TouchableOpacity onPress={onClose}>
                  <Text style={styles.close}>✕</Text>
                </TouchableOpacity>
              </View>

              <ScrollView style={styles.body} showsVerticalScrollIndicator={false}>
                <FormField label="任务标题" required error={errors.title}>
                  <TextInput
                    style={styles.input}
                    value={formData.title}
                    onChangeText={(text) => setFormData({ ...formData, title: text })}
                    placeholder="例如：给水稻施肥"
                    placeholderTextColor="#999"
                  />
                </FormField>

                <FormField label="任务类型" required error={errors.taskType}>
                  <RadioGroup<TaskType>
                    options={TASK_TYPE_OPTIONS}
                    selected={formData.taskType}
                    onSelect={(value) => setFormData({ ...formData, taskType: value })}
                  />
                </FormField>

                <CalendarDatePicker
                  label="计划日期"
                  required
                  value={formData.planDate}
                  placeholder="请选择计划日期"
                  error={errors.planDate}
                  onChange={(date) => setFormData({ ...formData, planDate: date })}
                />

                <FormField label="优先级">
                  <RadioGroup<TaskPriority>
                    options={PRIORITY_OPTIONS}
                    selected={formData.priority}
                    onSelect={(value) => setFormData({ ...formData, priority: value })}
                  />
                </FormField>

                <TimePicker
                  label="开始时间"
                  value={formData.startTime}
                  placeholder="请选择开始时间"
                  onChange={(time) => setFormData({ ...formData, startTime: time })}
                />

                <TimePicker
                  label="结束时间"
                  value={formData.endTime}
                  placeholder="请选择结束时间"
                  onChange={(time) => setFormData({ ...formData, endTime: time })}
                />

                <FormField label="任务描述">
                  <TextInput
                    style={styles.inputMultiline}
                    value={formData.description}
                    onChangeText={(text) => setFormData({ ...formData, description: text })}
                    placeholder="填写任务描述..."
                    placeholderTextColor="#999"
                    multiline
                    numberOfLines={4}
                    textAlignVertical="top"
                  />
                </FormField>
              </ScrollView>

              <View style={styles.footer}>
                <TouchableOpacity style={styles.cancelButton} onPress={onClose}>
                  <Text style={styles.cancelText}>取消</Text>
                </TouchableOpacity>
                <TouchableOpacity style={styles.submitButton} onPress={handleSubmit} disabled={loading}>
                  <Text style={styles.submitText}>{loading ? '提交中...' : '保存'}</Text>
                </TouchableOpacity>
              </View>
            </View>
          </TouchableWithoutFeedback>
        </View>
      </TouchableWithoutFeedback>
    </Modal>
  );
}

const styles = StyleSheet.create({
  overlay: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.5)',
    justifyContent: 'flex-end',
  },
  content: {
    backgroundColor: '#fff',
    borderTopLeftRadius: 24,
    borderTopRightRadius: 24,
    height: '85%',
    maxHeight: '90%',
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    padding: 20,
    borderBottomWidth: 1,
    borderBottomColor: '#eee',
  },
  title: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#333',
  },
  close: {
    fontSize: 24,
    color: '#999',
    padding: 4,
  },
  body: {
    flex: 1,
    padding: 20,
  },
  formField: {
    marginBottom: 16,
  },
  formLabel: {
    fontSize: 14,
    color: '#333',
    marginBottom: 8,
    fontWeight: '500',
  },
  requiredMark: {
    color: '#D32F2F',
  },
  input: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 10,
    padding: 14,
    fontSize: 16,
    color: '#333',
    backgroundColor: '#f9f9f9',
  },
  inputMultiline: {
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 10,
    padding: 14,
    fontSize: 16,
    color: '#333',
    backgroundColor: '#f9f9f9',
    minHeight: 100,
  },
  dateInput: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 10,
    padding: 14,
    backgroundColor: '#f9f9f9',
  },
  dateInputText: {
    fontSize: 16,
    color: '#333',
  },
  dateInputPlaceholder: {
    fontSize: 16,
    color: '#999',
  },
  errorText: {
    fontSize: 12,
    color: '#D32F2F',
    marginTop: 4,
  },
  radioGroup: {
    flexDirection: 'row',
    flexWrap: 'wrap',
    gap: 8,
  },
  radioOption: {
    flexDirection: 'row',
    alignItems: 'center',
    paddingHorizontal: 14,
    paddingVertical: 10,
    borderRadius: 10,
    backgroundColor: '#f5f5f5',
    borderWidth: 1,
    borderColor: '#ddd',
  },
  radioOptionSelected: {
    backgroundColor: '#E8F5E9',
    borderColor: '#4CAF50',
  },
  radioDot: {
    width: 14,
    height: 14,
    borderRadius: 7,
    backgroundColor: '#ddd',
    marginRight: 6,
  },
  radioDotSelected: {
    backgroundColor: '#4CAF50',
  },
  radioOptionText: {
    fontSize: 14,
    color: '#666',
  },
  radioOptionTextSelected: {
    color: '#4CAF50',
    fontWeight: '600',
  },
  footer: {
    flexDirection: 'row',
    gap: 12,
    padding: 20,
    paddingBottom: 32,
    borderTopWidth: 1,
    borderTopColor: '#eee',
  },
  cancelButton: {
    flex: 1,
    paddingVertical: 14,
    borderRadius: 12,
    backgroundColor: '#f5f5f5',
    alignItems: 'center',
  },
  cancelText: {
    fontSize: 16,
    color: '#666',
    fontWeight: '500',
  },
  submitButton: {
    flex: 1,
    paddingVertical: 14,
    borderRadius: 12,
    backgroundColor: '#4CAF50',
    alignItems: 'center',
  },
  submitText: {
    fontSize: 16,
    color: '#fff',
    fontWeight: '600',
  },
});