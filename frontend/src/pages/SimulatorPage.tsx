import React, { useState, useEffect } from 'react';
import {
  SlidersHorizontal,
  Zap,
  TrendingUp,
  TrendingDown,
  ArrowRight,
  RotateCcw,
  Download,
  AlertTriangle,
  ShieldCheck,
  Droplets,
  Layers,
  Sparkles,
  Info,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
  Cell,
} from 'recharts';
import { floodApi } from '../services/floodApi';
import { PresetItem, SimulateScenarioResponse } from '../types';
import { SEASIDE_COLORS, getRiskColor } from '../utils/colors';
import { formatNumber, formatPercent, downloadJSON, downloadCSV } from '../utils/formatters';
import LoadingSpinner from '../components/common/LoadingSpinner';
import RiskBadge from '../components/common/RiskBadge';

const DEFAULT_BASELINE = {
  'Latitude': 10.9094,
  'Longitude': 78.3665,
  'Rainfall (mm)': 120,
  'Temperature (°C)': 28,
  'Humidity (%)': 75,
  'River Discharge (m³/s)': 1500,
  'Water Level (m)': 3.5,
  'Elevation (m)': 45,
  'Land Cover': 'Agricultural',
  'Soil Type': 'Loam',
  'Population Density': 1200,
  'Infrastructure': 1,
  'Historical Floods': 1,
};

