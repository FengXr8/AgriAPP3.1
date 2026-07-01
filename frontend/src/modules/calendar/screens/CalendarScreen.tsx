import { useState, useEffect, useCallback, useMemo } from 'react';
import { View, Text, TouchableOpacity, ScrollView, StyleSheet, FlatList, Dimensions } from 'react-native';
import { Ionicons } from '@expo/vector-icons';
import { useFocusEffect, useNavigation } from '@react-navigation/native';
import type { Task, TaskMonthlySummary } from '../types/calendar.types';
import { taskService } from '../../../domain/services/task.service';
import {
  TASK_TYPE_LABELS,
  TASK_TYPE_COLORS,
  TASK_PRIORITY_COLORS,
  TASK_STATUS_LABELS,
} from '../types/calendar.types';
import SolarTermBadge from '../components/SolarTermBadge';
import TaskFilterBar from '../components/TaskFilterBar';
import TaskFormModal from '../components/TaskFormModal';
import { getSolarTerm, getSolarTermMonth, getSolarTermInfo, getSolarTermAdvice, SolarTermInfo } from '../utils/solarTerm';
import { getCalendarLunarInfo } from '../../crop/utils/lunarCalendar';

const WEEKDAYS = ['一', '二', '三', '四', '五', '六', '日'];

function getDaysInMonth(year: number, month: number): Date[] {
  const days: Date[] = [];
  const firstDay = new Date(year, month, 1);
  const lastDay = new Date(year, month + 1, 0);

  const startingDay = (firstDay.getDay() + 6) % 7;
  for (let i = 0; i < startingDay; i++) {
    days.push(new Date(year, month, -i));
  }

  for (let i = 1; i <= lastDay.getDate(); i++) {
    days.push(new Date(year, month, i));
  }

  return days;
}

function formatDate(date: Date): string {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}

function isToday(date: Date): boolean {
  const today = new Date();
  return (
    date.getDate() === today.getDate() &&
    date.getMonth() === today.getMonth() &&
    date.getFullYear() === today.getFullYear()
  );
}

