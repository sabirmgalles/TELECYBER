import uuid
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import require_permission
from app.database.session import get_db
from app.models.site import Site
from app.models.cell import Cell

router = APIRouter(prefix="/api/sites", tags=["telecom"])


@router.get("")
async def list_sites(
    technology: str | None = None,
    status_filter: str | None = Query(None, alias="status"),
    db: AsyncSession = Depends(get_db),
    _=Depends(require_permission("sites:read")),
):
    query = select(Site)
    if technology:
        query = query.where(Site.technology == technology)
    if status_filter:
        query = query.where(Site.status == status_filter)
    result = await db.execute(query)
    return result.scalars().all()


@router.get("/{site_id}")
async def get_site(
    site_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
    _=Depends(require_permission("sites:read")),
):
    site = await db.get(Site, site_id)
    if not site:
        raise HTTPException(404, "Site not found.")
    cells = (await db.execute(select(Cell).where(Cell.site_id == site_id))).scalars().all()
    return {"site": site, "cells": cells}
