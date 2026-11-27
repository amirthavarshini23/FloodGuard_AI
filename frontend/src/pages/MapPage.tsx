import React, { useState, useEffect, useMemo } from 'react';
import { MapContainer, TileLayer, Marker, Popup, useMap } from 'react-leaflet';
import {
  MapPin,
  Filter,
  Download,
  RotateCcw,
  Layers,
  Droplets,
  Gauge,
  Mountain,
  AlertTriangle,
  Info,
  Maximize2,
  CheckCircle,
} from 'lucide-react';
import { floodApi } from '../services/floodApi';
import { ObservationRecord, MapReadiness } from '../types';
import { SEASIDE_COLORS, getRiskColor } from '../utils/colors';
import { createStationIcon } from '../utils/mapIcons';
import { formatNumber, formatPercent, downloadCSV } from '../utils/formatters';
import LoadingSpinner from '../components/common/LoadingSpinner';
import RiskBadge from '../components/common/RiskBadge';

// Helper component to recenter map programmatically
function ChangeMapView({ center, zoom }: { center: [number, number]; zoom: number }) {
  const map = useMap();
  useEffect(() => {
    map.setView(center, zoom);
  }, [center, zoom, map]);
  return null;
}

const BASIN_COORDINATES: Record<string, { center: [number, number]; zoom: number }> = {
  All: { center: [10.9094, 78.3665], zoom: 7.2 },
  'Chennai Coastal Basin (Chennai, Tiruvallur, Chengalpattu)': { center: [13.0827, 80.2707], zoom: 9 },
  'Cauvery Delta Basin (Thanjavur, Tiruvarur, Nagapattinam, Trichy)': { center: [10.7905, 79.1378], zoom: 8.5 },
  'Vellar & Pennaiyar Basin (Cuddalore, Viluppuram, Kallakurichi)': { center: [11.7480, 79.7714], zoom: 8.5 },
  'Gundar & Southern River Basin (Ramanathapuram, Sivaganga, Virudhunagar)': { center: [9.4172, 78.3683], zoom: 8.5 },
  'Tamirabarani & Deep South Basin (Thoothukudi, Tirunelveli, Tenkasi, Kanyakumari)': { center: [8.7139, 77.7567], zoom: 8.5 },
  'Vaigai & Central Basin (Madurai, Dindigul, Theni)': { center: [9.9252, 78.1198], zoom: 8.5 },
  'Kongu & Western Ghats Zone (Coimbatore, Tiruppur, Erode, Nilgiris, Salem)': { center: [11.0168, 76.9558], zoom: 8.5 },
  'Northern Inland Zone (Vellore, Ranipet, Tirupathur, Dharmapuri, Krishnagiri)': { center: [12.9165, 79.1325], zoom: 8.5 },
};

