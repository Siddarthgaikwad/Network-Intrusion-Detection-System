"""
Main FastAPI application entry point.

Two servers run:
  1. Backend API      — port 8000 (this file via uvicorn)
  2. Honeypot server  — port 8080 (app/honeypot/server.py, started separately)

The honeypot runs as a SEPARATE FastAPI app on port 8080.
Both share the same SQLite database.
"""
import logging
import sys
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.config import settings
from app.database import init_db
from app.routes import events, dashboard, blocked_ips

# ─────────────────────────────────────────────────────────────────────────────
# Logging
# ─────────────────────────────────────────────────────────────────────────────
logging.basicConfig(
    stream=sys.stdout,
    level=getattr(logging, settings.LOG_LEVEL, logging.INFO),
    format="%(asctime)s [%(name)s] %(levelname)s: %(message)s",
)
logger = logging.getLogger(__name__)


# ─────────────────────────────────────────────────────────────────────────────
# Lifespan
# ─────────────────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting Network Intrusion Detection System — Backend API")
    await init_db()
    logger.info(f"Blocking mode: {settings.BLOCKING_MODE}")
    yield
    logger.info("Shutting down backend.")


# ─────────────────────────────────────────────────────────────────────────────
# App
# ─────────────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="Network Intrusion Detection System",
    description=(
        "Honeypot-based deception system with automated IP blocking. "
        "Academic cybersecurity project — safe isolated lab demonstration."
    ),
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list + ["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────────────────────────────────────
# Routers
# ─────────────────────────────────────────────────────────────────────────────
app.include_router(events.router)
app.include_router(dashboard.router)
app.include_router(blocked_ips.router)


# ─────────────────────────────────────────────────────────────────────────────
# Health + system status
# ─────────────────────────────────────────────────────────────────────────────
@app.get("/api/health", tags=["health"])
async def health():
    return {
        "status": "ONLINE",
        "backend": "ONLINE",
        "detection_engine": "ACTIVE",
        "blocking_engine": "ACTIVE",
        "blocking_mode": settings.BLOCKING_MODE,
        "database": "CONNECTED",
    }


@app.get("/", tags=["root"])
async def root():
    return {
        "system": "Network Intrusion Detection System",
        "version": "1.0.0",
        "api_docs": "/docs",
        "health": "/api/health",
    }
