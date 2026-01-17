"""
Port scanning using nmap.

ALL DATA IS FROM REAL SCANS ONLY.
No mock ports, no hardcoded data.
If nmap is unavailable, returns empty list with error indication.
"""

import subprocess
import re
from typing import List, Optional, Tuple
import xml.etree.ElementTree as ET


class PortScannerError(Exception):
    """Raised when port scanning fails."""
    pass


class PortScanner:
    """Scan open ports on network devices."""

    def __init__(self, top_ports: int = 100):
        """
        Initialize port scanner.

        Args:
            top_ports: Number of top ports to scan (default: 100)
        """
        self.top_ports = top_ports

    def scan_ports(self, ip_address: str) -> List[int]:
        """
        Scan open ports on a device.

        Args:
            ip_address: Target IP address

        Returns:
            List of open port numbers
        """
        open_ports = []

        try:
            # Run nmap with XML output for easier parsing
            # -Pn: Skip host discovery (assume host is up)
            # --top-ports: Scan most common ports
            # -T4: Aggressive timing (faster)
            # --host-timeout: Max time per host
            result = subprocess.run(
                [
                    "nmap",
                    "-Pn",
                    "--top-ports", str(self.top_ports),
                    "-T4",
                    "--host-timeout", "60s",
                    "-oX", "-",  # Output XML to stdout
                    ip_address
                ],
                capture_output=True,
                text=True,
                timeout=90
            )

            if result.returncode == 0:
                open_ports = self._parse_nmap_xml(result.stdout)
            else:
                print(f"nmap failed for {ip_address}: {result.stderr}")

        except subprocess.TimeoutExpired:
            print(f"nmap timeout for {ip_address}")
        except FileNotFoundError:
            print("nmap not installed (install via: apt-get install nmap)")
        except Exception as e:
            print(f"Port scan error for {ip_address}: {e}")

        return open_ports

    def _parse_nmap_xml(self, xml_output: str) -> List[int]:
        """Parse nmap XML output to extract open ports."""
        open_ports = []

        try:
            root = ET.fromstring(xml_output)

            # Find all open ports
            for port in root.findall(".//port"):
                state = port.find("state")
                if state is not None and state.get("state") == "open":
                    port_id = port.get("portid")
                    if port_id:
                        open_ports.append(int(port_id))

        except Exception as e:
            print(f"Error parsing nmap XML: {e}")

        return sorted(open_ports)

    def scan_ports_fast(self, ip_address: str, ports: List[int]) -> List[int]:
        """
        Fast scan of specific ports.

        Args:
            ip_address: Target IP
            ports: List of ports to check

        Returns:
            List of open ports from the input list
        """
        if not ports:
            return []

        open_ports = []

        try:
            port_list = ",".join(map(str, ports))

            result = subprocess.run(
                [
                    "nmap",
                    "-Pn",
                    "-p", port_list,
                    "-T4",
                    "--host-timeout", "30s",
                    "-oX", "-",
                    ip_address
                ],
                capture_output=True,
                text=True,
                timeout=45
            )

            if result.returncode == 0:
                open_ports = self._parse_nmap_xml(result.stdout)

        except Exception as e:
            print(f"Fast port scan error for {ip_address}: {e}")

        return open_ports


def scan_device_ports(ip_address: str, top_ports: int = 100) -> List[int]:
    """
    Scan open ports on a device.

    Args:
        ip_address: Target IP address
        top_ports: Number of top ports to scan

    Returns:
        List of open port numbers
    """
    scanner = PortScanner(top_ports=top_ports)
    return scanner.scan_ports(ip_address)
