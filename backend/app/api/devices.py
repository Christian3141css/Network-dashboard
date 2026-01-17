"""
Device API endpoints.

ALL DATA IS FROM REAL SCANS ONLY.
No mock data, no hardcoded IPs, no placeholder MACs.
If scans fail, proper HTTP error codes are returned.
"""

from fastapi import APIRouter, HTTPException
from typing import List, Optional
from pydantic import BaseModel

from ..models import Device, DeviceList, ScanResponse
from ..services import DeviceService
from datetime import datetime

router = APIRouter(prefix="/devices", tags=["devices"])
device_service = DeviceService()


class ScanResponseExtended(BaseModel):
    """Extended scan response with optional warning."""
    message: str
    timestamp: str
    warning: Optional[str] = None
    ip_changes: int = 0
    offline_devices: int = 0


@router.get("", response_model=DeviceList)
async def get_devices():
    """
    Get all devices from database.

    Returns ONLY devices discovered via real network scans.
    If no scans have been performed, returns empty list.
    """
    devices = device_service.get_all_devices()
    return DeviceList(devices=devices, total=len(devices))


@router.get("/{device_id}", response_model=Device)
async def get_device(device_id: int):
    """
    Get specific device by ID.

    Returns device data from real scans only.
    """
    device = device_service.get_device_by_id(device_id)
    if not device:
        raise HTTPException(status_code=404, detail="Device not found")
    return device


@router.post("/scan", response_model=ScanResponseExtended)
async def trigger_scan():
    """
    Trigger a REAL network scan.

    This endpoint performs actual ARP scanning on the network.
    - Uses arp-scan or system ARP table
    - Requires appropriate permissions (sudo for arp-scan on Linux)
    - Returns only real discovered devices

    Error responses:
    - 409: Scan already in progress
    - 500: Scanning tools unavailable or failed completely
    """
    try:
        result = await device_service.perform_full_scan()

        if "error" in result:
            if "in progress" in result["error"]:
                raise HTTPException(status_code=409, detail=result["error"])
            else:
                raise HTTPException(status_code=500, detail=result["error"])

        # Build response message
        msg_parts = [
            f"{result['new_devices']} new",
            f"{result['updated_devices']} updated",
            f"{result['online_devices']} online"
        ]
        if result.get('ip_changes', 0) > 0:
            msg_parts.append(f"{result['ip_changes']} IP changes")
        if result.get('offline_devices', 0) > 0:
            msg_parts.append(f"{result['offline_devices']} went offline")

        return ScanResponseExtended(
            message=f"Scan complete: {', '.join(msg_parts)}",
            timestamp=result["timestamp"],
            warning=result.get("warning"),
            ip_changes=result.get("ip_changes", 0),
            offline_devices=result.get("offline_devices", 0)
        )

    except HTTPException:
        raise
    except Exception as e:
        # Unexpected error - return 500
        raise HTTPException(
            status_code=500,
            detail=f"Scan failed: {str(e)}. Check that scanning tools are installed."
        )
