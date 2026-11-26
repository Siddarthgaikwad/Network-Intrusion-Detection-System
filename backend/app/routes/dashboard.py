"""
Dashboard stats API + SSE real-time stream.
GET /api/dashboard/stats   — aggregated metrics
GET /api/dashboard/stream  — SSE endpoint for live updates
GET /api/dashboard/timeline — events over time
"""
import asyncio
import json
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, distinct

from app.database import get_db
from app.models.security_event import SecurityEvent
from app.models.blocked_ip import BlockedIP
from app.honeypot.events import event_broadcaster

router = APIRouter(prefix="/api/dashboard", tags=["dashboard"])


@router.get("/stats")
async def dashboard_stats(
    period: str = Query("all", pattern="^(15m|1h|24h|all)$"),
    db: AsyncSession = Depends(get_db),
):
    now = datetime.now(timezone.utc)
    cutoff = None
    if period == "15m":
        cutoff = now - timedelta(minutes=15)
    elif period == "1h":
        cutoff = now - timedelta(hours=1)
    elif period == "24h":
        cutoff = now - timedelta(hours=24)

    def _apply_cutoff(q):
        if cutoff:
            return q.where(SecurityEvent.timestamp >= cutoff)
        return q

    # Total events
    total_q = _apply_cutoff(select(func.count(SecurityEvent.id)))
    total_events = (await db.execute(total_q)).scalar() or 0

    # Active threats (HIGH + CRITICAL, not blocked)
    threat_q = _apply_cutoff(
        select(func.count(SecurityEvent.id)).where(
            SecurityEvent.severity.in_(["HIGH", "CRITICAL"]),
            SecurityEvent.blocked == False,
        )
    )
    active_threats = (await db.execute(threat_q)).scalar() or 0

    # Blocked IPs
    blocked_q = select(func.count(BlockedIP.id)).where(BlockedIP.status == "ACTIVE")
    blocked_ips = (await db.execute(blocked_q)).scalar() or 0

    # Honeypot interactions
    hp_q = _apply_cutoff(select(func.count(SecurityEvent.id)))
    honeypot_interactions = (await db.execute(hp_q)).scalar() or 0

    # Severity breakdown
    sev_result = await db.execute(
        _apply_cutoff(
            select(SecurityEvent.severity, func.count(SecurityEvent.id))
            .group_by(SecurityEvent.severity)
        )
    )
    severity_dist = {row[0]: row[1] for row in sev_result.all()}

    # Top attacking IPs
    top_ips_result = await db.execute(
        _apply_cutoff(
            select(SecurityEvent.source_ip, func.count(SecurityEvent.id).label("count"))
            .group_by(SecurityEvent.source_ip)
            .order_by(desc("count"))
            .limit(10)
        )
    )
    top_ips = [{"ip": r[0], "count": r[1]} for r in top_ips_result.all()]

    # Most targeted endpoints
    top_endpoints_result = await db.execute(
        _apply_cutoff(
            select(SecurityEvent.endpoint, func.count(SecurityEvent.id).label("count"))
            .group_by(SecurityEvent.endpoint)
            .order_by(desc("count"))
            .limit(10)
        )
    )
    top_endpoints = [{"endpoint": r[0], "count": r[1]} for r in top_endpoints_result.all()]

    # Last event timestamp
    last_event_result = await db.execute(
        select(func.max(SecurityEvent.timestamp))
    )
    last_event = last_event_result.scalar()

    # Unique attacker IPs
    unique_ips_result = await db.execute(
        _apply_cutoff(select(func.count(distinct(SecurityEvent.source_ip))))
    )
    unique_ips = (await db.execute(
        _apply_cutoff(select(func.count(distinct(SecurityEvent.source_ip))))
    )).scalar() or 0

    return {
        "total_events": total_events,
        "active_threats": active_threats,
        "blocked_ips": blocked_ips,
        "honeypot_interactions": honeypot_interactions,
        "unique_attacking_ips": unique_ips,
        "severity_distribution": severity_dist,
        "top_attacking_ips": top_ips,
        "top_endpoints": top_endpoints,
        "last_event": last_event.isoformat() if last_event else None,
        "period": period,
        "generated_at": now.isoformat(),
    }


@router.get("/timeline")
async def event_timeline(
    period: str = Query("1h", pattern="^(15m|1h|24h|all)$"),
    db: AsyncSession = Depends(get_db),
):
    """Events grouped by minute/hour for chart rendering."""
    now = datetime.now(timezone.utc)
    if period == "15m":
        cutoff = now - timedelta(minutes=15)
        trunc = "minute"
    elif period == "1h":
        cutoff = now - timedelta(hours=1)
        trunc = "minute"
    elif period == "24h":
        cutoff = now - timedelta(hours=24)
        trunc = "hour"
    else:
        cutoff = now - timedelta(days=7)
        trunc = "hour"

    result = await db.execute(
        select(SecurityEvent.timestamp, SecurityEvent.severity)
        .where(SecurityEvent.timestamp >= cutoff)
        .order_by(SecurityEvent.timestamp)
    )
    rows = result.all()

    # Build time buckets
    buckets = {}
    for row in rows:
        ts = row[0]
        if ts.tzinfo is None:
            ts = ts.replace(tzinfo=timezone.utc)
        if trunc == "minute":
            key = ts.strftime("%H:%M")
        else:
            key = ts.strftime("%Y-%m-%d %H:00")
        if key not in buckets:
            buckets[key] = {"time": key, "total": 0, "LOW": 0, "MEDIUM": 0, "HIGH": 0, "CRITICAL": 0}
        buckets[key]["total"] += 1
        sev = row[1]
        if sev in buckets[key]:
            buckets[key][sev] += 1

    return sorted(buckets.values(), key=lambda x: x["time"])


@router.get("/stream")
async def sse_stream(db: AsyncSession = Depends(get_db)):
    """
    Server-Sent Events stream.
    The frontend connects here and receives live event updates.
    """
    queue = event_broadcaster.subscribe()

    async def event_generator():
        try:
            # Send a heartbeat first
            yield "data: {\"type\":\"connected\"}\n\n"
            while True:
                try:
                    message = await asyncio.wait_for(queue.get(), timeout=30.0)
                    yield f"data: {message}\n\n"
                except asyncio.TimeoutError:
                    # Heartbeat to keep connection alive
                    yield "data: {\"type\":\"heartbeat\"}\n\n"
        except asyncio.CancelledError:
            pass
        finally:
            event_broadcaster.unsubscribe(queue)

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "X-Accel-Buffering": "no",
        },
    )
