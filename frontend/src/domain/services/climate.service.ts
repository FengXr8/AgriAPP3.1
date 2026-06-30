import type { ClimateInfo, FarmingSuggestion, WeatherAlert } from '../types';
import { API_BASE_URL } from './config';
import { getSolarTermInfo } from './solar-term.service';

const mapClimateData = (data: any): ClimateInfo => {
  const solarTermInfo = getSolarTermInfo();
  return {
    id: data.id,
    location: {
      longitude: data.longitude,
      latitude: data.latitude,
      address: data.address,
      city: data.city,
    },
    date: data.date,
    temperature: data.temperature,
    humidity: data.humidity,
    wind: data.wind,
    weatherType: data.weatherType,
    airQuality: data.airQuality,
    solarTerm: data.solarTerm || solarTermInfo.currentTerm.name,
    createdAt: data.createdAt,
    province: data.province,
    district: data.district,
    aqi: data.aqi,
    aqiLevel: data.aqiLevel,
    rainfall: data.rainfall,
    windSpeed: data.windSpeed,
    windDirection: data.windDirection,
    updateTime: data.updateTime,
    visibility: data.visibility,
    pressure: data.pressure,
    pm25: data.pm25,
    forecast: data.forecast?.map((item: any) => ({
      date: item.date,
      weatherType: item.weatherType,
      tempMin: item.tempMin,
      tempMax: item.tempMax,
      windDirection: item.windDirection,
    })),
    solarTermInfo,
  };
};

export const climateService = {
  getCurrentWeather: async (location?: { city?: string; longitude?: number; latitude?: number; farmId?: string }): Promise<ClimateInfo> => {
    try {
      const params = new URLSearchParams();
      if (location?.city) params.append('city', location.city);
      if (typeof location?.longitude === 'number') params.append('longitude', String(location.longitude));
      if (typeof location?.latitude === 'number') params.append('latitude', String(location.latitude));
      if (location?.farmId) params.append('farmId', location.farmId);

      // 如果有 farmId，优先使用 weather-by-farm 接口
      if (location?.farmId) {
        const url = `${API_BASE_URL}/api/climate/weather-by-farm?farmId=${location.farmId}`;
        const response = await fetch(url, {
          method: 'GET',
          headers: { 'Content-Type': 'application/json' },
        });
        const result = await response.json();
        if (result.code === 200 && result.data) {
          return mapClimateData(result.data);
        }
        throw new Error(result.message || '获取天气信息失败');
      }

      const queryString = params.toString();
      const url = `${API_BASE_URL}/api/climate/current${queryString ? `?${queryString}` : ''}`;
      const response = await fetch(url, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
      });
      const result = await response.json();

      if (result.code === 200 && result.data) {
        return mapClimateData(result.data);
      }
      throw new Error(result.message || '获取天气信息失败');
    } catch (error) {
      console.error('[climateService] request failed:', error);
      throw error;
    }
  },

  getWeatherAlerts: async (location?: { longitude?: number; latitude?: number; farmId?: string }): Promise<WeatherAlert[]> => {
    try {
      const params = new URLSearchParams();
      if (typeof location?.longitude === 'number') params.append('longitude', String(location.longitude));
      if (typeof location?.latitude === 'number') params.append('latitude', String(location.latitude));
      if (location?.farmId) params.append('farmId', location.farmId);
      const queryString = params.toString();
      const response = await fetch(`${API_BASE_URL}/api/climate/alerts${queryString ? `?${queryString}` : ''}`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
      });
      const result = await response.json();
      if (result.code === 200 && Array.isArray(result.data)) {
        return result.data;
      }
      throw new Error(result.message || '获取天气预警失败');
    } catch (error) {
      console.error('[climateService] request failed:', error);
      throw error;
    }
  },

  getFarmingAdvice: async (location?: { city?: string; farmId?: string }, cropType?: string): Promise<FarmingSuggestion[]> => {
    try {
      const params = new URLSearchParams();
      if (location?.city) params.append('location', location.city);
      if (location?.farmId) params.append('farmId', location.farmId);
      if (cropType) params.append('cropType', cropType);
      const queryString = params.toString();
      const url = `${API_BASE_URL}/api/climate/farming-advice${queryString ? `?${queryString}` : ''}`;
      const response = await fetch(url, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
      });
      const result = await response.json();
      if (result.code === 200 && result.data) {
        const rawAdviceList = Array.isArray(result.data)
          ? result.data
          : [result.data];

        return rawAdviceList.map((item: any): FarmingSuggestion => {
          const content =
            item.content ??
            [
              item.overallAdvice,
              item.weatherAlert,
              ...(Array.isArray(item.farmingActivities) ? item.farmingActivities : []),
              ...(Array.isArray(item.warnings) ? item.warnings : []),
            ]
              .filter(Boolean)
              .join('\n');

          return {
            ...item,
            content,
          } as FarmingSuggestion;
        });
      }
      throw new Error(result.message || '获取农事建议失败');
    } catch (error) {
      console.error('[climateService] request failed:', error);
      throw error;
    }
  },

  searchCities: async (query: string): Promise<Array<{ id: string; name: string; province: string; city: string; district: string; longitude: number; latitude: number }>> => {
    try {
      const response = await fetch(`${API_BASE_URL}/api/climate/city/search?query=${encodeURIComponent(query)}`, {
        method: 'GET',
        headers: { 'Content-Type': 'application/json' },
      });
      const result = await response.json();
      if (result.code === 200 && Array.isArray(result.data)) {
        return result.data.map((item: any) => ({
          id: item.id,
          name: item.name,
          province: item.province,
          city: item.city,
          district: item.district || item.name,
          longitude: Number(item.longitude),
          latitude: Number(item.latitude),
        }));
      }
      throw new Error(result.message || '城市搜索失败');
    } catch (error) {
      console.error('[climateService] request failed:', error);
      throw error;
    }
  },
};
