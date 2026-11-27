import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import {
  Activity,
  Map,
  Navigation,
  Sliders,
  Database,
  ArrowRight,
  TrendingUp,
  AlertTriangle,
  Download,
  Filter,
} from 'lucide-react';
import {
  BarChart,
  Bar,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  ScatterChart,
  Scatter,
  ZAxis,
  Legend,
} from 'recharts';
import { floodApi } from '../services/floodApi';
import { DashboardData, ScatterPoint } from '../types';
import { KPICard } from '../components/common/KPICard';
import { LoadingSpinner } from '../components/common/LoadingSpinner';
import { EmptyState } from '../components/common/EmptyState';
import { SEASIDE_COLORS } from '../utils/colors';
import { formatInteger, formatPercent, downloadCSV } from '../utils/formatters';

export const DashboardPage: React.FC = () => {
  const [data, setData] = useState<DashboardData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [distributionView, setDistributionView] = useState<'land' | 'region'>('land');

  useEffect(() => {
    fetchDashboard();
  }, []);

  const fetchDashboard = () => {
    setLoading(true);
    setError(null);
    floodApi
      .getDashboard()
      .then((res) => {
        setData(res);
        setLoading(false);
      })
      .catch((err) => {
        setError(err.message || 'Failed to load dashboard data');
        setLoading(false);
      });
  };

  if (loading) {
    return <LoadingSpinner message="Assembling Tamil Nadu environmental intelligence grid..." size="lg" />;
  }

  if (error || !data) {
    return (
      <EmptyState
        title="Command Center Unavailable"
        description={error || 'Unable to establish connection with environmental intelligence backend.'}
        action={{ label: 'Retry Connection', onClick: fetchDashboard }}
      />
    );
  }

  const { kpi, risk_distribution_land, risk_distribution_region, scatter_sample, feature_importance, sample_stations } = data;
  const activeDistribution = distributionView === 'land' ? risk_distribution_land : risk_distribution_region;
  const categoryKey = distributionView === 'land' ? 'Land Cover' : 'Region';

  return (
    <div className="space-y-6">
      {/* Welcome Banner in Sea Side Ocean Gradient */}
      <div className="bg-gradient-to-r from-[#26648E] via-[#2F73A3] to-[#4F8FC0] rounded-2xl p-6 lg:p-8 text-white shadow-md relative overflow-hidden">
        <div className="relative z-10 max-w-3xl">
          <div className="inline-flex items-center gap-2 px-3 py-1 bg-white/15 backdrop-blur-xs rounded-full text-xs font-semibold text-[#FFE3B3] mb-3 border border-white/20">
            <span className="w-2 h-2 rounded-full bg-[#53D2DC] animate-ping" />
            OPERATIONAL // REAL-TIME DISASTER SUPPORT
          </div>
          <h1 className="text-2xl lg:text-3xl font-extrabold tracking-tight text-white mb-2">
            Flood intelligence, made actionable.
          </h1>
          <p className="text-sm lg:text-base text-blue-50/90 leading-relaxed font-normal">
            Explore environmental risk, assess flood scenarios, and compare risk-aware evacuation routes with calibrated machine-learning pipelines and graph-theoretic optimization.
          </p>

          <div className="flex flex-wrap items-center gap-3 mt-5">
            <Link
              to="/predict"
              className="inline-flex items-center gap-2 px-4 py-2 bg-white text-[#26648E] hover:bg-[#FFE3B3] rounded-xl text-xs font-bold transition-all shadow-sm"
            >
              <Activity size={14} />
              Run Risk Prediction
            </Link>
            <Link
              to="/map"
              className="inline-flex items-center gap-2 px-4 py-2 bg-white/10 hover:bg-white/20 text-white rounded-xl text-xs font-bold border border-white/25 transition-all"
            >
              <Map size={14} />
              Inspect Geospatial Map
            </Link>
            <Link
              to="/evacuation"
              className="inline-flex items-center gap-2 px-4 py-2 bg-white/10 hover:bg-white/20 text-white rounded-xl text-xs font-bold border border-white/25 transition-all"
            >
              <Navigation size={14} />
              Evacuation Route Studio
            </Link>
          </div>
        </div>

        {/* Decorative background circles */}
        <div className="absolute right-0 bottom-0 translate-x-12 translate-y-12 w-64 h-64 rounded-full bg-[#53D2DC]/10 pointer-events-none blur-xl" />
      </div>

      {/* 4 Data-Driven KPI Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <KPICard
          title="Records Analyzed"
          value={formatInteger(kpi.total_records)}
          subtitle="100% Surveyed Grid &bull; 0 Missing Values"
          icon={<Database className="text-[#26648E]" size={16} />}
          accentColor={SEASIDE_COLORS.ocean}
          badgeText="Verified Set"
          iconBg="#EDF5FA"
        />
        <KPICard
          title="High-Risk Inundations"
          value={formatInteger(kpi.high_risk_records)}
          subtitle={`${formatPercent(kpi.flood_occurrence_rate)} of Surveyed Stations`}
          icon={<AlertTriangle className="text-red-600" size={16} />}
          accentColor="#EF4444"
          badgeText="Ground Truth"
          iconBg="#FEE2E2"
        />
        <KPICard
          title="Flood Occurrence Rate"
          value={formatPercent(kpi.flood_occurrence_rate)}
          subtitle={`${formatInteger(kpi.high_risk_records)} Inundated / ${formatInteger(kpi.total_records - kpi.high_risk_records)} Safe`}
          icon={<TrendingUp className="text-[#4F8FC0]" size={16} />}
          accentColor={SEASIDE_COLORS.sky}
          badgeText="Balanced Baseline"
          iconBg="#EDF5FA"
        />
        <KPICard
          title="Model Benchmark"
          value={formatPercent(kpi.model_accuracy)}
          subtitle={`5-Fold CV: ${formatPercent(kpi.cv_accuracy)} &bull; AUC: ${kpi.roc_auc.toFixed(3)}`}
          icon={<Activity className="text-[#53D2DC]" size={16} />}
          accentColor={SEASIDE_COLORS.turquoise}
          badgeText={kpi.active_model}
          iconBg="#E0F7FA"
        />
      </div>

      {/* Charts Section: 2 Columns */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        {/* Left: Class Distribution Chart */}
        <div className="lg:col-span-6 bg-white p-5 rounded-2xl border border-[#E3EAF0] shadow-xs">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-base font-bold text-[#263746]">Historical Flood Distribution</h3>
              <p className="text-xs text-[#667789]">Inundation outcomes partitioned across physical categories.</p>
            </div>
            <div className="flex items-center bg-[#F7FAFC] border border-[#E3EAF0] rounded-lg p-0.5 text-xs font-semibold">
              <button
                onClick={() => setDistributionView('land')}
                className={`px-2.5 py-1 rounded-md transition-all ${
                  distributionView === 'land' ? 'bg-[#26648E] text-white' : 'text-[#667789] hover:text-[#26648E]'
                }`}
              >
                By Land Cover
              </button>
              <button
                onClick={() => setDistributionView('region')}
                className={`px-2.5 py-1 rounded-md transition-all ${
                  distributionView === 'region' ? 'bg-[#26648E] text-white' : 'text-[#667789] hover:text-[#26648E]'
                }`}
              >
                By Region
              </button>
            </div>
          </div>

          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={activeDistribution} margin={{ top: 10, right: 10, left: -10, bottom: 20 }}>
                <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#E3EAF0" />
                <XAxis dataKey={categoryKey} tick={{ fontSize: 11, fill: '#667789' }} interval={0} angle={-15} textAnchor="end" />
                <YAxis tick={{ fontSize: 11, fill: '#667789' }} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#FFFFFF', borderRadius: '8px', border: '1px solid #E3EAF0', fontSize: '12px' }}
                />
                <Legend verticalAlign="top" height={36} iconType="circle" />
                <Bar dataKey="Flood Occurred" name="Flood Inundated (1)" fill="#EF4444" stackId="a" radius={[0, 0, 0, 0]} />
                <Bar dataKey="No Flood" name="No Flood (0)" fill="#26648E" stackId="a" radius={[4, 4, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Right: Rainfall vs Water Level Stage Scatter Plot */}
        <div className="lg:col-span-6 bg-white p-5 rounded-2xl border border-[#E3EAF0] shadow-xs">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-base font-bold text-[#263746]">Rainfall vs. River Stage Relationship</h3>
              <p className="text-xs text-[#667789]">Multi-parameter physical interaction across 800 sampled stations.</p>
            </div>
            <span className="text-[11px] font-bold bg-[#EDF5FA] text-[#26648E] px-2.5 py-1 rounded-full border border-[#E3EAF0]">
              Sample N=800
            </span>
          </div>

          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <ScatterChart margin={{ top: 10, right: 10, left: -10, bottom: 10 }}>
                <CartesianGrid strokeDasharray="3 3" stroke="#E3EAF0" />
                <XAxis type="number" dataKey="Rainfall (mm)" name="Rainfall" unit="mm" tick={{ fontSize: 11, fill: '#667789' }} />
                <YAxis type="number" dataKey="Water Level (m)" name="Water Level" unit="m" tick={{ fontSize: 11, fill: '#667789' }} />
                <ZAxis range={[25, 25]} />
                <Tooltip
                  cursor={{ strokeDasharray: '3 3' }}
                  content={({ payload }) => {
                    if (!payload || !payload.length) return null;
                    const d = payload[0].payload as ScatterPoint;
                    return (
                      <div className="bg-white p-2.5 border border-[#E3EAF0] rounded-lg shadow-sm text-xs space-y-1">
                        <div className="font-bold text-[#263746]">{d.Region} &bull; {d['Land Cover']}</div>
                        <div>Rainfall: <b>{d['Rainfall (mm)']} mm</b></div>
                        <div>Water Level: <b>{d['Water Level (m)']} m</b></div>
                        <div>Status: <b className={d.Flood_Status === 'Flood Occurred' ? 'text-red-600' : 'text-[#26648E]'}>{d.Flood_Status}</b></div>
                      </div>
                    );
                  }}
                />
                <Scatter name="Stations" data={scatter_sample} fill="#4F8FC0" fillOpacity={0.7} />
              </ScatterChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      {/* Feature Importance Panel (60%) + Analytical Key Takeaways (40%) */}
      <div className="grid grid-cols-1 lg:grid-cols-12 gap-6">
        <div className="lg:col-span-7 bg-white p-5 rounded-2xl border border-[#E3EAF0] shadow-xs">
          <div className="flex items-center justify-between mb-4">
            <div>
              <h3 className="text-base font-bold text-[#26648E]">Model Feature Attribution & Importance</h3>
              <p className="text-xs text-[#667789]">Gini contribution ranking extracted directly from calibrated Random Forest.</p>
            </div>
            <span className="text-[11px] font-bold bg-[#FFF9EE] text-[#92400E] px-2.5 py-1 rounded-full border border-[#FFE3B3]">
              Random Forest Gini
            </span>
          </div>

          <div className="h-72 w-full">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart
                data={feature_importance.slice(0, 8)}
                layout="vertical"
                margin={{ top: 5, right: 30, left: 60, bottom: 5 }}
              >
                <CartesianGrid strokeDasharray="3 3" horizontal={false} stroke="#E3EAF0" />
                <XAxis type="number" unit="%" tick={{ fontSize: 11, fill: '#667789' }} />
                <YAxis type="category" dataKey="feature" tick={{ fontSize: 11, fill: '#263746' }} width={90} />
                <Tooltip
                  formatter={(value: any) => [`${value}%`, 'Relative Importance']}
                  contentStyle={{ backgroundColor: '#FFFFFF', borderRadius: '8px', border: '1px solid #E3EAF0', fontSize: '12px' }}
                />
                <Bar dataKey="importance" fill="#26648E" radius={[0, 4, 4, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Analytical Takeaways Card */}
        <div className="lg:col-span-5 bg-white p-5 rounded-2xl border border-[#E3EAF0] shadow-xs flex flex-col justify-between">
          <div>
            <h3 className="text-base font-bold text-[#263746] mb-1">Analytical Takeaways</h3>
            <p className="text-xs text-[#667789] mb-4">Key environmental mechanisms driving inundation events.</p>

            <div className="space-y-3">
              <div className="p-3 bg-[#EDF5FA] rounded-xl border-l-4 border-[#26648E]">
                <div className="text-xs font-bold text-[#26648E]">1. River Discharge & Stage Level</div>
                <p className="text-xs text-[#263746] mt-0.5 leading-relaxed">
                  Channel bankfull capacities are governed by peak river discharges exceeding 3,500 m³/s, escalating overflow risk.
                </p>
              </div>

              <div className="p-3 bg-[#EDF5FA] rounded-xl border-l-4 border-[#4F8FC0]">
                <div className="text-xs font-bold text-[#4F8FC0]">2. Low-Elevation Alluvial Plains</div>
                <p className="text-xs text-[#263746] mt-0.5 leading-relaxed">
                  Lowland terrain (&lt; 150m) in river deltas experiences rapid pooling when heavy precipitation coincides with high soil saturation.
                </p>
              </div>

              <div className="p-3 bg-[#EDF5FA] rounded-xl border-l-4 border-[#53D2DC]">
                <div className="text-xs font-bold text-[#0E7490]">3. Soil Drainage & Infiltration</div>
                <p className="text-xs text-[#263746] mt-0.5 leading-relaxed">
                  Clay soils with low percolation drastically lower the safe rainfall threshold before surface runoff triggers flash inundation.
                </p>
              </div>
            </div>
          </div>

          <div className="mt-4 p-3 bg-[#FFF9EE] border border-[#FFE3B3] rounded-xl text-xs text-[#92400E] font-medium flex items-center justify-between">
            <span>Verify single-point observations in the Prediction Lab.</span>
            <Link to="/predict" className="font-bold text-[#26648E] hover:underline flex items-center gap-1">
              Test Now <ArrowRight size={13} />
            </Link>
          </div>
        </div>
      </div>

      {/* Monitored Stations Audit Table */}
      <div className="bg-white p-5 rounded-2xl border border-[#E3EAF0] shadow-xs">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h3 className="text-base font-bold text-[#263746]">Representative Monitored Station Samples</h3>
            <p className="text-xs text-[#667789]">Verified environmental telemetry points from the Tamil Nadu River Basin Network.</p>
          </div>
          <button
            onClick={() => downloadCSV('floodguard_sample_stations.csv', sample_stations)}
            className="inline-flex items-center gap-1.5 px-3 py-1.5 bg-white border border-[#4F8FC0] text-[#26648E] hover:bg-[#EDF5FA] rounded-xl text-xs font-bold transition-all"
          >
            <Download size={13} />
            Export Sample (CSV)
          </button>
        </div>

        <div className="overflow-x-auto">
          <table className="w-full text-xs text-left">
            <thead className="bg-[#F7FAFC] text-[#667789] font-bold uppercase tracking-wider border-b border-[#E3EAF0]">
              <tr>
                <th className="py-2.5 px-3">Coordinates</th>
                <th className="py-2.5 px-3">Region</th>
                <th className="py-2.5 px-3">Rainfall</th>
                <th className="py-2.5 px-3">Water Level</th>
                <th className="py-2.5 px-3">Discharge</th>
                <th className="py-2.5 px-3">Elevation</th>
                <th className="py-2.5 px-3">Land Cover</th>
                <th className="py-2.5 px-3">Ground Truth</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-[#E3EAF0]">
              {sample_stations.map((stn, idx) => (
                <tr key={idx} className="hover:bg-[#F7FAFC] transition-colors">
                  <td className="py-2.5 px-3 font-semibold text-[#263746]">
                    {stn['Latitude'].toFixed(2)}°N, {stn['Longitude'].toFixed(2)}°E
                  </td>
                  <td className="py-2.5 px-3 text-[#4F8FC0] font-semibold">{stn.Region}</td>
                  <td className="py-2.5 px-3">{stn['Rainfall (mm)'].toFixed(1)} mm</td>
                  <td className="py-2.5 px-3">{stn['Water Level (m)'].toFixed(1)} m</td>
                  <td className="py-2.5 px-3">{stn['River Discharge (m³/s)'].toFixed(0)} m³/s</td>
                  <td className="py-2.5 px-3">{stn['Elevation (m)'].toFixed(0)} m</td>
                  <td className="py-2.5 px-3">{stn['Land Cover']}</td>
                  <td className="py-2.5 px-3">
                    <span
                      className={`px-2 py-0.5 rounded-full font-bold text-[10px] ${
                        stn.Flood_Status === 'Flood Occurred'
                          ? 'bg-red-50 text-red-700 border border-red-200'
                          : 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                      }`}
                    >
                      {stn.Flood_Status}
                    </span>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

export default DashboardPage;
