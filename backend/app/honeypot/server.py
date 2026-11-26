"""
Honeypot Server — runs on port 8080 as a separate FastAPI application.

This is a decoy service. It has no real functionality.
Every request it receives is logged, analyzed, and potentially blocked.

To start:  python -m app.honeypot.server
Or:        uvicorn app.honeypot.server:honeypot_app --port 8080
"""
import logging
import sys
from contextlib import asynccontextmanager
from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.config import settings
from app.database import init_db
from app.honeypot.endpoints import router as honeypot_router

_STATIC_DIR = Path(__file__).parent / "static"

logging.basicConfig(
    stream=sys.stdout,
    level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
    format="%(asctime)s [HONEYPOT] %(levelname)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("=" * 60)
    logger.info("  HONEYPOT DECOY SERVER STARTING")
    logger.info(f"  Port:          {settings.HONEYPOT_PORT}")
    logger.info(f"  Server Name:   {settings.HONEYPOT_NAME}")
    logger.info(f"  Blocking Mode: {settings.BLOCKING_MODE}")
    logger.info("  WARNING: This is a decoy. All interactions are logged.")
    logger.info("=" * 60)
    await init_db()
    yield
    logger.info("Honeypot server shutting down.")


honeypot_app = FastAPI(
    title=settings.HONEYPOT_NAME,
    description="Internal CorpNet Portal — Authorized access only",
    version="2.1.0",
    docs_url=None,   # Hide API docs on honeypot
    redoc_url=None,
    lifespan=lifespan,
)

# Allow all origins on the honeypot (decoy should look accessible)
honeypot_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

honeypot_app.include_router(honeypot_router)

# Serve static assets (CSS, JS) for the fake website
honeypot_app.mount("/static", StaticFiles(directory=str(_STATIC_DIR)), name="static")


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.honeypot.server:honeypot_app",
        host=settings.HONEYPOT_HOST,
        port=settings.HONEYPOT_PORT,
        reload=False,
    )
