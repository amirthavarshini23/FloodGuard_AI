import React, { useState, useEffect } from 'react';
import { Outlet } from 'react-router-dom';
import { Sidebar } from './Sidebar';
import { Header } from './Header';
import { HealthStatus } from '../../types';
import { floodApi } from '../../services/floodApi';

export const MainLayout: React.FC = () => {
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [health, setHealth] = useState<HealthStatus | null>(null);

  const fetchHealth = () => {
    floodApi.getHealth().then(setHealth).catch((err) => {
      console.warn('Backend offline or health unreachable:', err);
    });
  };

  useEffect(() => {
    fetchHealth();
    const timer = setInterval(fetchHealth, 30000); // 30s heartbeat
    return () => clearInterval(timer);
  }, []);

  return (
    <div className="min-h-screen bg-[#F7FAFC] flex flex-col font-sans">
      <Sidebar
        health={health}
        isOpen={sidebarOpen}
        onToggle={() => setSidebarOpen(!sidebarOpen)}
      />
      <Header
        health={health}
        onRefreshHealth={fetchHealth}
        sidebarOpen={sidebarOpen}
      />
      <main
        className={`flex-1 transition-all duration-300 pt-20 pb-12 px-6 lg:px-8 ${
          sidebarOpen ? 'ml-64' : 'ml-20'
        }`}
      >
        <div className="w-full max-w-[1600px] mx-auto">
          <Outlet />
        </div>
      </main>
    </div>
  );
};

export default MainLayout;

