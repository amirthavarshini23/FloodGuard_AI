export interface HealthStatus {
  status: string;
  service: string;
  version: string;
  dataset: {
    loaded: boolean;
    total_records: number;
    missing_values: number;
  };
  model: {
    loaded: boolean;
    primary_model: string;
    features_count: number;
  };
  routing: {
    ready: boolean;
    networks_available: number;
    demonstration_mode: boolean;
  };
}

export interface KPICardsData {
  total_records: number;
  high_risk_records: number;
  flood_occurrence_rate: number;
  model_accuracy: number;
  cv_accuracy: number;
  roc_auc: number;
  active_model: string;
}

export interface RiskDistributionRecord {
  Flood_Status: string;
  count?: number;
  [key: string]: any;
}

export interface ScatterPoint {
  'Rainfall (mm)': number;
  'Water Level (m)': number;
  'Elevation (m)': number;
  'River Discharge (m³/s)': number;
  'Land Cover': string;
  Flood_Status: string;
  Region: string;
}

export interface FeatureImportanceItem {
  feature: string;
  importance: number;
  raw_gini?: number;
}

export interface DashboardData {
  kpi: KPICardsData;
  risk_distribution_land: any[];
  risk_distribution_region: any[];
  scatter_sample: ScatterPoint[];
  feature_importance: FeatureImportanceItem[];
  sample_stations: any[];
}

export interface FeatureBound {
  min: number;
  max: number;
  default: number;
  step: number;
  unit: string;
  label?: string;
  desc?: string;
  group?: string;
}

export interface FeatureMetadataItem {
  name: string;
  type: string;
  is_binary?: boolean;
  min?: number;
  max?: number;
  default?: number;
  mean?: number;
  std?: number;
  unit?: string;
  label: string;
  group: string;
  desc: string;
  categories?: string[];
}

export interface PredictSchemaResponse {
  feature_columns: string[];
  feature_metadata: Record<string, FeatureMetadataItem>;
  feature_bounds: Record<string, FeatureBound>;
}

export interface FactorContribution {
  feature: string;
  impact_score: number;
  direction: 'Risk Escalator' | 'Risk Mitigator';
  raw_value: string;
}

export interface Advisories {
  alert_status: string;
  evacuation_directive: string;
  infrastructure_actions: string[];
  field_directives: string[];
}

export interface PredictResponse {
  flood_probability: number;
  percentage: number;
  predicted_class: number;
  risk_tier: 'Low' | 'Moderate' | 'High' | 'Critical';
  risk_color: string;
  factor_contributions: FactorContribution[];
  advisories: Advisories;
  input_features: Record<string, any>;
  inference_id: string;
}

export interface PresetItem {
  name: string;
  description: string;
  features: Record<string, any>;
}

export interface SimulateScenarioResponse {
  baseline: PredictResponse;
  modified: PredictResponse;
  probability_delta: number;
  risk_tier_changed: boolean;
  summary: string;
  feature_deltas: Record<string, any>;
}

export interface ObservationRecord {
  id: number;
  latitude: number;
  longitude: number;
  rainfall: number;
  temperature: number;
  humidity: number;
  discharge: number;
  water_level: number;
  elevation: number;
  land_cover: string;
  soil_type: string;
  population_density: number;
  infrastructure: number;
  historical_floods: number;
  flood_occurred: number;
  region: string;
  predicted_probability: number;
  predicted_tier: string;
  predicted_color: string;
}

export interface MapObservationsResponse {
  total_matching: number;
  displayed_count: number;
  summary: {
    inundated_count: number;
    inundated_pct: number;
    avg_rain: number;
    avg_discharge: number;
    avg_water_level: number;
  };
  observations: ObservationRecord[];
}

export interface MapReadiness {
  has_coordinates: boolean;
  lat_col: string | null;
  lon_col: string | null;
  reason?: string;
  errors?: string[];
}

export interface DatasetMetadata {
  total_records: number;
  columns: string[];
  numerical_columns: string[];
  categorical_columns: string[];
  missing_values_total: number;
  flood_occurrence_count: number;
  flood_occurrence_rate: number;
  geographic_coverage: {
    latitude_min: number;
    latitude_max: number;
    longitude_min: number;
    longitude_max: number;
    has_valid_coordinates: boolean;
  };
  regions: string[];
  land_cover_options: string[];
  soil_type_options: string[];
  feature_bounds: Record<string, FeatureBound>;
}

export interface PaginatedRecordsResponse {
  total: number;
  page: number;
  page_size: number;
  records: Record<string, any>[];
}

export interface EDAResponse {
  correlation_matrix: {
    features: string[];
    values: number[][];
  };
  numerical_summary: Record<string, {
    mean: number;
    std: number;
    min: number;
    p25: number;
    median: number;
    p75: number;
    max: number;
  }>;
  validation_report: any;
}

export interface NetworkNode {
  id: string;
  name: string;
  pos: [number, number];
  elevation: number;
  type: 'origin' | 'shelter' | 'junction';
  population?: number;
  capacity?: number;
  available_beds?: number;
  facilities?: string;
}

export interface NetworkEdge {
  u: string;
  v: string;
  distance: number;
  base_hazard: number;
  road_name: string;
  is_bridge: boolean;
}

