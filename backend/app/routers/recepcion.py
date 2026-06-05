from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List
import aiofiles, os, re, uuid

from app.core.database import get_db
from app.core.permissions import require_permission, block_readonly_write
from app.models.all_models import Recepcion, RecepcionFoto, RecepcionObservacion, Requerimiento, Usuario, AuditLog
from app.schemas.schemas import RecepcionCreate, RecepcionOut, RecepcionFotoOut, RecepcionObservacionCreate, RecepcionObservacionOut

router = APIRouter()


@router.get("/", response_model=List[RecepcionOut])
async def list_recepciones(
    id_req: Optional[str] = None,
    cliente: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(100, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_permission("recepcion_read")),
):
    q = select(Recepcion)
    if id_req:
        q = q.where(Recepcion.id_req == id_req)
    if cliente:
        q = q.where(Recepcion.cliente.ilike(f"%{cliente}%"))
    q = q.order_by(Recepcion.created_at.desc())
    result = await db.execute(q.offset((page - 1) * page_size).limit(page_size))
    return [RecepcionOut.model_validate(r) for r in result.scalars().all()]


@router.get("/requerimiento/{id_req}", response_model=List[RecepcionOut])
async def list_recepciones_por_requerimiento(
    id_req: str,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_permission("recepcion_read")),
):
    result = await db.execute(
        select(Recepcion).where(Recepcion.id_req == id_req).order_by(Recepcion.created_at.desc())
    )
    return [RecepcionOut.model_validate(r) for r in result.scalars().all()]


@router.post("/", response_model=RecepcionOut, status_code=201)
async def create_recepcion(
    data: RecepcionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_permission("recepcion_write")),
):
    block_readonly_write(current_user)

    if data.id_req:
        result = await db.execute(select(Requerimiento).where(Requerimiento.id_req == data.id_req))
        if not result.scalar_one_or_none():
            raise HTTPException(status_code=404, detail="Requerimiento no encontrado")

    recepcion = Recepcion(**data.model_dump(), usuario_creador_id=current_user.id)
    db.add(recepcion)

    log = AuditLog(
        usuario=current_user.username,
        accion="CREATE_RECEPCION",
        entidad="recepcion",
        entidad_id=data.id_req or str(recepcion.id),
        detalle=f"Tipo: {data.tipo_recepcion}, Estado inicial: {data.estado_inicial}",
    )
    db.add(log)

    await db.commit()
    await db.refresh(recepcion)
    return RecepcionOut.model_validate(recepcion)


@router.get("/{recepcion_id}/observaciones", response_model=List[RecepcionObservacionOut])
async def list_recepcion_observaciones(
    recepcion_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_permission("recepcion_read")),
):
    result = await db.execute(
        select(RecepcionObservacion).where(RecepcionObservacion.recepcion_id == recepcion_id).order_by(RecepcionObservacion.fecha.desc())
    )
    return [RecepcionObservacionOut.model_validate(r) for r in result.scalars().all()]


@router.post("/{recepcion_id}/observaciones", response_model=RecepcionObservacionOut, status_code=201)
async def create_recepcion_observacion(
    recepcion_id: int,
    data: RecepcionObservacionCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_permission("recepcion_observaciones_write")),
):
    block_readonly_write(current_user)

    result = await db.execute(select(Recepcion).where(Recepcion.id == recepcion_id))
    recepcion = result.scalar_one_or_none()
    if not recepcion:
        raise HTTPException(status_code=404, detail="Recepción no encontrada")

    observacion = RecepcionObservacion(
        recepcion_id=recepcion_id,
        autor=current_user.username,
        **data.model_dump(),
    )
    db.add(observacion)
    await db.commit()
    await db.refresh(observacion)
    return RecepcionObservacionOut.model_validate(observacion)


