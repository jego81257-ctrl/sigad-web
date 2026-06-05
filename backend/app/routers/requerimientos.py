from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, delete
from typing import Optional
import math

from app.core.database import get_db
from app.core.permissions import require_roles, block_readonly_write
from app.models.all_models import Requerimiento, EquipoLote, Usuario, AuditLog
from app.schemas.schemas import RequerimientoCreate, RequerimientoUpdate, RequerimientoOut, PaginatedResponse
from app.services.historial_service import calcular_avance, evaluar_sla

router = APIRouter()


async def _enrich_req(db: AsyncSession, r: Requerimiento) -> RequerimientoOut:
    equipos_res = await db.execute(select(EquipoLote).where(EquipoLote.id_req == r.id_req))
    equipos = equipos_res.scalars().all()
    ok_count = sum(1 for e in equipos if e.estado_clonado == "OK")
    avance = calcular_avance(equipos)
    r.avance_pct = avance
    sla = evaluar_sla(r.fecha_limite, avance, r.sla_dias or 5, r.created_at)
    ro = RequerimientoOut.model_validate(r)
    ro.equipos_count = len(equipos)
    ro.equipos_ok = ok_count
    ro.sla_alerta = sla["nivel_alerta"]
    ro.en_riesgo = sla["en_riesgo"]
    return ro


@router.get("/")
async def list_requerimientos(
    estado: Optional[str] = None,
    cliente: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "comercial", "tecnico", "qc", "logistica", "readonly")),
):
    q = select(Requerimiento)
    count_q = select(func.count()).select_from(Requerimiento)
    if estado:
        q = q.where(Requerimiento.estado == estado)
        count_q = count_q.where(Requerimiento.estado == estado)
    if cliente:
        q = q.where(Requerimiento.cliente.ilike(f"%{cliente}%"))
        count_q = count_q.where(Requerimiento.cliente.ilike(f"%{cliente}%"))
    total = (await db.execute(count_q)).scalar() or 0
    q = q.order_by(Requerimiento.created_at.desc()).offset((page - 1) * page_size).limit(page_size)
    result = await db.execute(q)
    items = [await _enrich_req(db, r) for r in result.scalars().all()]
    return PaginatedResponse(
        items=items, total=total, page=page, page_size=page_size,
        pages=max(1, math.ceil(total / page_size)),
    )


@router.post("/", response_model=RequerimientoOut, status_code=201)
async def create_requerimiento(
    data: RequerimientoCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "comercial")),
):
    block_readonly_write(current_user)
    existing = await db.execute(select(Requerimiento).where(Requerimiento.id_req == data.id_req))
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail=f"El código {data.id_req} ya existe")

    req = Requerimiento(**data.model_dump(), usuario_creador_id=current_user.id)
    db.add(req)

    for i in range(1, data.cantidad + 1):
        eq = EquipoLote(
            id_req=data.id_req,
            num_item=f"{i:03d}",
            hostname=f"PC-{data.id_req}-{i:03d}",
            tecnico="Sin Asignar",
            estado_general="Recibido",
        )
        db.add(eq)

    log = AuditLog(usuario=current_user.username, accion="CREATE_REQ",
                   entidad="requerimiento", entidad_id=data.id_req,
                   detalle=f"Cliente: {data.cliente}, Cantidad: {data.cantidad}")
    db.add(log)
    await db.commit()
    await db.refresh(req)
    return await _enrich_req(db, req)


@router.get("/{id_req}", response_model=RequerimientoOut)
async def get_requerimiento(
    id_req: str,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "comercial", "tecnico", "qc", "logistica", "readonly")),
):
    result = await db.execute(select(Requerimiento).where(Requerimiento.id_req == id_req))
    req = result.scalar_one_or_none()
    if not req:
        raise HTTPException(status_code=404, detail="Requerimiento no encontrado")
    return await _enrich_req(db, req)


@router.patch("/{id_req}", response_model=RequerimientoOut)
async def update_requerimiento(
    id_req: str,
    data: RequerimientoUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "comercial", "tecnico")),
):
    block_readonly_write(current_user)
    result = await db.execute(select(Requerimiento).where(Requerimiento.id_req == id_req))
    req = result.scalar_one_or_none()
    if not req:
        raise HTTPException(status_code=404, detail="No encontrado")

    for k, v in data.model_dump(exclude_none=True).items():
        setattr(req, k, v)

    log = AuditLog(usuario=current_user.username, accion="UPDATE_REQ",
                   entidad="requerimiento", entidad_id=id_req)
    db.add(log)
    await db.commit()
    await db.refresh(req)
    return await _enrich_req(db, req)


@router.delete("/{id_req}", status_code=204)
async def delete_requerimiento(
    id_req: str,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin")),
):
    await db.execute(delete(Requerimiento).where(Requerimiento.id_req == id_req))
    await db.commit()
