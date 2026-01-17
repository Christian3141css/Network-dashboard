"""
Latency monitoring using ICMP ping.
"""

import subprocess
import re
import platform
from typing import Optional


class LatencyMonitor:
    """Monitor device latency using ping."""

    def __init__(self, count: int = 3):
        """
        Initialize latency monitor.

        Args:
            count: Number of ping packets to send
        """
        self.count = count
        self.is_windows = platform.system() == "Windows"

    def measure_latency(self, ip_address: str) -> Optional[float]:
        """
        Measure average latency to a device.

        Args:
            ip_address: Target IP address

        Returns:
            Average latency in milliseconds, or None if unreachable
        """
        try:
            if self.is_windows:
                # Windows ping format
                result = subprocess.run(
                    ["ping", "-n", str(self.count), "-w", "1000", ip_address],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
            else:
                # Linux/Unix ping format
                result = subprocess.run(
                    ["ping", "-c", str(self.count), "-W", "1", ip_address],
                    capture_output=True,
                    text=True,
                    timeout=10
                )

            if result.returncode == 0:
                return self._parse_ping_output(result.stdout)

        except subprocess.TimeoutExpired:
            print(f"Ping timeout for {ip_address}")
        except Exception as e:
            print(f"Ping error for {ip_address}: {e}")

        return None

    def _parse_ping_output(self, output: str) -> Optional[float]:
        """Parse ping output to extract average latency."""
        try:
            if self.is_windows:
                # Windows format: "Average = 15ms"
                match = re.search(r"Average\s*=\s*([\d.]+)ms", output, re.IGNORECASE)
                if match:
                    return float(match.group(1))
            else:
                # Linux format: "rtt min/avg/max/mdev = 0.123/0.456/0.789/0.012 ms"
                match = re.search(r"rtt min/avg/max/[a-z]+\s*=\s*[\d.]+/([\d.]+)/", output)
                if match:
                    return float(match.group(1))

                # Alternative format: "round-trip min/avg/max = ..."
                match = re.search(r"round-trip min/avg/max\s*=\s*[\d.]+/([\d.]+)/", output)
                if match:
                    return float(match.group(1))

        except Exception as e:
            print(f"Error parsing ping output: {e}")

        return None

    def is_reachable(self, ip_address: str, timeout: int = 2) -> bool:
        """
        Quick check if device is reachable (single ping).

        Args:
            ip_address: Target IP address
            timeout: Timeout in seconds

        Returns:
            True if device responds to ping
        """
        try:
            if self.is_windows:
                result = subprocess.run(
                    ["ping", "-n", "1", "-w", str(timeout * 1000), ip_address],
                    capture_output=True,
                    timeout=timeout + 1
                )
            else:
                result = subprocess.run(
                    ["ping", "-c", "1", "-W", str(timeout), ip_address],
                    capture_output=True,
                    timeout=timeout + 1
                )

            return result.returncode == 0

        except Exception:
            return False


def get_device_latency(ip_address: str, count: int = 3) -> Optional[float]:
    """
    Get average latency to a device.

    Args:
        ip_address: Target IP address
        count: Number of ping attempts

    Returns:
        Average latency in ms, or None if unreachable
    """
    monitor = LatencyMonitor(count=count)
    return monitor.measure_latency(ip_address)


def check_device_online(ip_address: str) -> bool:
    """
    Quick check if device is online.

    Args:
        ip_address: Target IP address

    Returns:
        True if device is reachable
    """
    monitor = LatencyMonitor()
    return monitor.is_reachable(ip_address)
