"""
SecurityEvent model — persists every honeypot interaction as a security event.
"""
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Text, Index, Float
from sqlalchemy.sql import func
from app.database import Base


class SecurityEvent(Base):
    __tablename__ = "security_events"

    id = Column(Integer, primary_key=True, index=True)
    source_ip = Column(String(45), nullable=False, index=True)
    timestamp = Column(DateTime(timezone=True), server_default=func.now(), index=True)
    method = Column(String(10), nullable=False, default="GET")
    endpoint = Column(String(512), nullable=False)
    user_agent = Column(Text, nullable=True)
    event_type = Column(String(64), nullable=False, default="HONEYPOT_INTERACTION")
    severity = Column(String(16), nullable=False, default="MEDIUM", index=True)
    detection_reason = Column(Text, nullable=True)
    status = Column(String(32), nullable=False, default="DETECTED")
    blocked = Column(Boolean, default=False, index=True)
    request_count = Column(Integer, default=1)
    metadata_ = Column("metadata", Text, nullable=True)  # JSON string

    __table_args__ = (
        Index("ix_security_events_source_ip_timestamp", "source_ip", "timestamp"),
        Index("ix_security_events_severity_blocked", "severity", "blocked"),
    )

    def to_dict(self):
        return {
            "id": self.id,
            "source_ip": self.source_ip,
            "timestamp": self.timestamp.isoformat() if self.timestamp else None,
            "method": self.method,
            "endpoint": self.endpoint,
            "user_agent": self.user_agent,
            "event_type": self.event_type,
            "severity": self.severity,
            "detection_reason": self.detection_reason,
            "status": self.status,
            "blocked": self.blocked,
            "request_count": self.request_count,
            "metadata": self.metadata_,
        }
