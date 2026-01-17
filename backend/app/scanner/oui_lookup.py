"""
MAC address OUI (Organizationally Unique Identifier) lookup.
Uses local IEEE OUI database - no external APIs.
"""

import os
from typing import Optional, Dict


class OUILookup:
    """OUI database lookup for MAC vendor identification."""

    def __init__(self, oui_file_path: str):
        self.oui_file_path = oui_file_path
        self.oui_dict: Dict[str, str] = {}
        self._load_oui_database()

    def _load_oui_database(self):
        """Load OUI database from file into memory."""
        if not os.path.exists(self.oui_file_path):
            print(f"Warning: OUI database not found at {self.oui_file_path}")
            return

        try:
            with open(self.oui_file_path, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    line = line.strip()
                    if not line or "(hex)" not in line:
                        continue

                    # Format: "XX-XX-XX   (hex)		Vendor Name"
                    parts = line.split("(hex)")
                    if len(parts) < 2:
                        continue

                    mac_prefix = parts[0].strip().replace("-", ":").lower()
                    vendor = parts[1].strip()

                    self.oui_dict[mac_prefix] = vendor

            print(f"Loaded {len(self.oui_dict)} OUI entries")
        except Exception as e:
            print(f"Error loading OUI database: {e}")

    def lookup(self, mac_address: str) -> Optional[str]:
        """
        Lookup vendor by MAC address.

        Args:
            mac_address: MAC address in any format (e.g., "AA:BB:CC:DD:EE:FF")

        Returns:
            Vendor name or None if not found
        """
        if not mac_address:
            return None

        # Normalize MAC address to lowercase with colons
        mac_normalized = mac_address.replace("-", ":").replace(".", ":").lower()

        # Extract first 3 octets (OUI prefix)
        parts = mac_normalized.split(":")
        if len(parts) < 3:
            return None

        oui_prefix = ":".join(parts[:3])

        return self.oui_dict.get(oui_prefix)


# Singleton instance
_oui_lookup_instance: Optional[OUILookup] = None


def get_oui_lookup(oui_file_path: str) -> OUILookup:
    """Get or create OUI lookup singleton."""
    global _oui_lookup_instance
    if _oui_lookup_instance is None:
        _oui_lookup_instance = OUILookup(oui_file_path)
    return _oui_lookup_instance
