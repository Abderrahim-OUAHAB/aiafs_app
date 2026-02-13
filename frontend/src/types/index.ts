/**
 * Types TypeScript pour AIAFS Monitor
 */

export interface WaterLevelData {
  id: number;
  timestamp: string;
  level_meters: number;
  flow_rate?: number;
  rainfall_mm?: number;
  source: string;
  created_at: string;
}

export interface Prediction {
  predicted_timestamp: string;
  predicted_level: number;
  confidence_interval_lower?: number;
  confidence_interval_upper?: number;
  model_version: string;
}

export interface PredictionsResponse {
  current_level: number;
  last_updated: string;
  predictions: Prediction[];
  trend: 'rising' | 'falling' | 'stable';
  estimated_peak_hour?: number;
}

export interface TrendIndicator {
  direction: 'rising' | 'falling' | 'stable';
  percentage: number;
  symbol: '↑' | '↓' | '→';
  description: string;
}

export interface KPI {
  current_level: number;
  level_status: 'normal' | 'vigilance' | 'alert';
  trend: TrendIndicator;
  estimated_peak_time?: string;
  rate_of_change: number;
  last_24h_min: number;
  last_24h_max: number;
  last_updated: string;
}

export interface Alert {
  id: number;
  alert_type: 'info' | 'vigilance' | 'alert';
  message: string;
  alert_level: number;
  triggered_at: string;
  resolved_at?: string;
  is_active: boolean;
}

export interface AlertsResponse {
  active_alerts: Alert[];
  alert_count: number;
  highest_alert_level?: 'info' | 'vigilance' | 'alert';
  last_updated: string;
}

export interface DashboardData {
  station_name: string;
  map_center: {
    lat: number;
    lng: number;
    zoom: number;
  };
  current_data: WaterLevelData;
  historical_data: WaterLevelData[];
  predictions: PredictionsResponse;
  kpis: KPI;
  alerts: AlertsResponse;
  last_updated: string;
}

export interface StatusLevel {
  status: 'normal' | 'vigilance' | 'alert';
  level: number;
  color: string;
  symbol: string;
  message: string;
  updated_at: string;
}
