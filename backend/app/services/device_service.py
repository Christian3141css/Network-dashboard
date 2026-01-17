"""
Device service - orchestrates scanning, risk scoring, and persistence.

ALL DATA IS FROM REAL SCANS ONLY.
No mock data, no hardcoded IPs, no placeholder MACs.
Events and alerts are triggered ONLY by real network conditions.
"""

import asyncio
from typing import List, Dict, Any, Optional
from datetime import datetime
import socket

from ..database import DeviceDB, EventDB, AlertDB
from ..scanner import (
    discover_devices,
    scan_device_ports,
    get_device_latency,
    check_device_online,
    get_oui_lookup
)
from ..risk import calculate_device_risk
from ..config import config


class ScanError(Exception):
    """Raised when network scanning fails."""
    pass


class DeviceService:
    """Service for device discovery and monitoring using REAL data only."""

    def __init__(self):
        self.oui_lookup = get_oui_lookup(config.OUI_DB_PATH)
        self.scanning = False
        self.last_scan_error: Optional[str] = None

    async def perform_full_scan(self, subnet: Optional[str] = None) -> Dict[str, Any]:
        """
        Perform full network scan using REAL data only.

        Args:
            subnet: Target subnet (auto-detect if None)

        Returns:
            Scan results summary

        IMPORTANT: All discovered devices come from real network scans.
        No mock data, no fake IPs, no placeholder MACs.
        Alerts are triggered ONLY by real conditions:
        - New MAC address appears on network
        - Known device changes IP address
        - Risk score crosses threshold
        """
        if self.scanning:
            return {"error": "Scan already in progress"}

        self.scanning = True
        self.last_scan_error = None
        start_time = datetime.now()

        try:
            # Mark all devices as offline initially
            DeviceDB.mark_all_offline()

            # Discover devices via REAL ARP scan
            discovered, scan_error = discover_devices(subnet=subnet)

            if scan_error:
                self.last_scan_error = scan_error
                print(f"Scan warning: {scan_error}")

            new_devices = 0
            updated_devices = 0
            online_devices = 0
            ip_changes = 0

            # Process each REAL discovered device
            for device_data in discovered:
                ip = device_data["ip_address"]
                mac = device_data["mac_address"]

                # Check if device exists by MAC (the unique identifier)
                existing = DeviceDB.get_device_by_mac(mac)
                is_new = existing is None

                # Enrich device data with REAL lookups
                enriched = await self._enrich_device(device_data)

                # Save to database
                device_id = DeviceDB.upsert_device(enriched)

                if is_new:
                    new_devices += 1
                    # REAL TRIGGER: New MAC address appeared on network
                    EventDB.create_event(
                        device_id=device_id,
                        event_type="discovered",
                        message=f"New device discovered: {ip} ({mac})"
                    )

                    # Alert for genuinely new device
                    AlertDB.create_alert(
                        device_id=device_id,
                        alert_type="new_device",
                        message=f"New device joined network: {enriched.get('hostname') or ip}",
                        severity="MEDIUM"
                    )
                else:
                    updated_devices += 1

                    # REAL TRIGGER: Check if known device changed IP
                    old_ip = existing["ip_address"]
                    if old_ip != ip:
                        ip_changes += 1
                        EventDB.create_event(
                            device_id=device_id,
                            event_type="ip_changed",
                            message=f"Device IP changed: {old_ip} → {ip} ({mac})"
                        )
                        # Alert for IP change (could indicate DHCP or spoofing)
                        AlertDB.create_alert(
                            device_id=device_id,
                            alert_type="ip_changed",
                            message=f"Device changed IP: {enriched.get('hostname') or mac} ({old_ip} → {ip})",
                            severity="LOW"
                        )

                    # REAL TRIGGER: Check if device came back online
                    if not existing["is_online"]:
                        EventDB.create_event(
                            device_id=device_id,
                            event_type="online",
                            message=f"Device came online: {ip}"
                        )

                online_devices += 1

                # REAL TRIGGER: Check for high risk based on actual scan data
                if enriched.get("risk_level") == "HIGH":
                    # Only alert if risk level increased (avoid duplicate alerts)
                    if not existing or existing.get("risk_level") != "HIGH":
                        AlertDB.create_alert(
                            device_id=device_id,
                            alert_type="high_risk",
                            message=f"High-risk device detected: {enriched.get('hostname') or ip} (Score: {enriched.get('risk_score')})",
                            severity="HIGH"
                        )

            # REAL TRIGGER: Check for devices that went offline
            all_devices = DeviceDB.get_all_devices()
            offline_count = 0
            for device in all_devices:
                if not device["is_online"] and device.get("last_seen"):
                    offline_count += 1
                    EventDB.create_event(
                        device_id=device["id"],
                        event_type="offline",
                        message=f"Device went offline: {device['ip_address']}"
                    )

            elapsed = (datetime.now() - start_time).total_seconds()

            result = {
                "success": True,
                "new_devices": new_devices,
                "updated_devices": updated_devices,
                "online_devices": online_devices,
                "ip_changes": ip_changes,
                "offline_devices": offline_count,
                "scan_duration_seconds": elapsed,
                "timestamp": datetime.now().isoformat()
            }

            # Include scan error if any (but scan still returned some data)
            if self.last_scan_error:
                result["warning"] = self.last_scan_error

            return result

        finally:
            self.scanning = False

    async def _enrich_device(self, device_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Enrich device data with additional REAL information.

        Args:
            device_data: Basic device info (ip_address, mac_address) from real scan

        Returns:
            Enriched device data

        All enrichment uses real lookups:
        - Hostname: Real reverse DNS lookup (returns None if no PTR record)
        - Vendor: Real OUI database lookup based on MAC prefix
        - Latency: Real ICMP ping measurement
        """
        ip = device_data["ip_address"]
        mac = device_data["mac_address"]

        enriched = device_data.copy()
        enriched["last_seen"] = datetime.now().isoformat()
        enriched["is_online"] = True

        # REAL hostname via reverse DNS lookup
        # Returns None if no PTR record exists - DO NOT guess or fabricate
        try:
            hostname = socket.gethostbyaddr(ip)[0]
            enriched["hostname"] = hostname
        except socket.herror:
            # No PTR record - this is normal, return None
            enriched["hostname"] = None
        except Exception:
            enriched["hostname"] = None

        # REAL vendor lookup from IEEE OUI database
        vendor = self.oui_lookup.lookup(mac)
        enriched["vendor"] = vendor

        # REAL latency measurement via ICMP ping
        latency = get_device_latency(ip, count=2)
        enriched["avg_latency"] = latency  # None if unreachable

        # Set first_seen if new device
        if "first_seen" not in enriched:
            enriched["first_seen"] = enriched["last_seen"]

        # Port scanning is expensive - skip in basic scan
        # Will be done periodically in background via scan_device_ports_background
        enriched["open_ports"] = []

        # Calculate risk score based on real data
        risk_data = calculate_device_risk(
            open_ports=enriched["open_ports"],
            vendor=vendor,
            hostname=enriched.get("hostname"),
            first_seen=enriched.get("first_seen", enriched["last_seen"]),
            device_type=enriched.get("device_type"),
            risky_ports=config.RISKY_PORTS,
            iot_patterns=config.IOT_PATTERNS,
            new_device_threshold_hours=config.NEW_DEVICE_THRESHOLD_HOURS
        )

        enriched.update(risk_data)

        return enriched

    async def scan_device_ports_background(self, device_id: int):
        """
        Scan ports for a specific device (background task).

        Args:
            device_id: Device database ID
        """
        device = DeviceDB.get_device_by_id(device_id)
        if not device:
            return

        # Scan ports
        open_ports = scan_device_ports(
            device["ip_address"],
            top_ports=config.NMAP_TOP_PORTS
        )

        # Recalculate risk with port data
        risk_data = calculate_device_risk(
            open_ports=open_ports,
            vendor=device.get("vendor"),
            hostname=device.get("hostname"),
            first_seen=device["first_seen"],
            device_type=device.get("device_type"),
            risky_ports=config.RISKY_PORTS,
            iot_patterns=config.IOT_PATTERNS,
            new_device_threshold_hours=config.NEW_DEVICE_THRESHOLD_HOURS
        )

        # Update device
        update_data = {
            "mac_address": device["mac_address"],
            "ip_address": device["ip_address"],
            "open_ports": open_ports,
            **risk_data
        }

        DeviceDB.upsert_device(update_data)

        # Check for new high risk
        if risk_data["risk_level"] == "HIGH":
            AlertDB.create_alert(
                device_id=device_id,
                alert_type="high_risk",
                message=f"Device elevated to high risk: {device.get('hostname') or device['ip_address']}",
                severity="HIGH"
            )

    def get_all_devices(self) -> List[Dict[str, Any]]:
        """Get all devices from database."""
        return DeviceDB.get_all_devices()

    def get_device_by_id(self, device_id: int) -> Optional[Dict[str, Any]]:
        """Get specific device by ID."""
        return DeviceDB.get_device_by_id(device_id)
