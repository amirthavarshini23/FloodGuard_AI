import api from './api';
import {
  HealthStatus,
  DashboardData,
  PredictSchemaResponse,
  PresetItem,
  PredictResponse,
  SimulateScenarioResponse,
  MapObservationsResponse,
  MapReadiness,
  DatasetMetadata,
  PaginatedRecordsResponse,
  EDAResponse,
  NetworkMetadata,
  RouteOptimizeResponse,
  IncidentListResponse,
  IncidentItem,
  ModelMetricsResponse,
  FeatureImportanceItem,
  RealStation,
  RealForecastResponse,
  RealHistoryResponse,
  RealMetricsResponse,
} from '../types';

export const floodApi = {
  // Health
  getHealth: async (): Promise<HealthStatus> => {
    const res = await api.get<HealthStatus>('/health');
    return res.data;
  },

  // Dashboard
  getDashboard: async (): Promise<DashboardData> => {
    const res = await api.get<DashboardData>('/dashboard');
    return res.data;
  },

  // Predict
  getPredictSchema: async (): Promise<PredictSchemaResponse> => {
    const res = await api.get<PredictSchemaResponse>('/predict/schema');
    return res.data;
  },

  getPredictPresets: async (): Promise<PresetItem[]> => {
    const res = await api.get<PresetItem[]>('/predict/presets');
    return res.data;
  },

  predictRisk: async (features: Record<string, any>): Promise<PredictResponse> => {
    const res = await api.post<PredictResponse>('/predict', features);
    return res.data;
  },

  simulateScenario: async (baseline: Record<string, any>, modified: Record<string, any>): Promise<SimulateScenarioResponse> => {
    const res = await api.post<SimulateScenarioResponse>('/simulate/scenario', {
      baseline_features: baseline,
      modified_features: modified,
    });
    return res.data;
  },

  // Map
  getMapReadiness: async (): Promise<MapReadiness> => {
    const res = await api.get<MapReadiness>('/map/readiness');
    return res.data;
  },

  getMapObservations: async (params?: {
    limit?: number;
    region?: string;
    flood_status?: string;
    land_cover?: string;
    soil_type?: string;
    min_rain?: number;
    max_rain?: number;
    min_elev?: number;
    max_elev?: number;
  }): Promise<MapObservationsResponse> => {
    const res = await api.get<MapObservationsResponse>('/map/observations', { params });
    return res.data;
  },

  // Evacuation Routes
  getNetworks: async (): Promise<NetworkMetadata[]> => {
    const res = await api.get<NetworkMetadata[]>('/routes/networks');
    return res.data;
  },

  optimizeRoute: async (params: {
    network_key: string;
    origin_node: string;
    target_shelter?: string;
    algorithm?: string;
    risk_weight?: number;
    surge_multiplier?: number;
    road_cutoff?: number;
    blocked_edges?: string[][];
  }): Promise<RouteOptimizeResponse> => {
    const res = await api.post<RouteOptimizeResponse>('/routes/optimize', params);
    return res.data;
  },

  // Dataset
  getDatasetMetadata: async (): Promise<DatasetMetadata> => {
    const res = await api.get<DatasetMetadata>('/dataset/metadata');
    return res.data;
  },

  getDatasetRecords: async (params?: {
    page?: number;
    page_size?: number;
    search?: string;
    region?: string;
    land_cover?: string;
    flood_status?: string;
    sort_by?: string;
    sort_desc?: boolean;
  }): Promise<PaginatedRecordsResponse> => {
    const res = await api.get<PaginatedRecordsResponse>('/dataset/records', { params });
    return res.data;
  },

  getDatasetEDA: async (): Promise<EDAResponse> => {
    const res = await api.get<EDAResponse>('/dataset/eda');
    return res.data;
  },

  // Model Performance
  getModelMetrics: async (): Promise<ModelMetricsResponse> => {
    const res = await api.get<ModelMetricsResponse>('/model/metrics');
    return res.data;
  },

  getModelFeatureImportance: async (): Promise<FeatureImportanceItem[]> => {
    const res = await api.get<FeatureImportanceItem[]>('/model/feature-importance');
    return res.data;
  },

  // Incidents
  getIncidents: async (params?: {
    severity?: string;
    status?: string;
    search?: string;
  }): Promise<IncidentListResponse> => {
    const res = await api.get<IncidentListResponse>('/incidents', { params });
    return res.data;
  },

  acknowledgeIncident: async (incidentId: string, status?: string, notes?: string): Promise<IncidentItem> => {
    const res = await api.post<IncidentItem>('/incidents/acknowledge', {
      incident_id: incidentId,
      status: status || 'Acknowledged',
      notes,
    });
    return res.data;
  },

  // Real Telemetry Forecasting (Tamil Nadu Hydrometric Network)
  getRealStations: async (): Promise<RealStation[]> => {
    const res = await api.get<RealStation[]>('/real-forecast/stations');
    return res.data;
  },

  getRealForecast: async (station: string): Promise<RealForecastResponse> => {
    const res = await api.get<RealForecastResponse>('/real-forecast/predict', {
      params: { station },
    });
    return res.data;
  },

  getRealHistory: async (station: string, hours = 168): Promise<RealHistoryResponse> => {
    const res = await api.get<RealHistoryResponse>('/real-forecast/history', {
      params: { station, hours },
    });
    return res.data;
  },

  getRealMetrics: async (): Promise<RealMetricsResponse> => {
    const res = await api.get<RealMetricsResponse>('/real-forecast/metrics');
    return res.data;
  },
};
