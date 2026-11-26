"""
Blocked IPs API routes.
GET  /api/blocked-ips              — list all
POST /api/blocked-ips/{ip}/unblock — unblock an IP
DELETE /api/blocked-ips/clear      — clear all blocks (admin)
GET  /api/ips/{ip}                 — IP investigation summary
GET  /api/ips/{ip}/events          — all events from this IP
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, distinct

from app.database import get_db
from app.models.blocked_ip import BlockedIP
from app.models.security_event import SecurityEvent
from app.blocking.manager import BlockingManager

router = APIRouter(tags=["blocked_ips"])
_manager = BlockingManager()


@router.get("/api/blocked-ips")
async def list_blocked_ips(db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(BlockedIP).order_by(desc(BlockedIP.blocked_at))
    )
    return [r.to_dict() for r in result.scalars().all()]


@router.post("/api/blocked-ips/{ip}/unblock")
async def unblock_ip(ip: str, db: AsyncSession = Depends(get_db)):
    success = await _manager.unblock_ip(ip, db)
    if not success:
        raise HTTPException(status_code=404, detail=f"IP {ip} not found in block list")
    return {"message": f"IP {ip} has been unblocked", "ip": ip}


@router.delete("/api/blocked-ips/clear")
async def clear_blocked_ips(db: AsyncSession = Depends(get_db)):
    """Admin: unblock all IPs."""
    await db.execute(BlockedIP.__table__.delete())
    await db.commit()
    return {"message": "All blocked IPs cleared"}


# ─────────────────────────────────────────────────────────────────────────────
# IP Investigation
# ─────────────────────────────────────────────────────────────────────────────

@router.get("/api/ips/{ip}")
async def ip_detail(ip: str, db: AsyncSession = Depends(get_db)):
    """Return full IP investigation summary."""
    # Event stats
    count_result = await db.execute(
        select(func.count(SecurityEvent.id)).where(SecurityEvent.source_ip == ip)
    )
    total_interactions = count_result.scalar() or 0

    if total_interactions == 0:
        raise HTTPException(status_code=404, detail=f"No events found for IP {ip}")

    # First / last seen
    first_result = await db.execute(
        select(func.min(SecurityEvent.timestamp)).where(SecurityEvent.source_ip == ip)
    )
    last_result = await db.execute(
        select(func.max(SecurityEvent.timestamp)).where(SecurityEvent.source_ip == ip)
    )
    first_seen = first_result.scalar()
    last_seen = last_result.scalar()

    # Unique endpoints
    ep_result = await db.execute(
        select(distinct(SecurityEvent.endpoint)).where(SecurityEvent.source_ip == ip)
    )
    endpoints = [r[0] for r in ep_result.all()]

    # Max severity
    sev_map = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}
    sev_result = await db.execute(
        select(SecurityEvent.severity).where(SecurityEvent.source_ip == ip)
    )
    severities = [r[0] for r in sev_result.all()]
    max_severity = max(severities, key=lambda s: sev_map.get(s, 0)) if severities else "LOW"

    # Block status
    block_result = await db.execute(
        select(BlockedIP).where(BlockedIP.ip_address == ip)
    )
    block_record = block_result.scalar_one_or_none()

    return {
        "ip_address": ip,
        "first_seen": first_seen.isoformat() if first_seen else None,
        "last_seen": last_seen.isoformat() if last_seen else None,
        "total_interactions": total_interactions,
        "endpoints_accessed": endpoints,
        "endpoint_count": len(endpoints),
        "max_severity": max_severity,
        "block_status": block_record.to_dict() if block_record else None,
        "is_blocked": block_record.status == "ACTIVE" if block_record else False,
    }


@router.get("/api/ips/{ip}/events")
async def ip_events(
    ip: str,
    limit: int = 100,
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(SecurityEvent)
        .where(SecurityEvent.source_ip == ip)
        .order_by(desc(SecurityEvent.timestamp))
        .limit(limit)
    )
    events = result.scalars().all()
    if not events:
        raise HTTPException(status_code=404, detail=f"No events for IP {ip}")
    return [e.to_dict() for e in events]
