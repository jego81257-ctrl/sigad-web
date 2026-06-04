from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
import aiofiles, os, uuid
from datetime import datetime

from app.core.database import get_db
from app.core.permissions import require_roles, block_readonly_write
from app.models.all_models import ChecklistQC, EquipoLote, Usuario
from app.schemas.schemas import ChecklistCreate, ChecklistOut
from app.services.pdf_service import generar_acta_qc
from app.services.historial_service import registrar_evento

router = APIRouter()

OBLIGATORIOS = [
    "chasis_ok", "puertos_ok", "so_ok", "hostname_ok", "red_ok",
    "antivirus_ok", "cargador_ok", "caja_sellada_ok",
]


def _validar_obligatorios(data: ChecklistCreate) -> list:
    faltantes = []
    for campo in OBLIGATORIOS:
        if not getattr(data, campo, False):
            faltantes.append(campo.replace("_ok", ""))
    return faltantes


@router.get("/equipo/{equipo_id}", response_model=ChecklistOut)
async def get_checklist(
    equipo_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "tecnico", "qc", "readonly")),
):
    result = await db.execute(select(ChecklistQC).where(ChecklistQC.equipo_id == equipo_id))
    qc = result.scalar_one_or_none()
    if not qc:
        raise HTTPException(status_code=404, detail="Checklist no encontrado")
    return ChecklistOut.model_validate(qc)


@router.post("/", response_model=ChecklistOut, status_code=201)
async def create_checklist(
    data: ChecklistCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "qc", "tecnico")),
):
    block_readonly_write(current_user)
    if data.resultado == "Aprobado":
        faltantes = _validar_obligatorios(data)
        if faltantes:
            raise HTTPException(
                status_code=400,
                detail=f"Controles obligatorios incompletos: {', '.join(faltantes)}",
            )

    eq_res = await db.execute(select(EquipoLote).where(EquipoLote.id == data.equipo_id))
    equipo = eq_res.scalar_one_or_none()
    if not equipo:
        raise HTTPException(status_code=404, detail="Equipo no encontrado")

    existing = await db.execute(select(ChecklistQC).where(ChecklistQC.equipo_id == data.equipo_id))
    old = existing.scalar_one_or_none()
    if old:
        await db.delete(old)

    qc = ChecklistQC(**data.model_dump())
    db.add(qc)

    if data.resultado == "Aprobado":
        equipo.qc_visual = "OK"
        equipo.estado_qc = "Aprobado"
        equipo.estado_general = "Aprobado"
        equipo.fecha_qc = datetime.utcnow()
    else:
        equipo.qc_visual = "Rechazado"
        equipo.estado_qc = "Rechazado"
        equipo.intentos_qc = (equipo.intentos_qc or 0) + 1

    await registrar_evento(
        db, equipo.id, "Validación", current_user.username,
        f"QC {data.resultado}: {data.observaciones or ''}",
    )
    await db.commit()
    await db.refresh(qc)
    return ChecklistOut.model_validate(qc)


@router.post("/{qc_id}/firma")
async def upload_firma(
    qc_id: int,
    firma: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "qc")),
):
    result = await db.execute(select(ChecklistQC).where(ChecklistQC.id == qc_id))
    qc = result.scalar_one_or_none()
    if not qc:
        raise HTTPException(status_code=404, detail="No encontrado")

    filename = f"firma_{qc_id}_{uuid.uuid4().hex[:8]}.png"
    path = f"uploads/firmas/{filename}"
    async with aiofiles.open(path, "wb") as f:
        await f.write(await firma.read())

    qc.firma_tecnico_path = path
    await db.commit()
    return {"path": path}


@router.post("/{qc_id}/foto")
async def upload_foto(
    qc_id: int,
    foto: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "qc", "tecnico")),
):
    result = await db.execute(select(ChecklistQC).where(ChecklistQC.id == qc_id))
    qc = result.scalar_one_or_none()
    if not qc:
        raise HTTPException(status_code=404, detail="No encontrado")

    filename = f"qc_{qc_id}_{uuid.uuid4().hex[:8]}.jpg"
    path = f"uploads/fotos_qc/{filename}"
    async with aiofiles.open(path, "wb") as f:
        await f.write(await foto.read())

    qc.foto_qc_path = path
    await db.commit()
    return {"path": path}


@router.get("/{qc_id}/pdf")
async def get_acta_pdf(
    qc_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "qc", "tecnico", "readonly")),
):
    result = await db.execute(select(ChecklistQC).where(ChecklistQC.id == qc_id))
    qc = result.scalar_one_or_none()
    if not qc:
        raise HTTPException(status_code=404, detail="No encontrado")

    eq_res = await db.execute(select(EquipoLote).where(EquipoLote.id == qc.equipo_id))
    equipo = eq_res.scalar_one_or_none()
    pdf_path = generar_acta_qc(qc, equipo)
    qc.pdf_acta_path = pdf_path
    await db.commit()

    return FileResponse(pdf_path, media_type="application/pdf",
                        filename=f"Acta_QC_{qc.num_serie}.pdf")
