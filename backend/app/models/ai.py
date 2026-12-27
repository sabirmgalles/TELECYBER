import uuid
from datetime import datetime

from sqlalchemy import String, Float, DateTime, Text, JSON, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID

from app.database.session import Base


class AIAnalysis(Base):
    """Result of a single anomaly-detection / threat-classification run."""
    __tablename__ = "ai_analyses"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    target_type: Mapped[str] = mapped_column(String(30))   # "cell" | "traffic" | "security_event"
    target_id: Mapped[str] = mapped_column(String(60))
    prediction: Mapped[str] = mapped_column(String(60))     # e.g. "Normal", "DDoS"
    confidence: Mapped[float] = mapped_column(Float)
    risk_score: Mapped[float] = mapped_column(Float)
    explanation: Mapped[str] = mapped_column(Text)
    model_name: Mapped[str] = mapped_column(String(60))     # e.g. "IsolationForest-v1"
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class Prediction(Base):
    """Forward-looking prediction, e.g. congestion / outage probability."""
    __tablename__ = "predictions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    subject: Mapped[str] = mapped_column(String(120))       # e.g. "Cell GAFSA-05"
    metric: Mapped[str] = mapped_column(String(60))         # "congestion" | "outage" | "kpi_degradation"
    probability_pct: Mapped[float] = mapped_column(Float)
    horizon_hours: Mapped[int] = mapped_column(default=24)
    confidence_interval: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())


class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    user_id: Mapped[uuid.UUID | None] = mapped_column(UUID(as_uuid=True), nullable=True)
    action: Mapped[str] = mapped_column(String(80))          # "LOGIN", "ALERT_RESOLVED", ...
    resource: Mapped[str] = mapped_column(String(120))
    ip_address: Mapped[str] = mapped_column(String(45))
    metadata_json: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