export const SimulatorPage: React.FC = () => {
  const [presets, setPresets] = useState<PresetItem[]>([]);
  const [loading, setLoading] = useState<boolean>(true);
  const [simulating, setSimulating] = useState<boolean>(false);

  // Scenario states
  const [baselineFeatures, setBaselineFeatures] = useState<Record<string, any>>(DEFAULT_BASELINE);
  const [modifiedFeatures, setModifiedFeatures] = useState<Record<string, any>>({
    ...DEFAULT_BASELINE,
    'Rainfall (mm)': 280,
    'Water Level (m)': 7.2,
    'River Discharge (m³/s)': 4200,
  });

  const [simResult, setSimResult] = useState<SimulateScenarioResponse | null>(null);

  useEffect(() => {
    const initPresets = async () => {
      try {
        const pList = await floodApi.getPredictPresets();
        setPresets(pList);
      } catch (err) {
        console.error('Failed to fetch presets:', err);
      } finally {
        setLoading(false);
      }
    };
    initPresets();
  }, []);

  const runSimulation = async (base = baselineFeatures, mod = modifiedFeatures) => {
    setSimulating(true);
    try {
      const res = await floodApi.simulateScenario(base, mod);
      setSimResult(res);
    } catch (err) {
      console.error('Simulation failed:', err);
    } finally {
      setSimulating(false);
    }
  };

  useEffect(() => {
    runSimulation(baselineFeatures, modifiedFeatures);
  }, [baselineFeatures, modifiedFeatures]);

  const loadPresetIntoBaseline = (preset: PresetItem) => {
    setBaselineFeatures({ ...preset.features });
    // Default modified with a rain surge
    setModifiedFeatures({
      ...preset.features,
      'Rainfall (mm)': Math.min(500, (preset.features['Rainfall (mm)'] || 100) + 120),
      'Water Level (m)': Math.min(15, (preset.features['Water Level (m)'] || 3) + 3.5),
    });
  };

  const handleBaselineChange = (key: string, val: any) => {
    setBaselineFeatures((prev) => ({ ...prev, [key]: val }));
  };

  const handleModifiedChange = (key: string, val: any) => {
    setModifiedFeatures((prev) => ({ ...prev, [key]: val }));
  };

  const applyStressPreset = (type: 'rain_burst' | 'water_surge' | 'infra_boost' | 'river_discharge') => {
    setModifiedFeatures((prev) => {
      const next = { ...prev };
      if (type === 'rain_burst') {
        next['Rainfall (mm)'] = Math.min(500, (Number(next['Rainfall (mm)']) || 0) + 100);
      } else if (type === 'water_surge') {
        next['Water Level (m)'] = parseFloat(Math.min(15, (Number(next['Water Level (m)']) || 0) + 3.0).toFixed(1));
      } else if (type === 'river_discharge') {
        next['River Discharge (m³/s)'] = Math.min(10000, (Number(next['River Discharge (m³/s)']) || 0) + 2500);
      } else if (type === 'infra_boost') {
        next['Infrastructure'] = Math.min(100, (Number(next['Infrastructure']) || 0) + 30);
      }
      return next;
    });
  };

  const handleExportJSON = () => {
    if (!simResult) return;
    downloadJSON('flood_simulation_scenario.json', simResult);
  };

  const comparisonChartData = simResult
    ? [
        {
          metric: 'Flood Probability (%)',
          Baseline: Number(simResult.baseline.percentage.toFixed(1)),
          Modified: Number(simResult.modified.percentage.toFixed(1)),
        },
        {
          metric: 'Rainfall (Normalized %)',
          Baseline: Number(((Number(baselineFeatures['Rainfall (mm)']) / 500) * 100).toFixed(1)),
          Modified: Number(((Number(modifiedFeatures['Rainfall (mm)']) / 500) * 100).toFixed(1)),
        },
        {
          metric: 'Water Level (Norm %)',
          Baseline: Number(((Number(baselineFeatures['Water Level (m)']) / 15) * 100).toFixed(1)),
          Modified: Number(((Number(modifiedFeatures['Water Level (m)']) / 15) * 100).toFixed(1)),
        },
        {
          metric: 'Discharge (Norm %)',
          Baseline: Number(((Number(baselineFeatures['River Discharge (m³/s)']) / 10000) * 100).toFixed(1)),
          Modified: Number(((Number(modifiedFeatures['River Discharge (m³/s)']) / 10000) * 100).toFixed(1)),
        },
        {
          metric: 'Infrastructure Index',
          Baseline: Number(baselineFeatures['Infrastructure']),
          Modified: Number(modifiedFeatures['Infrastructure']),
        },
      ]
    : [];

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white p-6 rounded-2xl border border-[#E3EAF0] shadow-sm">
        <div>
          <div className="flex items-center gap-3 mb-1">
            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-[#EDF5FA] text-[#26648E] border border-[#CBD5E1]">
              Hydrometric Stress Testing
            </span>
            <span className="inline-flex items-center gap-1.5 text-xs text-[#26648E] font-medium">
              <Sparkles className="w-3.5 h-3.5 text-[#53D2DC]" />
              Real-Time Inference Delta
            </span>
          </div>
          <h1 className="text-2xl font-bold text-[#263746]">What-If Flood Risk Simulator</h1>
          <p className="text-sm text-[#667789] mt-1">
            Stress-test hydrometric tipping points by mutating rainfall, river levels, and embankment infrastructure side-by-side.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={handleExportJSON}
            disabled={!simResult}
            className="inline-flex items-center gap-2 px-4 py-2.5 bg-white border border-[#CBD5E1] hover:border-[#4F8FC0] text-[#26648E] rounded-xl text-sm font-semibold transition-all shadow-sm"
          >
            <Download className="w-4 h-4 text-[#4F8FC0]" />
            Export Scenario JSON
          </button>
        </div>
      </div>

      {/* Preset Corridor Selector */}
      <div className="bg-white p-4 rounded-2xl border border-[#E3EAF0] shadow-xs">
        <div className="text-xs font-bold text-[#263746] uppercase tracking-wider mb-2 flex items-center gap-2">
          <Layers className="w-4 h-4 text-[#26648E]" />
          Preload Disaster Scenario Baselines
        </div>
        <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-2">
          {presets.map((preset) => (
            <button
              key={preset.name}
              type="button"
              onClick={() => loadPresetIntoBaseline(preset)}
              className="text-left p-2.5 rounded-xl border border-[#CBD5E1] hover:border-[#26648E] bg-[#F7FAFC] hover:bg-[#EDF5FA] transition-all group"
            >
              <div className="font-bold text-xs text-[#263746] group-hover:text-[#26648E]">
                {preset.name}
              </div>
              <div className="text-[10px] text-[#667789] line-clamp-1 mt-0.5">
                {preset.description}
              </div>
            </button>
          ))}
        </div>
      </div>

      {/* Simulator Quick Injections Strip */}
      <div className="flex flex-wrap items-center gap-2 bg-[#FFF9EE] p-3 rounded-xl border border-[#FFE3B3]">
        <span className="text-xs font-bold text-amber-900 flex items-center gap-1.5 mr-2">
          <Zap className="w-4 h-4 text-amber-600" />
          Quick Stress Injections:
        </span>
        <button
          type="button"
          onClick={() => applyStressPreset('rain_burst')}
          className="px-3 py-1 bg-white hover:bg-amber-100/60 border border-amber-300 text-amber-900 rounded-lg text-xs font-semibold transition-all"
        >
          +100 mm Cloudburst
        </button>
        <button
          type="button"
          onClick={() => applyStressPreset('water_surge')}
          className="px-3 py-1 bg-white hover:bg-amber-100/60 border border-amber-300 text-amber-900 rounded-lg text-xs font-semibold transition-all"
        >
          +3.0 m River Stage Surge
        </button>
        <button
          type="button"
          onClick={() => applyStressPreset('river_discharge')}
          className="px-3 py-1 bg-white hover:bg-amber-100/60 border border-amber-300 text-amber-900 rounded-lg text-xs font-semibold transition-all"
        >
          +2,500 m³/s Discharge
        </button>
        <button
          type="button"
          onClick={() => applyStressPreset('infra_boost')}
          className="px-3 py-1 bg-white hover:bg-emerald-100/60 border border-emerald-300 text-emerald-900 rounded-lg text-xs font-semibold transition-all"
        >
          +30 Embankment Reinforcement
        </button>
      </div>

      {/* Simulation Result Header Card */}
      {simResult && (
        <div className="bg-white p-6 rounded-2xl border border-[#E3EAF0] shadow-sm">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-6 items-center">
            {/* Baseline Column */}
            <div className="text-center p-4 bg-[#F7FAFC] rounded-xl border border-[#E3EAF0]">
              <span className="text-xs font-bold text-[#667789] uppercase tracking-wider">
                Baseline Scenario
              </span>
              <div className="text-3xl font-extrabold text-[#263746] mt-1">
                {formatPercent(simResult.baseline.percentage)}
              </div>
              <div className="mt-2 flex justify-center">
                <RiskBadge tier={simResult.baseline.risk_tier} />
              </div>
            </div>

            {/* Transition Delta Indicator */}
            <div className="text-center space-y-2">
              <div className="flex items-center justify-center gap-2">
                <span className="text-xs font-semibold text-[#667789]">Predicted Impact Shift</span>
                <ArrowRight className="w-4 h-4 text-[#4F8FC0]" />
              </div>

              <div className="inline-flex items-center gap-1.5 px-4 py-2 rounded-2xl text-lg font-black border shadow-xs">
                {simResult.probability_delta > 0 ? (
                  <span className="text-red-600 flex items-center gap-1">
                    <TrendingUp className="w-5 h-5 text-red-500" />
                    +{formatNumber(simResult.probability_delta, 1)}% Risk Shift
                  </span>
                ) : (
                  <span className="text-emerald-600 flex items-center gap-1">
                    <TrendingDown className="w-5 h-5 text-emerald-500" />
                    {formatNumber(simResult.probability_delta, 1)}% Risk Reduction
                  </span>
                )}
              </div>

              <div className="text-xs text-[#667789]">
                {simResult.risk_tier_changed ? (
                  <span className="text-amber-700 font-bold">
                    Tier Shift: {simResult.baseline.risk_tier} → {simResult.modified.risk_tier}
                  </span>
                ) : (
                  <span>Risk tier remained stable at {simResult.modified.risk_tier}</span>
                )}
              </div>
            </div>

            {/* Modified Column */}
            <div className="text-center p-4 bg-[#EDF5FA] rounded-xl border border-[#CBD5E1]">
              <span className="text-xs font-bold text-[#26648E] uppercase tracking-wider">
                Mutated Scenario
              </span>
              <div className="text-3xl font-extrabold text-[#26648E] mt-1">
                {formatPercent(simResult.modified.percentage)}
              </div>
              <div className="mt-2 flex justify-center">
                <RiskBadge tier={simResult.modified.risk_tier} />
              </div>
            </div>
          </div>

          <div className="mt-4 pt-4 border-t border-[#E3EAF0] text-xs text-[#263746] bg-[#F7FAFC] p-3 rounded-xl flex items-start gap-2.5">
            <Info className="w-4 h-4 text-[#26648E] shrink-0 mt-0.5" />
            <div>
              <strong className="text-[#26648E]">Hydrologic Delta Assessment:</strong> {simResult.summary}
            </div>
          </div>
        </div>
      )}

      {/* Side-by-Side Sliders Workspace */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Baseline Controls */}
        <div className="bg-white p-5 rounded-2xl border border-[#E3EAF0] shadow-sm space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-[#E3EAF0]">
            <h3 className="font-bold text-sm text-[#263746]">State A — Baseline Inputs</h3>
            <span className="text-xs font-medium text-[#667789]">Reference Conditions</span>
          </div>

          {/* Rainfall */}
          <div>
            <div className="flex justify-between text-xs font-bold text-[#263746] mb-1">
              <span>Rainfall (mm)</span>
              <span className="text-[#26648E]">{baselineFeatures['Rainfall (mm)']} mm</span>
            </div>
            <input
              type="range"
              min="0"
              max="500"
              step="5"
              value={baselineFeatures['Rainfall (mm)']}
              onChange={(e) => handleBaselineChange('Rainfall (mm)', Number(e.target.value))}
              className="w-full accent-[#26648E] cursor-pointer"
            />
          </div>

          {/* Water Level */}
          <div>
            <div className="flex justify-between text-xs font-bold text-[#263746] mb-1">
              <span>River Water Level (m)</span>
              <span className="text-[#26648E]">{baselineFeatures['Water Level (m)']} m</span>
            </div>
            <input
              type="range"
              min="0"
              max="15"
              step="0.1"
              value={baselineFeatures['Water Level (m)']}
              onChange={(e) => handleBaselineChange('Water Level (m)', Number(e.target.value))}
              className="w-full accent-[#26648E] cursor-pointer"
            />
          </div>

          {/* River Discharge */}
          <div>
            <div className="flex justify-between text-xs font-bold text-[#263746] mb-1">
              <span>River Discharge (m³/s)</span>
              <span className="text-[#26648E]">{baselineFeatures['River Discharge (m³/s)']} m³/s</span>
            </div>
            <input
              type="range"
              min="0"
              max="10000"
              step="50"
              value={baselineFeatures['River Discharge (m³/s)']}
              onChange={(e) => handleBaselineChange('River Discharge (m³/s)', Number(e.target.value))}
              className="w-full accent-[#26648E] cursor-pointer"
            />
          </div>

          {/* Elevation */}
          <div>
            <div className="flex justify-between text-xs font-bold text-[#263746] mb-1">
              <span>Elevation (m)</span>
              <span className="text-[#26648E]">{baselineFeatures['Elevation (m)']} m</span>
            </div>
            <input
              type="range"
              min="0"
              max="3000"
              step="10"
              value={baselineFeatures['Elevation (m)']}
              onChange={(e) => handleBaselineChange('Elevation (m)', Number(e.target.value))}
              className="w-full accent-[#26648E] cursor-pointer"
            />
          </div>

          {/* Infrastructure */}
          <div>
            <div className="flex justify-between text-xs font-bold text-[#263746] mb-1">
              <span>Infrastructure Quality (0-100)</span>
              <span className="text-[#26648E]">{baselineFeatures['Infrastructure']} / 100</span>
            </div>
            <input
              type="range"
              min="0"
              max="100"
              step="1"
              value={baselineFeatures['Infrastructure']}
              onChange={(e) => handleBaselineChange('Infrastructure', Number(e.target.value))}
              className="w-full accent-[#26648E] cursor-pointer"
            />
          </div>
        </div>

        {/* Modified Controls */}
        <div className="bg-white p-5 rounded-2xl border border-[#4F8FC0] shadow-sm space-y-4">
          <div className="flex items-center justify-between pb-3 border-b border-[#CBD5E1]">
            <h3 className="font-bold text-sm text-[#26648E]">State B — Mutated Stress Inputs</h3>
            <span className="text-xs font-semibold text-[#4F8FC0]">Simulated Perturbation</span>
          </div>

          {/* Rainfall */}
          <div>
            <div className="flex justify-between text-xs font-bold text-[#263746] mb-1">
              <span>Rainfall (mm)</span>
              <span className="text-red-600 font-bold">{modifiedFeatures['Rainfall (mm)']} mm</span>
            </div>
            <input
              type="range"
              min="0"
              max="500"
              step="5"
              value={modifiedFeatures['Rainfall (mm)']}
              onChange={(e) => handleModifiedChange('Rainfall (mm)', Number(e.target.value))}
              className="w-full accent-red-600 cursor-pointer"
            />
          </div>

          {/* Water Level */}
          <div>
            <div className="flex justify-between text-xs font-bold text-[#263746] mb-1">
              <span>River Water Level (m)</span>
              <span className="text-red-600 font-bold">{modifiedFeatures['Water Level (m)']} m</span>
            </div>
            <input
              type="range"
              min="0"
              max="15"
              step="0.1"
              value={modifiedFeatures['Water Level (m)']}
              onChange={(e) => handleModifiedChange('Water Level (m)', Number(e.target.value))}
              className="w-full accent-red-600 cursor-pointer"
            />
          </div>

          {/* River Discharge */}
          <div>
            <div className="flex justify-between text-xs font-bold text-[#263746] mb-1">
              <span>River Discharge (m³/s)</span>
              <span className="text-red-600 font-bold">{modifiedFeatures['River Discharge (m³/s)']} m³/s</span>
            </div>
            <input
              type="range"
              min="0"
              max="10000"
              step="50"
              value={modifiedFeatures['River Discharge (m³/s)']}
              onChange={(e) => handleModifiedChange('River Discharge (m³/s)', Number(e.target.value))}
              className="w-full accent-red-600 cursor-pointer"
            />
          </div>

          {/* Elevation */}
          <div>
            <div className="flex justify-between text-xs font-bold text-[#263746] mb-1">
              <span>Elevation (m)</span>
              <span className="text-red-600 font-bold">{modifiedFeatures['Elevation (m)']} m</span>
            </div>
            <input
              type="range"
              min="0"
              max="3000"
              step="10"
              value={modifiedFeatures['Elevation (m)']}
              onChange={(e) => handleModifiedChange('Elevation (m)', Number(e.target.value))}
              className="w-full accent-red-600 cursor-pointer"
            />
          </div>

          {/* Infrastructure */}
          <div>
            <div className="flex justify-between text-xs font-bold text-[#263746] mb-1">
              <span>Infrastructure Quality (0-100)</span>
              <span className="text-emerald-700 font-bold">{modifiedFeatures['Infrastructure']} / 100</span>
            </div>
            <input
              type="range"
              min="0"
              max="100"
              step="1"
              value={modifiedFeatures['Infrastructure']}
              onChange={(e) => handleModifiedChange('Infrastructure', Number(e.target.value))}
              className="w-full accent-emerald-600 cursor-pointer"
            />
          </div>
        </div>
      </div>

      {/* Comparative Visualizations & Feature Deltas */}
      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Recharts Bar Chart */}
        <div className="bg-white p-5 rounded-2xl border border-[#E3EAF0] shadow-sm">
          <h3 className="font-bold text-sm text-[#263746] mb-4">
            Normalized Parametric Comparison
          </h3>
          <div className="h-64">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={comparisonChartData}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E3EAF0" />
                <XAxis dataKey="metric" tick={{ fontSize: 11, fill: '#667789' }} />
                <YAxis tick={{ fontSize: 11, fill: '#667789' }} />
                <Tooltip />
                <Legend />
                <Bar dataKey="Baseline" fill="#4F8FC0" radius={[4, 4, 0, 0]} />
                <Bar dataKey="Modified" fill="#26648E" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Feature Delta Table */}
        <div className="bg-white p-5 rounded-2xl border border-[#E3EAF0] shadow-sm">
          <h3 className="font-bold text-sm text-[#263746] mb-3">
            Hydrometric Delta Breakdown
          </h3>
          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs">
              <thead className="bg-[#F7FAFC] text-[#667789] uppercase tracking-wider font-semibold border-y border-[#E3EAF0]">
                <tr>
                  <th className="py-2.5 px-3">Hydrologic Factor</th>
                  <th className="py-2.5 px-3">Baseline</th>
                  <th className="py-2.5 px-3">Modified</th>
                  <th className="py-2.5 px-3 text-right">Delta Shift</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E3EAF0]">
                {['Rainfall (mm)', 'Water Level (m)', 'River Discharge (m³/s)', 'Elevation (m)', 'Infrastructure'].map((feat) => {
                  const bVal = Number(baselineFeatures[feat]);
                  const mVal = Number(modifiedFeatures[feat]);
                  const delta = mVal - bVal;
                  return (
                    <tr key={feat} className="hover:bg-[#F7FAFC]/80">
                      <td className="py-2.5 px-3 font-semibold text-[#263746]">{feat}</td>
                      <td className="py-2.5 px-3 text-[#667789]">{bVal}</td>
                      <td className="py-2.5 px-3 font-medium text-[#26648E]">{mVal}</td>
                      <td className="py-2.5 px-3 text-right">
                        <span
                          className={`font-bold ${
                            delta > 0 ? 'text-red-600' : delta < 0 ? 'text-emerald-600' : 'text-[#667789]'
                          }`}
                        >
                          {delta > 0 ? `+${delta}` : delta}
                        </span>
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  );
};

export default SimulatorPage;
