"""
ARP-based network device discovery.
Uses arp-scan and system ARP table.

ALL DATA IS FROM REAL SCANS ONLY.
No mock data, no hardcoded IPs, no placeholder MACs.
"""

import subprocess
import re
from typing import List, Dict, Optional, Tuple
import platform


class ScannerError(Exception):
    """Raised when scanning tools are unavailable or fail."""
    pass


class ARPScanner:
    """Discover devices using ARP scanning."""

    def __init__(self, interface: Optional[str] = None):
        """
        Initialize ARP scanner.

        Args:
            interface: Network interface to scan (e.g., "eth0", "wlan0").
                      If None, auto-detect.
        """
        self.interface = interface
        self.is_linux = platform.system() == "Linux"

    def _get_default_interface(self) -> Optional[str]:
        """Auto-detect default network interface."""
        if not self.is_linux:
            return None

        try:
            # Get default route interface
            result = subprocess.run(
                ["ip", "route", "show", "default"],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode == 0:
                # Parse: "default via 192.168.1.1 dev eth0 ..."
                match = re.search(r"dev\s+(\S+)", result.stdout)
                if match:
                    return match.group(1)
        except Exception as e:
            print(f"Error detecting interface: {e}")

        return None

    def _get_subnet_from_interface(self, interface: str) -> Optional[str]:
        """Get subnet CIDR from interface."""
        if not self.is_linux:
            return None

        try:
            result = subprocess.run(
                ["ip", "-4", "addr", "show", interface],
                capture_output=True,
                text=True,
                timeout=5
            )

            if result.returncode == 0:
                # Parse: "inet 192.168.1.100/24 ..."
                match = re.search(r"inet\s+([\d.]+/\d+)", result.stdout)
                if match:
                    # Convert to network address
                    ip_cidr = match.group(1)
                    # Simple approach: just return the CIDR
                    # For production, calculate actual network address
                    ip_part = ip_cidr.split("/")[0]
                    subnet_part = ip_cidr.split("/")[1]
                    # Assume /24 for simplicity - use first 3 octets
                    octets = ip_part.split(".")
                    network = f"{octets[0]}.{octets[1]}.{octets[2]}.0/{subnet_part}"
                    return network
        except Exception as e:
            print(f"Error getting subnet: {e}")

        return None

    def scan_network(self, subnet: Optional[str] = None) -> Tuple[List[Dict[str, str]], Optional[str]]:
        """
        Scan network for devices using arp-scan.

        Args:
            subnet: Target subnet in CIDR notation (e.g., "192.168.1.0/24")
                   If None, auto-detect from interface.

        Returns:
            Tuple of (list of devices with ip_address and mac_address, error message or None)

        IMPORTANT: Returns ONLY real scan data. No mock data ever.
        If scan fails completely, returns empty list with error message.
        """
        devices = []
        error_msg = None

        # Determine interface and subnet dynamically from system
        interface = self.interface or self._get_default_interface()
        if not interface:
            error_msg = "Could not detect network interface. Check network connection."
            print(f"Warning: {error_msg}")
            # Try fallback anyway
            devices = self._fallback_arp_table_scan()
            return (devices, error_msg if not devices else None)

        if not subnet:
            subnet = self._get_subnet_from_interface(interface)
            if not subnet:
                error_msg = f"Could not detect subnet for interface {interface}"
                print(f"Warning: {error_msg}")
                devices = self._fallback_arp_table_scan()
                return (devices, error_msg if not devices else None)

        print(f"Scanning subnet {subnet} on interface {interface}")

        # Try arp-scan first (requires root/sudo)
        if self.is_linux:
            devices, scan_error = self._arp_scan_linux(interface, subnet)
            if scan_error:
                error_msg = scan_error

        # Fallback to ARP table if arp-scan failed or returned nothing
        if not devices:
            print("Falling back to ARP table scan")
            devices = self._fallback_arp_table_scan()
            if not devices and not error_msg:
                error_msg = "No devices found via ARP scan or ARP table"

        return (devices, error_msg if not devices else None)

    def _arp_scan_linux(self, interface: str, subnet: str) -> Tuple[List[Dict[str, str]], Optional[str]]:
        """
        Run arp-scan on Linux.

        Returns:
            Tuple of (devices list, error message or None)
        """
        devices = []
        error_msg = None

        try:
            # Run arp-scan - requires sudo/root privileges
            # REAL SCAN ONLY - parses actual command output
            result = subprocess.run(
                ["sudo", "arp-scan", "--interface", interface, subnet, "--quiet"],
                capture_output=True,
                text=True,
                timeout=30
            )

            if result.returncode == 0:
                # Parse REAL arp-scan output
                # Format: "192.168.1.1	aa:bb:cc:dd:ee:ff	Vendor Name"
                for line in result.stdout.split("\n"):
                    match = re.match(r"([\d.]+)\s+([\da-fA-F:]+)", line)
                    if match:
                        devices.append({
                            "ip_address": match.group(1),
                            "mac_address": match.group(2).lower()
                        })
                print(f"arp-scan found {len(devices)} devices")
            else:
                error_msg = f"arp-scan failed: {result.stderr.strip()}"
                print(error_msg)

        except subprocess.TimeoutExpired:
            error_msg = "arp-scan timed out after 30 seconds"
            print(error_msg)
        except FileNotFoundError:
            error_msg = "arp-scan not installed. Install via: apt-get install arp-scan"
            print(error_msg)
        except Exception as e:
            error_msg = f"arp-scan error: {str(e)}"
            print(error_msg)

        return (devices, error_msg)

    def _fallback_arp_table_scan(self) -> List[Dict[str, str]]:
        """
        Fallback: Read system ARP table.
        Less comprehensive but doesn't require arp-scan.
        """
        devices = []

        try:
            if self.is_linux:
                # Read /proc/net/arp
                with open("/proc/net/arp", "r") as f:
                    lines = f.readlines()[1:]  # Skip header

                    for line in lines:
                        parts = line.split()
                        if len(parts) >= 4:
                            ip = parts[0]
                            mac = parts[3]

                            # Skip incomplete entries
                            if mac != "00:00:00:00:00:00" and ip != "0.0.0.0":
                                devices.append({
                                    "ip_address": ip,
                                    "mac_address": mac.lower()
                                })
            else:
                # Windows: arp -a
                result = subprocess.run(
                    ["arp", "-a"],
                    capture_output=True,
                    text=True,
                    timeout=10
                )

                if result.returncode == 0:
                    for line in result.stdout.split("\n"):
                        # Format: "  192.168.1.1           aa-bb-cc-dd-ee-ff     dynamic"
                        match = re.search(r"([\d.]+)\s+([\da-fA-F-]+)", line)
                        if match:
                            ip = match.group(1)
                            mac = match.group(2).replace("-", ":").lower()
                            devices.append({
                                "ip_address": ip,
                                "mac_address": mac
                            })

        except Exception as e:
            print(f"ARP table scan error: {e}")

        return devices


def discover_devices(subnet: Optional[str] = None, interface: Optional[str] = None) -> Tuple[List[Dict[str, str]], Optional[str]]:
    """
    Discover all devices on the network using REAL scans only.

    Args:
        subnet: Target subnet (e.g., "192.168.1.0/24") - auto-detected if None
        interface: Network interface (e.g., "eth0") - auto-detected if None

    Returns:
        Tuple of (list of devices with ip_address and mac_address, error message or None)

    IMPORTANT: This function NEVER returns mock data.
    - All IPs come from real ARP scans or system ARP table
    - All MACs come from real network traffic
    - If no devices found, returns empty list (not fake devices)
    """
    scanner = ARPScanner(interface=interface)
    return scanner.scan_network(subnet=subnet)
