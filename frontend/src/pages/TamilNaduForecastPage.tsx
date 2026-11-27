import React, { useState, useEffect } from 'react';
import {
  Waves,
  Droplets,
  Activity,
  Gauge,
  TrendingUp,
  TrendingDown,
  Minus,
  Info,
  AlertTriangle,
  ShieldCheck,
  Calendar,
  Clock,
  Compass,
  ArrowRight,
  Database,
  CheckCircle2,
} from 'lucide-react';
import {
  ResponsiveContainer,
  ComposedChart,
  Line,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  CartesianGrid,
  ReferenceLine,
} from 'recharts';
import { floodApi } from '../services/floodApi';
import {
  RealStation,
  RealForecastResponse,
  RealHistoryResponse,
  RealMetricsResponse,
} from '../types';
import LoadingSpinner from '../components/common/LoadingSpinner';

const TamilNaduForecastPage: React.FC = () => {
  const [stations, setStations] = useState<RealStation[]>([]);
  const [selectedStationName, setSelectedStationName] = useState<string>('Kamuthi Bridge');
  const [forecast, setForecast] = useState<RealForecastResponse | null>(null);
  const [history, setHistory] = useState<RealHistoryResponse | null>(null);
  const [metrics, setMetrics] = useState<RealMetricsResponse | null>(null);
  const [historyHours, setHistoryHours] = useState<number>(72);
  const [loading, setLoading] = useState<boolean>(true);
  const [forecastLoading, setForecastLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);

  // Initial load: stations and evaluation metrics
  useEffect(() => {
    const initData = async () => {
      try {
        setLoading(true);
        setError(null);
        const [stns, mtr] = await Promise.all([
          floodApi.getRealStations(),
          floodApi.getRealMetrics(),
        ]);
        setStations(stns);
        setMetrics(mtr);

        if (stns.length > 0) {
          const initial = stns.some((s) => s.station_name === 'Kamuthi Bridge')
            ? 'Kamuthi Bridge'
            : stns[0].station_name;
          setSelectedStationName(initial);
        }
      } catch (err: any) {
        setError(err?.response?.data?.detail || err.message || 'Failed to initialize real telemetry data.');
      } finally {
        setLoading(false);
      }
    };
    initData();
  }, []);

  // Station or history window change
  useEffect(() => {
    if (!selectedStationName) return;

    const loadStationData = async () => {
      try {
        setForecastLoading(true);
        const [fc, hist] = await Promise.all([
          floodApi.getRealForecast(selectedStationName),
          floodApi.getRealHistory(selectedStationName, historyHours),
        ]);
        setForecast(fc);
        setHistory(hist);
      } catch (err: any) {
        setError(err?.response?.data?.detail || err.message || 'Failed to load telemetry for selected station.');
      } finally {
        setForecastLoading(false);
      }
    };

    loadStationData();
  }, [selectedStationName, historyHours]);

  if (loading) {
    return (
      <div className="flex flex-col items-center justify-center min-h-[60vh] gap-3">
        <LoadingSpinner />
        <p className="text-sm font-medium text-[#667789]">Loading real hydrometric stations & telemetry models...</p>
      </div>
    );
  }

  if (error && stations.length === 0) {
    return (
      <div className="p-8 max-w-4xl mx-auto">
        <div className="bg-red-50 border border-red-200 rounded-2xl p-6 text-red-800 flex items-start gap-4">
          <AlertTriangle className="w-6 h-6 shrink-0 mt-0.5 text-red-600" />
          <div className="space-y-3">
            <h3 className="font-bold text-lg">Unable to Load Telemetry Pipeline</h3>
            <p className="text-sm text-red-700">{error}</p>
            <button
              onClick={() => window.location.reload()}
              className="px-4 py-2 bg-red-600 hover:bg-red-700 text-white font-semibold rounded-xl text-xs transition-colors cursor-pointer"
            >
              Retry Connection
            </button>
          </div>
        </div>
      </div>
    );
  }

  const selectedStation = stations.find((s) => s.station_name === selectedStationName);

  // Prepare chart series: combine historical readings with projected forecast point
  const chartData = (history?.observations || []).map((obs) => {
    const raw = obs.timestamp || '';
    const timeStr = raw.includes(' ')
      ? raw.split(' ')[1]
      : raw.includes('T')
      ? raw.split('T')[1].slice(0, 5)
      : raw;
    return {
      time: timeStr,
      fullTime: raw,
      stage: obs.water_level_m,
      rainfall: obs.rainfall_mm,
      type: 'Historical',
    };
  });

  // Append future forecast point if available
  if (forecast && chartData.length > 0) {
    const fcRaw = forecast.forecast_timestamp || '';
    const fcTimeStr = fcRaw.includes(' ')
      ? fcRaw.split(' ')[1]
      : fcRaw.includes('T')
      ? fcRaw.split('T')[1].slice(0, 5)
      : fcRaw;
    chartData.push({
      time: `+6h (${fcTimeStr})`,
      fullTime: fcRaw,
      stage: forecast.forecasted_water_level_m,
      rainfall: 0,
      type: 'Forecast',
    });
  }

  return (
    <div className="space-y-6 pb-12">
      {/* Header Banner */}
      <div className="bg-gradient-to-r from-[#26648E] to-[#4F8FC0] rounded-2xl p-6 text-white shadow-sm flex flex-col md:flex-row justify-between items-start md:items-center gap-4">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <span className="px-2.5 py-0.5 rounded-full text-xs font-semibold bg-white/20 backdrop-blur-sm flex items-center gap-1.5">
              <span className="w-2 h-2 rounded-full bg-[#53D2DC] animate-pulse" />
              Tamil Nadu Observational Network
            </span>
            <span className="text-xs text-white/80">National Water Data Portal</span>
          </div>
          <h1 className="text-2xl md:text-3xl font-extrabold tracking-tight">
            River Water-Level Forecasting
          </h1>
          <p className="text-sm text-white/90 mt-1 max-w-2xl leading-relaxed">
            Real hydrometric telemetry across 4 river basins in Tamil Nadu. 6-hour ahead predictive stage
            modeling evaluated against empirical persistence baselines with strict chronological validation.
          </p>
        </div>

        <div className="flex items-center gap-2 bg-white/10 backdrop-blur-md px-4 py-2 rounded-xl border border-white/15">
          <Database size={16} className="text-[#53D2DC]" />
          <div className="text-xs">
            <div className="font-bold">40,591 Observations</div>
            <div className="text-white/80">Continuous 1-Hour Grids</div>
          </div>
        </div>
      </div>

      {/* Station Selector Bar */}
      <div className="bg-white rounded-2xl border border-[#E3EAF0] p-4 shadow-xs">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
          <div className="flex items-center gap-2 text-xs font-bold text-[#667789] uppercase tracking-wider">
            <Compass size={14} className="text-[#26648E]" />
            Select Telemetry Station:
          </div>
          <div className="flex flex-wrap gap-2 w-full sm:w-auto">
            {stations.map((stn) => {
              const isSelected = stn.station_name === selectedStationName;
              return (
                <button
                  key={stn.station_name}
                  onClick={() => setSelectedStationName(stn.station_name)}
                  className={`px-3.5 py-2 rounded-xl text-xs font-semibold transition-all duration-150 flex items-center gap-2 cursor-pointer ${
                    isSelected
                      ? 'bg-[#26648E] text-white shadow-xs'
                      : 'bg-[#F7FAFC] text-[#1C2A38] border border-[#E3EAF0] hover:bg-[#EDF5FA] hover:text-[#26648E]'
                  }`}
                >
                  <Waves size={13} className={isSelected ? 'text-[#53D2DC]' : 'text-[#667789]'} />
                  <span>{stn.station_name}</span>
                  <span className={`text-[10px] px-1.5 py-0.5 rounded-md ${
                    isSelected ? 'bg-white/20 text-white' : 'bg-gray-200 text-gray-600'
                  }`}>
                    {stn.district}
                  </span>
                </button>
              );
            })}
          </div>
        </div>
      </div>

      {/* Key Telemetry & Forecast Metrics */}
      {forecast && (
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
          {/* Current Stage */}
          <div className="bg-white rounded-2xl p-5 border border-[#E3EAF0] shadow-xs relative overflow-hidden">
            <div className="flex items-center justify-between text-[#667789] mb-2">
              <span className="text-xs font-bold uppercase tracking-wider">Current Water Level</span>
              <Gauge size={18} className="text-[#26648E]" />
            </div>
            <div className="flex items-baseline gap-2">
              <span className="text-3xl font-extrabold text-[#1C2A38]">{forecast.current_water_level_m.toFixed(3)}</span>
              <span className="text-sm font-semibold text-[#667789]">meters</span>
            </div>
            <div className="mt-3 text-xs text-[#667789] flex items-center gap-1.5">
              <Clock size={12} />
              <span>Acquired: {forecast.observation_timestamp}</span>
            </div>
          </div>

          {/* 6-Hour Forecast */}
          <div className="bg-white rounded-2xl p-5 border border-[#53D2DC]/50 bg-gradient-to-br from-white to-[#53D2DC]/5 shadow-xs relative overflow-hidden">
            <div className="flex items-center justify-between text-[#26648E] mb-2">
              <span className="text-xs font-bold uppercase tracking-wider flex items-center gap-1">
                <span className="w-2 h-2 rounded-full bg-[#53D2DC]" />
                6-Hour Forecast
              </span>
              <Activity size={18} className="text-[#26648E]" />
            </div>
            <div className="flex items-baseline gap-2">
              <span className="text-3xl font-extrabold text-[#26648E]">
                {forecast.forecasted_water_level_m.toFixed(3)}
              </span>
              <span className="text-sm font-semibold text-[#667789]">meters</span>
            </div>
            <div className="mt-3 text-xs text-[#26648E] font-medium flex items-center gap-1">
              <span>68% Band:</span>
              <span className="font-bold">
                [{forecast.model_metadata.confidence_interval_68_pct[0].toFixed(2)}m –{' '}
                {forecast.model_metadata.confidence_interval_68_pct[1].toFixed(2)}m]
              </span>
            </div>
          </div>

          {/* Persistence Baseline Comparison */}
          <div className="bg-white rounded-2xl p-5 border border-[#E3EAF0] shadow-xs relative overflow-hidden">
            <div className="flex items-center justify-between text-[#667789] mb-2">
              <span className="text-xs font-bold uppercase tracking-wider">Persistence Baseline</span>
              <Minus size={18} className="text-gray-400" />
            </div>
            <div className="flex items-baseline gap-2">
              <span className="text-3xl font-extrabold text-[#1C2A38]">
                {forecast.persistence_baseline_m.toFixed(3)}
              </span>
              <span className="text-sm font-semibold text-[#667789]">meters</span>
            </div>
            <div className="mt-3 text-xs text-[#667789] flex items-center gap-1.5">
              <span>Empirical benchmark: </span>
              <span className="font-mono font-bold text-[#1C2A38]">W(t+6) = W(t)</span>
            </div>
          </div>

          {/* Dynamic Trend & Matched Rain */}
          <div className="bg-white rounded-2xl p-5 border border-[#E3EAF0] shadow-xs relative overflow-hidden">
            <div className="flex items-center justify-between text-[#667789] mb-2">
              <span className="text-xs font-bold uppercase tracking-wider">Stage Trend</span>
              {forecast.predicted_change_m > 0 ? (
                <TrendingUp size={18} className="text-amber-500" />
              ) : forecast.predicted_change_m < 0 ? (
                <TrendingDown size={18} className="text-emerald-500" />
              ) : (
                <Minus size={18} className="text-gray-400" />
              )}
            </div>
            <div className="text-base font-bold text-[#1C2A38] truncate">{forecast.trend}</div>
            <div className="mt-3 text-xs text-[#667789] flex items-center gap-1.5 truncate">
              <Droplets size={12} className="text-[#4F8FC0] shrink-0" />
              <span className="truncate">
                Rain gauge: {selectedStation?.nearest_rain_gauge.name} ({selectedStation?.nearest_rain_gauge.distance_km}km)
              </span>
            </div>
          </div>
        </div>
      )}

      {/* Main Interactive Hydrograph Chart */}
      <div className="bg-white rounded-2xl border border-[#E3EAF0] p-6 shadow-xs space-y-4">
        <div className="flex flex-col sm:flex-row items-start sm:items-center justify-between gap-3">
          <div>
            <div className="flex items-center gap-2">
              <h2 className="text-lg font-bold text-[#1C2A38]">
                Hydrometric Hydrograph & Precipitation
              </h2>
              <span className="text-xs px-2 py-0.5 rounded-full bg-[#EDF5FA] text-[#26648E] font-semibold">
                {selectedStation?.river} River — {selectedStation?.district}
              </span>
            </div>
            <p className="text-xs text-[#667789] mt-0.5">
              Continuous hourly water level telemetry (meters) and local matched rainfall (mm).
            </p>
          </div>

          {/* Timeframe controls */}
          <div className="flex items-center gap-1 bg-[#F7FAFC] p-1 rounded-xl border border-[#E3EAF0]">
            {[24, 72, 168].map((hrs) => (
              <button
                key={hrs}
                onClick={() => setHistoryHours(hrs)}
                className={`px-3 py-1.5 rounded-lg text-xs font-semibold transition-all cursor-pointer ${
                  historyHours === hrs
                    ? 'bg-white text-[#26648E] shadow-xs'
                    : 'text-[#667789] hover:text-[#1C2A38]'
                }`}
              >
                {hrs === 24 ? '24 Hours' : hrs === 72 ? '72 Hours' : '7 Days'}
              </button>
            ))}
          </div>
        </div>

        {/* Chart */}
        <div className="h-80 w-full pt-2">
          {forecastLoading ? (
            <div className="h-full flex items-center justify-center">
              <LoadingSpinner />
            </div>
          ) : chartData.length === 0 ? (
            <div className="h-full flex items-center justify-center text-sm text-[#667789]">
              No continuous telemetry records available for this time window.
            </div>
          ) : (
            <ResponsiveContainer width="100%" height="100%">
              <ComposedChart data={chartData} margin={{ top: 10, right: 20, left: 0, bottom: 20 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#F1F5F9" vertical={false} />
                <XAxis
                  dataKey="time"
                  stroke="#94A3B8"
                  fontSize={11}
                  tickLine={false}
                  interval={Math.ceil(chartData.length / 8)}
                />
                <YAxis
                  yAxisId="left"
                  stroke="#26648E"
                  fontSize={11}
                  tickLine={false}
                  domain={['auto', 'auto']}
                  unit="m"
                />
                <YAxis
                  yAxisId="right"
                  orientation="right"
                  stroke="#53D2DC"
                  fontSize={11}
                  tickLine={false}
                  unit="mm"
                  domain={[0, (dataMax: number) => Math.max(10, dataMax * 2)]}
                />
                <Tooltip
                  content={({ active, payload }) => {
                    if (active && payload && payload.length) {
                      const data = payload[0].payload;
                      return (
                        <div className="bg-white p-3 rounded-xl shadow-lg border border-[#E3EAF0] text-xs space-y-1">
                          <div className="font-bold text-[#1C2A38] flex items-center gap-1.5">
                            <Clock size={12} className="text-[#667789]" />
                            <span>{data.fullTime}</span>
                            <span className={`px-1.5 py-0.2 rounded text-[10px] ${
                              data.type === 'Forecast' ? 'bg-[#53D2DC]/20 text-[#26648E] font-bold' : 'bg-gray-100 text-gray-600'
                            }`}>
                              {data.type}
                            </span>
                          </div>
                          <div className="text-[#26648E] font-semibold">
                            Water Level: {Number(data.stage).toFixed(3)} m
                          </div>
                          {data.rainfall > 0 && (
                            <div className="text-[#4F8FC0] font-medium">
                              Hourly Rainfall: {Number(data.rainfall).toFixed(1)} mm
                            </div>
                          )}
                        </div>
                      );
                    }
                    return null;
                  }}
                />
                <Legend
                  verticalAlign="top"
                  align="right"
                  wrapperStyle={{ paddingBottom: '10px', fontSize: '11px' }}
                />

                {/* Historical 90th percentile reference */}
                {selectedStation?.historical_stats.p90_m && (
                  <ReferenceLine
                    yAxisId="left"
                    y={selectedStation.historical_stats.p90_m}
                    stroke="#F59E0B"
                    strokeDasharray="4 4"
                    label={{
                      value: `p90 (${selectedStation.historical_stats.p90_m}m)`,
                      fill: '#D97706',
                      fontSize: 10,
                      position: 'insideBottomRight',
                    }}
                  />
                )}

                {/* Rainfall bars */}
                <Bar
                  yAxisId="right"
                  dataKey="rainfall"
                  name="Rainfall (mm)"
                  fill="#53D2DC"
                  opacity={0.65}
                  barSize={6}
                />

                {/* Water Level stage line */}
                <Line
                  yAxisId="left"
                  type="monotone"
                  dataKey="stage"
                  name="Water Level (m)"
                  stroke="#26648E"
                  strokeWidth={2.4}
                  dot={(props: any) => {
                    const { cx, cy, payload } = props;
                    if (payload.type === 'Forecast') {
                      return (
                        <circle
                          key={`dot-${cx}`}
                          cx={cx}
                          cy={cy}
                          r={6}
                          fill="#53D2DC"
                          stroke="#26648E"
                          strokeWidth={2}
                        />
                      );
                    }
                    return null;
                  }}
                />
              </ComposedChart>
            </ResponsiveContainer>
          )}
        </div>
      </div>

      {/* Model Performance & Ethical AI Transparency Notice */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Model Performance Card */}
        <div className="bg-white rounded-2xl border border-[#E3EAF0] p-6 shadow-xs space-y-4">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-xl bg-[#26648E]/10 flex items-center justify-center text-[#26648E]">
              <Activity size={18} />
            </div>
            <div>
              <h3 className="font-bold text-[#1C2A38]">Calibrated Model Architecture</h3>
              <p className="text-xs text-[#667789]">Station-specific out-of-sample test results</p>
            </div>
          </div>

          <div className="space-y-3 pt-1">
            <div className="flex items-center justify-between p-3 rounded-xl bg-[#F7FAFC] border border-[#E3EAF0]">
              <span className="text-xs font-medium text-[#667789]">Primary Algorithm</span>
              <span className="text-xs font-bold text-[#26648E]">
                {forecast?.model_metadata.algorithm_display || 'Histogram Gradient Boosting'}
              </span>
            </div>

            <div className="grid grid-cols-2 gap-3">
              <div className="p-3 rounded-xl bg-[#F7FAFC] border border-[#E3EAF0]">
                <div className="text-[11px] font-semibold text-[#667789]">Test MAE</div>
                <div className="text-base font-extrabold text-[#1C2A38]">
                  {forecast?.model_metadata.expected_mae_m.toFixed(4)} m
                </div>
              </div>
              <div className="p-3 rounded-xl bg-[#F7FAFC] border border-[#E3EAF0]">
                <div className="text-[11px] font-semibold text-[#667789]">Test RMSE</div>
                <div className="text-base font-extrabold text-[#1C2A38]">
                  {forecast?.model_metadata.expected_rmse_m.toFixed(4)} m
                </div>
              </div>
            </div>

            <div className="p-3 rounded-xl bg-[#EDF5FA] border border-[#4F8FC0]/20 flex items-center gap-2 text-xs text-[#26648E]">
              <CheckCircle2 size={16} className="shrink-0 text-[#26648E]" />
              <span>
                {forecast?.model_metadata.improved_on_persistence
                  ? 'Demonstrated superior error reduction compared to empirical persistence baseline.'
                  : 'Persistence baseline remains competitive due to steady barrage crest holding.'}
              </span>
            </div>
          </div>
        </div>

        {/* Ethical Transparency & Threshold Notice */}
        <div className="bg-white rounded-2xl border border-[#E3EAF0] p-6 shadow-xs space-y-4">
          <div className="flex items-center gap-2">
            <div className="w-8 h-8 rounded-xl bg-amber-500/10 flex items-center justify-center text-amber-600">
              <AlertTriangle size={18} />
            </div>
            <div>
              <h3 className="font-bold text-[#1C2A38]">Official Flood Threshold Disclosure</h3>
              <p className="text-xs text-[#667789]">Compliance with Scientific Integrity Rules</p>
            </div>
          </div>

          <div className="space-y-2.5 text-xs text-[#1C2A38] leading-relaxed">
            <p>
              <strong>No Fabricated Danger Marks:</strong> Official Central Water Commission (CWC) or State
              Disaster Management Authority Warning and Danger levels are not published for these specific minor
              state telemetry barrages in the National Water Data Portal export.
            </p>
            <p className="text-[#667789]">
              FloodGuard AI outputs physical stage elevations in meters ($m$) with historical empirical
              percentiles (90th and 99th percentile crest stages). No arbitrary color thresholds are invented.
            </p>
            <div className="p-3 rounded-xl bg-amber-50 border border-amber-200 text-amber-900 flex items-start gap-2">
              <Info size={15} className="shrink-0 text-amber-700 mt-0.5" />
              <span>
                Evacuation directives or crisis declarations must strictly follow official alerts issued by the
                Tamil Nadu State Disaster Management Authority (TNSDMA).
              </span>
            </div>
          </div>
        </div>
      </div>

      {/* Cross-Station Benchmark Summary Table */}
      {metrics && metrics.stations && (
        <div className="bg-white rounded-2xl border border-[#E3EAF0] p-6 shadow-xs space-y-4">
          <div>
            <h3 className="font-bold text-base text-[#1C2A38]">
              Cross-Station Machine Learning Benchmarks (Out-of-Sample Test Sets)
            </h3>
            <p className="text-xs text-[#667789] mt-0.5">
              Strict chronological validation across 6,091 test observations in Tamil Nadu basins.
            </p>
          </div>

          <div className="overflow-x-auto">
            <table className="w-full text-left border-collapse text-xs">
              <thead>
                <tr className="border-b border-[#E3EAF0] text-[#667789] uppercase tracking-wider text-[10px]">
                  <th className="py-2.5 px-3">Station</th>
                  <th className="py-2.5 px-3">River Basin</th>
                  <th className="py-2.5 px-3">Test Size</th>
                  <th className="py-2.5 px-3">Persistence MAE</th>
                  <th className="py-2.5 px-3">Persistence RMSE</th>
                  <th className="py-2.5 px-3">Best Model</th>
                  <th className="py-2.5 px-3">Best RMSE</th>
                  <th className="py-2.5 px-3">RMSE Improvement</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E3EAF0]">
                {Object.entries(metrics.stations).map(([stnName, sdata]) => {
                  const base = sdata.models.persistence_baseline;
                  const best = sdata.best_model;
                  const bestModelData = sdata.models[best.algorithm_key];
                  const isCurrent = stnName === selectedStationName;

                  return (
                    <tr
                      key={stnName}
                      className={`hover:bg-[#F7FAFC] transition-colors ${
                        isCurrent ? 'bg-[#EDF5FA]/60 font-semibold' : ''
                      }`}
                    >
                      <td className="py-3 px-3 flex items-center gap-2">
                        <Waves size={13} className="text-[#26648E]" />
                        <span>{stnName}</span>
                        {isCurrent && (
                          <span className="text-[9px] bg-[#26648E] text-white px-1.5 py-0.2 rounded font-normal">
                            Viewing
                          </span>
                        )}
                      </td>
                      <td className="py-3 px-3 text-[#667789]">{sdata.river || 'Regional River'} ({sdata.district})</td>
                      <td className="py-3 px-3">{sdata.sample_counts.test}</td>
                      <td className="py-3 px-3 font-mono">{base.mae_meters.toFixed(4)} m</td>
                      <td className="py-3 px-3 font-mono">{base.rmse_meters.toFixed(4)} m</td>
                      <td className="py-3 px-3 text-[#26648E] font-medium">{best.algorithm_name}</td>
                      <td className="py-3 px-3 font-mono font-bold text-[#1C2A38]">
                        {best.rmse_meters.toFixed(4)} m
                      </td>
                      <td className="py-3 px-3">
                        {best.improved_on_persistence ? (
                          <span className="px-2 py-0.5 rounded-full bg-emerald-100 text-emerald-800 font-bold">
                            +{bestModelData?.rmse_improvement_over_baseline_pct?.toFixed(1)}%
                          </span>
                        ) : (
                          <span className="px-2 py-0.5 rounded-full bg-gray-100 text-gray-700">
                            Baseline Optimal
                          </span>
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
};

export default TamilNaduForecastPage;
