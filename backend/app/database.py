"""
Database module for network monitoring dashboard.
Uses SQLite for persistent storage.
"""

import sqlite3
from datetime import datetime
from typing import Optional, List, Dict, Any
from contextlib import contextmanager
import json
import os


DATABASE_PATH = os.path.join(os.path.dirname(__file__), "..", "network_monitor.db")


def init_database():
    """Initialize database with required tables."""
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    # Devices table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS devices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ip_address TEXT UNIQUE NOT NULL,
            mac_address TEXT UNIQUE NOT NULL,
            hostname TEXT,
            vendor TEXT,
            first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            last_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            is_online BOOLEAN DEFAULT 1,
            device_type TEXT,
            avg_latency REAL,
            total_rx_bytes INTEGER DEFAULT 0,
            total_tx_bytes INTEGER DEFAULT 0,
            risk_score INTEGER DEFAULT 0,
            risk_level TEXT DEFAULT 'LOW',
            risk_explanation TEXT,
            open_ports TEXT
        )
    """)

    # Events table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id INTEGER NOT NULL,
            event_type TEXT NOT NULL,
            message TEXT NOT NULL,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (device_id) REFERENCES devices(id)
        )
    """)

    # Alerts table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            device_id INTEGER NOT NULL,
            alert_type TEXT NOT NULL,
            message TEXT NOT NULL,
            severity TEXT DEFAULT 'MEDIUM',
            acknowledged BOOLEAN DEFAULT 0,
            timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (device_id) REFERENCES devices(id)
        )
    """)

    conn.commit()
    conn.close()


@contextmanager
def get_db():
    """Context manager for database connections."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
    finally:
        conn.close()


class DeviceDB:
    """Database operations for devices."""

    @staticmethod
    def upsert_device(device_data: Dict[str, Any]) -> int:
        """Insert or update device. Returns device ID."""
        with get_db() as conn:
            cursor = conn.cursor()

            # Check if device exists by MAC address
            cursor.execute("SELECT id FROM devices WHERE mac_address = ?", (device_data["mac_address"],))
            existing = cursor.fetchone()

            if existing:
                # Update existing device
                device_id = existing["id"]
                cursor.execute("""
                    UPDATE devices
                    SET ip_address = ?, hostname = ?, vendor = ?, last_seen = ?,
                        is_online = ?, device_type = ?, avg_latency = ?,
                        total_rx_bytes = ?, total_tx_bytes = ?,
                        risk_score = ?, risk_level = ?, risk_explanation = ?,
                        open_ports = ?
                    WHERE id = ?
                """, (
                    device_data.get("ip_address"),
                    device_data.get("hostname"),
                    device_data.get("vendor"),
                    device_data.get("last_seen", datetime.now().isoformat()),
                    device_data.get("is_online", True),
                    device_data.get("device_type"),
                    device_data.get("avg_latency"),
                    device_data.get("total_rx_bytes", 0),
                    device_data.get("total_tx_bytes", 0),
                    device_data.get("risk_score", 0),
                    device_data.get("risk_level", "LOW"),
                    device_data.get("risk_explanation"),
                    json.dumps(device_data.get("open_ports", [])),
                    device_id
                ))
            else:
                # Insert new device
                cursor.execute("""
                    INSERT INTO devices (
                        ip_address, mac_address, hostname, vendor, first_seen, last_seen,
                        is_online, device_type, avg_latency, total_rx_bytes, total_tx_bytes,
                        risk_score, risk_level, risk_explanation, open_ports
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """, (
                    device_data.get("ip_address"),
                    device_data.get("mac_address"),
                    device_data.get("hostname"),
                    device_data.get("vendor"),
                    device_data.get("first_seen", datetime.now().isoformat()),
                    device_data.get("last_seen", datetime.now().isoformat()),
                    device_data.get("is_online", True),
                    device_data.get("device_type"),
                    device_data.get("avg_latency"),
                    device_data.get("total_rx_bytes", 0),
                    device_data.get("total_tx_bytes", 0),
                    device_data.get("risk_score", 0),
                    device_data.get("risk_level", "LOW"),
                    device_data.get("risk_explanation"),
                    json.dumps(device_data.get("open_ports", []))
                ))
                device_id = cursor.lastrowid

            conn.commit()
            return device_id

    @staticmethod
    def get_all_devices() -> List[Dict[str, Any]]:
        """Get all devices."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM devices ORDER BY last_seen DESC")
            rows = cursor.fetchall()

            devices = []
            for row in rows:
                device = dict(row)
                device["open_ports"] = json.loads(device["open_ports"]) if device["open_ports"] else []
                devices.append(device)

            return devices

    @staticmethod
    def get_device_by_id(device_id: int) -> Optional[Dict[str, Any]]:
        """Get device by ID."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM devices WHERE id = ?", (device_id,))
            row = cursor.fetchone()

            if row:
                device = dict(row)
                device["open_ports"] = json.loads(device["open_ports"]) if device["open_ports"] else []
                return device
            return None

    @staticmethod
    def get_device_by_mac(mac_address: str) -> Optional[Dict[str, Any]]:
        """Get device by MAC address."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM devices WHERE mac_address = ?", (mac_address,))
            row = cursor.fetchone()

            if row:
                device = dict(row)
                device["open_ports"] = json.loads(device["open_ports"]) if device["open_ports"] else []
                return device
            return None

    @staticmethod
    def mark_device_offline(device_id: int):
        """Mark device as offline."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE devices SET is_online = 0 WHERE id = ?", (device_id,))
            conn.commit()

    @staticmethod
    def mark_all_offline():
        """Mark all devices as offline (used before scan)."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE devices SET is_online = 0")
            conn.commit()


class EventDB:
    """Database operations for events."""

    @staticmethod
    def create_event(device_id: int, event_type: str, message: str):
        """Create new event."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO events (device_id, event_type, message, timestamp)
                VALUES (?, ?, ?, ?)
            """, (device_id, event_type, message, datetime.now().isoformat()))
            conn.commit()

    @staticmethod
    def get_all_events(limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent events."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT e.*, d.ip_address, d.hostname, d.mac_address
                FROM events e
                JOIN devices d ON e.device_id = d.id
                ORDER BY e.timestamp DESC
                LIMIT ?
            """, (limit,))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    @staticmethod
    def get_events_by_device(device_id: int, limit: int = 50) -> List[Dict[str, Any]]:
        """Get events for specific device."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT * FROM events
                WHERE device_id = ?
                ORDER BY timestamp DESC
                LIMIT ?
            """, (device_id, limit))
            rows = cursor.fetchall()
            return [dict(row) for row in rows]


