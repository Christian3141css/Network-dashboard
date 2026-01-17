/**
 * DeviceTable component - displays all network devices in a table.
 */

import React from 'react';
import { formatDistanceToNow } from '../utils/dateUtils';

const getRiskColor = (score) => {
  if (score >= 70) return 'text-red-500';
  if (score >= 40) return 'text-yellow-500';
  return 'text-green-500';
};

const getRiskBgColor = (score) => {
  if (score >= 70) return 'bg-red-500/20 border-red-500/50';
  if (score >= 40) return 'bg-yellow-500/20 border-yellow-500/50';
  return 'bg-green-500/20 border-green-500/50';
};

export default function DeviceTable({ devices, onDeviceClick }) {
  if (!devices || devices.length === 0) {
    return (
      <div className="bg-slate-800 rounded-lg p-8 text-center">
        <p className="text-slate-400">No devices found. Click "Scan Network" to discover devices.</p>
      </div>
    );
  }

  return (
    <div className="bg-slate-800 rounded-lg shadow-xl overflow-hidden border border-slate-700">
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead className="bg-slate-700/50 border-b border-slate-600">
            <tr>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-300 uppercase tracking-wider">
                Status
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-300 uppercase tracking-wider">
                Device
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-300 uppercase tracking-wider">
                IP Address
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-300 uppercase tracking-wider">
                MAC Address
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-300 uppercase tracking-wider">
                Vendor
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-300 uppercase tracking-wider">
                Risk
              </th>
              <th className="px-6 py-4 text-left text-xs font-semibold text-slate-300 uppercase tracking-wider">
                Last Seen
              </th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-700">
            {devices.map((device) => (
              <tr
                key={device.id}
                onClick={() => onDeviceClick(device)}
                className="hover:bg-slate-700/50 cursor-pointer transition-colors"
              >
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="flex items-center">
                    <div
                      className={`h-3 w-3 rounded-full ${
                        device.is_online
                          ? 'bg-green-500 animate-pulse'
                          : 'bg-slate-600'
                      }`}
                    />
                  </div>
                </td>
                <td className="px-6 py-4">
                  <div className="text-sm font-medium text-slate-100">
                    {device.hostname || 'Unknown'}
                  </div>
                  {device.device_type && (
                    <div className="text-xs text-slate-400">{device.device_type}</div>
                  )}
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="text-sm text-slate-300 font-mono">
                    {device.ip_address}
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <div className="text-sm text-slate-400 font-mono uppercase">
                    {device.mac_address}
                  </div>
                </td>
                <td className="px-6 py-4">
                  <div className="text-sm text-slate-300 max-w-xs truncate">
                    {device.vendor || 'Unknown'}
                  </div>
                </td>
                <td className="px-6 py-4 whitespace-nowrap">
                  <div
                    className={`inline-flex items-center px-3 py-1 rounded-full text-xs font-semibold border ${getRiskBgColor(
                      device.risk_score
                    )}`}
                  >
                    <span className={getRiskColor(device.risk_score)}>
                      {device.risk_level}
                    </span>
                    <span className="ml-2 text-slate-300">{device.risk_score}</span>
                  </div>
                  {device.risk_score >= 70 && (
                    <div className="mt-1">
                      <span className="inline-block h-2 w-2 bg-red-500 rounded-full animate-pulse" />
                    </div>
                  )}
                </td>
                <td className="px-6 py-4 whitespace-nowrap text-sm text-slate-400">
                  {formatDistanceToNow(device.last_seen)}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
