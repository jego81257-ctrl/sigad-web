from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import aiofiles, uuid

from app.core.database import get_db
from app.core.permissions import require_roles
from app.models.all_models import Acta, Requerimiento, Usuario
from app.schemas.schemas import ActaCreate, ActaOut
from app.services.pdf_service import generar_acta_pdf

router = APIRouter()


@router.get("/{id_req}", response_model=List[ActaOut])
async def get_actas(id_req: str, db: AsyncSession = Depends(get_db),
                     current_user: Usuario = Depends(require_roles("admin", "logistica", "comercial", "readonly"))):
    result = await db.execute(select(Acta).where(Acta.id_req == id_req).order_by(Acta.fecha))
    return [ActaOut.model_validate(a) for a in result.scalars().all()]


@router.post("/", response_model=ActaOut, status_code=201)
async def create_acta(data: ActaCreate, db: AsyncSession = Depends(get_db),
                       current_user: Usuario = Depends(require_roles("admin", "logistica"))):
    req_res = await db.execute(select(Requerimiento).where(Requerimiento.id_req == data.id_req))
    if not req_res.scalar_one_or_none():
        raise HTTPException(status_code=404, detail="Requerimiento no encontrado")

    acta = Acta(**data.model_dump())
    db.add(acta)
    await db.commit()
    await db.refresh(acta)
    return ActaOut.model_validate(acta)


@router.post("/{acta_id}/firma")
async def upload_firma_acta(acta_id: int, firma: UploadFile = File(...),
                              db: AsyncSession = Depends(get_db),
                              current_user: Usuario = Depends(require_roles("admin", "logistica"))):
    result = await db.execute(select(Acta).where(Acta.id == acta_id))
    acta = result.scalar_one_or_none()
    if not acta:
        raise HTTPException(status_code=404, detail="Acta no encontrada")

    filename = f"acta_{acta_id}_{uuid.uuid4().hex[:8]}.png"
    path = f"uploads/actas/{filename}"
    async with aiofiles.open(path, "wb") as f:
        await f.write(await firma.read())

    acta.firma_path = path
    await db.commit()
    return {"path": path, "message": "Firma registrada correctamente"}


@router.get("/{acta_id}/pdf")
async def get_acta_pdf(acta_id: int, db: AsyncSession = Depends(get_db),
                        current_user: Usuario = Depends(require_roles("admin", "logistica", "readonly"))):
    result = await db.execute(select(Acta).where(Acta.id == acta_id))
    acta = result.scalar_one_or_none()
    if not acta:
        raise HTTPException(status_code=404, detail="No encontrada")

    pdf_path = generar_acta_pdf(acta)
    acta.pdf_path = pdf_path
    await db.commit()

    tipo_label = "Recepcion" if acta.tipo == "recepcion" else "Entrega"
    return FileResponse(pdf_path, media_type="application/pdf",
                        filename=f"Acta_{tipo_label}_{acta.id_req}.pdf")