export const MapPage: React.FC = () => {
  const [loading, setLoading] = useState<boolean>(true);
  const [error, setError] = useState<string | null>(null);
  const [readiness, setReadiness] = useState<MapReadiness | null>(null);
  const [observations, setObservations] = useState<ObservationRecord[]>([]);
  const [selectedStation, setSelectedStation] = useState<ObservationRecord | null>(null);
  const [summary, setSummary] = useState<{
    inundated_count: number;
    inundated_pct: number;
    avg_rain: number;
    avg_discharge: number;
    avg_water_level: number;
  }>({
    inundated_count: 0,
    inundated_pct: 0,
    avg_rain: 0,
    avg_discharge: 0,
    avg_water_level: 0,
  });

  // Filters state
  const [regionFilter, setRegionFilter] = useState<string>('All');
  const [floodFilter, setFloodFilter] = useState<string>('All');
  const [landCoverFilter, setLandCoverFilter] = useState<string>('All');
  const [soilTypeFilter, setSoilTypeFilter] = useState<string>('All');
  const [minRain, setMinRain] = useState<number>(0);
  const [maxRain, setMaxRain] = useState<number>(500);
  const [sampleLimit, setSampleLimit] = useState<number>(400);

  // Map center state (Default over Tamil Nadu)
  const [mapCenter, setMapCenter] = useState<[number, number]>([10.9094, 78.3665]);
  const [mapZoom, setMapZoom] = useState<number>(7.2);

  const handleRegionChange = (newRegion: string) => {
    setRegionFilter(newRegion);
    const coords = BASIN_COORDINATES[newRegion] || BASIN_COORDINATES.All;
    setMapCenter(coords.center);
    setMapZoom(coords.zoom);
  };

  const fetchMapData = async () => {
    setLoading(true);
    setError(null);
    try {
      const [readinessResult, obsResult] = await Promise.allSettled([
        floodApi.getMapReadiness(),
        floodApi.getMapObservations({
          limit: sampleLimit,
          region: regionFilter !== 'All' ? regionFilter : undefined,
          flood_status: floodFilter !== 'All' ? floodFilter : undefined,
          land_cover: landCoverFilter !== 'All' ? landCoverFilter : undefined,
          soil_type: soilTypeFilter !== 'All' ? soilTypeFilter : undefined,
          min_rain: minRain > 0 ? minRain : undefined,
          max_rain: maxRain < 500 ? maxRain : undefined,
        }),
      ]);

      if (readinessResult.status === 'fulfilled') {
        setReadiness(readinessResult.value);
      }

      if (obsResult.status === 'fulfilled') {
        const obsData = obsResult.value;
        setObservations(obsData.observations);
        setSummary(obsData.summary);
        if (obsData.observations.length > 0) {
          setSelectedStation(obsData.observations[0]);
        } else {
          setSelectedStation(null);
        }
      } else {
        const reason = obsResult.reason;
        const msg = reason?.message || 'Failed to fetch map observation telemetry';
        console.error('Failed to load map observations:', reason);
        setError(msg);
      }
    } catch (err: any) {
      console.error('Unexpected error loading map data:', err);
      setError(err?.message || 'An unexpected error occurred while loading map telemetry');
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchMapData();
  }, [regionFilter, floodFilter, landCoverFilter, soilTypeFilter, sampleLimit, minRain, maxRain]);

  const handleResetFilters = () => {
    setRegionFilter('All');
    setFloodFilter('All');
    setLandCoverFilter('All');
    setSoilTypeFilter('All');
    setMinRain(0);
    setMaxRain(500);
    setSampleLimit(400);
    setMapCenter([10.9094, 78.3665]);
    setMapZoom(7.2);
  };

  const handleExportCSV = () => {
    if (!observations.length) return;
    const exportData = observations.map((obs) => ({
      Station_ID: obs.id,
      Region: obs.region,
      Latitude: obs.latitude,
      Longitude: obs.longitude,
      'Rainfall (mm)': obs.rainfall,
      'Water Level (m)': obs.water_level,
      'River Discharge (m3/s)': obs.discharge,
      'Elevation (m)': obs.elevation,
      'Land Cover': obs.land_cover,
      'Soil Type': obs.soil_type,
      'Historical Inundation': obs.flood_occurred ? 'Flooded' : 'Safe',
      'Predicted Risk Tier': obs.predicted_tier,
      'Predicted Probability (%)': (obs.predicted_probability * 100).toFixed(1),
    }));
    downloadCSV(`floodguard_stations_${regionFilter.toLowerCase()}.csv`, exportData);
  };

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white p-6 rounded-2xl border border-[#E3EAF0] shadow-sm">
        <div>
          <div className="flex items-center gap-3 mb-1">
            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-[#EDF5FA] text-[#26648E] border border-[#CBD5E1]">
              Geospatial Telemetry
            </span>
            <span className="inline-flex items-center gap-1.5 text-xs text-emerald-700 font-medium">
              <span className="w-2 h-2 rounded-full bg-emerald-500 animate-pulse"></span>
              Live Spatial Index
            </span>
          </div>
          <h1 className="text-2xl font-bold text-[#263746]">
            Interactive Tamil Nadu Flood Intelligence Map
          </h1>
          <p className="text-sm text-[#667789] mt-1">
            Real geographic exploration of telemetry & meteorological stations across Tamil Nadu river basins with dual ground-truth and ML calibrated predictions.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={handleExportCSV}
            disabled={loading || observations.length === 0}
            className="inline-flex items-center gap-2 px-4 py-2.5 bg-white border border-[#CBD5E1] hover:border-[#4F8FC0] text-[#26648E] rounded-xl text-sm font-semibold transition-all shadow-sm hover:shadow"
          >
            <Download className="w-4 h-4 text-[#4F8FC0]" />
            Export CSV ({observations.length})
          </button>
          <button
            onClick={fetchMapData}
            disabled={loading}
            className="inline-flex items-center gap-2 px-4 py-2.5 bg-[#26648E] hover:bg-[#1E5276] text-white rounded-xl text-sm font-semibold transition-all shadow-sm"
          >
            <RotateCcw className={`w-4 h-4 ${loading ? 'animate-spin' : ''}`} />
            Refresh Telemetry
          </button>
        </div>
      </div>

      {/* Error State Banner */}
      {error && (
        <div className="bg-red-50 border border-red-200 rounded-2xl p-6 text-center space-y-3">
          <div className="inline-flex items-center justify-center w-12 h-12 rounded-full bg-red-100 text-red-600 mb-1">
            <AlertTriangle className="w-6 h-6" />
          </div>
          <h2 className="text-lg font-bold text-red-900">Map Data Telemetry Notice</h2>
          <p className="text-sm text-red-700 max-w-xl mx-auto">{error}</p>
          <button
            onClick={fetchMapData}
            className="px-5 py-2 bg-red-600 text-white rounded-xl text-sm font-semibold hover:bg-red-700 transition-colors shadow-sm inline-flex items-center gap-2"
          >
            <RotateCcw className="w-4 h-4" />
            Retry Connection
          </button>
        </div>
      )}

      {/* Geospatial KPI Summary Strip */}
      <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-5 gap-3">
        <div className="bg-white p-4 rounded-xl border border-[#E3EAF0] shadow-xs">
          <div className="text-xs font-semibold text-[#667789] uppercase tracking-wider">Stations Plotted</div>
          <div className="text-xl font-bold text-[#263746] mt-1">
            {observations.length.toLocaleString()} <span className="text-xs font-normal text-[#667789]">stations</span>
          </div>
          <div className="text-xs text-[#4F8FC0] mt-0.5 font-medium">Sampled across basins</div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-[#E3EAF0] shadow-xs">
          <div className="text-xs font-semibold text-[#667789] uppercase tracking-wider">Inundated Stations</div>
          <div className="text-xl font-bold text-red-600 mt-1">
            {summary.inundated_count} <span className="text-xs font-normal text-red-500">({formatPercent(summary.inundated_pct)})</span>
          </div>
          <div className="text-xs text-[#667789] mt-0.5">Historical Ground Truth</div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-[#E3EAF0] shadow-xs">
          <div className="text-xs font-semibold text-[#667789] uppercase tracking-wider">Average Rainfall</div>
          <div className="text-xl font-bold text-[#26648E] mt-1">
            {formatNumber(summary.avg_rain, 1)} <span className="text-xs font-normal text-[#667789]">mm</span>
          </div>
          <div className="text-xs text-[#667789] mt-0.5">Filter window mean</div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-[#E3EAF0] shadow-xs">
          <div className="text-xs font-semibold text-[#667789] uppercase tracking-wider">Mean River Stage</div>
          <div className="text-xl font-bold text-[#26648E] mt-1">
            {formatNumber(summary.avg_water_level, 2)} <span className="text-xs font-normal text-[#667789]">m</span>
          </div>
          <div className="text-xs text-[#667789] mt-0.5">River gauge reading</div>
        </div>

        <div className="bg-white p-4 rounded-xl border border-[#E3EAF0] shadow-xs col-span-2 sm:col-span-1">
          <div className="text-xs font-semibold text-[#667789] uppercase tracking-wider">Mean Discharge</div>
          <div className="text-xl font-bold text-[#26648E] mt-1">
            {formatNumber(summary.avg_discharge, 0)} <span className="text-xs font-normal text-[#667789]">m³/s</span>
          </div>
          <div className="text-xs text-[#667789] mt-0.5">Hydrodynamic flux</div>
        </div>
      </div>

      {/* Main Map + Inspector Layout */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Left Column: Filters */}
        <div className="lg:col-span-1 bg-white p-5 rounded-2xl border border-[#E3EAF0] shadow-sm space-y-5">
          <div className="flex items-center justify-between pb-3 border-b border-[#E3EAF0]">
            <div className="flex items-center gap-2 text-sm font-bold text-[#263746]">
              <Filter className="w-4 h-4 text-[#26648E]" />
              Geographic Filters
            </div>
            <button
              onClick={handleResetFilters}
              className="text-xs text-[#4F8FC0] hover:text-[#26648E] font-medium flex items-center gap-1"
            >
              <RotateCcw className="w-3 h-3" />
              Reset
            </button>
          </div>

          {/* Region */}
          <div>
            <label className="block text-xs font-bold text-[#263746] uppercase tracking-wider mb-1.5">
              Tamil Nadu River Basin
            </label>
            <select
              value={regionFilter}
              onChange={(e) => handleRegionChange(e.target.value)}
              className="w-full px-3 py-2 text-sm bg-[#F7FAFC] border border-[#CBD5E1] rounded-xl text-[#263746] focus:border-[#4F8FC0] focus:ring-1 focus:ring-[#4F8FC0] outline-hidden font-medium"
            >
              <option value="All">All River Basins of Tamil Nadu</option>
              <option value="Chennai Coastal Basin (Chennai, Tiruvallur, Chengalpattu)">Chennai & Northern Coastal Plains</option>
              <option value="Cauvery Delta Basin (Thanjavur, Tiruvarur, Nagapattinam, Trichy)">Cauvery Delta & Central Basin</option>
              <option value="Vellar & Pennaiyar Basin (Cuddalore, Viluppuram, Kallakurichi)">Vellar & Pennaiyar Basin</option>
              <option value="Gundar & Southern River Basin (Ramanathapuram, Sivaganga, Virudhunagar)">Gundar & Southern River Basin</option>
              <option value="Tamirabarani & Deep South Basin (Thoothukudi, Tirunelveli, Tenkasi, Kanyakumari)">Tamirabarani & Deep South Basin</option>
              <option value="Vaigai & Central Basin (Madurai, Dindigul, Theni)">Vaigai & Madurai Basin</option>
              <option value="Kongu & Western Ghats Zone (Coimbatore, Tiruppur, Erode, Nilgiris, Salem)">Kongu & Western Ghats Zone</option>
              <option value="Northern Inland Zone (Vellore, Ranipet, Tirupathur, Dharmapuri, Krishnagiri)">Northern Inland Zone (Palar)</option>
            </select>
          </div>

          {/* Flood Status */}
          <div>
            <label className="block text-xs font-bold text-[#263746] uppercase tracking-wider mb-1.5">
              Historical Flood Outcome
            </label>
            <div className="grid grid-cols-3 gap-1.5">
              {[
                { val: 'All', label: 'All' },
                { val: 'Flooded', label: 'Inundated' },
                { val: 'Safe', label: 'Safe' },
              ].map((opt) => (
                <button
                  key={opt.val}
                  type="button"
                  onClick={() => setFloodFilter(opt.val)}
                  className={`py-1.5 text-xs font-semibold rounded-lg border transition-all ${
                    floodFilter === opt.val
                      ? 'bg-[#26648E] text-white border-[#26648E]'
                      : 'bg-[#F7FAFC] text-[#667789] border-[#CBD5E1] hover:border-[#4F8FC0]'
                  }`}
                >
                  {opt.label}
                </button>
              ))}
            </div>
          </div>

          {/* Land Cover */}
          <div>
            <label className="block text-xs font-bold text-[#263746] uppercase tracking-wider mb-1.5">
              Land Cover Type
            </label>
            <select
              value={landCoverFilter}
              onChange={(e) => setLandCoverFilter(e.target.value)}
              className="w-full px-3 py-2 text-sm bg-[#F7FAFC] border border-[#CBD5E1] rounded-xl text-[#263746] focus:border-[#4F8FC0] focus:ring-1 focus:ring-[#4F8FC0] outline-hidden font-medium"
            >
              <option value="All">All Land Covers</option>
              <option value="Agricultural">Agricultural</option>
              <option value="Urban">Urban / Built-up</option>
              <option value="Forest">Forest / Vegetation</option>
              <option value="Water Body">Water Body / Wetland / Marsh</option>
              <option value="Desert">Desert / Barren / Arid</option>
            </select>
          </div>

          {/* Soil Type */}
          <div>
            <label className="block text-xs font-bold text-[#263746] uppercase tracking-wider mb-1.5">
              Soil Composition
            </label>
            <select
              value={soilTypeFilter}
              onChange={(e) => setSoilTypeFilter(e.target.value)}
              className="w-full px-3 py-2 text-sm bg-[#F7FAFC] border border-[#CBD5E1] rounded-xl text-[#263746] focus:border-[#4F8FC0] focus:ring-1 focus:ring-[#4F8FC0] outline-hidden"
            >
              <option value="All">All Soil Types</option>
              <option value="Clay">Clay (Slow Infiltration)</option>
              <option value="Loam">Loam (Moderate)</option>
              <option value="Sandy">Sandy (High Permeability)</option>
              <option value="Silt">Silt / Alluvial</option>
              <option value="Peat">Peat / Organic</option>
            </select>
          </div>

          {/* Sample Density Slider */}
          <div>
            <div className="flex justify-between items-center text-xs font-bold text-[#263746] uppercase tracking-wider mb-1.5">
              <span>Display Sample Limit</span>
              <span className="text-[#26648E] font-bold">{sampleLimit}</span>
            </div>
            <input
              type="range"
              min="100"
              max="800"
              step="50"
              value={sampleLimit}
              onChange={(e) => setSampleLimit(Number(e.target.value))}
              className="w-full accent-[#26648E] cursor-pointer"
            />
            <div className="flex justify-between text-[10px] text-[#667789] mt-1">
              <span>100 stations</span>
              <span>800 stations</span>
            </div>
          </div>

          {/* Map Legend */}
          <div className="p-3.5 bg-[#F7FAFC] rounded-xl border border-[#E3EAF0] space-y-2">
            <div className="text-xs font-bold text-[#263746] uppercase tracking-wider flex items-center gap-1.5">
              <Layers className="w-3.5 h-3.5 text-[#26648E]" />
              Marker Symbology
            </div>
            <div className="space-y-1.5 text-xs text-[#263746]">
              <div className="flex items-center gap-2">
                <span className="w-3.5 h-3.5 rounded-full bg-red-500 border border-white shadow-xs"></span>
                <span>Confirmed Historical Inundation</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-3.5 h-3.5 rounded-full bg-orange-500 border border-white shadow-xs"></span>
                <span>High ML Estimated Risk (&gt;65%)</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-3.5 h-3.5 rounded-full bg-amber-500 border border-white shadow-xs"></span>
                <span>Moderate ML Estimated Risk (40-65%)</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-3.5 h-3.5 rounded-full bg-emerald-500 border border-white shadow-xs"></span>
                <span>Safe / Low Risk (&lt;40%)</span>
              </div>
            </div>
          </div>
        </div>

        {/* Center & Right Column: Map + Inspector */}
        <div className="lg:col-span-3 space-y-4">
          <div className="relative bg-white rounded-2xl border border-[#E3EAF0] shadow-sm overflow-hidden h-[540px]">
            {loading && (
              <div className="absolute inset-0 z-50 bg-white/70 backdrop-blur-xs flex items-center justify-center">
                <LoadingSpinner text="Rendering geospatial stations..." />
              </div>
            )}

            <MapContainer
              center={mapCenter}
              zoom={mapZoom}
              scrollWheelZoom={true}
              className="w-full h-full"
            >
              <ChangeMapView center={mapCenter} zoom={mapZoom} />
              
              {/* OpenStreetMap standard basemap - 100% free, reliable, no API key required */}
              <TileLayer
                attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                maxZoom={19}
              />

              {observations.map((station) => {
                const isSelected = selectedStation?.id === station.id;
                const isFlooded = station.flood_occurred === 1;

                return (
                  <Marker
                    key={station.id}
                    position={[station.latitude, station.longitude]}
                    icon={createStationIcon(station.predicted_tier, isFlooded)}
                    eventHandlers={{
                      click: () => {
                        setSelectedStation(station);
                      },
                    }}
                  >
                    <Popup className="station-leaflet-popup">
                      <div className="p-3 max-w-[240px]">
                        <div className="flex items-center justify-between gap-2 mb-1.5">
                          <span className="font-bold text-xs text-[#263746]">
                            Station #{station.id} ({station.region})
                          </span>
                          <span
                            className={`text-[10px] font-bold px-1.5 py-0.5 rounded-sm ${
                              isFlooded
                                ? 'bg-red-100 text-red-800'
                                : 'bg-emerald-100 text-emerald-800'
                            }`}
                          >
                            {isFlooded ? 'FLOODED' : 'SAFE'}
                          </span>
                        </div>
                        <div className="space-y-1 text-xs text-[#667789]">
                          <div className="flex justify-between">
                            <span>Rainfall:</span>
                            <span className="font-semibold text-[#263746]">{station.rainfall} mm</span>
                          </div>
                          <div className="flex justify-between">
                            <span>Water Level:</span>
                            <span className="font-semibold text-[#263746]">{station.water_level} m</span>
                          </div>
                          <div className="flex justify-between">
                            <span>Model Tier:</span>
                            <span className="font-semibold text-[#26648E]">{station.predicted_tier}</span>
                          </div>
                        </div>
                        <button
                          onClick={() => setSelectedStation(station)}
                          className="mt-2.5 w-full py-1 text-[11px] font-semibold bg-[#26648E] text-white rounded-md hover:bg-[#1E5276]"
                        >
                          Inspect Station Details
                        </button>
                      </div>
                    </Popup>
                  </Marker>
                );
              })}
            </MapContainer>

            {/* Float Info Pill inside Map */}
            <div className="absolute top-4 right-4 z-40 bg-white/90 backdrop-blur-md px-3.5 py-2 rounded-xl border border-[#CBD5E1] shadow-md text-xs flex items-center gap-2 text-[#263746]">
              <MapPin className="w-4 h-4 text-[#26648E]" />
              <span>Showing <strong>{observations.length}</strong> Stations in Tamil Nadu</span>
            </div>
          </div>

          {/* Selected Station Telemetry Inspector */}
          {selectedStation ? (
            <div className="bg-white p-5 rounded-2xl border border-[#E3EAF0] shadow-sm animate-in fade-in">
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 pb-4 border-b border-[#E3EAF0]">
                <div className="flex items-center gap-3">
                  <div className="w-10 h-10 rounded-xl bg-[#EDF5FA] border border-[#CBD5E1] flex items-center justify-center text-[#26648E]">
                    <MapPin className="w-5 h-5" />
                  </div>
                  <div>
                    <div className="flex items-center gap-2">
                      <h3 className="text-lg font-bold text-[#263746]">
                        Hydrometric Monitoring Station #{selectedStation.id}
                      </h3>
                      <RiskBadge tier={selectedStation.predicted_tier as any} />
                    </div>
                    <p className="text-xs text-[#667789]">
                      Region: <span className="font-medium text-[#263746]">{selectedStation.region}</span> • Coordinates: {selectedStation.latitude.toFixed(4)}°N, {selectedStation.longitude.toFixed(4)}°E
                    </p>
                  </div>
                </div>

                <div className="flex items-center gap-2">
                  <span
                    className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-bold border ${
                      selectedStation.flood_occurred === 1
                        ? 'bg-red-50 text-red-700 border-red-200'
                        : 'bg-emerald-50 text-emerald-700 border-emerald-200'
                    }`}
                  >
                    {selectedStation.flood_occurred === 1 ? (
                      <>
                        <AlertTriangle className="w-3.5 h-3.5" />
                        Historical Flood Event Observed
                      </>
                    ) : (
                      <>
                        <CheckCircle className="w-3.5 h-3.5" />
                        Historical Safe (No Flood)
                      </>
                    )}
                  </span>
                </div>
              </div>

              {/* Station Metrics Grid */}
              <div className="grid grid-cols-2 sm:grid-cols-3 lg:grid-cols-6 gap-3 mt-4">
                <div className="p-3 bg-[#F7FAFC] rounded-xl border border-[#E3EAF0]">
                  <div className="text-[11px] font-semibold text-[#667789] uppercase flex items-center gap-1">
                    <Droplets className="w-3 h-3 text-[#4F8FC0]" />
                    Rainfall
                  </div>
                  <div className="text-base font-bold text-[#263746] mt-0.5">
                    {selectedStation.rainfall} <span className="text-xs font-normal text-[#667789]">mm</span>
                  </div>
                </div>

                <div className="p-3 bg-[#F7FAFC] rounded-xl border border-[#E3EAF0]">
                  <div className="text-[11px] font-semibold text-[#667789] uppercase flex items-center gap-1">
                    <Gauge className="w-3 h-3 text-[#4F8FC0]" />
                    River Stage
                  </div>
                  <div className="text-base font-bold text-[#263746] mt-0.5">
                    {selectedStation.water_level} <span className="text-xs font-normal text-[#667789]">m</span>
                  </div>
                </div>

                <div className="p-3 bg-[#F7FAFC] rounded-xl border border-[#E3EAF0]">
                  <div className="text-[11px] font-semibold text-[#667789] uppercase flex items-center gap-1">
                    <Mountain className="w-3 h-3 text-[#4F8FC0]" />
                    Elevation
                  </div>
                  <div className="text-base font-bold text-[#263746] mt-0.5">
                    {selectedStation.elevation} <span className="text-xs font-normal text-[#667789]">m</span>
                  </div>
                </div>

                <div className="p-3 bg-[#F7FAFC] rounded-xl border border-[#E3EAF0]">
                  <div className="text-[11px] font-semibold text-[#667789] uppercase">Discharge</div>
                  <div className="text-base font-bold text-[#263746] mt-0.5">
                    {selectedStation.discharge} <span className="text-xs font-normal text-[#667789]">m³/s</span>
                  </div>
                </div>

                <div className="p-3 bg-[#F7FAFC] rounded-xl border border-[#E3EAF0]">
                  <div className="text-[11px] font-semibold text-[#667789] uppercase">Land Cover</div>
                  <div className="text-sm font-bold text-[#263746] mt-0.5 truncate">
                    {selectedStation.land_cover}
                  </div>
                </div>

                <div className="p-3 bg-[#F7FAFC] rounded-xl border border-[#E3EAF0]">
                  <div className="text-[11px] font-semibold text-[#667789] uppercase">Soil Type</div>
                  <div className="text-sm font-bold text-[#263746] mt-0.5 truncate">
                    {selectedStation.soil_type}
                  </div>
                </div>
              </div>

              {/* Model Assessment Footer */}
              <div className="mt-4 pt-3 border-t border-[#E3EAF0] flex flex-col sm:flex-row sm:items-center justify-between text-xs text-[#667789] gap-2">
                <div className="flex items-center gap-2">
                  <span className="font-semibold text-[#263746]">Calibrated ML Probability:</span>
                  <span className="font-bold text-[#26648E]">
                    {(selectedStation.predicted_probability * 100).toFixed(1)}%
                  </span>
                  <span>(Risk Level: {selectedStation.predicted_tier})</span>
                </div>
                <div className="text-[11px] text-[#667789]">
                  Station coordinates sourced directly from Tamil Nadu hydro-basin telemetry dataset.
                </div>
              </div>
            </div>
          ) : (
            <div className="bg-white p-6 rounded-2xl border border-[#E3EAF0] text-center text-sm text-[#667789]">
              Click any station pin on the map to inspect its real hydrometric readings and model assessment.
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default MapPage;
