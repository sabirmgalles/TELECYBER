import enum
import uuid
from datetime import datetime

from sqlalchemy import String, Boolean, DateTime, Enum, func
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID

from app.database.session import Base


class RoleEnum(str, enum.Enum):
    ADMIN = "ADMIN"
    SOC_ANALYST = "SOC_ANALYST"
    NETWORK_ENGINEER = "NETWORK_ENGINEER"
    DATA_ANALYST = "DATA_ANALYST"


class User(Base):
    __tablename__ = "users"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    first_name: Mapped[str] = mapped_column(String(80), nullable=False)
    last_name: Mapped[str] = mapped_column(String(80), nullable=False)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[RoleEnum] = mapped_column(Enum(RoleEnum), default=RoleEnum.DATA_ANALYST, nullable=False)

    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_email_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    mfa_enabled: Mapped[bool] = mapped_column(Boolean, default=False)
    mfa_secret: Mapped[str | None] = mapped_column(String(64), nullable=True)

    failed_login_attempts: Mapped[int] = mapped_column(default=0)
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now())

    # Permissions per role — enforced again in app/api/deps.py at the API layer.
    PERMISSIONS = {
        RoleEnum.ADMIN: {"*"},
        RoleEnum.SOC_ANALYST: {"cyber:read", "cyber:write", "alerts:read", "alerts:write", "incidents:read", "incidents:write"},
        RoleEnum.NETWORK_ENGINEER: {"telecom:read", "telecom:write", "kpis:read", "sites:read", "sites:write", "cells:read", "cells:write"},
        RoleEnum.DATA_ANALYST: {"analytics:read", "reports:read", "reports:write", "ai:read"},
    }
