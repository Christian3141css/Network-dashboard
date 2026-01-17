"""
Configuration for network monitoring dashboard.
"""

import os
from typing import List


class Config:
    """Application configuration."""

    # Scanning intervals (seconds)
    SCAN_INTERVAL = int(os.getenv("SCAN_INTERVAL", "30"))
    PORT_SCAN_INTERVAL = int(os.getenv("PORT_SCAN_INTERVAL", "300"))  # 5 minutes for port scans

    # Network settings
    # Auto-detect local subnet if not specified
    SUBNET = os.getenv("SUBNET", None)  # e.g., "192.168.1.0/24"

    # Risk scoring thresholds
    RISK_THRESHOLD_HIGH = 70
    RISK_THRESHOLD_MEDIUM = 40

    # Risky ports (commonly targeted or unnecessary for home networks)
    RISKY_PORTS = [
        21,    # FTP
        22,    # SSH
        23,    # Telnet
        25,    # SMTP
        135,   # MS-RPC
        139,   # NetBIOS
        445,   # SMB
        1433,  # MS-SQL
        3306,  # MySQL
        3389,  # RDP
        5900,  # VNC
        8080,  # HTTP-Proxy
        8888,  # HTTP-Alt
    ]

    # IoT device patterns (simple keyword matching in vendor/hostname)
    IOT_PATTERNS = [
        "camera", "cam", "ring", "nest", "wyze", "smart", "iot",
        "thermostat", "alexa", "echo", "google home", "philips hue",
        "sonos", "roku", "chromecast", "firestick"
    ]

    # New device threshold (hours)
    NEW_DEVICE_THRESHOLD_HOURS = 1

    # Port scanning (top N ports for faster scans)
    NMAP_TOP_PORTS = 100

    # OUI database path
    OUI_DB_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "oui.txt")

    # API settings
    API_HOST = "0.0.0.0"
    API_PORT = 8000

    # CORS origins (frontend)
    CORS_ORIGINS = [
        "http://localhost:5173",  # Vite default
        "http://localhost:3000",  # Alternative
        "http://raspberrypi.local:5173",
        "http://raspberrypi.local:3000",
    ]


config = Config()
