"""
Security Events API routes.
GET /api/events          — paginated list
GET /api/events/recent   — last 50 events
GET /api/events/{id}     — single event detail
DELETE /api/events/clear — admin: clear all events
GET /api/events/export   — CSV or JSON export
"""
import csv
import io
import json
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc

from app.database import get_db
from app.models.security_event import SecurityEvent

router = APIRouter(prefix="/api/events", tags=["events"])


@router.get("")
async def list_events(
    skip: int = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    severity: str = Query(None),
    blocked: bool = Query(None),
    source_ip: str = Query(None),
    db: AsyncSession = Depends(get_db),
):
    q = select(SecurityEvent).order_by(desc(SecurityEvent.timestamp))
    if severity:
        q = q.where(SecurityEvent.severity == severity.upper())
    if blocked is not None:
        q = q.where(SecurityEvent.blocked == blocked)
    if source_ip:
        q = q.where(SecurityEvent.source_ip == source_ip)
    q = q.offset(skip).limit(limit)
    result = await db.execute(q)
    events = result.scalars().all()

    count_q = select(func.count(SecurityEvent.id))
    if severity:
        count_q = count_q.where(SecurityEvent.severity == severity.upper())
    if blocked is not None:
        count_q = count_q.where(SecurityEvent.blocked == blocked)
    if source_ip:
        count_q = count_q.where(SecurityEvent.source_ip == source_ip)
    total = (await db.execute(count_q)).scalar()

    return {"total": total, "events": [e.to_dict() for e in events]}


@router.get("/recent")
async def recent_events(
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(SecurityEvent)
        .order_by(desc(SecurityEvent.timestamp))
        .limit(limit)
    )
    return [e.to_dict() for e in result.scalars().all()]


@router.get("/export")
async def export_events(
    format: str = Query("csv", pattern="^(csv|json)$"),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(SecurityEvent).order_by(desc(SecurityEvent.timestamp))
    )
    events = [e.to_dict() for e in result.scalars().all()]

    if format == "json":
        content = json.dumps(events, indent=2)
        return StreamingResponse(
            io.StringIO(content),
            media_type="application/json",
            headers={"Content-Disposition": "attachment; filename=security_events.json"},
        )
    else:
        output = io.StringIO()
        if events:
            writer = csv.DictWriter(output, fieldnames=events[0].keys())
            writer.writeheader()
            writer.writerows(events)
        output.seek(0)
        return StreamingResponse(
            output,
            media_type="text/csv",
            headers={"Content-Disposition": "attachment; filename=security_events.csv"},
        )


@router.get("/{event_id}")
async def get_event(event_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(SecurityEvent).where(SecurityEvent.id == event_id)
    )
    event = result.scalar_one_or_none()
    if not event:
        raise HTTPException(status_code=404, detail="Event not found")
    return event.to_dict()


@router.delete("/clear")
async def clear_events(db: AsyncSession = Depends(get_db)):
    """Admin: clear all security events (local demo use only)."""
    await db.execute(SecurityEvent.__table__.delete())
    await db.commit()
    return {"message": "All security events cleared"}
