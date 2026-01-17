/**
 * API service for backend communication.
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

/**
 * Fetch wrapper with error handling.
 */
async function fetchAPI(endpoint, options = {}) {
  const url = `${API_BASE_URL}${endpoint}`;

  try {
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.status} ${response.statusText}`);
    }

    return await response.json();
  } catch (error) {
    console.error(`API request failed: ${endpoint}`, error);
    throw error;
  }
}

/**
 * Device API.
 */
export const deviceAPI = {
  /**
   * Get all devices.
   */
  async getDevices() {
    return await fetchAPI('/devices');
  },

  /**
   * Get device by ID.
   */
  async getDevice(deviceId) {
    return await fetchAPI(`/devices/${deviceId}`);
  },

  /**
   * Trigger network scan.
   */
  async triggerScan() {
    return await fetchAPI('/devices/scan', { method: 'POST' });
  },
};

/**
 * Events API.
 */
export const eventsAPI = {
  /**
   * Get all events.
   */
  async getEvents(limit = 100) {
    return await fetchAPI(`/events?limit=${limit}`);
  },

  /**
   * Get events for a specific device.
   */
  async getDeviceEvents(deviceId, limit = 50) {
    return await fetchAPI(`/events/device/${deviceId}?limit=${limit}`);
  },
};

/**
 * Alerts API.
 */
export const alertsAPI = {
  /**
   * Get all alerts.
   */
  async getAlerts(acknowledged = null, limit = 100) {
    const params = new URLSearchParams({ limit });
    if (acknowledged !== null) {
      params.append('acknowledged', acknowledged);
    }
    return await fetchAPI(`/alerts?${params}`);
  },

  /**
   * Acknowledge alert.
   */
  async acknowledgeAlert(alertId) {
    return await fetchAPI(`/alerts/${alertId}/acknowledge`, { method: 'POST' });
  },
};
