import uuid
from datetime import datetime

from sqlalchemy import String, Float, Integer, ForeignKey, DateTime, func, Enum
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID

from app.database.session import Base
from app.models.site import Technology


class Cell(Base):
    __tablename__ = "cells"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    cell_code: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    site_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("sites.id"), index=True)
    technology: Mapped[Technology] = mapped_column(Enum(Technology))

    frequency_mhz: Mapped[float] = mapped_column(Float)
    band: Mapped[str] = mapped_column(String(20))
    pci: Mapped[int] = mapped_column(Integer)
    tac: Mapped[int] = mapped_column(Integer)

    # Radio KPIs (latest snapshot — historical values live in NetworkMetric)
    rsrp: Mapped[float] = mapped_column(Float)   # dBm
    rsrq: Mapped[float] = mapped_column(Float)   # dB
    sinr: Mapped[float] = mapped_column(Float)   # dB
    cqi: Mapped[float] = mapped_column(Float)

    traffic_gb: Mapped[float] = mapped_column(Float, default=0)
    connected_users: Mapped[int] = mapped_column(Integer, default=0)
    latency_ms: Mapped[float] = mapped_column(Float, default=0)
    packet_loss_pct: Mapped[float] = mapped_column(Float, default=0)
    availability_pct: Mapped[float] = mapped_column(Float, default=99.9)

    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())