export interface NetworkMetadata {
  key: string;
  name: string;
  center: [number, number];
  zoom: number;
  description: string;
  nodes: Record<string, NetworkNode>;
  edges: NetworkEdge[];
  hazard_zones: Array<{
    name: string;
    pos: [number, number];
    radius: number;
    hazard: string;
  }>;
}

export interface RouteSegment {
  step: number;
  from_node: string;
  to_node: string;
  road_name: string;
  is_bridge: boolean;
  distance_km: number;
  hazard_level: number;
  status: string;
}

export interface RouteStats {
  total_distance_km: number;
  cumulative_risk_cost: number;
  total_norm_cost: number;
  avg_hazard_exposure: number;
  max_hazard_exposure: number;
  flooded_segments_km: number;
  estimated_time_mins: number;
  segments: RouteSegment[];
}

export interface RouteOptimizeResponse {
  has_valid_routes: boolean;
  algorithm_used: string;
  network_key: string;
  origin_node: string;
  target_shelter: string;
  shortest_route: string[];
  safe_route: string[];
  shortest_stats: RouteStats;
  safe_stats: RouteStats;
  detour_distance_km: number;
  hazard_reduction_pct: number;
  explanation: string;
  shelter_info: Record<string, any>;
  origin_info: Record<string, any>;
  active_blocked_edges: string[][];
  demonstration_mode: boolean;
  safety_disclaimer: string;
}

export interface IncidentItem {
  id: string;
  title: string;
  severity: 'Critical' | 'High' | 'Moderate' | 'Low';
  location: string;
  coordinates: [number, number];
  probability: number;
  status: 'Active' | 'Monitoring' | 'Investigating' | 'Acknowledged' | 'Resolved';
  detected_at: string;
  rainfall_mm: number;
  water_level_m: number;
  discharge_m3s: number;
  primary_driver: string;
  directive: string;
  is_simulated: boolean;
  acknowledged: boolean;
  notes?: string;
}

export interface IncidentListResponse {
  total: number;
  active_count: number;
  critical_count: number;
  acknowledged_count: number;
  incidents: IncidentItem[];
  disclaimer: string;
}

export interface ModelMetricsResponse {
  primary_model_name: string;
  models_benchmarks: Record<string, any>;
  feature_importance: Record<string, number>;
  train_samples: number;
  test_samples: number;
  total_samples: number;
  trained_at: string;
}

export interface RealStation {
  station_name: string;
  district: string;
  river: string;
  basin: string;
  latitude: number;
  longitude: number;
  date_start: string;
  date_end: string;
  valid_samples_count: number;
  historical_stats: {
    min_m: number;
    median_m: number;
    p90_m: number;
    p99_m: number;
    max_m: number;
    unit: string;
  };
  nearest_rain_gauge: {
    name: string;
    distance_km: number;
  };
  model_summary: {
    best_algorithm: string;
    best_rmse_m: number;
    baseline_rmse_m: number;
    improved_on_baseline: boolean;
  };
  official_thresholds_available: boolean;
  threshold_source: string;
}

export interface RealForecastResponse {
  station_name: string;
  district: string;
  river: string;
  basin: string;
  latitude: number;
  longitude: number;
  observation_timestamp: string;
  forecast_timestamp: string;
  forecast_horizon_hours: number;
  units: string;
  current_water_level_m: number;
  forecasted_water_level_m: number;
  persistence_baseline_m: number;
  predicted_change_m: number;
  trend: string;
  model_metadata: {
    algorithm: string;
    algorithm_display: string;
    expected_mae_m: number;
    expected_rmse_m: number;
    confidence_interval_68_pct: [number, number];
    improved_on_persistence: boolean;
  };
  historical_context: {
    median_m: number;
    p90_m: number;
    p99_m: number;
    max_recorded_m: number;
    percentile_context: string;
  };
  official_threshold_notice: string;
}

export interface RealHistoryObservation {
  timestamp: string;
  water_level_m: number;
  rainfall_mm: number;
  diff_1h: number;
  diff_6h: number;
}

export interface RealHistoryResponse {
  station_name: string;
  district: string;
  river: string;
  count: number;
  observations: RealHistoryObservation[];
  historical_p90_m: number;
  historical_p99_m: number;
  historical_max_m: number;
}

export interface RealModelMetricItem {
  algorithm: string;
  mae_meters: number;
  rmse_meters: number;
  r2_score: number;
  mae_improvement_over_baseline_pct?: number;
  rmse_improvement_over_baseline_pct?: number;
}

export interface RealMetricsResponse {
  evaluation_timestamp: string;
  task: string;
  units: string;
  prediction_horizon_hours: number;
  stations: Record<
    string,
    {
      station_name: string;
      district: string;
      river: string;
      sample_counts: { total: number; train: number; val: number; test: number };
      date_ranges: { train: string; val: string; test: string };
      models: Record<string, RealModelMetricItem>;
      best_model: {
        algorithm_key: string;
        algorithm_name: string;
        rmse_meters: number;
        mae_meters: number;
        improved_on_persistence: boolean;
      };
    }
  >;
  pooled_evaluation: {
    test_sample_count: number;
    persistence_baseline: RealModelMetricItem;
    ridge_regression: RealModelMetricItem;
  };
}
