/**
 * DeviceDetailPanel component - slide-over panel showing device details.
 */

import React, { useEffect, useState } from 'react';
import { eventsAPI } from '../services/api';
import { formatDateTime } from '../utils/dateUtils';

const getRiskColor = (score) => {
  if (score >= 70) return 'text-red-500';
  if (score >= 40) return 'text-yellow-500';
  return 'text-green-500';
};

export default function DeviceDetailPanel({ device, onClose }) {
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (device) {
      loadEvents();
    }
  }, [device]);

  const loadEvents = async () => {
    try {
      setLoading(true);
      const data = await eventsAPI.getDeviceEvents(device.id, 20);
      setEvents(data.events);
    } catch (error) {
      console.error('Failed to load events:', error);
    } finally {
      setLoading(false);
    }
  };

  if (!device) return null;

  return (
    <>
      {/* Overlay */}
      <div
        className="fixed inset-0 bg-black/50 z-40 transition-opacity"
        onClick={onClose}
      />

      {/* Panel */}
      <div className="fixed inset-y-0 right-0 w-full max-w-2xl bg-slate-800 shadow-2xl z-50 overflow-y-auto border-l border-slate-700">
        {/* Header */}
        <div className="sticky top-0 bg-slate-800 border-b border-slate-700 px-6 py-4 flex items-center justify-between">
          <h2 className="text-2xl font-bold text-slate-100">
            {device.hostname || device.ip_address}
          </h2>
          <button
            onClick={onClose}
            className="text-slate-400 hover:text-slate-100 transition-colors p-2 rounded-lg hover:bg-slate-700"
          >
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
                d="M6 18L18 6M6 6l12 12"
              />
            </svg>
          </button>
        </div>

        {/* Content */}
        <div className="p-6 space-y-6">
          {/* Basic Info */}
          <section>
            <h3 className="text-lg font-semibold text-slate-100 mb-4">Basic Information</h3>
            <div className="bg-slate-700/50 rounded-lg p-4 space-y-3">
              <InfoRow label="IP Address" value={device.ip_address} mono />
              <InfoRow label="MAC Address" value={device.mac_address?.toUpperCase()} mono />
              <InfoRow label="Vendor" value={device.vendor || 'Unknown'} />
              <InfoRow label="Hostname" value={device.hostname || 'Unknown'} />
              <InfoRow
                label="Status"
                value={
                  <span
                    className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-semibold ${
                      device.is_online
                        ? 'bg-green-500/20 text-green-400'
                        : 'bg-slate-600/50 text-slate-400'
                    }`}
                  >
                    {device.is_online ? 'Online' : 'Offline'}
                  </span>
                }
              />
              {device.avg_latency && (
                <InfoRow label="Latency" value={`${device.avg_latency.toFixed(2)} ms`} />
              )}
            </div>
          </section>

          {/* Risk Score */}
          <section>
            <h3 className="text-lg font-semibold text-slate-100 mb-4">Risk Assessment</h3>
            <div className="bg-slate-700/50 rounded-lg p-4 space-y-4">
              <div className="flex items-center justify-between">
                <span className="text-slate-300">Risk Score</span>
                <div className="flex items-center space-x-3">
                  <span className={`text-2xl font-bold ${getRiskColor(device.risk_score)}`}>
                    {device.risk_score}
                  </span>
                  <span className="text-slate-400">/</span>
                  <span className="text-slate-500">100</span>
                </div>
              </div>
              <div className="flex items-center justify-between">
                <span className="text-slate-300">Risk Level</span>
                <span
                  className={`px-3 py-1 rounded-full text-sm font-semibold ${getRiskColor(
                    device.risk_score
                  )}`}
                >
                  {device.risk_level}
                </span>
              </div>
              {device.risk_explanation && (
                <div className="pt-3 border-t border-slate-600">
                  <p className="text-sm text-slate-400 leading-relaxed">
                    {device.risk_explanation}
                  </p>
                </div>
              )}
            </div>
          </section>

          {/* Open Ports */}
          {device.open_ports && device.open_ports.length > 0 && (
            <section>
              <h3 className="text-lg font-semibold text-slate-100 mb-4">Open Ports</h3>
              <div className="bg-slate-700/50 rounded-lg p-4">
                <div className="flex flex-wrap gap-2">
                  {device.open_ports.map((port) => (
                    <span
                      key={port}
                      className="px-3 py-1 bg-slate-600 text-slate-100 rounded-md text-sm font-mono"
                    >
                      {port}
                    </span>
                  ))}
                </div>
              </div>
            </section>
          )}

          {/* Bandwidth */}
          <section>
            <h3 className="text-lg font-semibold text-slate-100 mb-4">Bandwidth Usage</h3>
            <div className="bg-slate-700/50 rounded-lg p-4 space-y-3">
              <InfoRow label="RX (Received)" value={formatBytes(device.total_rx_bytes)} />
              <InfoRow label="TX (Transmitted)" value={formatBytes(device.total_tx_bytes)} />
            </div>
          </section>

          {/* Events History */}
          <section>
            <h3 className="text-lg font-semibold text-slate-100 mb-4">Recent Events</h3>
            <div className="bg-slate-700/50 rounded-lg p-4">
              {loading ? (
                <p className="text-slate-400 text-sm">Loading events...</p>
              ) : events.length === 0 ? (
                <p className="text-slate-400 text-sm">No events recorded</p>
              ) : (
                <div className="space-y-3">
                  {events.map((event) => (
                    <div
                      key={event.id}
                      className="flex items-start space-x-3 pb-3 border-b border-slate-600 last:border-0 last:pb-0"
                    >
                      <div className="flex-shrink-0 mt-1">
                        <div
                          className={`h-2 w-2 rounded-full ${getEventColor(
                            event.event_type
                          )}`}
                        />
                      </div>
                      <div className="flex-1 min-w-0">
                        <p className="text-sm text-slate-200">{event.message}</p>
                        <p className="text-xs text-slate-500 mt-1">
                          {formatDateTime(event.timestamp)}
                        </p>
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          </section>

          {/* Timestamps */}
          <section>
            <h3 className="text-lg font-semibold text-slate-100 mb-4">Timestamps</h3>
            <div className="bg-slate-700/50 rounded-lg p-4 space-y-3">
              <InfoRow label="First Seen" value={formatDateTime(device.first_seen)} />
              <InfoRow label="Last Seen" value={formatDateTime(device.last_seen)} />
            </div>
          </section>
        </div>
      </div>
    </>
  );
}

function InfoRow({ label, value, mono = false }) {
  return (
    <div className="flex items-center justify-between">
      <span className="text-slate-400 text-sm">{label}</span>
      <span className={`text-slate-100 text-sm ${mono ? 'font-mono' : ''}`}>
        {value}
      </span>
    </div>
  );
}

function formatBytes(bytes) {
  if (!bytes || bytes === 0) return '0 B';
  const k = 1024;
  const sizes = ['B', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  return `${parseFloat((bytes / Math.pow(k, i)).toFixed(2))} ${sizes[i]}`;
}

function getEventColor(eventType) {
  switch (eventType) {
    case 'discovered':
      return 'bg-blue-500';
    case 'online':
      return 'bg-green-500';
    case 'offline':
      return 'bg-slate-500';
    case 'alert':
      return 'bg-red-500';
    default:
      return 'bg-slate-400';
  }
}
