"""
BlockedIP model — tracks every IP address that has been blocked.
"""
from sqlalchemy import Column, Integer, String, DateTime, Text, Index
from sqlalchemy.sql import func
from app.database import Base


class BlockedIP(Base):
    __tablename__ = "blocked_ips"

    id = Column(Integer, primary_key=True, index=True)
    ip_address = Column(String(45), nullable=False, unique=True, index=True)
    blocked_at = Column(DateTime(timezone=True), server_default=func.now())
    reason = Column(Text, nullable=True)
    status = Column(String(16), nullable=False, default="ACTIVE")  # ACTIVE | UNBLOCKED | EXPIRED
    expires_at = Column(DateTime(timezone=True), nullable=True)
    unblocked_at = Column(DateTime(timezone=True), nullable=True)

    __table_args__ = (
        Index("ix_blocked_ips_status", "status"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "ip_address": self.ip_address,
            "blocked_at": self.blocked_at.isoformat() if self.blocked_at else None,
            "reason": self.reason,
            "status": self.status,
            "expires_at": self.expires_at.isoformat() if self.expires_at else None,
            "unblocked_at": self.unblocked_at.isoformat() if self.unblocked_at else None,
        }
