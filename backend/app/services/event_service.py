"""
Event service for event and alert management.
"""

from typing import List, Dict, Any, Optional

from ..database import EventDB, AlertDB


class EventService:
    """Service for events and alerts."""

    @staticmethod
    def get_all_events(limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get recent events.

        Args:
            limit: Maximum number of events to return

        Returns:
            List of events
        """
        return EventDB.get_all_events(limit=limit)

    @staticmethod
    def get_device_events(device_id: int, limit: int = 50) -> List[Dict[str, Any]]:
        """
        Get events for a specific device.

        Args:
            device_id: Device ID
            limit: Maximum number of events

        Returns:
            List of events
        """
        return EventDB.get_events_by_device(device_id=device_id, limit=limit)

    @staticmethod
    def get_all_alerts(acknowledged: Optional[bool] = None, limit: int = 100) -> List[Dict[str, Any]]:
        """
        Get alerts.

        Args:
            acknowledged: Filter by acknowledged status (None = all)
            limit: Maximum number of alerts

        Returns:
            List of alerts
        """
        return AlertDB.get_all_alerts(acknowledged=acknowledged, limit=limit)

    @staticmethod
    def acknowledge_alert(alert_id: int):
        """
        Mark alert as acknowledged.

        Args:
            alert_id: Alert ID
        """
        AlertDB.acknowledge_alert(alert_id=alert_id)
