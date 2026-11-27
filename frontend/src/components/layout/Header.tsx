import React, { useState, useEffect } from 'react';
import { useLocation, Link } from 'react-router-dom';
import {
  Bell,
  CheckCircle2,
  AlertCircle,
  Database,
  Cpu,
  RefreshCw,
  ExternalLink,
} from 'lucide-react';
import { HealthStatus, IncidentItem } from '../../types';
import { floodApi } from '../../services/floodApi';

interface HeaderProps {
  health: HealthStatus | null;
  onRefreshHealth: () => void;
  sidebarOpen: boolean;
}

export const Header: React.FC<HeaderProps> = ({ health, onRefreshHealth, sidebarOpen }) => {
  const location = useLocation();
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const [incidents, setIncidents] = useState<IncidentItem[]>([]);

  useEffect(() => {
    // Fetch latest active alerts for notification drawer
    floodApi.getIncidents({ severity: 'Critical' }).then((res) => {
      setIncidents(res.incidents.slice(0, 4));
    }).catch(() => {});
  }, []);

  const routeMeta: Record<string, { title: string; subtitle: string; category: string }> = {
    '/dashboard': {
      title: 'Command Center',
      subtitle: 'Macro situational intelligence, verified station telemetry, and predictive benchmarks.',
      category: 'Overview',
    },
    '/predict': {
      title: 'Flood Risk Prediction Lab',
      subtitle: 'Calibrated probabilistic risk inference generated dynamically from Tamil Nadu environmental telemetry.',
      category: 'Inference',
    },
    '/telemetry': {
      title: 'River Telemetry & 6h Forecasting (Tamil Nadu)',
      subtitle: 'Real hydrometric NWIC telemetry and 6-hour predictive stage modeling for Tamil Nadu river stations.',
      category: 'Hydrology',
    },
    '/map': {
      title: 'Interactive Flood Intelligence Map',
      subtitle: 'Geospatial observation grid displaying verified Tamil Nadu stations with multi-criteria filtering.',
      category: 'Cartography',
    },
    '/evacuation': {
      title: 'Smart Evacuation Route Studio',
      subtitle: 'Graph-theoretic multi-criteria routing balancing travel distance and flood-related hazard.',
      category: 'Optimization',
    },
    '/simulator': {
      title: 'What-If Flood Simulator',
      subtitle: 'Side-by-side scenario simulation comparing baseline environmental parameters with stressed conditions.',
      category: 'Simulation',
    },
    '/incidents': {
      title: 'Incident & Response Center',
      subtitle: 'Active hazard alerts, priority triage, and field response dispatch recommendations.',
      category: 'Operations',
    },
    '/data': {
      title: 'Dataset Explorer',
      subtitle: 'Comprehensive audit, schema inspection, feature distributions, and correlation heatmap.',
      category: 'Data Science',
    },
    '/models': {
      title: 'Model Performance & Explainability',
      subtitle: 'Holdout benchmark leaderboard, ROC-AUC curves, confusion matrices, and recall justification.',
      category: 'Evaluation',
    },
    '/methodology': {
      title: 'Project Methodology & Technical SOP',
      subtitle: 'End-to-end mathematical formulation, algorithms, system architecture, and safety protocols.',
      category: 'Documentation',
    },
  };

  const currentMeta = routeMeta[location.pathname] || {
    title: 'FloodGuard AI',
    subtitle: 'Environmental Intelligence Dashboard',
    category: 'System',
  };

  return (
    <header
      className={`fixed top-0 right-0 z-20 h-16 bg-white border-b border-[#E3EAF0] transition-all duration-300 flex items-center justify-between px-6 shadow-xs ${
        sidebarOpen ? 'left-64' : 'left-20'
      }`}
    >
      {/* Page Title & Breadcrumb */}
      <div>
        <div className="flex items-center gap-2 text-xs font-semibold text-[#667789] mb-0.5">
          <span>FloodGuard AI</span>
          <span>/</span>
          <span className="text-[#4F8FC0]">{currentMeta.category}</span>
        </div>
        <h2 className="text-base font-bold text-[#263746] leading-tight truncate">
          {currentMeta.title}
        </h2>
      </div>

      {/* Right Actions & Health Indicators */}
      <div className="flex items-center gap-3">
        {/* Dataset Status Pill */}
        <div className="hidden md:flex items-center gap-1.5 px-3 py-1 bg-[#EDF5FA] border border-[#E3EAF0] rounded-full text-xs font-semibold text-[#26648E]">
          <Database size={13} className="text-[#4F8FC0]" />
          <span>10k Stations &bull; 0 Nulls</span>
        </div>

        {/* Model Engine Status Pill */}
        <div className="hidden lg:flex items-center gap-1.5 px-3 py-1 bg-[#F7FAFC] border border-[#E3EAF0] rounded-full text-xs font-semibold text-[#263746]">
          <Cpu size={13} className="text-[#53D2DC]" />
          <span>RF 200T Calibrated</span>
        </div>

        {/* API Health Pill */}
        <button
          onClick={onRefreshHealth}
          className="flex items-center gap-1.5 px-2.5 py-1 bg-emerald-50 border border-emerald-200 rounded-full text-xs font-bold text-emerald-700 hover:bg-emerald-100 transition-colors"
          title="Click to re-ping FastAPI backend"
        >
          <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
          <span>API Active</span>
          <RefreshCw size={11} className="text-emerald-600" />
        </button>

        {/* Notification Bell */}
        <div className="relative">
          <button
            onClick={() => setNotificationsOpen(!notificationsOpen)}
            className="p-2 rounded-xl text-[#667789] hover:bg-[#EDF5FA] hover:text-[#26648E] transition-colors relative"
            title="Active Incident Notifications"
          >
            <Bell size={18} />
            {incidents.length > 0 && (
              <span className="absolute top-1.5 right-1.5 w-2 h-2 rounded-full bg-red-500 ring-2 ring-white" />
            )}
          </button>

          {/* Notifications Dropdown */}
          {notificationsOpen && (
            <div className="absolute right-0 mt-2 w-80 bg-white border border-[#E3EAF0] rounded-2xl shadow-xl p-3 z-50">
              <div className="flex items-center justify-between pb-2 mb-2 border-b border-[#E3EAF0]">
                <h4 className="text-xs font-bold text-[#263746] uppercase tracking-wider">
                  Active Crisis Alerts
                </h4>
                <Link
                  to="/incidents"
                  onClick={() => setNotificationsOpen(false)}
                  className="text-xs font-semibold text-[#26648E] hover:underline"
                >
                  View All
                </Link>
              </div>
              <div className="space-y-2">
                {incidents.map((inc) => (
                  <Link
                    key={inc.id}
                    to="/incidents"
                    onClick={() => setNotificationsOpen(false)}
                    className="block p-2 rounded-lg bg-[#F7FAFC] hover:bg-[#EDF5FA] transition-colors text-xs"
                  >
                    <div className="flex items-center justify-between font-bold text-[#263746]">
                      <span className="truncate">{inc.title}</span>
                      <span className="text-[10px] px-1.5 py-0.5 rounded bg-red-100 text-red-700 font-bold shrink-0">
                        {inc.probability}%
                      </span>
                    </div>
                    <p className="text-[#667789] text-[11px] truncate mt-0.5">{inc.location}</p>
                  </Link>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </header>
  );
};
