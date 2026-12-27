import enum
import uuid
from datetime import date, datetime

from sqlalchemy import String, Float, Integer, Date, DateTime, Enum, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID

from app.database.session import Base


class Technology(str, enum.Enum):
    G2 = "2G"
    G3 = "3G"
    G4 = "4G"
    G5 = "5G"
    FTTH = "FTTH"


class SiteStatus(str, enum.Enum):
    ACTIVE = "ACTIVE"
    DEGRADED = "DEGRADED"
    DOWN = "DOWN"
    MAINTENANCE = "MAINTENANCE"


class Site(Base):
    __tablename__ = "sites"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    site_code: Mapped[str] = mapped_column(String(30), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(120))
    operator: Mapped[str] = mapped_column(String(80))
    latitude: Mapped[float] = mapped_column(Float)
    longitude: Mapped[float] = mapped_column(Float)
    technology: Mapped[Technology] = mapped_column(Enum(Technology))
    status: Mapped[SiteStatus] = mapped_column(Enum(SiteStatus), default=SiteStatus.ACTIVE)
    cell_count: Mapped[int] = mapped_column(Integer, default=0)
    installation_date: Mapped[date] = mapped_column(Date)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
