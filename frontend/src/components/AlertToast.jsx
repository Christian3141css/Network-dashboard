/**
 * AlertToast component - toast-style notification for alerts.
 */

import React, { useEffect } from 'react';

const getSeverityColor = (severity) => {
  switch (severity) {
    case 'HIGH':
      return {
        bg: 'bg-red-500/90',
        border: 'border-red-600',
        icon: 'text-red-100',
      };
    case 'MEDIUM':
      return {
        bg: 'bg-yellow-500/90',
        border: 'border-yellow-600',
        icon: 'text-yellow-100',
      };
    case 'LOW':
      return {
        bg: 'bg-blue-500/90',
        border: 'border-blue-600',
        icon: 'text-blue-100',
      };
    default:
      return {
        bg: 'bg-slate-500/90',
        border: 'border-slate-600',
        icon: 'text-slate-100',
      };
  }
};

export default function AlertToast({ alert, onClose, onAcknowledge, autoDismiss = true }) {
  const colors = getSeverityColor(alert.severity);

  useEffect(() => {
    if (autoDismiss) {
      const timer = setTimeout(() => {
        onClose();
      }, 8000); // 8 seconds

      return () => clearTimeout(timer);
    }
  }, [autoDismiss, onClose]);

  const handleAcknowledge = () => {
    onAcknowledge(alert.id);
    onClose();
  };

  return (
    <div
      className={`${colors.bg} ${colors.border} border-l-4 rounded-lg shadow-2xl overflow-hidden max-w-md w-full backdrop-blur-sm`}
    >
      <div className="p-4">
        <div className="flex items-start">
          {/* Icon */}
          <div className={`flex-shrink-0 ${colors.icon}`}>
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
          </div>

          {/* Content */}
          <div className="ml-3 flex-1">
            <div className="flex items-center justify-between">
              <p className="text-sm font-bold text-white uppercase tracking-wider">
                {alert.severity} Alert
              </p>
              <span className="text-xs text-white/70">{alert.alert_type}</span>
            </div>
            <p className="mt-1 text-sm text-white/90">{alert.message}</p>
            {alert.hostname && (
              <p className="mt-1 text-xs text-white/70 font-mono">
                {alert.hostname} ({alert.ip_address})
              </p>
            )}

            {/* Actions */}
            <div className="mt-3 flex items-center space-x-3">
              <button
                onClick={handleAcknowledge}
                className="text-xs font-semibold text-white hover:text-white/80 transition-colors"
              >
                Acknowledge
              </button>
              <button
                onClick={onClose}
                className="text-xs font-semibold text-white/70 hover:text-white transition-colors"
              >
                Dismiss
              </button>
            </div>
          </div>

          {/* Close button */}
          <button
            onClick={onClose}
            className="flex-shrink-0 ml-4 text-white/70 hover:text-white transition-colors"
          >
            <svg className="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path
                strokeLinecap="round"
                strokeLinejoin="round"
                strokeWidth={2}
                d="M6 18L18 6M6 6l12 12"
              />
            </svg>
          </button>
        </div>
      </div>
    </div>
  );
}

/**
 * AlertsContainer - container for multiple toast notifications.
 */
export function AlertsContainer({ alerts, onClose, onAcknowledge }) {
  return (
    <div className="fixed top-4 right-4 z-50 space-y-3 max-w-md">
      {alerts.map((alert) => (
        <AlertToast
          key={alert.id}
          alert={alert}
          onClose={() => onClose(alert.id)}
          onAcknowledge={onAcknowledge}
        />
      ))}
    </div>
  );
}
