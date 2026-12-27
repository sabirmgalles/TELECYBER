import enum
import uuid
from datetime import datetime

from sqlalchemy import String, Float, Integer, DateTime, Enum, Text, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID

from app.database.session import Base


class Severity(str, enum.Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"
    CRITICAL = "CRITICAL"


class AttackType(str, enum.Enum):
    DDOS = "DDoS"
    BRUTE_FORCE = "Brute Force"
    PORT_SCAN = "Port Scan"
    BOTNET = "Botnet"
    WEB_ATTACK = "Web Attack"
    MALWARE = "Malware"
    SUSPICIOUS_TRAFFIC = "Suspicious Traffic"
    UNAUTHORIZED_ACCESS = "Unauthorized Access"
    ANOMALOUS_BEHAVIOR = "Anomalous Network Behavior"


class IncidentStatus(str, enum.Enum):
    NEW = "NEW"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    INVESTIGATING = "INVESTIGATING"
    RESOLVED = "RESOLVED"


class SecurityEvent(Base):
    __tablename__ = "security_events"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    timestamp: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    source_ip: Mapped[str] = mapped_column(String(45))
    destination_ip: Mapped[str] = mapped_column(String(45))
    attack_type: Mapped[AttackType] = mapped_column(Enum(AttackType))
    severity: Mapped[Severity] = mapped_column(Enum(Severity))
    confidence_score: Mapped[float] = mapped_column(Float)  # 0-100, from AI classifier
    is_simulated: Mapped[bool] = mapped_column(default=True)


class Incident(Base):
    __tablename__ = "incidents"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    incident_code: Mapped[str] = mapped_column(String(20), unique=True, index=True)
    security_event_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    attack_type: Mapped[AttackType] = mapped_column(Enum(AttackType))
    severity: Mapped[Severity] = mapped_column(Enum(Severity))
    confidence_score: Mapped[float] = mapped_column(Float)
    status: Mapped[IncidentStatus] = mapped_column(Enum(IncidentStatus), default=IncidentStatus.NEW)
    recommended_action: Mapped[str] = mapped_column(Text)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class AlertStatus(str, enum.Enum):
    NEW = "NEW"
    ACKNOWLEDGED = "ACKNOWLEDGED"
    INVESTIGATING = "INVESTIGATING"
    RESOLVED = "RESOLVED"


class Alert(Base):
    __tablename__ = "alerts"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    alert_type: Mapped[str] = mapped_column(String(60))
    source: Mapped[str] = mapped_column(String(120))
    severity: Mapped[Severity] = mapped_column(Enum(Severity))
    description: Mapped[str] = mapped_column(Text)
    ai_confidence: Mapped[float] = mapped_column(Float, default=0)
    status: Mapped[AlertStatus] = mapped_column(Enum(AlertStatus), default=AlertStatus.NEW)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
