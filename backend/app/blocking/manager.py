"""
Blocking Manager — handles IP blocking in SAFE simulation mode (default).

SAFETY RULE:
  BLOCKING_MODE=simulation (default):
    - Adds IP to blocked_ips table only.
    - No OS/firewall changes.

  BLOCKING_MODE=firewall:
    - ONLY for explicitly configured isolated private lab.
    - Requires FIREWALL_ALLOWED_RANGES setting.
    - Will refuse to block public IPs.
    - Logs every action.
    - (Not implemented in demo — simulation is sufficient for college demo.)
"""
import logging
import ipaddress
from datetime import datetime, timezone, timedelta
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.models.blocked_ip import BlockedIP
from app.config import settings

logger = logging.getLogger(__name__)

# Private / link-local ranges — only these can ever be blocked in firewall mode
_PRIVATE_RANGES = [
    ipaddress.IPv4Network("10.0.0.0/8"),
    ipaddress.IPv4Network("172.16.0.0/12"),
    ipaddress.IPv4Network("192.168.0.0/16"),
    ipaddress.IPv4Network("127.0.0.0/8"),
    ipaddress.IPv6Network("::1/128"),
    ipaddress.IPv6Network("fc00::/7"),
]


def _is_private_or_loopback(ip_str: str) -> bool:
    try:
        addr = ipaddress.ip_address(ip_str)
        return addr.is_private or addr.is_loopback or addr.is_link_local
    except ValueError:
        return False


class BlockingManager:

    async def is_blocked(self, ip: str, db: AsyncSession) -> bool:
        """Return True if IP has an ACTIVE block that has not expired."""
        result = await db.execute(
            select(BlockedIP).where(
                BlockedIP.ip_address == ip,
                BlockedIP.status == "ACTIVE",
            )
        )
        record = result.scalar_one_or_none()
        if record is None:
            return False
        # Check expiry — SQLite stores naive datetimes, compare without tzinfo
        if record.expires_at:
            now_naive = datetime.utcnow()
            expires = record.expires_at
            if expires.tzinfo is not None:
                expires = expires.replace(tzinfo=None)
            if expires < now_naive:
                record.status = "EXPIRED"
                await db.commit()
                return False
        return True

    async def block_ip(self, ip: str, reason: str, db: AsyncSession) -> bool:
        """
        Block an IP address.
        In simulation mode: database only.
        Returns True if block was applied (False if already blocked).
        """
        # Never block empty/unknown
        if not ip or ip == "unknown":
            return False

        # Check if already blocked
        if await self.is_blocked(ip, db):
            logger.debug(f"[BLOCKING] {ip} is already blocked.")
            return True  # still counts as blocked

        # Check if a record exists (unblocked/expired)
        result = await db.execute(
            select(BlockedIP).where(BlockedIP.ip_address == ip)
        )
        existing = result.scalar_one_or_none()

        expires = datetime.now(timezone.utc) + timedelta(
            minutes=settings.BLOCK_DURATION_MINUTES
        )

        if existing:
            existing.status = "ACTIVE"
            existing.blocked_at = datetime.now(timezone.utc)
            existing.reason = reason
            existing.expires_at = expires
            existing.unblocked_at = None
        else:
            block = BlockedIP(
                ip_address=ip,
                reason=reason,
                status="ACTIVE",
                expires_at=expires,
            )
            db.add(block)

        await db.commit()

        mode = settings.BLOCKING_MODE
        if mode == "simulation":
            logger.info(f"[BLOCKING][SIMULATION] IP {ip} added to block list. Reason: {reason}")
        elif mode == "firewall":
            # Safety gate — only private IPs, only if explicitly configured
            if not _is_private_or_loopback(ip):
                logger.warning(
                    f"[BLOCKING][FIREWALL] Refused to apply firewall rule for public IP {ip}. "
                    "Safety constraint: only private/loopback IPs may be blocked in firewall mode."
                )
            else:
                logger.info(
                    f"[BLOCKING][FIREWALL] Would apply OS firewall rule for {ip} "
                    "(firewall integration not active in demo build)."
                )

        return True

    async def unblock_ip(self, ip: str, db: AsyncSession) -> bool:
        """Unblock an IP — simulation only, sets status to UNBLOCKED."""
        result = await db.execute(
            select(BlockedIP).where(BlockedIP.ip_address == ip)
        )
        record = result.scalar_one_or_none()
        if not record:
            return False
        record.status = "UNBLOCKED"
        record.unblocked_at = datetime.now(timezone.utc)
        await db.commit()
        logger.info(f"[BLOCKING] IP {ip} unblocked.")
        return True

    async def get_all_blocked(self, db: AsyncSession) -> list:
        result = await db.execute(
            select(BlockedIP).order_by(BlockedIP.blocked_at.desc())
        )
        return [r.to_dict() for r in result.scalars().all()]
