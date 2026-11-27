import React, { useState } from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Activity,
  Map,
  Navigation,
  Sliders,
  AlertTriangle,
  Database,
  LineChart,
  BookOpen,
  ChevronLeft,
  ChevronRight,
  Shield,
  Radio,
  Waves,
} from 'lucide-react';
import { HealthStatus } from '../../types';

interface SidebarProps {
  health?: HealthStatus | null;
  isOpen: boolean;
  onToggle: () => void;
}

export const Sidebar: React.FC<SidebarProps> = ({ health, isOpen, onToggle }) => {
  const navItems = [
    { to: '/dashboard', label: 'Command Center', icon: LayoutDashboard },
    { to: '/predict', label: 'Risk Prediction Lab', icon: Activity },
    { to: '/telemetry', label: 'River Telemetry (TN)', icon: Waves },
    { to: '/map', label: 'Interactive Risk Map', icon: Map },
    { to: '/evacuation', label: 'Evacuation Route Studio', icon: Navigation },
    { to: '/simulator', label: 'What-If Simulator', icon: Sliders },
    { to: '/incidents', label: 'Incident Center', icon: AlertTriangle },
    { to: '/data', label: 'Dataset Explorer', icon: Database },
    { to: '/models', label: 'Model Benchmarks', icon: LineChart },
    { to: '/methodology', label: 'Methodology', icon: BookOpen },
  ];

  return (
    <aside
      className={`fixed top-0 left-0 z-30 h-screen bg-white border-r border-[#E3EAF0] transition-all duration-300 flex flex-col justify-between shadow-sm ${
        isOpen ? 'w-64' : 'w-20'
      }`}
    >
      {/* Brand Header */}
      <div className="p-4 border-b border-[#E3EAF0] flex items-center justify-between">
        <div className="flex items-center gap-3 overflow-hidden">
          <div className="w-10 h-10 rounded-xl bg-gradient-to-br from-[#26648E] to-[#4F8FC0] flex items-center justify-center shrink-0 shadow-sm shadow-[#26648E]/20">
            <svg width="24" height="24" viewBox="0 0 32 32" fill="none">
              <path d="M16 2L4 7V15C4 22.38 9.12 28.98 16 30C22.88 28.98 28 22.38 28 15V7L16 2Z" fill="white" fillOpacity="0.15" stroke="white" strokeWidth="2.2" strokeLinejoin="round"/>
              <path d="M9 16C10.5 14.5 12 14.5 13.5 16C15 17.5 16.5 17.5 18 16C19.5 14.5 21 14.5 22.5 16" stroke="#53D2DC" strokeWidth="2.2" strokeLinecap="round"/>
              <circle cx="16" cy="11" r="2.2" fill="white"/>
            </svg>
          </div>
          {isOpen && (
            <div className="leading-tight truncate">
              <h1 className="font-extrabold text-[#26648E] text-base tracking-tight">FloodGuard AI</h1>
              <p className="text-[11px] font-semibold text-[#667789] uppercase tracking-wider">Environmental Intel</p>
            </div>
          )}
        </div>
        <button
          onClick={onToggle}
          className="p-1.5 rounded-lg text-[#667789] hover:bg-[#EDF5FA] hover:text-[#26648E] transition-colors"
          title={isOpen ? 'Collapse Sidebar' : 'Expand Sidebar'}
        >
          {isOpen ? <ChevronLeft size={18} /> : <ChevronRight size={18} />}
        </button>
      </div>

      {/* Navigation List */}
      <div className="flex-1 overflow-y-auto py-3 px-3 space-y-1">
        {navItems.map((item) => {
          const Icon = item.icon;
          return (
            <NavLink
              key={item.to}
              to={item.to}
              className={({ isActive }) =>
                `flex items-center gap-3 px-3 py-2.5 rounded-xl font-medium text-sm transition-all duration-150 ${
                  isActive
                    ? 'bg-[#26648E] text-white font-semibold shadow-sm shadow-[#26648E]/25'
                    : 'text-[#667789] hover:bg-[#EDF5FA] hover:text-[#26648E]'
                } ${!isOpen ? 'justify-center px-0' : ''}`
              }
              title={!isOpen ? item.label : undefined}
            >
              <Icon size={19} className="shrink-0" />
              {isOpen && <span className="truncate">{item.label}</span>}
            </NavLink>
          );
        })}
      </div>

      {/* Bottom Telemetry & Health Box */}
      {isOpen ? (
        <div className="p-3 m-3 bg-[#F7FAFC] border border-[#E3EAF0] rounded-xl text-xs space-y-2">
          <div className="flex items-center justify-between text-[#667789] font-bold text-[10px] uppercase tracking-wider">
            <span>System Telemetry</span>
            <span className="flex items-center gap-1 text-emerald-600">
              <span className="w-1.5 h-1.5 rounded-full bg-emerald-500 animate-pulse" />
              {health?.status === 'healthy' ? 'Online' : 'Connected'}
            </span>
          </div>
          <div className="text-[11px] text-[#263746] font-medium leading-relaxed">
            <div className="flex justify-between py-0.5">
              <span className="text-[#667789]">Station Grid:</span>
              <span className="font-bold text-[#26648E]">10,000 Verified</span>
            </div>
            <div className="flex justify-between py-0.5">
              <span className="text-[#667789]">Engine:</span>
              <span className="font-bold text-[#26648E]">Random Forest (200T)</span>
            </div>
            <div className="flex justify-between py-0.5">
              <span className="text-[#667789]">Evac Routing:</span>
              <span className="font-bold text-[#4F8FC0]">NetworkX &bull; Dijkstra</span>
            </div>
          </div>
        </div>
      ) : (
        <div className="p-2 text-center text-emerald-500 pb-4" title="System Status: Online">
          <Radio size={16} className="mx-auto" />
        </div>
      )}
    </aside>
  );
};
