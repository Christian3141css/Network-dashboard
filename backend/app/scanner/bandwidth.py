"""
Bandwidth monitoring using /proc/net/dev.

ALL DATA IS FROM REAL SYSTEM STATS ONLY.
No mock bandwidth, no simulated traffic.

IMPORTANT LIMITATION:
Per-device bandwidth tracking is NOT possible without deep packet inspection (DPI).
This module provides ONLY interface-level totals from /proc/net/dev.

If per-device bandwidth is requested, this module returns null (not fake data).
To get per-device bandwidth, you would need:
- ntopng or similar DPI tool
- NetFlow/IPFIX data from router
- eBPF-based packet capture
"""

import platform
from typing import Dict, Optional, Tuple


class BandwidthMonitor:
    """Monitor network bandwidth usage."""

    def __init__(self):
        self.is_linux = platform.system() == "Linux"
        self.previous_stats: Dict[str, Tuple[int, int]] = {}

    def get_interface_stats(self, interface: str) -> Optional[Tuple[int, int]]:
        """
        Get RX/TX bytes for a network interface.

        Args:
            interface: Interface name (e.g., "eth0")

        Returns:
            Tuple of (rx_bytes, tx_bytes) or None if unavailable
        """
        if not self.is_linux:
            return None

        try:
            with open("/proc/net/dev", "r") as f:
                for line in f:
                    if interface in line:
                        # Format: "eth0: rx_bytes rx_packets ... tx_bytes tx_packets ..."
                        parts = line.split()
                        if len(parts) >= 10:
                            rx_bytes = int(parts[1])
                            tx_bytes = int(parts[9])
                            return (rx_bytes, tx_bytes)

        except Exception as e:
            print(f"Error reading interface stats: {e}")

        return None

    def get_interface_delta(self, interface: str) -> Optional[Tuple[int, int]]:
        """
        Get RX/TX bytes since last call for an interface.

        Args:
            interface: Interface name

        Returns:
            Tuple of (rx_delta, tx_delta) or None
        """
        current = self.get_interface_stats(interface)
        if current is None:
            return None

        rx_current, tx_current = current

        if interface in self.previous_stats:
            rx_prev, tx_prev = self.previous_stats[interface]
            rx_delta = max(0, rx_current - rx_prev)
            tx_delta = max(0, tx_current - tx_prev)
        else:
            # First measurement - no delta
            rx_delta = 0
            tx_delta = 0

        self.previous_stats[interface] = current

        return (rx_delta, tx_delta)

    def get_all_interfaces(self) -> Dict[str, Tuple[int, int]]:
        """
        Get stats for all network interfaces.

        Returns:
            Dict mapping interface name to (rx_bytes, tx_bytes)
        """
        interfaces = {}

        if not self.is_linux:
            return interfaces

        try:
            with open("/proc/net/dev", "r") as f:
                lines = f.readlines()[2:]  # Skip header lines

                for line in lines:
                    if ":" not in line:
                        continue

                    parts = line.split(":")
                    if len(parts) < 2:
                        continue

                    interface = parts[0].strip()
                    data = parts[1].split()

                    if len(data) >= 10:
                        rx_bytes = int(data[0])
                        tx_bytes = int(data[8])
                        interfaces[interface] = (rx_bytes, tx_bytes)

        except Exception as e:
            print(f"Error reading interfaces: {e}")

        return interfaces


# Note: Per-device bandwidth tracking requires:
# 1. Deep packet inspection (DPI) tools like ntopng, iftop
# 2. Netflow/IPFIX data from router
# 3. eBPF-based packet capture
#
# For a FREE solution without additional tools, we can only provide:
# - Interface-level totals (above)
# - Estimated per-device usage if we track connection counts and assume equal distribution
#
# For production-grade per-device bandwidth, consider integrating:
# - ntopng (open source, but complex setup)
# - eBPF programs (requires kernel 4.1+)


def get_total_bandwidth(interface: str) -> Optional[Tuple[int, int]]:
    """
    Get total RX/TX bytes for an interface.

    Args:
        interface: Interface name

    Returns:
        Tuple of (rx_bytes, tx_bytes)
    """
    monitor = BandwidthMonitor()
    return monitor.get_interface_stats(interface)