class AlertDB:
    """Database operations for alerts."""

    @staticmethod
    def create_alert(device_id: int, alert_type: str, message: str, severity: str = "MEDIUM"):
        """Create new alert."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO alerts (device_id, alert_type, message, severity, timestamp)
                VALUES (?, ?, ?, ?, ?)
            """, (device_id, alert_type, message, severity, datetime.now().isoformat()))
            conn.commit()
            return cursor.lastrowid

    @staticmethod
    def get_all_alerts(acknowledged: Optional[bool] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """Get alerts, optionally filtered by acknowledged status."""
        with get_db() as conn:
            cursor = conn.cursor()

            if acknowledged is None:
                query = """
                    SELECT a.*, d.ip_address, d.hostname, d.mac_address
                    FROM alerts a
                    JOIN devices d ON a.device_id = d.id
                    ORDER BY a.timestamp DESC
                    LIMIT ?
                """
                cursor.execute(query, (limit,))
            else:
                query = """
                    SELECT a.*, d.ip_address, d.hostname, d.mac_address
                    FROM alerts a
                    JOIN devices d ON a.device_id = d.id
                    WHERE a.acknowledged = ?
                    ORDER BY a.timestamp DESC
                    LIMIT ?
                """
                cursor.execute(query, (int(acknowledged), limit))

            rows = cursor.fetchall()
            return [dict(row) for row in rows]

    @staticmethod
    def acknowledge_alert(alert_id: int):
        """Mark alert as acknowledged."""
        with get_db() as conn:
            cursor = conn.cursor()
            cursor.execute("UPDATE alerts SET acknowledged = 1 WHERE id = ?", (alert_id,))
            conn.commit()
