import React from 'react';
import { View, Text, StyleSheet } from 'react-native';

interface SolarTermBadgeProps {
  name: string;
  size?: 'small' | 'medium';
}

/**
 * 节气徽标组件
 * 在月历日期格中显示节气名称
 */
export default function SolarTermBadge({ name, size = 'small' }: SolarTermBadgeProps) {
  const isSmall = size === 'small';

  return (
    <View style={[styles.badge, isSmall ? styles.badgeSmall : styles.badgeMedium]}>
      <Text style={[styles.text, isSmall ? styles.textSmall : styles.textMedium]}>
        {name}
      </Text>
    </View>
  );
}

const styles = StyleSheet.create({
  badge: {
    backgroundColor: '#FFF8E1',
    borderRadius: 4,
    justifyContent: 'center',
    alignItems: 'center',
    borderWidth: 1,
    borderColor: '#FFD54F',
  },
  badgeSmall: {
    paddingHorizontal: 2,
    paddingVertical: 1,
    marginTop: 2,
  },
  badgeMedium: {
    paddingHorizontal: 8,
    paddingVertical: 4,
  },
  text: {
    color: '#F57C00',
    fontWeight: '600',
  },
  textSmall: {
    fontSize: 8,
  },
  textMedium: {
    fontSize: 12,
  },
});
