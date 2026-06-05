from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.core.database import get_db
from app.core.permissions import require_roles, block_readonly_write
from app.models.all_models import NoConformidad, EquipoLote, Usuario
from app.schemas.schemas import NoConformidadCreate, NoConformidadOut

router = APIRouter()


@router.get("/", response_model=List[NoConformidadOut])
async def list_no_conformidades(
    id_req: str = None,
    resuelto: bool = None,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "qc", "tecnico", "readonly")),
):
    q = select(NoConformidad)
    if id_req:
        q = q.where(NoConformidad.id_req == id_req)
    if resuelto is not None:
        q = q.where(NoConformidad.resuelto == resuelto)
    q = q.order_by(NoConformidad.fecha.desc())
    result = await db.execute(q)
    return [NoConformidadOut.model_validate(n) for n in result.scalars().all()]


@router.post("/", response_model=NoConformidadOut, status_code=201)
async def create_no_conformidad(
    data: NoConformidadCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "qc", "tecnico")),
):
    block_readonly_write(current_user)
    eq_res = await db.execute(select(EquipoLote).where(EquipoLote.id == data.equipo_id))
    equipo = eq_res.scalar_one_or_none()
    if not equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")

    nc = NoConformidad(**data.model_dump(), id_req=data.id_req or equipo.id_req)
    db.add(nc)
    equipo.intentos_qc = (equipo.intentos_qc or 0) + 1
    equipo.estado_qc = "Rechazado"
    await db.commit()
    await db.refresh(nc)
    return NoConformidadOut.model_validate(nc)


@router.patch("/{nc_id}/resolver")
async def resolver(
    nc_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "qc")),
):
    result = await db.execute(select(NoConformidad).where(NoConformidad.id == nc_id))
    nc = result.scalar_one_or_none()
    if not nc:
        raise HTTPException(status_code=404, detail="No encontrada")
    from datetime import datetime
    nc.resuelto = True
    nc.fecha_resolucion = datetime.utcnow()
    await db.commit()
    return {"ok": True}
