import React, { useState, useEffect } from 'react';
import { MapContainer, TileLayer, Marker, Polyline, Circle, Popup, useMap } from 'react-leaflet';
import {
  Navigation,
  ShieldCheck,
  AlertTriangle,
  Clock,
  Compass,
  Sliders,
  CheckCircle,
  Download,
  RotateCcw,
  Info,
  Layers,
  MapPin,
  ArrowRight,
  Route,
  Zap,
} from 'lucide-react';
import { floodApi } from '../services/floodApi';
import { NetworkMetadata, RouteOptimizeResponse, RouteStats } from '../types';
import { SEASIDE_COLORS } from '../utils/colors';
import { createNodeIcon } from '../utils/mapIcons';
import { formatNumber, formatPercent, downloadCSV, downloadJSON } from '../utils/formatters';
import LoadingSpinner from '../components/common/LoadingSpinner';

function ChangeMapView({ center, zoom }: { center: [number, number]; zoom: number }) {
  const map = useMap();
  useEffect(() => {
    map.setView(center, zoom);
  }, [center, zoom, map]);
  return null;
}

export const EvacuationPage: React.FC = () => {
  const [loadingNetworks, setLoadingNetworks] = useState<boolean>(true);
  const [computing, setComputing] = useState<boolean>(false);
  const [networks, setNetworks] = useState<NetworkMetadata[]>([]);
  const [selectedNetworkKey, setSelectedNetworkKey] = useState<string>('Chennai — Adyar River Basin (Nandambakkam CheckDam) [Tamil Nadu]');
  
  // Route parameters
  const [originNode, setOriginNode] = useState<string>('Origin_Nandambakkam');
  const [targetShelter, setTargetShelter] = useState<string>('Shelter_StThomasMount');
  const [algorithm, setAlgorithm] = useState<string>('dijkstra');
  const [riskWeight, setRiskWeight] = useState<number>(0.65);
  const [surgeMultiplier, setSurgeMultiplier] = useState<number>(1.0);
  const [roadCutoff, setRoadCutoff] = useState<number>(0.90);
  const [blockedBridges, setBlockedBridges] = useState<string[]>([]);

  // Optimization Result
  const [routeResult, setRouteResult] = useState<RouteOptimizeResponse | null>(null);

  // Active network object
  const currentNetwork = networks.find((n) => n.key === selectedNetworkKey) || networks[0];

  useEffect(() => {
    const loadNetworks = async () => {
      setLoadingNetworks(true);
      try {
        const netList = await floodApi.getNetworks();
        setNetworks(netList);
        if (netList.length > 0) {
          const firstNet = netList[0];
          setSelectedNetworkKey(firstNet.key);
          const origins = Object.values(firstNet.nodes).filter((n) => n.type === 'origin');
          const shelters = Object.values(firstNet.nodes).filter((n) => n.type === 'shelter');
          if (origins.length > 0) setOriginNode(origins[0].id);
          if (shelters.length > 0) setTargetShelter(shelters[0].id);
        }
      } catch (err) {
        console.error('Failed to load networks:', err);
      } finally {
        setLoadingNetworks(false);
      }
    };
    loadNetworks();
  }, []);

  // When network changes, update available origin and shelter defaults
  const handleNetworkChange = (key: string) => {
    setSelectedNetworkKey(key);
    const net = networks.find((n) => n.key === key);
    if (net) {
      const origins = Object.values(net.nodes).filter((n) => n.type === 'origin');
      const shelters = Object.values(net.nodes).filter((n) => n.type === 'shelter');
      if (origins.length > 0) setOriginNode(origins[0].id);
      if (shelters.length > 0) setTargetShelter(shelters[0].id);
      setBlockedBridges([]);
    }
  };

  // Run route optimization
  const computeRoutes = async () => {
    if (!selectedNetworkKey || !originNode) return;
    setComputing(true);
    try {
      // Build blocked edges array from selected bridges
      const blockedPairs: string[][] = [];
      if (currentNetwork && blockedBridges.length > 0) {
        currentNetwork.edges.forEach((e) => {
          if (blockedBridges.includes(e.road_name)) {
            blockedPairs.push([e.u, e.v]);
          }
        });
      }

      const res = await floodApi.optimizeRoute({
        network_key: selectedNetworkKey,
        origin_node: originNode,
        target_shelter: targetShelter || undefined,
        algorithm,
        risk_weight: riskWeight,
        surge_multiplier: surgeMultiplier,
        road_cutoff: roadCutoff,
        blocked_edges: blockedPairs.length > 0 ? blockedPairs : undefined,
      });

      setRouteResult(res);
    } catch (err) {
      console.error('Route calculation failed:', err);
    } finally {
      setComputing(false);
    }
  };

  // Trigger compute whenever parameters change
  useEffect(() => {
    if (!loadingNetworks && networks.length > 0) {
      computeRoutes();
    }
  }, [selectedNetworkKey, originNode, targetShelter, algorithm, riskWeight, surgeMultiplier, roadCutoff, blockedBridges]);

  const toggleBridgeBlock = (bridgeName: string) => {
    setBlockedBridges((prev) =>
      prev.includes(bridgeName) ? prev.filter((b) => b !== bridgeName) : [...prev, bridgeName]
    );
  };

  // Build Polyline coordinates for shortest and safe paths
  const shortestCoords: [number, number][] = React.useMemo(() => {
    if (!routeResult || !routeResult.shortest_route || !currentNetwork) return [];
    return routeResult.shortest_route
      .map((nodeId) => currentNetwork.nodes[nodeId]?.pos)
      .filter(Boolean) as [number, number][];
  }, [routeResult, currentNetwork]);

  const safeCoords: [number, number][] = React.useMemo(() => {
    if (!routeResult || !routeResult.safe_route || !currentNetwork) return [];
    return routeResult.safe_route
      .map((nodeId) => currentNetwork.nodes[nodeId]?.pos)
      .filter(Boolean) as [number, number][];
  }, [routeResult, currentNetwork]);

  // Export turn-by-turn to CSV
  const handleExportCSV = () => {
    if (!routeResult || !routeResult.safe_stats?.segments) return;
    const rows = routeResult.safe_stats.segments.map((seg) => ({
      Step: seg.step,
      From: seg.from_node,
      To: seg.to_node,
      Road: seg.road_name,
      Distance_KM: seg.distance_km,
      Hazard_Level: (seg.hazard_level * 100).toFixed(0) + '%',
      Is_Bridge: seg.is_bridge ? 'YES' : 'NO',
      Status: seg.status,
    }));
    downloadCSV(`safe_evacuation_route_${selectedNetworkKey}.csv`, rows);
  };

  const handleExportJSON = () => {
    if (!routeResult) return;
    downloadJSON(`evacuation_plan_${selectedNetworkKey}.json`, routeResult);
  };

  if (loadingNetworks) {
    return (
      <div className="flex h-96 items-center justify-center">
        <LoadingSpinner text="Loading geographic evacuation networks..." />
      </div>
    );
  }

  const bridgesInNetwork = currentNetwork
    ? currentNetwork.edges.filter((e) => e.is_bridge)
    : [];

  return (
    <div className="space-y-6">
      {/* Top Banner */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 bg-white p-6 rounded-2xl border border-[#E3EAF0] shadow-sm">
        <div>
          <div className="flex items-center gap-3 mb-1">
            <span className="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold bg-[#EDF5FA] text-[#26648E] border border-[#CBD5E1]">
              Graph Route Optimization
            </span>
            <span className="inline-flex items-center gap-1.5 text-xs text-amber-700 bg-amber-50 px-2.5 py-0.5 rounded-full border border-amber-200 font-semibold">
              <Zap className="w-3 h-3 text-amber-600" />
              Multi-Objective Cost Engine
            </span>
          </div>
          <h1 className="text-2xl font-bold text-[#263746]">
            Smart Evacuation Route Studio
          </h1>
          <p className="text-sm text-[#667789] mt-1">
            Compute risk-aware civilian evacuation paths balancing travel distance against hydrodynamic flood hazard using NetworkX Dijkstra & A* algorithms.
          </p>
        </div>

        <div className="flex items-center gap-3">
          <button
            onClick={handleExportCSV}
            disabled={!routeResult}
            className="inline-flex items-center gap-2 px-3.5 py-2.5 bg-white border border-[#CBD5E1] hover:border-[#4F8FC0] text-[#26648E] rounded-xl text-xs font-semibold shadow-xs"
          >
            <Download className="w-3.5 h-3.5 text-[#4F8FC0]" />
            Export Dispatch CSV
          </button>
          <button
            onClick={handleExportJSON}
            disabled={!routeResult}
            className="inline-flex items-center gap-2 px-3.5 py-2.5 bg-[#26648E] hover:bg-[#1E5276] text-white rounded-xl text-xs font-semibold shadow-xs"
          >
            <Download className="w-3.5 h-3.5" />
            Export Plan JSON
          </button>
        </div>
      </div>

      {/* Main Studio Grid */}
      <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
        {/* Left Column: Route Parameters & Controls */}
        <div className="lg:col-span-1 bg-white p-5 rounded-2xl border border-[#E3EAF0] shadow-sm space-y-5">
          <div className="flex items-center justify-between pb-3 border-b border-[#E3EAF0]">
            <div className="flex items-center gap-2 text-sm font-bold text-[#263746]">
              <Sliders className="w-4 h-4 text-[#26648E]" />
              Route Configuration
            </div>
            {computing && <LoadingSpinner size="sm" />}
          </div>

          {/* Network Selector */}
          <div>
            <label className="block text-xs font-bold text-[#263746] uppercase tracking-wider mb-1.5">
              Evacuation Corridor
            </label>
            <select
              value={selectedNetworkKey}
              onChange={(e) => handleNetworkChange(e.target.value)}
              className="w-full px-3 py-2 text-sm bg-[#F7FAFC] border border-[#CBD5E1] rounded-xl text-[#263746] focus:border-[#4F8FC0] outline-hidden font-medium"
            >
              {networks.map((net) => (
                <option key={net.key} value={net.key}>
                  {net.name}
                </option>
              ))}
            </select>
            <p className="text-[11px] text-[#667789] mt-1">{currentNetwork?.description}</p>
          </div>

          {/* Origin Node */}
          <div>
            <label className="block text-xs font-bold text-[#263746] uppercase tracking-wider mb-1.5">
              Origin (Evacuation Zone)
            </label>
            <select
              value={originNode}
              onChange={(e) => setOriginNode(e.target.value)}
              className="w-full px-3 py-2 text-sm bg-[#F7FAFC] border border-[#CBD5E1] rounded-xl text-[#263746] focus:border-[#4F8FC0] outline-hidden"
            >
              {currentNetwork &&
                Object.values(currentNetwork.nodes).map((node) => (
                  <option key={node.id} value={node.id}>
                    {node.name} ({node.type}) - Elev {node.elevation}m
                  </option>
                ))}
            </select>
          </div>

          {/* Destination Shelter */}
          <div>
            <label className="block text-xs font-bold text-[#263746] uppercase tracking-wider mb-1.5">
              Destination Shelter
            </label>
            <select
              value={targetShelter}
              onChange={(e) => setTargetShelter(e.target.value)}
              className="w-full px-3 py-2 text-sm bg-[#F7FAFC] border border-[#CBD5E1] rounded-xl text-[#263746] focus:border-[#4F8FC0] outline-hidden"
            >
              <option value="">Any Accessible Safe Shelter</option>
              {currentNetwork &&
                Object.values(currentNetwork.nodes)
                  .filter((n) => n.type === 'shelter')
                  .map((shelter) => (
                    <option key={shelter.id} value={shelter.id}>
                      {shelter.name} (Beds: {shelter.available_beds}/{shelter.capacity})
                    </option>
                  ))}
            </select>
          </div>

          {/* Risk Weight Slider (Lambda) */}
          <div className="pt-2 border-t border-[#E3EAF0]">
            <div className="flex justify-between items-center text-xs font-bold text-[#263746] mb-1">
              <span>Risk vs Distance Weight (λ)</span>
              <span className="text-[#26648E] font-bold">{(riskWeight * 100).toFixed(0)}% Risk</span>
            </div>
            <input
              type="range"
              min="0.0"
              max="1.0"
              step="0.05"
              value={riskWeight}
              onChange={(e) => setRiskWeight(parseFloat(e.target.value))}
              className="w-full accent-[#26648E] cursor-pointer"
            />
            <div className="flex justify-between text-[10px] text-[#667789] mt-1">
              <span>0% (Shortest Path)</span>
              <span>50% (Balanced)</span>
              <span>100% (Safest)</span>
            </div>
          </div>

          {/* Surge Multiplier */}
          <div>
            <div className="flex justify-between items-center text-xs font-bold text-[#263746] mb-1">
              <span>Flood Surge Multiplier</span>
              <span className="text-amber-700 font-bold">{surgeMultiplier.toFixed(1)}x</span>
            </div>
            <input
              type="range"
              min="1.0"
              max="2.5"
              step="0.1"
              value={surgeMultiplier}
              onChange={(e) => setSurgeMultiplier(parseFloat(e.target.value))}
              className="w-full accent-amber-600 cursor-pointer"
            />
            <div className="flex justify-between text-[10px] text-[#667789] mt-1">
              <span>1.0x (Normal)</span>
              <span>1.8x (Monsoon)</span>
              <span>2.5x (Peak Flash)</span>
            </div>
          </div>

          {/* Road Cutoff */}
          <div>
            <div className="flex justify-between items-center text-xs font-bold text-[#263746] mb-1">
              <span>Impassable Cutoff</span>
              <span className="text-red-700 font-bold">{(roadCutoff * 100).toFixed(0)}%</span>
            </div>
            <input
              type="range"
              min="0.6"
              max="0.99"
              step="0.05"
              value={roadCutoff}
              onChange={(e) => setRoadCutoff(parseFloat(e.target.value))}
              className="w-full accent-red-600 cursor-pointer"
            />
            <p className="text-[10px] text-[#667789] mt-1">
              Roads exceeding this hazard level are automatically closed by civil defense.
            </p>
          </div>

          {/* Bridge Closures Toggle */}
          {bridgesInNetwork.length > 0 && (
            <div className="pt-2 border-t border-[#E3EAF0]">
              <label className="block text-xs font-bold text-[#263746] uppercase tracking-wider mb-2">
                Simulate Bridge Inundations
              </label>
              <div className="space-y-1.5">
                {bridgesInNetwork.map((bridge) => {
                  const isBlocked = blockedBridges.includes(bridge.road_name);
                  return (
                    <label
                      key={bridge.road_name}
                      className="flex items-center gap-2 text-xs text-[#263746] cursor-pointer hover:text-[#26648E]"
                    >
                      <input
                        type="checkbox"
                        checked={isBlocked}
                        onChange={() => toggleBridgeBlock(bridge.road_name)}
                        className="rounded-sm text-red-600 focus:ring-red-500 accent-red-600"
                      />
                      <span className={isBlocked ? 'line-through text-red-600 font-medium' : ''}>
                        {bridge.road_name}
                      </span>
                    </label>
                  );
                })}
              </div>
            </div>
          )}

          {/* Algorithm Toggle */}
          <div className="pt-2 border-t border-[#E3EAF0]">
            <label className="block text-xs font-bold text-[#263746] uppercase tracking-wider mb-1.5">
              Optimization Algorithm
            </label>
            <div className="grid grid-cols-2 gap-2">
              <button
                type="button"
                onClick={() => setAlgorithm('dijkstra')}
                className={`py-2 text-xs font-bold rounded-xl border transition-all ${
                  algorithm === 'dijkstra'
                    ? 'bg-[#26648E] text-white border-[#26648E]'
                    : 'bg-[#F7FAFC] text-[#667789] border-[#CBD5E1]'
                }`}
              >
                Dijkstra's Exact
              </button>
              <button
                type="button"
                onClick={() => setAlgorithm('astar')}
                className={`py-2 text-xs font-bold rounded-xl border transition-all ${
                  algorithm === 'astar'
                    ? 'bg-[#26648E] text-white border-[#26648E]'
                    : 'bg-[#F7FAFC] text-[#667789] border-[#CBD5E1]'
                }`}
              >
                A* Haversine
              </button>
            </div>
          </div>
        </div>

        {/* Center & Right Column: Map & Route Comparison */}
        <div className="lg:col-span-3 space-y-5">
          {/* Leaflet Network Visualization */}
          <div className="relative bg-white rounded-2xl border border-[#E3EAF0] shadow-sm overflow-hidden h-[500px]">
            {currentNetwork && (
              <MapContainer
                center={currentNetwork.center}
                zoom={currentNetwork.zoom}
                scrollWheelZoom={true}
                className="w-full h-full"
              >
                <ChangeMapView center={currentNetwork.center} zoom={currentNetwork.zoom} />
                
                {/* OpenStreetMap standard basemap - 100% free, reliable, no API key required */}
                <TileLayer
                  attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                  url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                  maxZoom={19}
                />

                {/* Base Road Network (Translucent Gray lines) */}
                {currentNetwork.edges.map((edge, idx) => {
                  const uNode = currentNetwork.nodes[edge.u];
                  const vNode = currentNetwork.nodes[edge.v];
                  if (!uNode || !vNode) return null;
                  const isBridge = edge.is_bridge;
                  const isBlocked = blockedBridges.includes(edge.road_name);

                  return (
                    <Polyline
                      key={`edge-${idx}`}
                      positions={[uNode.pos, vNode.pos]}
                      pathOptions={{
                        color: isBlocked ? '#EF4444' : isBridge ? '#0284C7' : '#94A3B8',
                        weight: isBridge ? 4 : 2,
                        dashArray: isBlocked ? '4, 4' : undefined,
                        opacity: 0.5,
                      }}
                    />
                  );
                })}

                {/* Hazard Inundation Zones (Translucent amber/red circles) */}
                {currentNetwork.hazard_zones.map((hz, idx) => (
                  <Circle
                    key={`hazard-${idx}`}
                    center={hz.pos}
                    radius={hz.radius}
                    pathOptions={{
                      color: hz.hazard === 'High Inundation' ? '#EF4444' : '#F59E0B',
                      fillColor: hz.hazard === 'High Inundation' ? '#EF4444' : '#F59E0B',
                      fillOpacity: 0.22,
                      weight: 1.5,
                    }}
                  >
                    <Popup>
                      <div className="p-2 text-xs">
                        <strong className="text-red-700">{hz.name}</strong>
                        <div>Hazard Class: {hz.hazard}</div>
                        <div>Surge Radius: {hz.radius}m</div>
                      </div>
                    </Popup>
                  </Circle>
                ))}

                {/* Shortest Route (Amber Dashed Line) */}
                {shortestCoords.length > 1 && (
                  <Polyline
                    positions={shortestCoords}
                    pathOptions={{
                      color: '#F59E0B',
                      weight: 4,
                      dashArray: '8, 8',
                      opacity: 0.9,
                    }}
                  />
                )}

                {/* Safe Risk-Aware Route (Ocean Blue Solid Line) */}
                {safeCoords.length > 1 && (
                  <Polyline
                    positions={safeCoords}
                    pathOptions={{
                      color: SEASIDE_COLORS.ocean,
                      weight: 6,
                      opacity: 0.95,
                    }}
                  />
                )}

                {/* Nodes Markers */}
                {Object.values(currentNetwork.nodes).map((node) => {
                  const isOrigin = node.id === originNode;
                  const isDestination = node.id === (routeResult?.target_shelter || targetShelter);

                  return (
                    <Marker
                      key={node.id}
                      position={node.pos}
                      icon={createNodeIcon(node.type, isOrigin || isDestination)}
                    >
                      <Popup>
                        <div className="p-2.5 max-w-[200px] text-xs">
                          <div className="font-bold text-[#263746] text-sm mb-1">{node.name}</div>
                          <div className="text-[#667789] space-y-0.5">
                            <div>Role: <strong className="capitalize text-[#263746]">{node.type}</strong></div>
                            <div>Elevation: {node.elevation}m ASL</div>
                            {node.available_beds && (
                              <div className="text-emerald-700 font-bold">
                                Available Beds: {node.available_beds} / {node.capacity}
                              </div>
                            )}
                            {node.facilities && (
                              <div className="text-[10px] text-[#667789]">Facilities: {node.facilities}</div>
                            )}
                          </div>
                        </div>
                      </Popup>
                    </Marker>
                  );
                })}
              </MapContainer>
            )}

            {/* Float Legend inside Map */}
            <div className="absolute bottom-4 left-4 z-40 bg-white/95 backdrop-blur-md p-3 rounded-xl border border-[#CBD5E1] shadow-md text-xs space-y-1.5 text-[#263746]">
              <div className="font-bold uppercase tracking-wider text-[10px] text-[#667789]">Route Symbology</div>
              <div className="flex items-center gap-2">
                <span className="w-5 h-1.5 rounded-full bg-[#26648E]"></span>
                <span className="font-semibold text-[#26648E]">Risk-Aware Safe Path</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-5 h-1 border-t-2 border-dashed border-[#F59E0B]"></span>
                <span className="font-semibold text-amber-700">Shortest Distance Path</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-3.5 h-3.5 rounded-full bg-emerald-500 text-white flex items-center justify-center text-[9px] font-bold">S</span>
                <span>Designated Shelter</span>
              </div>
              <div className="flex items-center gap-2">
                <span className="w-3.5 h-3.5 rounded-full bg-[#26648E] text-white flex items-center justify-center text-[9px] font-bold">O</span>
                <span>Evacuation Zone</span>
              </div>
            </div>
          </div>

          {/* Dual Route Comparison Cards */}
          {routeResult && routeResult.has_valid_routes && (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {/* Shortest Route Card */}
              <div className="bg-white p-5 rounded-2xl border border-amber-200 bg-amber-50/20 shadow-sm relative overflow-hidden">
                <div className="flex items-center justify-between pb-3 border-b border-amber-200/60 mb-3">
                  <div className="flex items-center gap-2">
                    <Route className="w-4 h-4 text-amber-600" />
                    <h3 className="font-bold text-sm text-[#263746]">Unweighted Shortest Path</h3>
                  </div>
                  <span className="text-xs px-2 py-0.5 rounded-full bg-amber-100 text-amber-800 font-bold">
                    Distance Priority
                  </span>
                </div>

                <div className="grid grid-cols-2 gap-3 text-xs">
                  <div>
                    <span className="text-[#667789]">Total Distance:</span>
                    <div className="text-lg font-bold text-[#263746]">
                      {formatNumber(routeResult.shortest_stats.total_distance_km, 2)} km
                    </div>
                  </div>
                  <div>
                    <span className="text-[#667789]">Cumulative Risk:</span>
                    <div className="text-lg font-bold text-red-600">
                      {formatNumber(routeResult.shortest_stats.cumulative_risk_cost, 2)} pts
                    </div>
                  </div>
                  <div>
                    <span className="text-[#667789]">Peak Hazard Exposure:</span>
                    <div className="text-base font-bold text-red-700">
                      {(routeResult.shortest_stats.max_hazard_exposure * 100).toFixed(0)}%
                    </div>
                  </div>
                  <div>
                    <span className="text-[#667789]">Submerged Road Traversed:</span>
                    <div className="text-base font-bold text-amber-700">
                      {formatNumber(routeResult.shortest_stats.flooded_segments_km, 1)} km
                    </div>
                  </div>
                </div>

                <div className="mt-3 pt-3 border-t border-amber-200/50 text-[11px] text-amber-800 font-medium">
                  Route Path: {routeResult.shortest_route.join(' → ')}
                </div>
              </div>

              {/* Safe Route Card */}
              <div className="bg-white p-5 rounded-2xl border border-[#4F8FC0] bg-[#EDF5FA]/40 shadow-sm relative overflow-hidden">
                <div className="flex items-center justify-between pb-3 border-b border-[#CBD5E1] mb-3">
                  <div className="flex items-center gap-2">
                    <ShieldCheck className="w-5 h-5 text-[#26648E]" />
                    <h3 className="font-bold text-sm text-[#263746]">Risk-Aware Safe Route</h3>
                  </div>
                  <span className="text-xs px-2.5 py-0.5 rounded-full bg-[#26648E] text-white font-bold">
                    {formatPercent(routeResult.hazard_reduction_pct, 0)} Hazard Reduced
                  </span>
                </div>

                <div className="grid grid-cols-2 gap-3 text-xs">
                  <div>
                    <span className="text-[#667789]">Total Distance:</span>
                    <div className="text-lg font-bold text-[#26648E]">
                      {formatNumber(routeResult.safe_stats.total_distance_km, 2)} km
                      <span className="text-[11px] font-normal text-[#667789] ml-1">
                        (+{formatNumber(routeResult.detour_distance_km, 2)} km detour)
                      </span>
                    </div>
                  </div>
                  <div>
                    <span className="text-[#667789]">Cumulative Risk:</span>
                    <div className="text-lg font-bold text-emerald-700">
                      {formatNumber(routeResult.safe_stats.cumulative_risk_cost, 2)} pts
                    </div>
                  </div>
                  <div>
                    <span className="text-[#667789]">Peak Hazard Exposure:</span>
                    <div className="text-base font-bold text-emerald-700">
                      {(routeResult.safe_stats.max_hazard_exposure * 100).toFixed(0)}%
                    </div>
                  </div>
                  <div>
                    <span className="text-[#667789]">Est. Evacuation Time:</span>
                    <div className="text-base font-bold text-[#263746]">
                      {formatNumber(routeResult.safe_stats.estimated_time_mins, 0)} mins
                    </div>
                  </div>
                </div>

                <div className="mt-3 pt-3 border-t border-[#CBD5E1] text-[11px] text-[#26648E] font-medium">
                  Safe Route: {routeResult.safe_route.join(' → ')}
                </div>
              </div>
            </div>
          )}

          {/* Turn-by-Turn Dispatch Instructions Table */}
          {routeResult && routeResult.safe_stats && (
            <div className="bg-white p-5 rounded-2xl border border-[#E3EAF0] shadow-sm">
              <div className="flex items-center justify-between pb-3 border-b border-[#E3EAF0] mb-4">
                <div className="flex items-center gap-2">
                  <Navigation className="w-4 h-4 text-[#26648E]" />
                  <h3 className="font-bold text-sm text-[#263746]">Turn-by-Turn Field Dispatch Directives</h3>
                </div>
                <span className="text-xs text-[#667789]">
                  {routeResult.safe_stats.segments.length} sequential highway legs
                </span>
              </div>

              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs text-[#263746]">
                  <thead className="bg-[#F7FAFC] text-[#667789] uppercase tracking-wider font-semibold border-y border-[#E3EAF0]">
                    <tr>
                      <th className="py-2.5 px-3">Step</th>
                      <th className="py-2.5 px-3">Segment Corridor</th>
                      <th className="py-2.5 px-3">Highway Name</th>
                      <th className="py-2.5 px-3 text-right">Distance</th>
                      <th className="py-2.5 px-3 text-center">Hazard Index</th>
                      <th className="py-2.5 px-3 text-right">Status</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-[#E3EAF0]">
                    {routeResult.safe_stats.segments.map((seg) => (
                      <tr key={seg.step} className="hover:bg-[#F7FAFC]/80 transition-colors">
                        <td className="py-2.5 px-3 font-bold text-[#26648E]">#{seg.step}</td>
                        <td className="py-2.5 px-3 font-semibold">
                          {seg.from_node} <ArrowRight className="inline w-3 h-3 text-[#667789]" /> {seg.to_node}
                        </td>
                        <td className="py-2.5 px-3 text-[#667789]">
                          {seg.road_name} {seg.is_bridge && <span className="text-sky-700 font-medium">(Bridge)</span>}
                        </td>
                        <td className="py-2.5 px-3 text-right font-medium">{seg.distance_km} km</td>
                        <td className="py-2.5 px-3 text-center">
                          <span
                            className={`inline-block px-2 py-0.5 rounded-full text-[10px] font-bold ${
                              seg.hazard_level > 0.6
                                ? 'bg-red-100 text-red-800'
                                : seg.hazard_level > 0.3
                                ? 'bg-amber-100 text-amber-800'
                                : 'bg-emerald-100 text-emerald-800'
                            }`}
                          >
                            {(seg.hazard_level * 100).toFixed(0)}%
                          </span>
                        </td>
                        <td className="py-2.5 px-3 text-right font-semibold text-emerald-700">
                          {seg.status}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* Safety & Demonstration Disclaimer */}
          <div className="bg-[#FFF9EE] p-4 rounded-xl border border-[#FFE3B3] flex items-start gap-3">
            <Info className="w-5 h-5 text-amber-700 shrink-0 mt-0.5" />
            <div className="text-xs text-[#263746] space-y-1">
              <p className="font-bold text-amber-900">Civilian Evacuation Demonstration Notice</p>
              <p className="text-[#667789] leading-relaxed">
                This routing engine utilizes a synthetic geometric road network model designed specifically for emergency evacuation algorithmic evaluation. 
                In actual flood emergencies, all movements must strictly comply with official evacuation orders from the 
                <strong> National Disaster Response Force (NDRF)</strong> and State Disaster Management Authorities (SDMA).
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default EvacuationPage;
