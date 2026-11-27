import React, { useState, useEffect } from 'react';
import {
  Bell,
  AlertTriangle,
  ShieldAlert,
  Search,
  Filter,
  CheckCircle2,
  Clock,
  MapPin,
  Droplets,
  Gauge,
  RotateCcw,
  MessageSquare,
  ShieldCheck,
  ChevronRight,
  Info,
  X,
} from 'lucide-react';
import { floodApi } from '../services/floodApi';
import { IncidentItem, IncidentListResponse } from '../types';
import { SEASIDE_COLORS, getRiskColor, getRiskBadgeClass } from '../utils/colors';
import { formatNumber, formatPercent } from '../utils/formatters';
import LoadingSpinner from '../components/common/LoadingSpinner';
import EmptyState from '../components/common/EmptyState';

export const IncidentsPage: React.FC = () => {
  const [loading, setLoading] = useState<boolean>(true);
  const [incidents, setIncidents] = useState<IncidentItem[]>([]);
  const [counts, setCounts] = useState<{
    total: number;
    active: number;
    critical: number;
    acknowledged: number;
  }>({ total: 0, active: 0, critical: 0, acknowledged: 0 });

  // Filters
  const [search, setSearch] = useState<string>('');
  const [severityFilter, setSeverityFilter] = useState<string>('All');
  const [statusFilter, setStatusFilter] = useState<string>('All');

  // Modal / Triage state
  const [triageItem, setTriageItem] = useState<IncidentItem | null>(null);
  const [triageStatus, setTriageStatus] = useState<string>('Acknowledged');
  const [triageNotes, setTriageNotes] = useState<string>('');
  const [submittingTriage, setSubmittingTriage] = useState<boolean>(false);

  const fetchIncidents = async () => {
    setLoading(true);
    try {
      const res: IncidentListResponse = await floodApi.getIncidents({
        severity: severityFilter !== 'All' ? severityFilter : undefined,
        status: statusFilter !== 'All' ? statusFilter : undefined,
        search: search.trim() || undefined,
      });

      setIncidents(res.incidents);
      setCounts({
        total: res.total,
        active: res.active_count,
        critical: res.critical_count,
        acknowledged: res.acknowledged_count,
      });
    } catch (err) {
      console.error('Failed to load incidents:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchIncidents();
  }, [severityFilter, statusFilter]);

  const handleSearchSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    fetchIncidents();
  };

  const handleOpenTriage = (item: IncidentItem) => {
    setTriageItem(item);
    setTriageStatus(item.status === 'Active' ? 'Acknowledged' : item.status);
    setTriageNotes(item.notes || '');
  };

  const handleCloseTriage = () => {
    setTriageItem(null);
    setTriageNotes('');
  };

  const handleSaveTriage = async () => {
    if (!triageItem) return;
    setSubmittingTriage(true);
    try {
      const updated = await floodApi.acknowledgeIncident(
        triageItem.id,
        triageStatus,
        triageNotes
      );

      // Update in state
      setIncidents((prev) =>
        prev.map((inc) => (inc.id === updated.id ? updated : inc))
      );
      handleCloseTriage();
    } catch (err) {
      console.error('Failed to acknowledge incident:', err);
    } finally {
      setSubmittingTriage(false);
    }
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white p-6 rounded-2xl border border-[#E3EAF0] shadow-sm">
        <div>
          <div className="flex items-center gap-3 mb-1">
            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-[#EDF5FA] text-[#26648E] border border-[#CBD5E1]">
              Disaster Response Triage
            </span>
            <span className="inline-flex items-center gap-1.5 text-xs text-red-600 font-semibold bg-red-50 px-2.5 py-0.5 rounded-full border border-red-200">
              <span className="w-2 h-2 rounded-full bg-red-500 animate-ping"></span>
              CWC Protocol Active
            </span>
          </div>
          <h1 className="text-2xl font-bold text-[#263746]">
            Incident & Crisis Response Center
          </h1>
          <p className="text-sm text-[#667789] mt-1">
            Real-time hydrologic anomaly tracking, severity ranking, and civil defense deployment coordination for Tamil Nadu river basins.
          </p>
        </div>

        <button
          onClick={fetchIncidents}
          disabled={loading}
          className="inline-flex items-center gap-2 px-4 py-2.5 bg-[#26648E] hover:bg-[#1E5276] text-white rounded-xl text-sm font-semibold transition-all shadow-sm"
        >
          <RotateCcw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
          Refresh Feed
        </button>
      </div>

      {/* KPI Triage Ribbon */}
      <div className="grid grid-cols-2 sm:grid-cols-4 gap-4">
        <div className="bg-white p-4 rounded-xl border border-[#E3EAF0] shadow-xs">
          <div className="text-xs font-semibold text-[#667789] uppercase tracking-wider">
            Active Alerts
          </div>
          <div className="text-2xl font-black text-red-600 mt-1">
            {counts.active}
          </div>
          <div className="text-xs text-red-700 mt-0.5 font-medium">Require Field Dispatch</div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-[#E3EAF0] shadow-xs">
          <div className="text-xs font-semibold text-[#667789] uppercase tracking-wider">
            Critical Thresholds
          </div>
          <div className="text-2xl font-black text-[#263746] mt-1">
            {counts.critical}
          </div>
          <div className="text-xs text-[#667789] mt-0.5">High Inundation Likelihood</div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-[#E3EAF0] shadow-xs">
          <div className="text-xs font-semibold text-[#667789] uppercase tracking-wider">
            Acknowledged / In Triage
          </div>
          <div className="text-2xl font-black text-emerald-600 mt-1">
            {counts.acknowledged}
          </div>
          <div className="text-xs text-emerald-700 mt-0.5 font-medium">Civil Defense Notified</div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-[#E3EAF0] shadow-xs">
          <div className="text-xs font-semibold text-[#667789] uppercase tracking-wider">
            Total Flagged Stations
          </div>
          <div className="text-2xl font-black text-[#26648E] mt-1">
            {counts.total}
          </div>
          <div className="text-xs text-[#667789] mt-0.5">Monitored Stations</div>
        </div>
      </div>

      {/* Filter and Search Bar */}
      <div className="bg-white p-4 rounded-2xl border border-[#E3EAF0] shadow-sm flex flex-col md:flex-row gap-3 items-center justify-between">
        {/* Search */}
        <form onSubmit={handleSearchSubmit} className="relative w-full md:w-80">
          <Search className="w-4 h-4 text-[#667789] absolute left-3.5 top-1/2 -translate-y-1/2" />
          <input
            type="text"
            value={search}
            onChange={(e) => setSearch(e.target.value)}
            placeholder="Search by river, state, or driver..."
            className="w-full pl-10 pr-4 py-2 text-xs bg-[#F7FAFC] border border-[#CBD5E1] rounded-xl text-[#263746] focus:border-[#4F8FC0] outline-hidden"
          />
        </form>

        {/* Severity Filters */}
        <div className="flex flex-wrap items-center gap-1.5 w-full md:w-auto">
          <span className="text-xs font-bold text-[#667789] mr-1 uppercase">Severity:</span>
          {['All', 'Critical', 'High', 'Moderate', 'Low'].map((sev) => (
            <button
              key={sev}
              type="button"
              onClick={() => setSeverityFilter(sev)}
              className={`px-3 py-1.5 text-xs font-semibold rounded-lg border transition-all ${
                severityFilter === sev
                  ? 'bg-[#26648E] text-white border-[#26648E]'
                  : 'bg-[#F7FAFC] text-[#667789] border-[#CBD5E1] hover:border-[#4F8FC0]'
              }`}
            >
              {sev}
            </button>
          ))}
        </div>

        {/* Status Filter */}
        <div className="flex items-center gap-2 w-full md:w-auto">
          <span className="text-xs font-bold text-[#667789] uppercase">Status:</span>
          <select
            value={statusFilter}
            onChange={(e) => setStatusFilter(e.target.value)}
            className="px-3 py-1.5 text-xs bg-[#F7FAFC] border border-[#CBD5E1] rounded-lg text-[#263746] focus:border-[#4F8FC0] outline-hidden font-medium"
          >
            <option value="All">All Statuses</option>
            <option value="Active">Active</option>
            <option value="Monitoring">Monitoring</option>
            <option value="Investigating">Investigating</option>
            <option value="Acknowledged">Acknowledged</option>
            <option value="Resolved">Resolved</option>
          </select>
        </div>
      </div>

      {/* Incidents Feed */}
      {loading ? (
        <div className="py-20">
          <LoadingSpinner text="Scanning hydrologic stations for anomalies..." />
        </div>
      ) : incidents.length === 0 ? (
        <div className="bg-white rounded-2xl border border-[#E3EAF0] p-12">
          <EmptyState
            title="No Incidents Match Filter"
            description="All hydrometric stations under current filter criteria are within standard operational thresholds."
            actionText="Reset Filters"
            onAction={() => {
              setSearch('');
              setSeverityFilter('All');
              setStatusFilter('All');
            }}
          />
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {incidents.map((incident) => {
            const isCrit = incident.severity === 'Critical';
            const isHigh = incident.severity === 'High';

            return (
              <div
                key={incident.id}
                className={`bg-white rounded-2xl border p-5 transition-all shadow-sm hover:shadow flex flex-col justify-between ${
                  isCrit
                    ? 'border-red-200 bg-red-50/10'
                    : isHigh
                    ? 'border-orange-200'
                    : 'border-[#E3EAF0]'
                }`}
              >
                <div>
                  {/* Card Header */}
                  <div className="flex items-start justify-between gap-3 mb-2">
                    <div className="flex items-center gap-2">
                      <span
                        className={`w-2.5 h-2.5 rounded-full shrink-0 ${
                          isCrit
                            ? 'bg-red-500 animate-ping'
                            : isHigh
                            ? 'bg-orange-500'
                            : 'bg-amber-500'
                        }`}
                      />
                      <h3 className="font-bold text-sm text-[#263746]">{incident.title}</h3>
                    </div>
                    <span
                      className={`text-xs font-bold px-2.5 py-0.5 rounded-full border ${getRiskBadgeClass(
                        incident.severity
                      )}`}
                    >
                      {incident.severity}
                    </span>
                  </div>

                  {/* Location & Time */}
                  <div className="flex flex-wrap items-center gap-3 text-xs text-[#667789] mb-3">
                    <span className="flex items-center gap-1 font-medium text-[#263746]">
                      <MapPin className="w-3.5 h-3.5 text-[#26648E]" />
                      {incident.location} ({incident.coordinates[0].toFixed(2)}°N, {incident.coordinates[1].toFixed(2)}°E)
                    </span>
                    <span className="flex items-center gap-1">
                      <Clock className="w-3.5 h-3.5" />
                      {incident.detected_at}
                    </span>
                  </div>

                  {/* Telemetry Pills */}
                  <div className="grid grid-cols-3 gap-2 py-2 border-y border-[#E3EAF0] my-2 text-xs">
                    <div>
                      <span className="text-[10px] text-[#667789] uppercase">Rainfall</span>
                      <div className="font-bold text-[#263746]">{incident.rainfall_mm} mm</div>
                    </div>
                    <div>
                      <span className="text-[10px] text-[#667789] uppercase">Water Level</span>
                      <div className="font-bold text-[#263746]">{incident.water_level_m} m</div>
                    </div>
                    <div>
                      <span className="text-[10px] text-[#667789] uppercase">Risk Probability</span>
                      <div className="font-bold text-[#26648E]">
                        {formatPercent(incident.probability * 100)}
                      </div>
                    </div>
                  </div>

                  {/* Primary Driver */}
                  <div className="text-xs text-[#263746] mt-2">
                    <strong className="text-[#667789] font-medium">Trigger Factor: </strong>
                    <span>{incident.primary_driver}</span>
                  </div>

                  {/* NDRF Directive */}
                  <div className="mt-2 text-xs p-2.5 bg-[#F7FAFC] rounded-xl border border-[#E3EAF0] text-[#263746]">
                    <span className="font-bold text-[#26648E] block mb-0.5">Civil Defense Directive:</span>
                    <span>{incident.directive}</span>
                  </div>

                  {/* Triage Notes if existing */}
                  {incident.notes && (
                    <div className="mt-2 text-[11px] text-[#667789] italic">
                      Triage Note: "{incident.notes}"
                    </div>
                  )}
                </div>

                {/* Footer Action */}
                <div className="mt-4 pt-3 border-t border-[#E3EAF0] flex items-center justify-between">
                  <span
                    className={`text-xs font-semibold px-2 py-0.5 rounded-md ${
                      incident.status === 'Active'
                        ? 'bg-red-100 text-red-800'
                        : incident.status === 'Acknowledged'
                        ? 'bg-blue-100 text-blue-800'
                        : incident.status === 'Resolved'
                        ? 'bg-emerald-100 text-emerald-800'
                        : 'bg-gray-100 text-gray-800'
                    }`}
                  >
                    Status: {incident.status}
                  </span>

                  <button
                    type="button"
                    onClick={() => handleOpenTriage(incident)}
                    className="inline-flex items-center gap-1.5 px-3 py-1.5 text-xs font-bold bg-[#EDF5FA] hover:bg-[#26648E] text-[#26648E] hover:text-white rounded-lg transition-colors border border-[#CBD5E1]"
                  >
                    <MessageSquare className="w-3.5 h-3.5" />
                    Manage Triage
                  </button>
                </div>
              </div>
            );
          })}
        </div>
      )}

      {/* Triage Management Modal */}
      {triageItem && (
        <div className="fixed inset-0 z-50 bg-black/40 backdrop-blur-xs flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl max-w-lg w-full p-6 shadow-2xl border border-[#CBD5E1] space-y-4 animate-in zoom-in-95">
            <div className="flex items-center justify-between pb-3 border-b border-[#E3EAF0]">
              <div className="flex items-center gap-2">
                <ShieldAlert className="w-5 h-5 text-[#26648E]" />
                <h3 className="font-bold text-base text-[#263746]">
                  Disaster Triage Dispatch — {triageItem.id}
                </h3>
              </div>
              <button
                type="button"
                onClick={handleCloseTriage}
                className="text-[#667789] hover:text-[#263746]"
              >
                <X className="w-5 h-5" />
              </button>
            </div>

            <div>
              <p className="text-xs text-[#667789] mb-1">Incident Summary</p>
              <h4 className="font-bold text-sm text-[#263746]">{triageItem.title}</h4>
              <p className="text-xs text-[#667789] mt-0.5">
                Location: {triageItem.location} • Probability: {formatPercent(triageItem.probability * 100)}
              </p>
            </div>

            <div>
              <label className="block text-xs font-bold text-[#263746] uppercase mb-1.5">
                Update Status
              </label>
              <select
                value={triageStatus}
                onChange={(e) => setTriageStatus(e.target.value)}
                className="w-full px-3 py-2 text-sm bg-[#F7FAFC] border border-[#CBD5E1] rounded-xl text-[#263746] focus:border-[#4F8FC0] outline-hidden font-medium"
              >
                <option value="Active">Active (Emergency Unaddressed)</option>
                <option value="Monitoring">Monitoring (Hydrologist Watch)</option>
                <option value="Investigating">Investigating (Survey Field Team En Route)</option>
                <option value="Acknowledged">Acknowledged (NDRF Alert Dispatched)</option>
                <option value="Resolved">Resolved (Water Level Normalized)</option>
              </select>
            </div>

            <div>
              <label className="block text-xs font-bold text-[#263746] uppercase mb-1.5">
                Incident Triage Log & Dispatch Notes
              </label>
              <textarea
                rows={3}
                value={triageNotes}
                onChange={(e) => setTriageNotes(e.target.value)}
                placeholder="Log actions taken, e.g. 'Evacuated 450 residents from Ward 4 to Higher Primary School Shelter'..."
                className="w-full p-3 text-xs bg-[#F7FAFC] border border-[#CBD5E1] rounded-xl text-[#263746] focus:border-[#4F8FC0] outline-hidden"
              />
            </div>

            <div className="flex items-center justify-end gap-3 pt-3 border-t border-[#E3EAF0]">
              <button
                type="button"
                onClick={handleCloseTriage}
                className="px-4 py-2 text-xs font-semibold text-[#667789] hover:text-[#263746]"
              >
                Cancel
              </button>
              <button
                type="button"
                onClick={handleSaveTriage}
                disabled={submittingTriage}
                className="px-5 py-2 text-xs font-bold bg-[#26648E] hover:bg-[#1E5276] text-white rounded-xl shadow-xs"
              >
                {submittingTriage ? 'Logging...' : 'Confirm Dispatch Log'}
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Standard Protocol Disclaimer */}
      <div className="bg-[#FFF9EE] p-4 rounded-xl border border-[#FFE3B3] flex items-start gap-3">
        <Info className="w-5 h-5 text-amber-700 shrink-0 mt-0.5" />
        <div className="text-xs text-[#263746] space-y-1">
          <p className="font-bold text-amber-900">Official Civil Defense Advisory Disclaimer</p>
          <p className="text-[#667789] leading-relaxed">
            Incident records in this operational center are synthesized from the Tamil Nadu Hydrometric & Telemetry Network. 
            All response actions are modeled in alignment with Tamil Nadu State Disaster Management Authority (TNSDMA) Flood Warning Protocols and 
            National Disaster Response Force (NDRF) Standard Operating Procedures.
          </p>
        </div>
      </div>
    </div>
  );
};

export default IncidentsPage;
