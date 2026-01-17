"""
API routes.
"""

from .devices import router as devices_router
from .events import router as events_router
from .alerts import router as alerts_router

__all__ = ["devices_router", "events_router", "alerts_router"]
