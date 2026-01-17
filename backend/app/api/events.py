"""
Events API endpoints.
"""

from fastapi import APIRouter, Query
from typing import Optional

from ..models import Event, EventList
from ..services import EventService

router = APIRouter(prefix="/events", tags=["events"])
event_service = EventService()


@router.get("", response_model=EventList)
async def get_events(limit: int = Query(100, ge=1, le=1000)):
    """Get recent events."""
    events = event_service.get_all_events(limit=limit)
    return EventList(events=events, total=len(events))


@router.get("/device/{device_id}", response_model=EventList)
async def get_device_events(device_id: int, limit: int = Query(50, ge=1, le=500)):
    """Get events for a specific device."""
    events = event_service.get_device_events(device_id=device_id, limit=limit)
    return EventList(events=events, total=len(events))
