/**
 * EventsTimeline component - vertical timeline of network events.
 */

import React from 'react';
import { formatDateTime, formatDistanceToNow } from '../utils/dateUtils';

const getEventIcon = (eventType) => {
  switch (eventType) {
    case 'discovered':
      return (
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
            d="M12 6v6m0 0v6m0-6h6m-6 0H6"
          />
        </svg>
      );
    case 'online':
      return (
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
            d="M5 13l4 4L19 7"
          />
        </svg>
      );
    case 'offline':
      return (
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
            d="M6 18L18 6M6 6l12 12"
          />
        </svg>
      );
    case 'alert':
      return (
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
            d="M12 9v2m0 4h.01m-6.938 4h13.856c1.54 0 2.502-1.667 1.732-3L13.732 4c-.77-1.333-2.694-1.333-3.464 0L3.34 16c-.77 1.333.192 3 1.732 3z"
          />
        </svg>
      );
    default:
      return (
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
            d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z"
          />
        </svg>
      );
  }
};

const getEventColor = (eventType) => {
  switch (eventType) {
    case 'discovered':
      return {
        bg: 'bg-blue-500/20',
        border: 'border-blue-500',
        text: 'text-blue-400',
        icon: 'bg-blue-500',
      };
    case 'online':
      return {
        bg: 'bg-green-500/20',
        border: 'border-green-500',
        text: 'text-green-400',
        icon: 'bg-green-500',
      };
    case 'offline':
      return {
        bg: 'bg-slate-500/20',
        border: 'border-slate-500',
        text: 'text-slate-400',
        icon: 'bg-slate-500',
      };
    case 'alert':
      return {
        bg: 'bg-red-500/20',
        border: 'border-red-500',
        text: 'text-red-400',
        icon: 'bg-red-500',
      };
    default:
      return {
        bg: 'bg-slate-500/20',
        border: 'border-slate-500',
        text: 'text-slate-400',
        icon: 'bg-slate-500',
      };
  }
};

export default function EventsTimeline({ events, loading }) {
  if (loading) {
    return (
      <div className="bg-slate-800 rounded-lg p-8 text-center border border-slate-700">
        <p className="text-slate-400">Loading events...</p>
      </div>
    );
  }

  if (!events || events.length === 0) {
    return (
      <div className="bg-slate-800 rounded-lg p-8 text-center border border-slate-700">
        <p className="text-slate-400">No events recorded yet.</p>
      </div>
    );
  }

  return (
    <div className="bg-slate-800 rounded-lg shadow-xl p-6 border border-slate-700">
      <h2 className="text-xl font-semibold text-slate-100 mb-6">Network Events</h2>

      <div className="relative">
        {/* Timeline line */}
        <div className="absolute left-6 top-0 bottom-0 w-0.5 bg-slate-700" />

        {/* Events */}
        <div className="space-y-4">
          {events.map((event, index) => {
            const colors = getEventColor(event.event_type);

            return (
              <div key={event.id} className="relative flex items-start space-x-4">
                {/* Icon */}
                <div
                  className={`relative z-10 flex-shrink-0 flex items-center justify-center w-12 h-12 rounded-full ${colors.icon} shadow-lg`}
                >
                  <div className={colors.text}>{getEventIcon(event.event_type)}</div>
                </div>

                {/* Content */}
                <div
                  className={`flex-1 rounded-lg border ${colors.border} ${colors.bg} p-4 transition-all hover:scale-[1.02]`}
                >
                  <div className="flex items-start justify-between">
                    <div className="flex-1">
                      <p className="text-sm font-medium text-slate-100">
                        {event.message}
                      </p>
                      {event.hostname && (
                        <p className="text-xs text-slate-400 mt-1">
                          {event.hostname} ({event.ip_address})
                        </p>
                      )}
                    </div>
                    <div className="flex flex-col items-end ml-4">
                      <span className="text-xs text-slate-500">
                        {formatDistanceToNow(event.timestamp)}
                      </span>
                    </div>
                  </div>
                  <div className="mt-2 pt-2 border-t border-slate-700/50">
                    <div className="flex items-center justify-between">
                      <span
                        className={`text-xs font-semibold uppercase tracking-wider ${colors.text}`}
                      >
                        {event.event_type}
                      </span>
                      <span className="text-xs text-slate-500 font-mono">
                        {formatDateTime(event.timestamp)}
                      </span>
                    </div>
                  </div>
                </div>
              </div>
            );
          })}
        </div>
      </div>
    </div>
  );
}
