import React from 'react';
import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import MainLayout from './components/layout/MainLayout';
import DashboardPage from './pages/DashboardPage';
import PredictPage from './pages/PredictPage';
import MapPage from './pages/MapPage';
import EvacuationPage from './pages/EvacuationPage';
import SimulatorPage from './pages/SimulatorPage';
import IncidentsPage from './pages/IncidentsPage';
import DataExplorerPage from './pages/DataExplorerPage';
import ModelPerformancePage from './pages/ModelPerformancePage';
import MethodologyPage from './pages/MethodologyPage';
import TamilNaduForecastPage from './pages/TamilNaduForecastPage';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route element={<MainLayout />}>
          <Route index element={<Navigate to="/dashboard" replace />} />
          <Route path="/dashboard" element={<DashboardPage />} />
          <Route path="/predict" element={<PredictPage />} />
          <Route path="/map" element={<MapPage />} />
          <Route path="/evacuation" element={<EvacuationPage />} />
          <Route path="/simulator" element={<SimulatorPage />} />
          <Route path="/incidents" element={<IncidentsPage />} />
          <Route path="/data" element={<DataExplorerPage />} />
          <Route path="/models" element={<ModelPerformancePage />} />
          <Route path="/telemetry" element={<TamilNaduForecastPage />} />
          <Route path="/methodology" element={<MethodologyPage />} />
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;
