from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.core.database import get_db
from app.core.permissions import require_roles, block_readonly_write
from app.models.all_models import DocumentoGobierno, BitacoraTurno, Usuario
from app.schemas.schemas import (
    DocumentoGobiernoCreate, DocumentoGobiernoOut,
    BitacoraCreate, BitacoraOut,
)

router = APIRouter()


@router.get("/documentos", response_model=List[DocumentoGobiernoOut])
async def list_documentos(
    tipo: str = None,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "tecnico", "qc", "readonly")),
):
    q = select(DocumentoGobierno).where(DocumentoGobierno.activo == True)
    if tipo:
        q = q.where(DocumentoGobierno.tipo == tipo)
    result = await db.execute(q.order_by(DocumentoGobierno.titulo))
    return [DocumentoGobiernoOut.model_validate(d) for d in result.scalars().all()]


@router.post("/documentos", response_model=DocumentoGobiernoOut, status_code=201)
async def create_documento(
    data: DocumentoGobiernoCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin")),
):
    doc = DocumentoGobierno(**data.model_dump())
    db.add(doc)
    await db.commit()
    await db.refresh(doc)
    return DocumentoGobiernoOut.model_validate(doc)


@router.get("/bitacoras", response_model=List[BitacoraOut])
async def list_bitacoras(
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "tecnico", "qc", "readonly")),
):
    result = await db.execute(select(BitacoraTurno).order_by(BitacoraTurno.fecha.desc()))
    return [BitacoraOut.model_validate(b) for b in result.scalars().all()]


@router.post("/bitacoras", response_model=BitacoraOut, status_code=201)
async def create_bitacora(
    data: BitacoraCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "tecnico")),
):
    block_readonly_write(current_user)
    bit = BitacoraTurno(**data.model_dump())
    db.add(bit)
    await db.commit()
    await db.refresh(bit)
    return BitacoraOut.model_validate(bit)
