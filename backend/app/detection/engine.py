"""
Detection Engine — orchestrates the analysis of each honeypot request.

Queries the database for historical request counts from the same IP,
then applies the rules to compute severity and blocking decision.
"""
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, distinct

from app.models.security_event import SecurityEvent
from app.detection import rules as detection_rules
from app.config import settings

logger = logging.getLogger(__name__)


class DetectionEngine:
    """
    Stateless engine — all state comes from the database.
    Each call to analyze() is independent and reproducible.
    """

    async def analyze(
        self,
        source_ip: str,
        method: str,
        endpoint: str,
        event_type: str,
        db: AsyncSession,
    ) -> dict:
        """
        Returns a dict with:
          - severity: str
          - reason: str
          - should_block: bool
          - request_count: int
          - unique_endpoints: int
        """
        # Count all previous requests from this IP
        count_result = await db.execute(
            select(func.count(SecurityEvent.id)).where(
                SecurityEvent.source_ip == source_ip
            )
        )
        request_count = (count_result.scalar() or 0) + 1  # +1 for current request

        # Count unique endpoints from this IP
        endpoint_result = await db.execute(
            select(func.count(distinct(SecurityEvent.endpoint))).where(
                SecurityEvent.source_ip == source_ip
            )
        )
        unique_endpoints = (endpoint_result.scalar() or 0)
        # Add current endpoint if not seen before (approximate)
        unique_endpoints += 1

        # Apply detection rules
        severity, reason = detection_rules.calculate_severity(
            request_count=request_count,
            unique_endpoints=unique_endpoints,
            endpoint=endpoint,
            event_type=event_type,
        )

        block = detection_rules.should_block(
            request_count=request_count,
            severity=severity,
            threshold=settings.BLOCK_THRESHOLD,
        )

        logger.debug(
            f"[DETECTION] IP={source_ip} count={request_count} "
            f"endpoints={unique_endpoints} severity={severity} block={block}"
        )

        return {
            "severity": severity,
            "reason": reason,
            "should_block": block,
            "request_count": request_count,
            "unique_endpoints": unique_endpoints,
        }
