from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from datetime import date

from app.core.database import get_db
from app.core.permissions import require_roles, block_readonly_write
from app.models.all_models import ProduccionRegistro, EquipoLote, Usuario
from app.schemas.schemas import ProduccionRegistroCreate, ProduccionRegistroOut

router = APIRouter()


@router.get("/", response_model=List[ProduccionRegistroOut])
async def list_produccion(
    fecha: Optional[date] = None,
    tecnico: Optional[str] = None,
    estado: Optional[str] = None,
    id_req: Optional[str] = None,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "tecnico", "qc", "readonly")),
):
    q = select(ProduccionRegistro)
    if fecha:
        q = q.where(ProduccionRegistro.fecha == fecha)
    if tecnico:
        q = q.where(ProduccionRegistro.tecnico.ilike(f"%{tecnico}%"))
    if estado:
        q = q.where(ProduccionRegistro.estado == estado)
    if id_req:
        q = q.where(ProduccionRegistro.id_req == id_req)
    q = q.order_by(ProduccionRegistro.fecha.desc(), ProduccionRegistro.id.desc())
    result = await db.execute(q)
    return [ProduccionRegistroOut.model_validate(r) for r in result.scalars().all()]


@router.post("/", response_model=ProduccionRegistroOut, status_code=201)
async def create_registro(
    data: ProduccionRegistroCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "tecnico")),
):
    block_readonly_write(current_user)
    eq_res = await db.execute(select(EquipoLote).where(EquipoLote.id == data.equipo_id))
    if not eq_res.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Equipo no encontrado")

    reg = ProduccionRegistro(**data.model_dump(), tecnico_id=current_user.id)
    db.add(reg)
    await db.commit()
    await db.refresh(reg)
    return ProduccionRegistroOut.model_validate(reg)


@router.get("/metricas")
async def metricas_produccion(
    fecha: Optional[date] = None,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "tecnico", "readonly")),
):
    from sqlalchemy import func
    q = select(
        ProduccionRegistro.tecnico,
        func.count().label("total"),
    ).group_by(ProduccionRegistro.tecnico)
    if fecha:
        q = q.where(ProduccionRegistro.fecha == fecha)
    result = await db.execute(q)
    return [{"tecnico": r[0], "total": r[1]} for r in result.all()]
