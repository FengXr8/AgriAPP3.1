import { Solar } from 'lunar-javascript';

/**
 * 节气农事建议映射
 */
const SOLAR_TERM_ADVICE: Record<string, string> = {
  '立春': '开始春耕准备',
  '雨水': '注意排水防涝',
  '惊蛰': '病虫害防治开始',
  '春分': '春播关键期',
  '清明': '播种育苗',
  '谷雨': '大田播种',
  '立夏': '作物生长旺盛期',
  '小满': '注意病虫害',
  '芒种': '收获播种两忙',
  '夏至': '防暑降温',
  '小暑': '适时追肥',
  '大暑': '防高温干旱',
  '立秋': '秋收准备',
  '处暑': '灌溉管理',
  '白露': '防寒露风',
  '秋分': '秋收秋种',
  '寒露': '收获',
  '霜降': '防霜冻',
  '立冬': '冬种开始',
  '小雪': '防寒',
  '大雪': '冬管',
  '冬至': '冬灌',
  '小寒': '防冻',
  '大寒': '防寒保暖',
};

/**
 * 所有节气名称列表（按时间顺序）
 */
export const SOLAR_TERMS = [
  '小寒', '大寒', '立春', '雨水', '惊蛰', '春分',
  '清明', '谷雨', '立夏', '小满', '芒种', '夏至',
  '小暑', '大暑', '立秋', '处暑', '白露', '秋分',
  '寒露', '霜降', '立冬', '小雪', '大雪', '冬至',
];

/**
 * 节气信息接口
 */
export interface SolarTermInfo {
  name: string;
  date: string; // yyyy-MM-dd
  advice: string;
}

/**
 * 获取指定日期的节气名称
 * @param date 日期字符串 (yyyy-MM-dd) 或 Date 对象
 * @returns 节气名称，无则返回 null
 */
export function getSolarTerm(date: string | Date): string | null {
  try {
    const dateObj = typeof date === 'string' ? new Date(date) : date;
    const solar = Solar.fromYmd(
      dateObj.getFullYear(),
      dateObj.getMonth() + 1,
      dateObj.getDate()
    );
    const lunar = solar.getLunar();
    const solarTerm = lunar.getJieQi();
    return solarTerm || null;
  } catch (error) {
    console.error('[solarTerm] getSolarTerm error:', error);
    return null;
  }
}

/**
 * 获取指定月份的所有节气日期和名称
 * @param year 年份
 * @param month 月份 (1-12)
 * @returns 节气信息数组
 */
export function getSolarTermMonth(year: number, month: number): SolarTermInfo[] {
  const result: SolarTermInfo[] = [];

  try {
    // 遍历当月所有日期，检查是否为节气日
    const daysInMonth = new Date(year, month, 0).getDate();

    for (let day = 1; day <= daysInMonth; day++) {
      const dateStr = `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')}`;
      const termName = getSolarTerm(dateStr);

      if (termName) {
        result.push({
          name: termName,
          date: dateStr,
          advice: SOLAR_TERM_ADVICE[termName] || '',
        });
      }
    }
  } catch (error) {
    console.error('[solarTerm] getSolarTermMonth error:', error);
  }

  return result;
}

/**
 * 返回节气对应的农事建议
 * @param termName 节气名称
 * @returns 农事建议
 */
export function getSolarTermAdvice(termName: string): string {
  return SOLAR_TERM_ADVICE[termName] || '暂无建议';
}

/**
 * 获取日期的节气信息
 * @param date 日期字符串 (yyyy-MM-dd) 或 Date 对象
 * @returns 节气信息，包含名称、日期和建议
 */
export function getSolarTermInfo(date: string | Date): SolarTermInfo | null {
  const termName = getSolarTerm(date);
  if (!termName) {
    return null;
  }

  const dateStr = typeof date === 'string' ? date : formatDate(date);

  return {
    name: termName,
    date: dateStr,
    advice: SOLAR_TERM_ADVICE[termName] || '',
  };
}

/**
 * 格式化日期为 yyyy-MM-dd
 */
function formatDate(date: Date): string {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}
