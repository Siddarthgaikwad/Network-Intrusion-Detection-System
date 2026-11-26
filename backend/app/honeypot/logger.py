"""
Honeypot logger — extracts request info and persists a security event,
then triggers the detection engine and blocking manager.

Every call to log_honeypot_request() is the ENTRY POINT for the full pipeline:
  Request → Log → Detect → Block → Broadcast
"""
import json
import logging
from datetime import datetime, timezone
from fastapi import Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.security_event import SecurityEvent
from app.detection.engine import DetectionEngine
from app.blocking.manager import BlockingManager
from app.honeypot.events import event_broadcaster

logger = logging.getLogger(__name__)
detection_engine = DetectionEngine()
blocking_manager = BlockingManager()


def _extract_ip(request: Request) -> str:
    """Extract real client IP, respecting proxy headers."""
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    real_ip = request.headers.get("X-Real-IP")
    if real_ip:
        return real_ip.strip()
    if request.client:
        return request.client.host
    return "unknown"


async def log_honeypot_request(
    request: Request,
    db: AsyncSession,
    endpoint: str,
    event_type: str = "HONEYPOT_INTERACTION",
    extra_metadata: dict = None,
) -> SecurityEvent:
    """
    Full pipeline: log → detect → block → broadcast.
    Returns the created SecurityEvent.
    """
    source_ip = _extract_ip(request)
    method = request.method
    user_agent = request.headers.get("User-Agent", "unknown")
    timestamp = datetime.now(timezone.utc)

    # Build metadata safely (no real secrets)
    meta = {
        "query_params": dict(request.query_params),
        "headers_subset": {
            k: v for k, v in request.headers.items()
            if k.lower() in ("user-agent", "accept", "content-type", "host", "referer")
        },
    }
    if extra_metadata:
        meta.update(extra_metadata)

    # --- Detection ---
    detection_result = await detection_engine.analyze(
        source_ip=source_ip,
        method=method,
        endpoint=endpoint,
        event_type=event_type,
        db=db,
    )

    severity = detection_result["severity"]
    detection_reason = detection_result["reason"]
    request_count = detection_result["request_count"]

    # --- Blocking ---
    should_block = detection_result["should_block"]
    blocked = False
    if should_block:
        blocked = await blocking_manager.block_ip(
            ip=source_ip,
            reason=detection_reason,
            db=db,
        )

    # --- Persist event ---
    event = SecurityEvent(
        source_ip=source_ip,
        timestamp=timestamp,
        method=method,
        endpoint=endpoint,
        user_agent=user_agent,
        event_type=event_type,
        severity=severity,
        detection_reason=detection_reason,
        status="BLOCKED" if blocked else "DETECTED",
        blocked=blocked,
        request_count=request_count,
        metadata_=json.dumps(meta),
    )
    db.add(event)
    await db.commit()
    await db.refresh(event)

    logger.info(
        f"[HONEYPOT] {method} {endpoint} from {source_ip} | "
        f"severity={severity} blocked={blocked}"
    )

    # --- Broadcast to SSE clients ---
    await event_broadcaster.broadcast(event.to_dict())

    return event
