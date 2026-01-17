"""
Pydantic models for API requests and responses.
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class Device(BaseModel):
    """Device model."""
    id: int
    ip_address: str
    mac_address: str
    hostname: Optional[str] = None
    vendor: Optional[str] = None
    first_seen: str
    last_seen: str
    is_online: bool
    device_type: Optional[str] = None
    avg_latency: Optional[float] = None
    total_rx_bytes: int = 0
    total_tx_bytes: int = 0
    risk_score: int = 0
    risk_level: str = "LOW"
    risk_explanation: Optional[str] = None
    open_ports: List[int] = []


class DeviceList(BaseModel):
    """List of devices."""
    devices: List[Device]
    total: int


class Event(BaseModel):
    """Event model."""
    id: int
    device_id: int
    event_type: str
    message: str
    timestamp: str
    ip_address: Optional[str] = None
    hostname: Optional[str] = None
    mac_address: Optional[str] = None


class EventList(BaseModel):
    """List of events."""
    events: List[Event]
    total: int


class Alert(BaseModel):
    """Alert model."""
    id: int
    device_id: int
    alert_type: str
    message: str
    severity: str
    acknowledged: bool
    timestamp: str
    ip_address: Optional[str] = None
    hostname: Optional[str] = None
    mac_address: Optional[str] = None


class AlertList(BaseModel):
    """List of alerts."""
    alerts: List[Alert]
    total: int


class ScanResponse(BaseModel):
    """Scan trigger response."""
    message: str
    timestamp: str


class AlertAcknowledge(BaseModel):
    """Alert acknowledgement request."""
    alert_id: int
