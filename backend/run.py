#!/usr/bin/env python3
"""
Run script for Network Monitor API.
"""

import uvicorn
from app.config import config


if __name__ == "__main__":
    uvicorn.run(
        "app.main:app",
        host=config.API_HOST,
        port=config.API_PORT,
        reload=True,  # Disable in production
        log_level="info"
    )