export default function CalendarScreen() {
  const navigation = useNavigation();
  const [currentDate, setCurrentDate] = useState(new Date());
  const [selectedDate, setSelectedDate] = useState<string | null>(null);
  const [monthlySummary, setMonthlySummary] = useState<TaskMonthlySummary[]>([]);
  const [selectedTasks, setSelectedTasks] = useState<Task[]>([]);
  const [loading, setLoading] = useState(true);
  const [solarTerms, setSolarTerms] = useState<SolarTermInfo[]>([]);
  const [selectedSolarTerm, setSelectedSolarTerm] = useState<SolarTermInfo | null>(null);
  const [filterStatus, setFilterStatus] = useState<string>('all');
  const [filterType, setFilterType] = useState<string>('all');
  const [windowWidth, setWindowWidth] = useState(Dimensions.get('window').width);
  const [showTaskModal, setShowTaskModal] = useState(false);

  useEffect(() => {
    const handleResize = () => {
      setWindowWidth(Dimensions.get('window').width);
    };
    const subscription = Dimensions.addEventListener('change', handleResize);
    return () => subscription?.remove();
  }, []);

  const year = currentDate.getFullYear();
  const month = currentDate.getMonth();

  const fontSize = useMemo(() => {
    const baseFontSize = 14;
    const baseWidth = 375;
    const scale = Math.min(windowWidth / baseWidth, 2);
    return Math.round(baseFontSize * scale);
  }, [windowWidth]);

  const loadMonthlySummary = useCallback(async () => {
    setLoading(true);
    try {
      const summary = await taskService.getMonthlySummary(year, month + 1);
      setMonthlySummary(summary);
      // 加载当月节气
      const terms = getSolarTermMonth(year, month + 1);
      setSolarTerms(terms);
    } catch (error) {
      console.error('[CalendarScreen] 加载月历摘要失败:', error);
      setMonthlySummary([]);
      setSolarTerms([]);
    } finally {
      setLoading(false);
    }
  }, [year, month]);

  const loadTasksForDate = useCallback(async (date: string) => {
    try {
      const tasks = await taskService.getTasks({ date });
      setSelectedTasks(tasks);
    } catch (error) {
      console.error('[CalendarScreen] 加载日期任务失败:', error);
      setSelectedTasks([]);
    }
  }, []);

  useEffect(() => {
    loadMonthlySummary();
  }, [loadMonthlySummary]);

  useFocusEffect(
    useCallback(() => {
      loadMonthlySummary();
    }, [loadMonthlySummary])
  );

  const handlePrevMonth = () => {
    setCurrentDate(new Date(year, month - 1, 1));
    setSelectedDate(null);
    setSelectedTasks([]);
    setSelectedSolarTerm(null);
  };

  const handleNextMonth = () => {
    setCurrentDate(new Date(year, month + 1, 1));
    setSelectedDate(null);
    setSelectedTasks([]);
    setSelectedSolarTerm(null);
  };

  const handleToday = () => {
    setCurrentDate(new Date());
    const todayStr = formatDate(new Date());
    setSelectedDate(todayStr);
    loadTasksForDate(todayStr);
    const termInfo = getSolarTermInfo(todayStr);
    setSelectedSolarTerm(termInfo);
  };

  const days = getDaysInMonth(year, month);

  const getTaskCount = (dateStr: string): number => {
    const item = monthlySummary.find(s => s.date === dateStr);
    return item?.count || 0;
  };

  const getSolarTermForDate = (dateStr: string): string | null => {
    const term = solarTerms.find(t => t.date === dateStr);
    return term?.name || null;
  };

  const handleFilterChange = (status: string, type: string) => {
    setFilterStatus(status);
    setFilterType(type);
  };

  const filteredTasks = useMemo(() => {
    return selectedTasks.filter(task => {
      const statusMatch = filterStatus === 'all' || task.status === filterStatus;
      const typeMatch = filterType === 'all' || task.taskType === filterType;
      return statusMatch && typeMatch;
    });
  }, [selectedTasks, filterStatus, filterType]);

  const handleDateSelect = (date: Date) => {
    const dateStr = formatDate(date);
    setSelectedDate(dateStr);
    loadTasksForDate(dateStr);
    const termInfo = getSolarTermInfo(dateStr);
    setSelectedSolarTerm(termInfo);
    setFilterStatus('all');
    setFilterType('all');
  };

  const renderDay = ({ item }: { item: Date }) => {
    const dateStr = formatDate(item);
    const day = item.getDate();
    const isCurrentMonth = item.getMonth() === month;
    const isSelected = selectedDate === dateStr;
    const isDayToday = isToday(item);
    const taskCount = getTaskCount(dateStr);
    const solarTerm = isCurrentMonth ? getSolarTermForDate(dateStr) : null;
    const lunarInfo = isCurrentMonth ? getCalendarLunarInfo(dateStr) : null;

    return (
      <TouchableOpacity
        key={dateStr}
        style={[
          styles.dayCell,
          !isCurrentMonth && styles.dayCellOtherMonth,
          isSelected && styles.dayCellSelected,
          isDayToday && isCurrentMonth && !isSelected && styles.dayCellToday,
        ]}
        onPress={() => isCurrentMonth && handleDateSelect(item)}
      >
        <Text
          style={[
            styles.dayText,
            !isCurrentMonth && styles.dayTextOtherMonth,
            isSelected && styles.dayTextSelected,
            isDayToday && isCurrentMonth && !isSelected && styles.dayTextToday,
            { fontSize },
          ]}
        >
          {day}
        </Text>
        {lunarInfo && (
          <Text
            style={[
              styles.lunarText,
              lunarInfo.type === 'solarTerm' && styles.solarTermText,
              isSelected && styles.lunarTextSelected,
              { fontSize: Math.round(fontSize * 0.7) },
            ]}
          >
            {lunarInfo.text}
          </Text>
        )}
        {solarTerm && (
          <SolarTermBadge name={solarTerm} size="small" />
        )}
        {isCurrentMonth && taskCount > 0 && (
          <View style={styles.taskBadge}>
            <Text style={styles.taskBadgeText}>{taskCount}</Text>
          </View>
        )}
      </TouchableOpacity>
    );
  };

  const renderTask = ({ item }: { item: Task }) => (
    <View key={item.id} style={styles.taskItem}>
      <View style={[styles.taskTypeIcon, { backgroundColor: `${TASK_TYPE_COLORS[item.taskType]}20` }]}>
        <Text style={{ color: TASK_TYPE_COLORS[item.taskType], fontSize: 12 }}>
          {TASK_TYPE_LABELS[item.taskType][0]}
        </Text>
      </View>
      <View style={styles.taskContent}>
        <View style={styles.taskHeader}>
          <Text style={styles.taskTitle}>{item.title}</Text>
          <View style={[styles.priorityDot, { backgroundColor: TASK_PRIORITY_COLORS[item.priority] }]} />
        </View>
        <Text style={styles.taskInfo}>
          {TASK_TYPE_LABELS[item.taskType]} · {TASK_STATUS_LABELS[item.status]}
        </Text>
        {item.startTime && (
          <Text style={styles.taskTime}>{item.startTime} - {item.endTime || ''}</Text>
        )}
      </View>
    </View>
  );

  return (
    <View style={styles.page}>
      <View style={styles.header}>
        <View style={styles.headerTop}>
          <TouchableOpacity style={styles.backButton} onPress={() => navigation.goBack()}>
            <Ionicons name="arrow-back" size={24} color="#333" />
          </TouchableOpacity>
          <Text style={styles.monthText}>{year}年{month + 1}月</Text>
          <View style={styles.headerRightPlaceholder} />
        </View>

        <View style={styles.headerBottom}>
          <TouchableOpacity style={styles.navButton} onPress={handlePrevMonth}>
            <Ionicons name="chevron-back" size={24} color="#333" />
          </TouchableOpacity>
          <TouchableOpacity onPress={handleToday} style={styles.todayButton}>
            <Text style={styles.todayText}>今天</Text>
          </TouchableOpacity>
          <TouchableOpacity style={styles.navButton} onPress={handleNextMonth}>
            <Ionicons name="chevron-forward" size={24} color="#333" />
          </TouchableOpacity>
        </View>
      </View>

      <ScrollView style={styles.calendarScrollView} showsVerticalScrollIndicator={false}>
        <View style={styles.calendarGrid}>
          <View style={styles.weekdaysRow}>
            {WEEKDAYS.map(day => (
              <Text key={day} style={styles.weekdayText}>
                {day}
              </Text>
            ))}
          </View>
          {loading ? (
            <View style={styles.loadingPlaceholder}>
              <Text style={styles.loadingText}>加载中...</Text>
            </View>
          ) : (
            <FlatList
              data={days}
              renderItem={renderDay}
              numColumns={7}
              keyExtractor={formatDate}
              style={styles.daysGrid}
              contentContainerStyle={styles.daysGridContent}
              columnWrapperStyle={styles.dayRow}
            />
          )}
        </View>

        <View style={styles.tasksSection}>
          <View style={styles.sectionHeader}>
            <Text style={styles.sectionTitle}>
              {selectedDate ? `${selectedDate} 任务列表` : '选择日期查看任务'}
            </Text>
            <TouchableOpacity style={styles.addButton} onPress={() => setShowTaskModal(true)}>
              <Ionicons name="add" size={20} color="#4CAF50" />
              <Text style={styles.addButtonText}>新建任务</Text>
            </TouchableOpacity>
          </View>

          {/* 节气信息卡片 */}
          {selectedSolarTerm && (
            <View style={styles.solarTermCard}>
              <View style={styles.solarTermHeader}>
                <Ionicons name="leaf" size={18} color="#4CAF50" />
                <Text style={styles.solarTermTitle}>今日节气</Text>
                <SolarTermBadge name={selectedSolarTerm.name} size="medium" />
              </View>
              <Text style={styles.solarTermAdvice}>{selectedSolarTerm.advice}</Text>
            </View>
          )}

          {/* 任务筛选栏 */}
          {selectedDate && (
            <TaskFilterBar
              filterStatus={filterStatus}
              filterType={filterType}
              onFilterChange={handleFilterChange}
            />
          )}

          {filteredTasks.length > 0 ? (
            <FlatList
              data={filteredTasks}
              renderItem={renderTask}
              keyExtractor={item => item.id}
              style={styles.taskList}
              showsVerticalScrollIndicator={false}
            />
          ) : (
            <View style={styles.emptyState}>
              <Ionicons name="calendar-outline" size={48} color="#ccc" />
              <Text style={styles.emptyText}>暂无任务</Text>
              <Text style={styles.emptyHint}>
                {selectedDate ? '当前筛选条件下暂无任务' : '点击日期查看当天任务'}
              </Text>
            </View>
          )}
        </View>

        <View style={styles.footerSpace} />
      </ScrollView>

      <TaskFormModal
        visible={showTaskModal}
        onClose={() => setShowTaskModal(false)}
        onSuccess={loadMonthlySummary}
        selectedDate={selectedDate || undefined}
      />
    </View>
  );
}

