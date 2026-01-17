"""
FastAPI application entry point.

ALL DATA IS FROM REAL SCANS ONLY.
No mock data, no hardcoded IPs, no placeholder MACs.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import asyncio
import subprocess
import platform

from .database import init_database
from .api import devices_router, events_router, alerts_router
from .config import config
from .services import DeviceService


# Background scanning task
background_task = None


def check_tool_availability() -> dict:
    """
    Check if required scanning tools are available.

    Returns dict with tool status.
    """
    tools = {
        "arp_scan": False,
        "nmap": False,
        "ping": True,  # Usually always available
    }

    is_linux = platform.system() == "Linux"

    # Check arp-scan (Linux only)
    if is_linux:
        try:
            result = subprocess.run(
                ["which", "arp-scan"],
                capture_output=True,
                timeout=5
            )
            tools["arp_scan"] = result.returncode == 0
        except Exception:
            pass
    else:
        # Windows uses arp -a which is built-in
        tools["arp_scan"] = True  # Will use fallback

    # Check nmap
    try:
        result = subprocess.run(
            ["nmap", "--version"],
            capture_output=True,
            timeout=5
        )
        tools["nmap"] = result.returncode == 0
    except Exception:
        pass

    return tools


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    print("=" * 50)
    print("Network Monitor - REAL DATA MODE")
    print("All data comes from actual network scans")
    print("=" * 50)

    # Check tools
    tools = check_tool_availability()
    print("Tool availability:")
    print(f"  arp-scan: {'[OK]' if tools['arp_scan'] else '[X] (will use ARP table fallback)'}")
    print(f"  nmap: {'[OK]' if tools['nmap'] else '[X] (port scanning disabled)'}")
    print(f"  ping: {'[OK]' if tools['ping'] else '[X]'}")

    print("\nInitializing database...")
    init_database()
    print("Database initialized.")

    # Start background scanner (with delay to allow server to start)
    print("Starting background scanner...")
    global background_task
    background_task = asyncio.create_task(background_scanner())
    print("Background task created.")

    yield

    # Shutdown
    print("Stopping background scanner...")
    if background_task:
        background_task.cancel()


async def background_scanner():
    """
    Background task for periodic REAL network scanning.

    Performs actual ARP scans at configured intervals.
    No simulated or mock scans.
    """
    # Wait a few seconds before first scan to allow server to fully start
    await asyncio.sleep(5)

    device_service = DeviceService()

    while True:
        try:
            print(f"Running scheduled network scan (real data only)...")
            result = await device_service.perform_full_scan()

            msg = f"Scan complete: {result.get('online_devices', 0)} devices online"
            if result.get('new_devices', 0) > 0:
                msg += f", {result['new_devices']} new"
            if result.get('ip_changes', 0) > 0:
                msg += f", {result['ip_changes']} IP changes"
            if result.get('warning'):
                msg += f" (warning: {result['warning']})"

            print(msg)
        except Exception as e:
            print(f"Background scan error: {e}")

        # Wait for next scan interval
        await asyncio.sleep(config.SCAN_INTERVAL)


# Create FastAPI app
app = FastAPI(
    title="Network Monitor API",
    description="Self-hosted network monitoring dashboard - REAL DATA ONLY",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=config.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(devices_router)
app.include_router(events_router)
app.include_router(alerts_router)


@app.get("/")
async def root():
    """API root endpoint."""
    return {
        "name": "Network Monitor API",
        "version": "1.0.0",
        "status": "running",
        "mode": "real_data_only"
    }


@app.get("/health")
async def health():
    """
    Health check endpoint.

    Returns tool availability status.
    If critical tools are missing, still returns 200 but indicates warnings.
    """
    tools = check_tool_availability()

    warnings = []
    if not tools["arp_scan"]:
        warnings.append("arp-scan not available (using ARP table fallback)")
    if not tools["nmap"]:
        warnings.append("nmap not available (port scanning disabled)")

    return {
        "status": "healthy",
        "mode": "real_data_only",
        "tools": tools,
        "warnings": warnings if warnings else None
    }