@router.get("/{recepcion_id}/fotos", response_model=List[RecepcionFotoOut])
async def get_recepcion_fotos(
    recepcion_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_permission("recepcion_read")),
):
    result = await db.execute(
        select(RecepcionFoto).where(RecepcionFoto.recepcion_id == recepcion_id).order_by(RecepcionFoto.created_at.desc())
    )
    return [RecepcionFotoOut.model_validate(foto) for foto in result.scalars().all()]


def _sanitize_folder_name(value: str) -> str:
    return re.sub(r"[^a-zA-Z0-9_-]+", "_", value or "default").strip("_") or "default"


@router.post("/{recepcion_id}/fotos", response_model=List[RecepcionFotoOut], status_code=201)
async def upload_recepcion_fotos(
    recepcion_id: int,
    fotos: List[UploadFile] = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_permission("recepcion_fotos_write")),
):
    block_readonly_write(current_user)

    result = await db.execute(select(Recepcion).where(Recepcion.id == recepcion_id))
    recepcion = result.scalar_one_or_none()
    if not recepcion:
        raise HTTPException(status_code=404, detail="Recepción no encontrada")

    cliente_folder = _sanitize_folder_name(recepcion.cliente)
    req_folder = _sanitize_folder_name(recepcion.id_req or "no_req")
    target_folder = f"uploads/recepciones/{cliente_folder}/{req_folder}"
    os.makedirs(target_folder, exist_ok=True)

    photos = []
    for foto in fotos:
        ext = os.path.splitext(foto.filename)[1] or ".jpg"
        filename = f"recepcion_{recepcion_id}_{uuid.uuid4().hex[:8]}{ext}"
        path = f"{target_folder}/{filename}"
        async with aiofiles.open(path, "wb") as f:
            await f.write(await foto.read())

        recepcion_foto = RecepcionFoto(
            recepcion_id=recepcion_id,
            filename=foto.filename,
            path=path,
            uploaded_by=current_user.username,
        )
        db.add(recepcion_foto)
        photos.append(recepcion_foto)

    await db.commit()
    for photo in photos:
        await db.refresh(photo)
    return [RecepcionFotoOut.model_validate(photo) for photo in photos]


@router.put("/fotos/{foto_id}", response_model=RecepcionFotoOut)
async def replace_recepcion_foto(
    foto_id: int,
    foto: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_permission("recepcion_fotos_write")),
):
    block_readonly_write(current_user)

    result = await db.execute(select(RecepcionFoto).where(RecepcionFoto.id == foto_id))
    recepcion_foto = result.scalar_one_or_none()
    if not recepcion_foto:
        raise HTTPException(status_code=404, detail="Foto no encontrada")

    old_path = recepcion_foto.path
    target_folder = os.path.dirname(old_path)
    os.makedirs(target_folder, exist_ok=True)

    ext = os.path.splitext(foto.filename)[1] or ".jpg"
    new_filename = f"recepcion_{recepcion_foto.recepcion_id}_{uuid.uuid4().hex[:8]}{ext}"
    new_path = f"{target_folder}/{new_filename}"
    async with aiofiles.open(new_path, "wb") as f:
        await f.write(await foto.read())

    if os.path.exists(old_path):
        try:
            os.remove(old_path)
        except OSError:
            pass

    recepcion_foto.filename = foto.filename
    recepcion_foto.path = new_path
    recepcion_foto.uploaded_by = current_user.username
    await db.commit()
    await db.refresh(recepcion_foto)
    return RecepcionFotoOut.model_validate(recepcion_foto)


@router.delete("/fotos/{foto_id}", status_code=204)
async def delete_recepcion_foto(
    foto_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_permission("recepcion_fotos_write")),
):
    block_readonly_write(current_user)

    result = await db.execute(select(RecepcionFoto).where(RecepcionFoto.id == foto_id))
    recepcion_foto = result.scalar_one_or_none()
    if not recepcion_foto:
        raise HTTPException(status_code=404, detail="Foto no encontrada")

    if os.path.exists(recepcion_foto.path):
        try:
            os.remove(recepcion_foto.path)
        except OSError:
            pass

    await db.delete(recepcion_foto)
    await db.commit()
    return None
