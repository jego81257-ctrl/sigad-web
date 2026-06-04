from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from typing import List
import io

from app.core.database import get_db
from app.core.permissions import require_roles, block_readonly_write
from app.models.all_models import EquipoLote, Usuario, AuditLog
from app.schemas.schemas import EquipoCreate, EquipoUpdate, EquipoOut, EquipoBulkUpdate
from app.services.excel_service import generar_excel_lote
from app.services.historial_service import registrar_evento, registrar_cambio_estado

router = APIRouter()


@router.get("/{id_req}/equipos", response_model=List[EquipoOut])
async def get_equipos_lote(id_req: str, db: AsyncSession = Depends(get_db),
                            current_user: Usuario = Depends(require_roles("admin", "tecnico", "qc", "logistica", "comercial", "readonly"))):
    result = await db.execute(
        select(EquipoLote).where(EquipoLote.id_req == id_req).order_by(EquipoLote.num_item)
    )
    return [EquipoOut.model_validate(e) for e in result.scalars().all()]


@router.post("/{id_req}/equipos", response_model=EquipoOut, status_code=201)
async def add_equipo(id_req: str, data: EquipoCreate,
                     db: AsyncSession = Depends(get_db),
                     current_user: Usuario = Depends(require_roles("admin", "tecnico"))):
    block_readonly_write(current_user)
    if data.num_serie:
        existing = await db.execute(select(EquipoLote).where(EquipoLote.num_serie == data.num_serie))
        if existing.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="Número de serie ya registrado")

    eq_data = data.model_dump()
    eq_data["id_req"] = id_req
    eq = EquipoLote(**eq_data)
    db.add(eq)
    await db.flush()
    await registrar_evento(db, eq.id, "Recepción", current_user.username, f"Lote: {id_req}")
    log = AuditLog(usuario=current_user.username, accion="ADD_EQUIPO",
                   entidad="equipo", entidad_id=data.num_serie or "nuevo",
                   detalle=f"Lote: {id_req}")
    db.add(log)
    await db.commit()
    await db.refresh(eq)
    return EquipoOut.model_validate(eq)


@router.patch("/equipos/{equipo_id}", response_model=EquipoOut)
async def update_equipo(equipo_id: int, data: EquipoUpdate,
                         db: AsyncSession = Depends(get_db),
                         current_user: Usuario = Depends(require_roles("admin", "tecnico"))):
    block_readonly_write(current_user)
    result = await db.execute(select(EquipoLote).where(EquipoLote.id == equipo_id))
    eq = result.scalar_one_or_none()
    if not eq:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")

    changes = data.model_dump(exclude_none=True)
    for k, v in changes.items():
        setattr(eq, k, v)

    if "estado_general" in changes:
        await registrar_cambio_estado(db, eq, changes["estado_general"], current_user.username)
    elif "estado_clonado" in changes and changes["estado_clonado"] == "OK":
        from datetime import datetime
        eq.fecha_clonado = datetime.utcnow()
        await registrar_evento(db, eq.id, "Clonación", current_user.username, "Clonado OK")

    log = AuditLog(usuario=current_user.username, accion="UPDATE_EQUIPO",
                   entidad="equipo", entidad_id=str(equipo_id),
                   detalle=str(changes))
    db.add(log)
    await db.commit()
    await db.refresh(eq)
    return EquipoOut.model_validate(eq)


@router.post("/equipos/bulk-update")
async def bulk_update_equipos(data: EquipoBulkUpdate,
                               db: AsyncSession = Depends(get_db),
                               current_user: Usuario = Depends(require_roles("admin", "tecnico"))):
    block_readonly_write(current_user)
    updates = {k: v for k, v in data.model_dump(exclude_none=True).items() if k != "ids"}
    if not updates:
        raise HTTPException(status_code=400, detail="Sin cambios para aplicar")

    await db.execute(update(EquipoLote).where(EquipoLote.id.in_(data.ids)).values(**updates))
    await db.commit()
    return {"updated": len(data.ids), "changes": updates}


@router.delete("/equipos/{equipo_id}", status_code=204)
async def delete_equipo(equipo_id: int, db: AsyncSession = Depends(get_db),
                         current_user: Usuario = Depends(require_roles("admin", "tecnico"))):
    if current_user.rol not in ("admin", "tecnico"):
        raise HTTPException(status_code=403, detail="Sin permisos")
    result = await db.execute(select(EquipoLote).where(EquipoLote.id == equipo_id))
    eq = result.scalar_one_or_none()
    if not eq:
        raise HTTPException(status_code=404, detail="No encontrado")
    await db.delete(eq)
    await db.commit()


@router.get("/{id_req}/export/xlsx")
async def export_excel(id_req: str, db: AsyncSession = Depends(get_db),
                        current_user: Usuario = Depends(require_roles("admin", "tecnico", "comercial", "readonly"))):
    result = await db.execute(
        select(EquipoLote).where(EquipoLote.id_req == id_req).order_by(EquipoLote.num_item)
    )
    equipos = result.scalars().all()
    if not equipos:
        raise HTTPException(status_code=404, detail="Sin equipos para exportar")

    output = generar_excel_lote(equipos, id_req)
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=Trazabilidad_{id_req}.xlsx"}
    )