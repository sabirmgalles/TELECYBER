import uuid
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_permission
from app.database.session import get_db
from app.models.security import SecurityEvent, Incident, Alert, IncidentStatus, Severity

router = APIRouter(prefix="/api/security", tags=["cybersecurity"])


@router.get("/summary")
async def security_summary(
    db: AsyncSession = Depends(get_db),
    _=Depends(require_permission("cyber:read")),
):
    total = (await db.execute(select(func.count()).select_from(Incident))).scalar_one()
    critical = (
        await db.execute(select(func.count()).select_from(Incident).where(Incident.severity == Severity.CRITICAL))
    ).scalar_one()
    active = (
        await db.execute(
            select(func.count()).select_from(Incident).where(Incident.status != IncidentStatus.RESOLVED)
        )
    ).scalar_one()
    return {"total_incidents": total, "critical_incidents": critical, "active_incidents": active}


@router.get("/incidents")
async def list_incidents(
    severity: str | None = None,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_permission("incidents:read")),
):
    query = select(Incident).order_by(Incident.created_at.desc())
    if severity:
        query = query.where(Incident.severity == severity)
    result = await db.execute(query)
    return result.scalars().all()


@router.patch("/incidents/{incident_id}/status")
async def update_incident_status(
    incident_id: uuid.UUID,
    new_status: IncidentStatus,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_permission("incidents:write")),
):
    incident = await db.get(Incident, incident_id)
    if not incident:
        raise HTTPException(404, "Incident not found.")
    incident.status = new_status
    await db.commit()
    return incident


@router.get("/alerts")
async def list_alerts(
    db: AsyncSession = Depends(get_db),
    _=Depends(require_permission("alerts:read")),
):
    result = await db.execute(select(Alert).order_by(Alert.created_at.desc()))
    return result.scalars().all()
