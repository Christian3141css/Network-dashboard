"""
Alerts API endpoints.
"""

from fastapi import APIRouter, Query, Body
from typing import Optional

from ..models import Alert, AlertList, AlertAcknowledge
from ..services import EventService

router = APIRouter(prefix="/alerts", tags=["alerts"])
event_service = EventService()


@router.get("", response_model=AlertList)
async def get_alerts(
    acknowledged: Optional[bool] = Query(None, description="Filter by acknowledged status"),
    limit: int = Query(100, ge=1, le=1000)
):
    """Get alerts."""
    alerts = event_service.get_all_alerts(acknowledged=acknowledged, limit=limit)
    return AlertList(alerts=alerts, total=len(alerts))


@router.post("/{alert_id}/acknowledge")
async def acknowledge_alert(alert_id: int):
    """Mark alert as acknowledged."""
    event_service.acknowledge_alert(alert_id=alert_id)
    return {"success": True, "alert_id": alert_id}