const styles = StyleSheet.create({
  page: {
    flex: 1,
    backgroundColor: '#f8f9fa',
  },
  header: {
    backgroundColor: '#fff',
    paddingTop: 50,
    paddingHorizontal: 16,
    paddingBottom: 16,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.06,
    shadowRadius: 8,
    elevation: 3,
  },
  headerTop: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  backButton: {
    width: 44,
    height: 44,
    justifyContent: 'center',
    alignItems: 'center',
    borderRadius: 12,
    backgroundColor: '#f5f5f5',
  },
  headerRightPlaceholder: {
    width: 44,
  },
  headerBottom: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
    paddingHorizontal: 8,
  },
  navButton: {
    width: 44,
    height: 44,
    justifyContent: 'center',
    alignItems: 'center',
    borderRadius: 12,
    backgroundColor: '#f5f5f5',
  },
  monthTitle: {
    alignItems: 'center',
  },
  monthText: {
    fontSize: 20,
    fontWeight: 'bold',
    color: '#333',
  },
  todayButton: {
    paddingHorizontal: 20,
    paddingVertical: 10,
    backgroundColor: '#E8F5E9',
    borderRadius: 20,
  },
  todayText: {
    fontSize: 14,
    color: '#4CAF50',
    fontWeight: '600',
  },
  weekdaysRow: {
    flexDirection: 'row',
    paddingVertical: 8,
    marginBottom: 4,
  },
  weekdayText: {
    flex: 1,
    textAlign: 'center',
    fontSize: 12,
    color: '#999',
    fontWeight: '500',
  },
  calendarScrollView: {
    flex: 1,
    width: '100%',
  },
  calendarGrid: {
    backgroundColor: '#fff',
    marginHorizontal: 12,
    marginVertical: 12,
    borderRadius: 16,
    padding: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.06,
    shadowRadius: 8,
    elevation: 3,
    width: '100%',
  },
  loadingPlaceholder: {
    padding: 40,
    alignItems: 'center',
  },
  loadingText: {
    fontSize: 14,
    color: '#999',
  },
  daysGrid: {
    marginTop: 8,
    width: '100%',
  },
  daysGridContent: {
    width: '100%',
  },
  dayRow: {
    width: '100%',
  },
  dayCell: {
    width: '14.28%',
    aspectRatio: 1,
    justifyContent: 'center',
    alignItems: 'center',
    position: 'relative',
    borderRadius: 20,
  },
  dayCellOtherMonth: {
    opacity: 0.2,
  },
  dayCellSelected: {
    backgroundColor: '#4CAF50',
  },
  dayCellToday: {
    borderWidth: 1,
    borderColor: '#4CAF50',
  },
  dayText: {
    fontSize: 14,
    color: '#333',
    fontWeight: '600',
  },
  dayTextOtherMonth: {
    color: '#999',
  },
  dayTextSelected: {
    color: '#fff',
    fontWeight: 'bold',
  },
  dayTextToday: {
    color: '#4CAF50',
    fontWeight: '600',
  },
  lunarText: {
    fontSize: 10,
    color: '#999',
    marginTop: 1,
  },
  solarTermText: {
    color: '#2E7D32',
    fontWeight: '500',
  },
  lunarTextSelected: {
    color: '#fff',
  },
  taskBadge: {
    position: 'absolute',
    bottom: 4,
    backgroundColor: '#F44336',
    borderRadius: 8,
    paddingHorizontal: 5,
    paddingVertical: 1,
    minWidth: 16,
    alignItems: 'center',
  },
  taskBadgeText: {
    fontSize: 10,
    color: '#fff',
    fontWeight: 'bold',
  },
  tasksSection: {
    marginHorizontal: 16,
    marginBottom: 16,
    width: '100%',
  },
  sectionHeader: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 12,
  },
  sectionTitle: {
    fontSize: 16,
    fontWeight: 'bold',
    color: '#333',
  },
  addButton: {
    flexDirection: 'row',
    alignItems: 'center',
    columnGap: 4,
    paddingHorizontal: 12,
    paddingVertical: 6,
    backgroundColor: '#E8F5E9',
    borderRadius: 20,
  },
  addButtonText: {
    fontSize: 13,
    color: '#4CAF50',
    fontWeight: '600',
  },
  taskList: {
    backgroundColor: '#fff',
    borderRadius: 16,
    overflow: 'hidden',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.06,
    shadowRadius: 8,
    elevation: 3,
  },
  taskItem: {
    flexDirection: 'row',
    padding: 14,
    borderBottomWidth: 1,
    borderBottomColor: '#f5f5f5',
  },
  taskItemLast: {
    borderBottomWidth: 0,
  },
  taskTypeIcon: {
    width: 36,
    height: 36,
    borderRadius: 10,
    justifyContent: 'center',
    alignItems: 'center',
    marginRight: 12,
  },
  taskContent: {
    flex: 1,
  },
  taskHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 4,
  },
  taskTitle: {
    flex: 1,
    fontSize: 14,
    fontWeight: '600',
    color: '#333',
  },
  priorityDot: {
    width: 8,
    height: 8,
    borderRadius: 4,
    marginLeft: 8,
  },
  taskInfo: {
    fontSize: 12,
    color: '#999',
    marginBottom: 2,
  },
  taskTime: {
    fontSize: 12,
    color: '#666',
  },
  emptyState: {
    backgroundColor: '#fff',
    borderRadius: 16,
    padding: 40,
    alignItems: 'center',
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.06,
    shadowRadius: 8,
    elevation: 3,
  },
  solarTermCard: {
    backgroundColor: '#fff',
    borderRadius: 12,
    padding: 14,
    marginBottom: 12,
    shadowColor: '#000',
    shadowOffset: { width: 0, height: 2 },
    shadowOpacity: 0.06,
    shadowRadius: 8,
    elevation: 3,
    borderLeftWidth: 4,
    borderLeftColor: '#4CAF50',
  },
  solarTermHeader: {
    flexDirection: 'row',
    alignItems: 'center',
    marginBottom: 8,
  },
  solarTermTitle: {
    fontSize: 14,
    fontWeight: '600',
    color: '#333',
    marginLeft: 6,
    marginRight: 8,
  },
  solarTermAdvice: {
    fontSize: 13,
    color: '#666',
    lineHeight: 20,
  },
  emptyText: {
    fontSize: 16,
    color: '#999',
    marginTop: 12,
  },
  emptyHint: {
    fontSize: 13,
    color: '#ccc',
    marginTop: 4,
  },
  footerSpace: {
    height: 32,
  },
});