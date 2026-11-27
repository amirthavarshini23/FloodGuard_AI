import React, { useState } from 'react';
import {
  BookOpen,
  Cpu,
  Layers,
  ShieldCheck,
  Code2,
  FileText,
  Activity,
  ArrowRight,
  GitBranch,
  CheckCircle2,
  ExternalLink,
} from 'lucide-react';
import { SEASIDE_COLORS } from '../utils/colors';

export const MethodologyPage: React.FC = () => {
  const [activeSection, setActiveSection] = useState<'architecture' | 'math' | 'dictionary' | 'protocols'>('architecture');

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="bg-white p-6 rounded-2xl border border-[#E3EAF0] shadow-sm">
        <div className="flex items-center gap-3 mb-1">
          <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-[#EDF5FA] text-[#26648E] border border-[#CBD5E1]">
            Engineering & Operational Brief
          </span>
          <span className="inline-flex items-center gap-1.5 text-xs text-[#26648E] font-medium">
            <BookOpen className="w-3.5 h-3.5 text-[#53D2DC]" />
            Peer-Review Specification v2.4
          </span>
        </div>
        <h1 className="text-2xl font-bold text-[#263746]">
          Project Methodology & Technical Brief
        </h1>
        <p className="text-sm text-[#667789] mt-1 max-w-3xl">
          Comprehensive documentation of mathematical formulations, graph optimization algorithms, 
          decoupled 3-tier software architecture, and CWC / NDRF disaster warning alignment.
        </p>
      </div>

      {/* Navigation Pills */}
      <div className="flex border-b border-[#E3EAF0] gap-4">
        {[
          { key: 'architecture', label: '1. System Architecture', icon: Layers },
          { key: 'math', label: '2. Mathematical Formulation', icon: Activity },
          { key: 'dictionary', label: '3. Data Dictionary (13 Features)', icon: FileText },
          { key: 'protocols', label: '4. CWC & NDRF Protocols', icon: ShieldCheck },
        ].map((tab) => {
          const Icon = tab.icon;
          const isActive = activeSection === tab.key;
          return (
            <button
              key={tab.key}
              onClick={() => setActiveSection(tab.key as any)}
              className={`flex items-center gap-2 pb-3 text-sm font-bold border-b-2 transition-all ${
                isActive
                  ? 'border-[#26648E] text-[#26648E]'
                  : 'border-transparent text-[#667789] hover:text-[#263746]'
              }`}
            >
              <Icon className="w-4 h-4" />
              {tab.label}
            </button>
          );
        })}
      </div>

      {/* SECTION 1: Architecture */}
      {activeSection === 'architecture' && (
        <div className="space-y-6">
          <div className="bg-white p-6 rounded-2xl border border-[#E3EAF0] shadow-sm space-y-4">
            <h3 className="font-bold text-lg text-[#263746]">
              Decoupled 3-Tier Enterprise Architecture
            </h3>
            <p className="text-xs text-[#667789] leading-relaxed">
              FloodGuard AI is engineered as an enterprise-grade decoupled system separating the heavy machine learning runtime 
              and graph optimization computations from the client-side presentation layer.
            </p>

            {/* Architecture Flow Diagram */}
            <div className="grid grid-cols-1 md:grid-cols-3 gap-4 pt-2">
              {/* Tier 1 */}
              <div className="p-4 rounded-xl border border-[#CBD5E1] bg-[#F7FAFC]">
                <div className="text-xs font-bold text-[#4F8FC0] uppercase mb-1">Tier 1 — Data & ML Engine</div>
                <h4 className="font-bold text-sm text-[#263746]">Python ML Core & NetworkX</h4>
                <ul className="text-xs text-[#667789] space-y-1.5 mt-2">
                  <li>• Scikit-learn Random Forest (100 trees)</li>
                  <li>• Preprocessing ColumnTransformer pipeline</li>
                  <li>• NetworkX Multi-Objective Dijkstra / A*</li>
                  <li>• 10,000-record Tamil Nadu telemetry dataset</li>
                  <li>• Haversine distance heuristics</li>
                </ul>
              </div>

              {/* Tier 2 */}
              <div className="p-4 rounded-xl border border-[#26648E] bg-[#EDF5FA]">
                <div className="text-xs font-bold text-[#26648E] uppercase mb-1">Tier 2 — Service API</div>
                <h4 className="font-bold text-sm text-[#263746]">FastAPI REST Microservice</h4>
                <ul className="text-xs text-[#667789] space-y-1.5 mt-2">
                  <li>• High-throughput Uvicorn ASGI on port 8000</li>
                  <li>• Strictly typed Pydantic validation schemas</li>
                  <li>• Paginated SQL-style dataset filtering</li>
                  <li>• In-memory disaster triage management</li>
                  <li>• CORS & Vite forward reverse-proxying</li>
                </ul>
              </div>

              {/* Tier 3 */}
              <div className="p-4 rounded-xl border border-[#53D2DC] bg-[#53D2DC]/10">
                <div className="text-xs font-bold text-teal-800 uppercase mb-1">Tier 3 — Interactive UI</div>
                <h4 className="font-bold text-sm text-[#263746]">React 19 + TypeScript + Leaflet</h4>
                <ul className="text-xs text-[#667789] space-y-1.5 mt-2">
                  <li>• Multi-page routing via React Router v7</li>
                  <li>• Tailwind CSS v4 Seaside-palette tokens</li>
                  <li>• Interactive Leaflet spatial rendering</li>
                  <li>• Recharts responsive data telemetry</li>
                  <li>• Framer Motion micro-interactions</li>
                </ul>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* SECTION 2: Mathematical Formulations */}
      {activeSection === 'math' && (
        <div className="space-y-6">
          <div className="bg-white p-6 rounded-2xl border border-[#E3EAF0] shadow-sm space-y-4">
            <h3 className="font-bold text-lg text-[#263746]">
              Mathematical Formulations & Algorithmic Rigor
            </h3>

            {/* Formula 1: Risk-Weighted Edge Cost */}
            <div className="p-4 rounded-xl border border-[#CBD5E1] bg-[#F7FAFC] space-y-2">
              <h4 className="font-bold text-sm text-[#26648E]">
                1. Multi-Objective Normalized Edge Cost Function
              </h4>
              <p className="text-xs text-[#667789]">
                Standard road routing minimizes solely physical distance ($d_e$), frequently directing evacuees into submerged valleys. 
                FloodGuard AI computes a composite cost $C(e)$ parameterizing physical distance and flood inundation risk:
              </p>
              <div className="p-3 bg-white rounded-lg border font-mono text-xs text-[#263746] text-center shadow-xs">
                C(e) = (1 - λ) · [ d_e / d_max ] + λ · [ H_e ]^γ
              </div>
              <div className="text-xs text-[#667789] space-y-1">
                <div>• <strong className="text-[#263746]">λ ∈ [0, 1]</strong>: Trade-off weight. At λ = 0, equivalent to pure shortest distance; at λ = 1, maximizes flood avoidance.</div>
                <div>• <strong className="text-[#263746]">d_e / d_max</strong>: Length of road segment normalized by maximum corridor edge distance.</div>
                <div>• <strong className="text-[#263746]">H_e ∈ [0, 1]</strong>: Hydrodynamic inundation hazard estimated from upstream river stage and rainfall.</div>
                <div>• <strong className="text-[#263746]">γ ≥ 1</strong>: Non-linear penalty exponent punishing severe inundations exponentially.</div>
              </div>
            </div>

            {/* Formula 2: Haversine Heuristic */}
            <div className="p-4 rounded-xl border border-[#CBD5E1] bg-[#F7FAFC] space-y-2">
              <h4 className="font-bold text-sm text-[#26648E]">
                2. A* Admissible Heuristic (Great-Circle Haversine Formulation)
              </h4>
              <p className="text-xs text-[#667789]">
                To accelerate graph searches in vast road networks without sacrificing optimality, the A* algorithm uses the Haversine distance as an admissible heuristic $h(u, v) \le d(u, v)$:
              </p>
              <div className="p-3 bg-white rounded-lg border font-mono text-xs text-[#263746] text-center shadow-xs">
                h(u, v) = 2 · R · arcsin( √( sin²(Δφ / 2) + cos(φ_u) · cos(φ_v) · sin²(Δλ / 2) ) )
              </div>
              <p className="text-xs text-[#667789]">
                Because the great-circle distance is the geometric lower bound for any real-world road path, the heuristic is strictly admissible ($h(n) \le h^*(n)$) and monotonic, guaranteeing that A* finds the provably optimal safe evacuation route.
              </p>
            </div>
          </div>
        </div>
      )}

      {/* SECTION 3: Data Dictionary */}
      {activeSection === 'dictionary' && (
        <div className="bg-white p-6 rounded-2xl border border-[#E3EAF0] shadow-sm space-y-4">
          <h3 className="font-bold text-lg text-[#263746]">
            Tamil Nadu Flood Risk Telemetry Dataset Dictionary (13 Features)
          </h3>
          <p className="text-xs text-[#667789]">
            Detailed feature descriptions, units, and hydrological roles across the 10,000 observational records.
          </p>

          <div className="overflow-x-auto">
            <table className="w-full text-left text-xs text-[#263746]">
              <thead className="bg-[#F7FAFC] text-[#667789] uppercase tracking-wider font-semibold border-y border-[#E3EAF0]">
                <tr>
                  <th className="py-2.5 px-3">Feature Name</th>
                  <th className="py-2.5 px-3">Type & Unit</th>
                  <th className="py-2.5 px-3">Range / Categories</th>
                  <th className="py-2.5 px-3">Hydrologic Significance</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-[#E3EAF0]">
                <tr>
                  <td className="py-2.5 px-3 font-bold text-[#26648E]">Rainfall</td>
                  <td className="py-2.5 px-3">Continuous (mm)</td>
                  <td className="py-2.5 px-3 font-mono">0.0 – 500.0</td>
                  <td className="py-2.5 px-3 text-[#667789]">Direct precipitation driving surface runoff accumulation.</td>
                </tr>
                <tr>
                  <td className="py-2.5 px-3 font-bold text-[#26648E]">Water Level</td>
                  <td className="py-2.5 px-3">Continuous (m)</td>
                  <td className="py-2.5 px-3 font-mono">0.0 – 15.0</td>
                  <td className="py-2.5 px-3 text-[#667789]">Gauge stage height relative to riverbed zero datum.</td>
                </tr>
                <tr>
                  <td className="py-2.5 px-3 font-bold text-[#26648E]">River Discharge</td>
                  <td className="py-2.5 px-3">Continuous (m³/s)</td>
                  <td className="py-2.5 px-3 font-mono">0 – 10,000</td>
                  <td className="py-2.5 px-3 text-[#667789]">Volumetric flow rate representing hydrodynamic volume.</td>
                </tr>
                <tr>
                  <td className="py-2.5 px-3 font-bold text-[#26648E]">Elevation</td>
                  <td className="py-2.5 px-3">Continuous (m)</td>
                  <td className="py-2.5 px-3 font-mono">0 – 3,000</td>
                  <td className="py-2.5 px-3 text-[#667789]">Topographical height above mean sea level.</td>
                </tr>
                <tr>
                  <td className="py-2.5 px-3 font-bold text-[#26648E]">Land Cover</td>
                  <td className="py-2.5 px-3">Categorical</td>
                  <td className="py-2.5 px-3">Urban, Forest, Agri, Barren</td>
                  <td className="py-2.5 px-3 text-[#667789]">Impervious surface proportion governing infiltration.</td>
                </tr>
                <tr>
                  <td className="py-2.5 px-3 font-bold text-[#26648E]">Soil Type</td>
                  <td className="py-2.5 px-3">Categorical</td>
                  <td className="py-2.5 px-3">Clay, Loam, Sandy, Silt, Peat</td>
                  <td className="py-2.5 px-3 text-[#667789]">Hydraulic conductivity determining drainage rate.</td>
                </tr>
                <tr>
                  <td className="py-2.5 px-3 font-bold text-[#26648E]">Infrastructure</td>
                  <td className="py-2.5 px-3">Integer (0-100)</td>
                  <td className="py-2.5 px-3 font-mono">0 – 100</td>
                  <td className="py-2.5 px-3 text-[#667789]">Embankment, levee, and storm drain capacity.</td>
                </tr>
                <tr>
                  <td className="py-2.5 px-3 font-bold text-red-600">Flood_Occurred</td>
                  <td className="py-2.5 px-3">Binary Target</td>
                  <td className="py-2.5 px-3 font-mono">0 (Safe) / 1 (Flooded)</td>
                  <td className="py-2.5 px-3 text-[#667789]">Observed ground truth inundation event.</td>
                </tr>
              </tbody>
            </table>
          </div>
        </div>
      )}

      {/* SECTION 4: Disaster Protocols */}
      {activeSection === 'protocols' && (
        <div className="bg-white p-6 rounded-2xl border border-[#E3EAF0] shadow-sm space-y-4">
          <h3 className="font-bold text-lg text-[#263746]">
            Civil Defense & Flood Forecasting Warning Protocols
          </h3>
          <p className="text-xs text-[#667789]">
            FloodGuard AI aligns with official Central Water Commission (CWC) and National Disaster Response Force (NDRF) standard operating procedures.
          </p>

          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 pt-2">
            <div className="p-4 rounded-xl border border-emerald-200 bg-emerald-50/30">
              <span className="text-xs font-bold text-emerald-800 uppercase block">Normal Stage (&lt;40% Probability)</span>
              <h4 className="font-bold text-sm text-[#263746] mt-1">Routine Hydrological Monitoring</h4>
              <p className="text-xs text-[#667789] mt-1">
                Standard telemetric observations; daily dam release scheduling; drainage channel maintenance.
              </p>
            </div>

            <div className="p-4 rounded-xl border border-amber-200 bg-amber-50/30">
              <span className="text-xs font-bold text-amber-800 uppercase block">Advisory Stage (40% - 65% Probability)</span>
              <h4 className="font-bold text-sm text-[#263746] mt-1">Watch & Precautionary Notice</h4>
              <p className="text-xs text-[#667789] mt-1">
                Civil defense teams put on standby; low-lying communities notified; emergency shelter keys verified.
              </p>
            </div>

            <div className="p-4 rounded-xl border border-orange-200 bg-orange-50/30">
              <span className="text-xs font-bold text-orange-800 uppercase block">Warning Stage (65% - 80% Probability)</span>
              <h4 className="font-bold text-sm text-[#263746] mt-1">Pre-Evacuation Mobilization</h4>
              <p className="text-xs text-[#667789] mt-1">
                Pre-positioning NDRF motorized boat battalions; securing safe bridge corridors; closing vulnerable roads.
              </p>
            </div>

            <div className="p-4 rounded-xl border border-red-200 bg-red-50/30">
              <span className="text-xs font-bold text-red-800 uppercase block">Danger Level (&gt;80% Probability)</span>
              <h4 className="font-bold text-sm text-[#263746] mt-1">Mandatory Civilian Evacuation</h4>
              <p className="text-xs text-[#667789] mt-1">
                Active sirens; compulsory evacuation along computed safe routes; emergency medical deployment.
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default MethodologyPage;
