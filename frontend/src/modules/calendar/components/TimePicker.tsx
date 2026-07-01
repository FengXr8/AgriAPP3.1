import { useState } from 'react';
import { View, Text, TouchableOpacity, Modal, StyleSheet, ScrollView } from 'react-native';

interface Props {
  label?: string;
  value: string;
  placeholder?: string;
  onChange: (time: string) => void;
  onClose?: () => void;
}

const HOURS = Array.from({ length: 24 }, (_, i) => String(i).padStart(2, '0'));
const MINUTES = ['00', '15', '30', '45'];

export default function TimePicker({ label, value, placeholder = '请选择时间', onChange, onClose }: Props) {
  const [modalVisible, setModalVisible] = useState(false);
  const [selectedHour, setSelectedHour] = useState(value ? value.split(':')[0] : '08');
  const [selectedMinute, setSelectedMinute] = useState(value ? value.split(':')[1] || '00' : '00');

  const handleConfirm = () => {
    // 后端期望格式为 HH:mm:ss，添加秒数 ":00"
    const time = `${selectedHour}:${selectedMinute}:00`;
    onChange(time);
    setModalVisible(false);
    onClose?.();
  };

  const handleClear = () => {
    onChange('');
    setModalVisible(false);
    onClose?.();
  };

  return (
    <>
      <View style={styles.field}>
        {label && (
          <Text style={styles.label}>{label}</Text>
        )}
        <TouchableOpacity style={styles.input} onPress={() => setModalVisible(true)}>
          <Text style={[styles.inputText, !value && styles.placeholder]}>
            {value || placeholder}
          </Text>
          <Text style={styles.icon}>🕐</Text>
        </TouchableOpacity>
      </View>

      <Modal visible={modalVisible} transparent animationType="fade" onRequestClose={() => setModalVisible(false)}>
        <TouchableOpacity
          style={styles.overlay}
          activeOpacity={1}
          onPress={() => setModalVisible(false)}
        >
          <TouchableOpacity activeOpacity={1} style={styles.content} onPress={() => {}}>
            <View style={styles.header}>
              <Text style={styles.title}>选择时间</Text>
              <TouchableOpacity onPress={() => setModalVisible(false)}>
                <Text style={styles.closeBtn}>✕</Text>
              </TouchableOpacity>
            </View>

            <View style={styles.pickerContainer}>
              <View style={styles.pickerColumn}>
                <Text style={styles.columnLabel}>时</Text>
                <ScrollView
                  style={styles.scrollView}
                  contentContainerStyle={styles.scrollContent}
                  showsVerticalScrollIndicator={false}
                >
                  {HOURS.map((hour) => (
                    <TouchableOpacity
                      key={hour}
                      style={[styles.pickerItem, selectedHour === hour && styles.pickerItemSelected]}
                      onPress={() => setSelectedHour(hour)}
                    >
                      <Text
                        style={[styles.pickerItemText, selectedHour === hour && styles.pickerItemTextSelected]}
                      >
                        {hour}
                      </Text>
                    </TouchableOpacity>
                  ))}
                </ScrollView>
              </View>

              <View style={styles.separator}>
                <Text style={styles.separatorText}>:</Text>
              </View>

              <View style={styles.pickerColumn}>
                <Text style={styles.columnLabel}>分</Text>
                <ScrollView
                  style={styles.scrollView}
                  contentContainerStyle={styles.scrollContent}
                  showsVerticalScrollIndicator={false}
                >
                  {MINUTES.map((minute) => (
                    <TouchableOpacity
                      key={minute}
                      style={[styles.pickerItem, selectedMinute === minute && styles.pickerItemSelected]}
                      onPress={() => setSelectedMinute(minute)}
                    >
                      <Text
                        style={[styles.pickerItemText, selectedMinute === minute && styles.pickerItemTextSelected]}
                      >
                        {minute}
                      </Text>
                    </TouchableOpacity>
                  ))}
                </ScrollView>
              </View>
            </View>

            <View style={styles.footer}>
              <TouchableOpacity style={styles.clearBtn} onPress={handleClear}>
                <Text style={styles.clearBtnText}>清空</Text>
              </TouchableOpacity>
              <TouchableOpacity style={styles.confirmBtn} onPress={handleConfirm}>
                <Text style={styles.confirmBtnText}>确认</Text>
              </TouchableOpacity>
            </View>
          </TouchableOpacity>
        </TouchableOpacity>
      </Modal>
    </>
  );
}

const styles = StyleSheet.create({
  field: {
    marginBottom: 12,
  },
  label: {
    fontSize: 14,
    color: '#333',
    marginBottom: 6,
    fontWeight: '500',
  },
  input: {
    flexDirection: 'row',
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#ddd',
    borderRadius: 10,
    padding: 14,
    backgroundColor: '#f9f9f9',
  },
  inputText: {
    flex: 1,
    fontSize: 16,
    color: '#333',
  },
  placeholder: {
    color: '#999',
  },
  icon: {
    fontSize: 18,
    marginLeft: 8,
  },
  overlay: {
    flex: 1,
    backgroundColor: 'rgba(0,0,0,0.6)',
    justifyContent: 'flex-end',
  },
  content: {
    backgroundColor: '#fff',
    borderTopLeftRadius: 24,
    borderTopRightRadius: 24,
    padding: 20,
    paddingBottom: 32,
  },
  header: {
    flexDirection: 'row',
    justifyContent: 'space-between',
    alignItems: 'center',
    marginBottom: 20,
  },
  title: {
    fontSize: 18,
    fontWeight: 'bold',
    color: '#333',
  },
  closeBtn: {
    fontSize: 24,
    color: '#999',
    padding: 4,
  },
  pickerContainer: {
    flexDirection: 'row',
    justifyContent: 'center',
    alignItems: 'center',
    height: 200,
  },
  pickerColumn: {
    width: 100,
    height: '100%',
    backgroundColor: '#f8f9fa',
    borderRadius: 12,
    paddingVertical: 8,
  },
  columnLabel: {
    textAlign: 'center',
    fontSize: 12,
    color: '#999',
    marginBottom: 8,
  },
  scrollView: {
    flex: 1,
  },
  scrollContent: {
    alignItems: 'center',
  },
  pickerItem: {
    paddingVertical: 12,
    width: '100%',
    alignItems: 'center',
  },
  pickerItemSelected: {
    backgroundColor: '#E8F5E9',
  },
  pickerItemText: {
    fontSize: 18,
    color: '#666',
    fontWeight: '500',
  },
  pickerItemTextSelected: {
    fontSize: 22,
    color: '#4CAF50',
    fontWeight: 'bold',
  },
  separator: {
    paddingHorizontal: 12,
    alignItems: 'center',
  },
  separatorText: {
    fontSize: 24,
    fontWeight: 'bold',
    color: '#4CAF50',
  },
  footer: {
    flexDirection: 'row',
    gap: 12,
    marginTop: 20,
  },
  clearBtn: {
    flex: 1,
    paddingVertical: 14,
    borderRadius: 12,
    borderWidth: 1,
    borderColor: '#ddd',
    alignItems: 'center',
  },
  clearBtnText: {
    fontSize: 16,
    color: '#666',
    fontWeight: '500',
  },
  confirmBtn: {
    flex: 1,
    paddingVertical: 14,
    borderRadius: 12,
    backgroundColor: '#4CAF50',
    alignItems: 'center',
  },
  confirmBtnText: {
    fontSize: 16,
    color: '#fff',
    fontWeight: '600',
  },
});