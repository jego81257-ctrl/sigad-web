from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user
from app.core.permissions import require_roles, block_readonly_write
from app.models.all_models import Despacho, Requerimiento, EquipoLote, ChecklistQC, Usuario
from app.schemas.schemas import DespachoCreate, DespachoOut

router = APIRouter()


@router.get("/", response_model=List[DespachoOut])
async def list_despachos(db: AsyncSession = Depends(get_db),
                          current_user: Usuario = Depends(require_roles("admin", "logistica", "comercial", "readonly", "tecnico"))):
    result = await db.execute(select(Despacho).order_by(Despacho.created_at.desc()))
    return [DespachoOut.model_validate(d) for d in result.scalars().all()]


@router.post("/", response_model=DespachoOut, status_code=201)
async def create_despacho(data: DespachoCreate, db: AsyncSession = Depends(get_db),
                           current_user: Usuario = Depends(require_roles("admin", "logistica"))):
    block_readonly_write(current_user)

    eq_res = await db.execute(select(EquipoLote).where(EquipoLote.id_req == data.id_req))
    equipos = eq_res.scalars().all()
    sin_qc = [e for e in equipos if e.estado_qc != "Aprobado" and e.qc_visual != "OK"]
    if sin_qc and current_user.rol != "admin":
        raise HTTPException(
            status_code=400,
            detail=f"{len(sin_qc)} equipos sin QC aprobado. Despacho bloqueado.",
        )

    d = Despacho(**data.model_dump())
    db.add(d)

    # Actualizar estado del requerimiento
    req_res = await db.execute(select(Requerimiento).where(Requerimiento.id_req == data.id_req))
    req = req_res.scalar_one_or_none()
    if req:
        req.estado = "Despachado"

    await db.commit()
    await db.refresh(d)
    return DespachoOut.model_validate(d)


@router.patch("/{despacho_id}/estado")
async def update_estado(despacho_id: int, estado: str,
                         db: AsyncSession = Depends(get_db),
                         current_user: Usuario = Depends(get_current_user)):
    result = await db.execute(select(Despacho).where(Despacho.id == despacho_id))
    d = result.scalar_one_or_none()
    if not d:
        raise HTTPException(status_code=404, detail="No encontrado")
    d.estado = estado
    await db.commit()
    return {"ok": True}