import React, { useState, useEffect } from 'react';
import {
  Activity,
  Sliders,
  CheckCircle2,
  AlertTriangle,
  Download,
  RotateCcw,
  Sparkles,
  ShieldAlert,
  ArrowRight,
  TrendingDown,
  TrendingUp,
  MapPin,
  Clock,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Cell,
  PieChart,
  Pie,
} from 'recharts';
import { floodApi } from '../services/floodApi';
import {
  PredictSchemaResponse,
  PresetItem,
  PredictResponse,
} from '../types';
import { LoadingSpinner } from '../components/common/LoadingSpinner';
import { EmptyState } from '../components/common/EmptyState';
import { RiskBadge } from '../components/common/RiskBadge';
import { SEASIDE_COLORS, getRiskColor } from '../utils/colors';
import { formatNumber, formatPercent, downloadJSON, downloadCSV } from '../utils/formatters';

export const PredictPage: React.FC = () => {
  const [schema, setSchema] = useState<PredictSchemaResponse | null>(null);
  const [presets, setPresets] = useState<PresetItem[]>([]);
  const [selectedPreset, setSelectedPreset] = useState<string>('Custom');
  const [formInputs, setFormInputs] = useState<Record<string, any>>({});
  const [prediction, setPrediction] = useState<PredictResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [predicting, setPredicting] = useState(false);
  const [history, setHistory] = useState<Array<PredictResponse & { timestamp: string; scenario: string }>>([]);

  useEffect(() => {
    Promise.all([floodApi.getPredictSchema(), floodApi.getPredictPresets()])
      .then(([schemaRes, presetsRes]) => {
        setSchema(schemaRes);
        setPresets(presetsRes);

        // Initialize with default values or first preset
        const initialInputs: Record<string, any> = {};
        if (presetsRes.length > 0) {
          const first = presetsRes[0];
          setSelectedPreset(first.name);
          Object.assign(initialInputs, first.features);
        } else {
          for (const [key, meta] of Object.entries(schemaRes.feature_metadata)) {
            initialInputs[key] = meta.default ?? 0;
          }
        }
        setFormInputs(initialInputs);

        // Run initial inference
        return floodApi.predictRisk(initialInputs).then((res) => {
          setPrediction(res);
          setLoading(false);
        });
      })
      .catch((err) => {
        console.error('Initialization error:', err);
        setLoading(false);
      });
  }, []);

  const handlePresetSelect = (presetName: string) => {
    setSelectedPreset(presetName);
    if (presetName === 'Custom') return;

    const found = presets.find((p) => p.name === presetName);
    if (found) {
      setFormInputs({ ...found.features });
      executePrediction({ ...found.features }, presetName);
    }
  };

  const handleInputChange = (key: string, value: any) => {
    setSelectedPreset('Custom');
    const updated = { ...formInputs, [key]: value };
    setFormInputs(updated);
  };

  const executePrediction = (inputsToPredict = formInputs, scenarioLabel = selectedPreset) => {
    setPredicting(true);
    floodApi
      .predictRisk(inputsToPredict)
      .then((res) => {
        setPrediction(res);
        setPredicting(false);
        setHistory((prev) => [
          {
            ...res,
            timestamp: new Date().toLocaleTimeString(),
            scenario: scenarioLabel,
          },
          ...prev.slice(0, 9),
        ]);
      })
      .catch((err) => {
        console.error('Prediction failed:', err);
        setPredicting(false);
      });
  };

  const resetForm = () => {
    if (!schema) return;
    const defaults: Record<string, any> = {};
    for (const [key, meta] of Object.entries(schema.feature_metadata)) {
      defaults[key] = meta.default ?? 0;
    }
    setFormInputs(defaults);
    setSelectedPreset('Custom');
    executePrediction(defaults, 'Default Baseline');
  };

  if (loading || !schema) {
    return <LoadingSpinner message="Preparing calibrated machine-learning inference lab..." size="lg" />;
  }

  const { feature_columns, feature_metadata, feature_bounds } = schema;
  const geoFeats = feature_columns.filter((c) => feature_metadata[c]?.group === 'Geographic');
  const hydroFeats = feature_columns.filter((c) => feature_metadata[c]?.group === 'Hydrometeorological');
  const envFeats = feature_columns.filter(
    (c) => feature_metadata[c]?.group !== 'Geographic' && feature_metadata[c]?.group !== 'Hydrometeorological'
  );

  return (
    <div className="space-y-6">
      {/* Scenario Presets Bar in Seaside Theme */}
      <div className="bg-white p-5 rounded-2xl border border-[#E3EAF0] shadow-xs">
        <div className="flex flex-wrap items-center justify-between gap-3 mb-3">
          <div className="flex items-center gap-2">
            <div className="w-7 h-7 rounded-lg bg-[#EDF5FA] text-[#26648E] flex items-center justify-center font-bold">
              ⚡
            </div>
            <div>
              <h3 className="text-sm font-bold text-[#263746]">1-Click Disaster Crisis Presets</h3>
              <p className="text-xs text-[#667789]">Populate parameters instantly with Tamil Nadu basin disaster benchmarks.</p>
            </div>
          </div>
          <span className="text-[11px] font-bold bg-[#FFF9EE] text-[#92400E] px-2.5 py-0.5 rounded-full border border-[#FFE3B3]">
            Verified Disaster Profiles
          </span>
        </div>

        <div className="flex flex-wrap gap-2">
          {presets.map((p) => {
            const isSelected = selectedPreset === p.name;
            return (
              <button
                key={p.name}
                onClick={() => handlePresetSelect(p.name)}
                className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition-all text-left flex items-center gap-1.5 ${
                  isSelected
                    ? 'bg-[#26648E] text-white shadow-xs'
                    : 'bg-[#F7FAFC] border border-[#E3EAF0] text-[#263746] hover:bg-[#EDF5FA] hover:border-[#4F8FC0]'
                }`}
              >
                <span>{p.name.split(' (')[0]}</span>
                {isSelected && <CheckCircle2 size={13} className="text-[#53D2DC]" />}
              </button>
            );
          })}
          <button
            onClick={() => setSelectedPreset('Custom')}
            className={`px-3 py-1.5 rounded-xl text-xs font-semibold transition-all ${
              selectedPreset === 'Custom'
                ? 'bg-[#26648E] text-white shadow-xs'
                : 'bg-[#F7FAFC] border border-[#E3EAF0] text-[#667789] hover:bg-[#EDF5FA]'
            }`}
          >
            Custom Entry
          </button>
        </div>
      </div>

      {/* Main 2-Column Prediction Workspace */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left: Input Form Controls (7 Cols) */}
        <div className="lg:col-span-7 bg-white p-6 rounded-2xl border border-[#E3EAF0] shadow-xs space-y-6">
          <div className="flex items-center justify-between border-b border-[#E3EAF0] pb-4">
            <div>
              <h3 className="text-base font-bold text-[#263746]">Environmental Telemetry Inputs</h3>
              <p className="text-xs text-[#667789]">Parameters validated against empirical dataset bounds.</p>
            </div>
            <button
              onClick={resetForm}
              className="inline-flex items-center gap-1 px-3 py-1 text-xs font-semibold text-[#667789] hover:text-[#26648E] hover:bg-[#EDF5FA] rounded-lg transition-colors"
            >
              <RotateCcw size={12} />
              Reset Inputs
            </button>
          </div>

          {/* Section 1: Geospatial & Terrain */}
          <div>
            <div className="text-xs font-bold uppercase tracking-wider text-[#26648E] mb-3 flex items-center gap-1.5">
              <MapPin size={14} className="text-[#4F8FC0]" />
              1. Spatial Coordinates & Elevation
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-3 gap-3">
              {geoFeats.map((feat) => {
                const meta = feature_metadata[feat];
                const bounds = feature_bounds[feat] || {};
                return (
                  <div key={feat} className="space-y-1">
                    <label className="text-xs font-semibold text-[#667789] flex justify-between">
                      <span>{meta.label}</span>
                      <span className="text-[#4F8FC0]">{meta.unit}</span>
                    </label>
                    <input
                      type="number"
                      step={bounds.step || 0.1}
                      min={bounds.min}
                      max={bounds.max}
                      value={formInputs[feat] ?? meta.default}
                      onChange={(e) => handleInputChange(feat, parseFloat(e.target.value) || 0)}
                      className="w-full px-3 py-2 text-xs bg-white border border-[#E3EAF0] rounded-xl focus:outline-hidden focus:border-[#4F8FC0] focus:ring-1 focus:ring-[#4F8FC0]"
                    />
                  </div>
                );
              })}
            </div>
          </div>

          {/* Section 2: Hydrometeorological Drivers */}
          <div>
            <div className="text-xs font-bold uppercase tracking-wider text-[#26648E] mb-3 flex items-center gap-1.5">
              <Activity size={14} className="text-[#4F8FC0]" />
              2. Meteorological & Hydrological Stress
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
              {hydroFeats.map((feat) => {
                const meta = feature_metadata[feat];
                const bounds = feature_bounds[feat] || { min: 0, max: 100, step: 1 };
                const currentVal = formInputs[feat] ?? meta.default;
                return (
                  <div key={feat} className="p-3 bg-[#F7FAFC] border border-[#E3EAF0] rounded-xl space-y-1.5">
                    <div className="flex justify-between items-center text-xs">
                      <span className="font-semibold text-[#263746]">{meta.label}</span>
                      <span className="font-bold text-[#26648E]">
                        {currentVal} {meta.unit}
                      </span>
                    </div>
                    <input
                      type="range"
                      min={bounds.min}
                      max={bounds.max}
                      step={bounds.step || 1}
                      value={currentVal}
                      onChange={(e) => handleInputChange(feat, parseFloat(e.target.value))}
                      className="w-full h-1.5 bg-[#E3EAF0] rounded-lg appearance-none cursor-pointer accent-[#26648E]"
                    />
                    <div className="flex justify-between text-[10px] text-[#667789]">
                      <span>{bounds.min}</span>
                      <span>{bounds.max} {meta.unit}</span>
                    </div>
                  </div>
                );
              })}
            </div>
          </div>

          {/* Section 3: Socio-Structural & Vulnerability */}
          <div>
            <div className="text-xs font-bold uppercase tracking-wider text-[#26648E] mb-3 flex items-center gap-1.5">
              <Sliders size={14} className="text-[#4F8FC0]" />
              3. Terrain Composition & Infrastructure
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
              {envFeats.map((feat) => {
                const meta = feature_metadata[feat];
                const val = formInputs[feat];

                if (meta.type === 'categorical') {
                  const opts = meta.categories || [];
                  return (
                    <div key={feat} className="space-y-1">
                      <label className="text-xs font-semibold text-[#667789]">{meta.label}</label>
                      <select
                        value={val || opts[0]}
                        onChange={(e) => handleInputChange(feat, e.target.value)}
                        className="w-full px-3 py-2 text-xs bg-white border border-[#E3EAF0] rounded-xl focus:outline-hidden focus:border-[#4F8FC0]"
                      >
                        {opts.map((opt) => (
                          <option key={opt} value={opt}>
                            {opt}
                          </option>
                        ))}
                      </select>
                    </div>
                  );
                }

                if (meta.is_binary) {
                  return (
                    <div key={feat} className="space-y-1">
                      <label className="text-xs font-semibold text-[#667789]">{meta.label}</label>
                      <select
                        value={val !== undefined ? val : 0}
                        onChange={(e) => handleInputChange(feat, parseInt(e.target.value, 10))}
                        className="w-full px-3 py-2 text-xs bg-white border border-[#E3EAF0] rounded-xl focus:outline-hidden focus:border-[#4F8FC0]"
                      >
                        <option value={1}>
                          {feat.includes('Infra') ? 'Present (Engineered Defenses)' : 'Confirmed Past Floods (1)'}
                        </option>
                        <option value={0}>
                          {feat.includes('Infra') ? 'Absent (Vulnerable / Deficient)' : 'No Prior Floods Documented (0)'}
                        </option>
                      </select>
                    </div>
                  );
                }

                return (
                  <div key={feat} className="space-y-1">
                    <label className="text-xs font-semibold text-[#667789] flex justify-between">
                      <span>{meta.label}</span>
                      <span className="text-[#4F8FC0]">{meta.unit}</span>
                    </label>
                    <input
                      type="number"
                      value={val ?? meta.default}
                      onChange={(e) => handleInputChange(feat, parseFloat(e.target.value) || 0)}
                      className="w-full px-3 py-2 text-xs bg-white border border-[#E3EAF0] rounded-xl focus:outline-hidden focus:border-[#4F8FC0]"
                    />
                  </div>
                );
              })}
            </div>
          </div>

          <button
            onClick={() => executePrediction()}
            disabled={predicting}
            className="w-full py-3 bg-[#26648E] hover:bg-[#1E4F70] text-white rounded-xl text-sm font-bold shadow-sm transition-all flex items-center justify-center gap-2 cursor-pointer disabled:opacity-50"
          >
            {predicting ? (
              <>
                <div className="w-4 h-4 border-2 border-white border-t-transparent rounded-full animate-spin" />
                Calculating Ensemble Prediction...
              </>
            ) : (
              <>
                <Activity size={16} />
                Execute ML Flood Risk Inference
              </>
            )}
          </button>
        </div>

        {/* Right: Inference Results & Factor Explainability (5 Cols) */}
        <div className="lg:col-span-5 space-y-6">
          {predicting && !prediction && (
            <div className="bg-white p-8 rounded-2xl border border-[#E3EAF0] shadow-xs text-center space-y-4">
              <div className="w-12 h-12 rounded-2xl bg-[#EDF5FA] text-[#26648E] flex items-center justify-center mx-auto">
                <Activity size={24} className="animate-spin text-[#26648E]" />
              </div>
              <div>
                <h4 className="text-base font-bold text-[#263746]">Calculating Calibrated Risk</h4>
                <p className="text-xs text-[#667789] mt-1 max-w-sm mx-auto">
                  Running 200-tree Random Forest ensemble inference across Tamil Nadu basin parameters...
                </p>
              </div>
            </div>
          )}

          {!prediction && !predicting && (
            <div className="bg-white p-8 rounded-2xl border border-[#E3EAF0] shadow-xs text-center space-y-5">
              <div className="w-14 h-14 rounded-2xl bg-gradient-to-br from-[#26648E] to-[#4F8FC0] text-white flex items-center justify-center mx-auto shadow-sm shadow-[#26648E]/20">
                <Sparkles size={28} className="text-[#53D2DC]" />
              </div>
              <div className="space-y-1">
                <h4 className="text-lg font-bold text-[#263746]">Tamil Nadu ML Risk Engine</h4>
                <p className="text-xs text-[#667789] max-w-xs mx-auto leading-relaxed">
                  Select any disaster preset above or adjust parameters on the left, then execute inference to view calibrated probabilities and emergency directives.
                </p>
              </div>

              <div className="p-4 rounded-xl bg-[#F7FAFC] border border-[#E3EAF0] text-left text-xs space-y-2">
                <div className="flex items-center justify-between text-[#667789]">
                  <span>Active Scenario:</span>
                  <span className="font-bold text-[#263746] truncate max-w-[170px]">{selectedPreset}</span>
                </div>
                <div className="flex items-center justify-between text-[#667789]">
                  <span>Algorithm:</span>
                  <span className="font-bold text-[#26648E]">Random Forest (200 Trees)</span>
                </div>
                <div className="flex items-center justify-between text-[#667789]">
                  <span>Validation Accuracy:</span>
                  <span className="font-bold text-emerald-600">90.00% (5-Fold CV)</span>
                </div>
              </div>

              <button
                onClick={() => executePrediction()}
                className="w-full py-3 bg-[#26648E] hover:bg-[#1E4F70] text-white rounded-xl text-xs font-bold transition-all shadow-sm flex items-center justify-center gap-2 cursor-pointer"
              >
                <Activity size={15} />
                Execute ML Flood Risk Inference
              </button>
            </div>
          )}

          {prediction && (
            <>
              {/* Primary Risk Output Card */}
              <div
                className="bg-white p-6 rounded-2xl border border-[#E3EAF0] shadow-xs relative overflow-hidden"
                style={{ borderTop: `5px solid ${prediction.risk_color}` }}
              >
                <div className="flex items-center justify-between mb-4">
                  <RiskBadge tier={prediction.risk_tier} size="lg" />
                  <span className="text-xs text-[#667789] font-mono">
                    ID #{prediction.inference_id ? prediction.inference_id.slice(-6) : 'LIVE'}
                  </span>
                </div>

                <div className="space-y-1">
                  <div className="text-xs font-bold uppercase tracking-wider text-[#667789]">
                    Calibrated Flood Probability
                  </div>
                  <div
                    className="text-4xl font-extrabold tracking-tight"
                    style={{ color: prediction.risk_color }}
                  >
                    {prediction.percentage}%
                  </div>
                </div>

                <p className="text-xs text-[#667789] mt-2 leading-relaxed">
                  Binary Decision: <b>{prediction.predicted_class === 1 ? 'FLOOD INUNDATION (1)' : 'NO INUNDATION (0)'}</b> &bull; Random Forest Ensemble (200 Trees).
                </p>

                {/* Probability Gauge Bar */}
                <div className="mt-4 pt-4 border-t border-[#E3EAF0]">
                  <div className="flex justify-between text-xs font-bold text-[#263746] mb-1">
                    <span>Low (&lt;35%)</span>
                    <span>Mod (35-65%)</span>
                    <span>High (65-85%)</span>
                    <span>Crit (&ge;85%)</span>
                  </div>
                  <div className="w-full h-2.5 bg-[#E3EAF0] rounded-full overflow-hidden flex">
                    <div className="w-[35%] bg-emerald-400" />
                    <div className="w-[30%] bg-amber-400" />
                    <div className="w-[20%] bg-orange-400" />
                    <div className="w-[15%] bg-red-500" />
                  </div>
                </div>

                {/* Export Report Buttons */}
                <div className="flex items-center gap-2 mt-4 pt-3 border-t border-[#F1F5F9]">
                  <button
                    onClick={() => downloadJSON(`flood_assessment_${prediction.inference_id || 'result'}.json`, prediction)}
                    className="flex-1 py-1.5 text-xs font-bold bg-[#EDF5FA] text-[#26648E] hover:bg-[#D5E4F0] rounded-lg transition-colors flex items-center justify-center gap-1.5 cursor-pointer"
                  >
                    <Download size={13} /> JSON Report
                  </button>
                  <button
                    onClick={() => downloadCSV(`flood_features_${prediction.inference_id || 'result'}.csv`, [formInputs])}
                    className="flex-1 py-1.5 text-xs font-bold bg-[#F7FAFC] border border-[#E3EAF0] text-[#263746] hover:bg-[#EDF5FA] rounded-lg transition-colors flex items-center justify-center gap-1.5 cursor-pointer"
                  >
                    <Download size={13} /> CSV Summary
                  </button>
                </div>
              </div>

              {/* Dominant Environmental Drivers Chart */}
              <div className="bg-white p-5 rounded-2xl border border-[#E3EAF0] shadow-xs">
                <div className="flex items-center justify-between mb-3">
                  <div>
                    <h4 className="text-sm font-bold text-[#263746]">Dominant Environmental Drivers</h4>
                    <p className="text-xs text-[#667789]">Key variables exerting upward/downward pressure on risk.</p>
                  </div>
                  <span className="text-[10px] font-bold px-2 py-0.5 rounded-full bg-[#EDF5FA] text-[#26648E]">
                    Explainability
                  </span>
                </div>

                <div className="h-56 w-full">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart
                      data={prediction.factor_contributions}
                      layout="vertical"
                      margin={{ top: 5, right: 10, left: 70, bottom: 5 }}
                    >
                      <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#E3EAF0" />
                      <XAxis type="number" tick={{ fontSize: 10, fill: '#667789' }} />
                      <YAxis type="category" dataKey="feature" tick={{ fontSize: 10, fill: '#263746' }} width={80} />
                      <Tooltip
                        content={({ payload }) => {
                          if (!payload || !payload.length) return null;
                          const d = payload[0].payload;
                          return (
                            <div className="bg-white p-2 border border-[#E3EAF0] rounded-lg shadow-sm text-xs">
                              <div className="font-bold text-[#263746]">{d.feature}</div>
                              <div>Influence: <b>{d.impact_score}</b></div>
                              <div>Direction: <b className={d.direction === 'Risk Escalator' ? 'text-red-600' : 'text-emerald-600'}>{d.direction}</b></div>
                              <div>Value: {d.raw_value}</div>
                            </div>
                          );
                        }}
                      />
                      <Bar dataKey="impact_score" radius={[0, 4, 4, 0]}>
                        {prediction.factor_contributions.map((entry, index) => (
                          <Cell
                            key={`cell-${index}`}
                            fill={entry.direction === 'Risk Escalator' ? '#EF4444' : '#26648E'}
                          />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Action Directives Card */}
              <div className="bg-white p-5 rounded-2xl border border-[#E3EAF0] shadow-xs space-y-3">
                <div className="flex items-center justify-between">
                  <h4 className="text-sm font-bold text-[#263746]">Operational Directives</h4>
                  <span className="text-xs font-bold text-amber-700 bg-amber-50 border border-amber-200 px-2 py-0.5 rounded-full">
                    {prediction.advisories.alert_status}
                  </span>
                </div>

                <div className="p-3 bg-[#EDF5FA] rounded-xl text-xs text-[#263746] font-medium leading-relaxed">
                  {prediction.advisories.evacuation_directive}
                </div>

                <div className="space-y-2 text-xs">
                  <div className="font-bold text-[#26648E]">Field Infrastructure Protocols:</div>
                  <ul className="list-disc pl-4 space-y-1 text-[#667789]">
                    {prediction.advisories.infrastructure_actions.map((act, i) => (
                      <li key={i}>{act}</li>
                    ))}
                  </ul>
                </div>
              </div>
            </>
          )}

          {/* Session Inferences History */}
          {history.length > 0 && (
            <div className="bg-white p-5 rounded-2xl border border-[#E3EAF0] shadow-xs">
              <div className="flex items-center justify-between mb-3">
                <h4 className="text-sm font-bold text-[#263746]">Recent Session Inferences</h4>
                <span className="text-xs text-[#667789]">{history.length} Run(s)</span>
              </div>
              <div className="space-y-2 max-h-48 overflow-y-auto">
                {history.map((h, i) => (
                  <div
                    key={i}
                    className="p-2.5 rounded-xl bg-[#F7FAFC] border border-[#E3EAF0] flex items-center justify-between text-xs"
                  >
                    <div>
                      <div className="font-bold text-[#263746] truncate max-w-[160px]">{h.scenario}</div>
                      <div className="text-[10px] text-[#667789]">{h.timestamp}</div>
                    </div>
                    <div className="flex items-center gap-2">
                      <span className="font-extrabold" style={{ color: h.risk_color }}>
                        {h.percentage}%
                      </span>
                      <span className="text-[10px] font-bold px-1.5 py-0.5 rounded-md bg-white border border-[#E3EAF0]">
                        {h.risk_tier}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default PredictPage;

