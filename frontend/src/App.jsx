/**
 * Main App component - Network Monitor Dashboard.
 */

import React, { useState, useEffect } from 'react';
import DeviceTable from './components/DeviceTable';
import DeviceDetailPanel from './components/DeviceDetailPanel';
import EventsTimeline from './components/EventsTimeline';
import { AlertsContainer } from './components/AlertToast';
import { deviceAPI, eventsAPI, alertsAPI } from './services/api';

export default function App() {
  const [devices, setDevices] = useState([]);
  const [events, setEvents] = useState([]);
  const [alerts, setAlerts] = useState([]);
  const [selectedDevice, setSelectedDevice] = useState(null);
  const [loading, setLoading] = useState(true);
  const [eventsLoading, setEventsLoading] = useState(true);
  const [scanning, setScanning] = useState(false);
  const [darkMode, setDarkMode] = useState(true); // Always dark mode by default

  // Load data on mount and set up polling
  useEffect(() => {
    loadData();

    // Poll every 10 seconds
    const interval = setInterval(() => {
      loadData();
    }, 10000);

    return () => clearInterval(interval);
  }, []);

  // Apply dark mode class to HTML element
  useEffect(() => {
    if (darkMode) {
      document.documentElement.classList.add('dark');
    } else {
      document.documentElement.classList.remove('dark');
    }
  }, [darkMode]);

  const loadData = async () => {
    try {
      // Load devices
      const devicesData = await deviceAPI.getDevices();
      setDevices(devicesData.devices);

      // Load events
      setEventsLoading(true);
      const eventsData = await eventsAPI.getEvents(50);
      setEvents(eventsData.events);
      setEventsLoading(false);

      // Load unacknowledged alerts
      const alertsData = await alertsAPI.getAlerts(false, 10);
      setAlerts(alertsData.alerts);

      setLoading(false);
    } catch (error) {
      console.error('Failed to load data:', error);
      setLoading(false);
      setEventsLoading(false);
    }
  };

  const handleScanNetwork = async () => {
    try {
      setScanning(true);
      await deviceAPI.triggerScan();
      // Wait a moment then reload
      setTimeout(() => {
        loadData();
        setScanning(false);
      }, 2000);
    } catch (error) {
      console.error('Scan failed:', error);
      setScanning(false);
    }
  };

  const handleDeviceClick = (device) => {
    setSelectedDevice(device);
  };

  const handleCloseDevicePanel = () => {
    setSelectedDevice(null);
  };

  const handleCloseAlert = (alertId) => {
    setAlerts((prev) => prev.filter((a) => a.id !== alertId));
  };

  const handleAcknowledgeAlert = async (alertId) => {
    try {
      await alertsAPI.acknowledgeAlert(alertId);
      setAlerts((prev) => prev.filter((a) => a.id !== alertId));
    } catch (error) {
      console.error('Failed to acknowledge alert:', error);
    }
  };

  const onlineCount = devices.filter((d) => d.is_online).length;
  const highRiskCount = devices.filter((d) => d.risk_level === 'HIGH').length;

  return (
    <div className="min-h-screen bg-slate-900">
      {/* Header */}
      <header className="bg-slate-800 border-b border-slate-700 shadow-lg">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-slate-100">
                Network Monitor Dashboard
              </h1>
              <p className="mt-1 text-sm text-slate-400">
                Real-time network device discovery and monitoring
              </p>
            </div>
            <button
              onClick={handleScanNetwork}
              disabled={scanning}
              className="bg-blue-600 hover:bg-blue-700 disabled:bg-blue-800 disabled:cursor-not-allowed text-white px-6 py-3 rounded-lg font-semibold shadow-lg transition-all hover:scale-105 disabled:hover:scale-100 flex items-center space-x-2"
            >
              {scanning ? (
                <>
                  <svg
                    className="animate-spin h-5 w-5"
                    fill="none"
                    viewBox="0 0 24 24"
                  >
                    <circle
                      className="opacity-25"
                      cx="12"
                      cy="12"
                      r="10"
                      stroke="currentColor"
                      strokeWidth="4"
                    />
                    <path
                      className="opacity-75"
                      fill="currentColor"
                      d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"
                    />
                  </svg>
                  <span>Scanning...</span>
                </>
              ) : (
                <>
                  <svg
                    className="w-5 h-5"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
                    />
                  </svg>
                  <span>Scan Network</span>
                </>
              )}
            </button>
          </div>

          {/* Stats */}
          <div className="mt-6 grid grid-cols-1 md:grid-cols-4 gap-4">
            <StatCard
              label="Total Devices"
              value={devices.length}
              icon={
                <svg
                  className="w-6 h-6"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z"
                  />
                </svg>
              }
              color="blue"
            />
            <StatCard
              label="Online"
              value={onlineCount}
              icon={
                <svg
                  className="w-6 h-6"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z"
                  />
                </svg>
              }
              color="green"
            />
            <StatCard
              label="Offline"
              value={devices.length - onlineCount}
              icon={
                <svg
                  className="w-6 h-6"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M10 14l2-2m0 0l2-2m-2 2l-2-2m2 2l2 2m7-2a9 9 0 11-18 0 9 9 0 0118 0z"
                  />
                </svg>
              }
              color="slate"
            />
            <StatCard
              label="High Risk"
              value={highRiskCount}
              icon={
                <svg
                  className="w-6 h-6"
                  fill="none"
                  stroke="currentColor"
                  viewBox="0 0 24 24"
                >
                  <path
                    strokeLinecap="round"
                    strokeLinejoin="round"
                    strokeWidth={2}
                    d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
                  />
                </svg>
              }
              color="red"
              pulse={highRiskCount > 0}
            />
          </div>
        </div>
      </header>

      {/* Main Content */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {loading ? (
          <div className="text-center py-12">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-b-2 border-blue-500" />
            <p className="mt-4 text-slate-400">Loading network data...</p>
          </div>
        ) : (
          <div className="space-y-8">
            {/* Devices Table */}
            <section>
              <h2 className="text-2xl font-semibold text-slate-100 mb-4">
                Network Devices
              </h2>
              <DeviceTable devices={devices} onDeviceClick={handleDeviceClick} />
            </section>

            {/* Events Timeline */}
            <section>
              <EventsTimeline events={events} loading={eventsLoading} />
            </section>
          </div>
        )}
      </main>

      {/* Device Detail Panel */}
      {selectedDevice && (
        <DeviceDetailPanel device={selectedDevice} onClose={handleCloseDevicePanel} />
      )}

      {/* Alert Toasts */}
      <AlertsContainer
        alerts={alerts}
        onClose={handleCloseAlert}
        onAcknowledge={handleAcknowledgeAlert}
      />

      {/* Footer */}
      <footer className="bg-slate-800 border-t border-slate-700 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <p className="text-center text-sm text-slate-400">
            Network Monitor Dashboard - Self-hosted network monitoring
          </p>
        </div>
      </footer>
    </div>
  );
}

function StatCard({ label, value, icon, color = 'blue', pulse = false }) {
  const colorClasses = {
    blue: 'bg-blue-500/20 border-blue-500/50 text-blue-400',
    green: 'bg-green-500/20 border-green-500/50 text-green-400',
    red: 'bg-red-500/20 border-red-500/50 text-red-400',
    slate: 'bg-slate-500/20 border-slate-500/50 text-slate-400',
  };

  return (
    <div
      className={`rounded-lg border p-4 ${colorClasses[color]} ${
        pulse ? 'animate-pulse' : ''
      }`}
    >
      <div className="flex items-center justify-between">
        <div>
          <p className="text-sm font-medium text-slate-300">{label}</p>
          <p className="mt-1 text-3xl font-bold">{value}</p>
        </div>
        <div className="opacity-75">{icon}</div>
      </div>
    </div>
  );
}
