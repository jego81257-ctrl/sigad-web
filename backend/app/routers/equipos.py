from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, or_
from typing import List, Optional

from app.core.database import get_db
from app.core.permissions import require_roles
from app.models.all_models import EquipoLote, HistorialEquipo, Usuario
from app.schemas.schemas import HistorialOut, EquipoOut

router = APIRouter()


@router.get("/buscar", response_model=List[EquipoOut])
async def buscar_equipos(
    q: str = Query(..., min_length=2),
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "tecnico", "qc", "logistica", "readonly", "comercial")),
):
    pattern = f"%{q}%"
    result = await db.execute(
        select(EquipoLote).where(
            or_(
                EquipoLote.num_serie.ilike(pattern),
                EquipoLote.hostname.ilike(pattern),
                EquipoLote.mac_address.ilike(pattern),
                EquipoLote.asset_tag.ilike(pattern),
                EquipoLote.num_lote.ilike(pattern),
            )
        ).limit(50)
    )
    return [EquipoOut.model_validate(e) for e in result.scalars().all()]


@router.get("/{equipo_id}/historial", response_model=List[HistorialOut])
async def get_historial(
    equipo_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "tecnico", "qc", "logistica", "readonly")),
):
    eq = await db.execute(select(EquipoLote).where(EquipoLote.id == equipo_id))
    if not eq.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Equipo no encontrado")
    result = await db.execute(
        select(HistorialEquipo).where(HistorialEquipo.equipo_id == equipo_id).order_by(HistorialEquipo.fecha)
    )
    return [HistorialOut.model_validate(h) for h in result.scalars().all()]
