from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.core.database import get_db
from app.core.permissions import require_roles, block_readonly_write
from app.models.all_models import Cliente, Usuario
from app.schemas.schemas import ClienteCreate, ClienteOut

router = APIRouter()


@router.get("/", response_model=List[ClienteOut])
async def list_clientes(
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "comercial", "readonly", "tecnico", "qc", "logistica")),
):
    result = await db.execute(select(Cliente).where(Cliente.activo == True).order_by(Cliente.razon_social))
    return [ClienteOut.model_validate(c) for c in result.scalars().all()]


@router.post("/", response_model=ClienteOut, status_code=201)
async def create_cliente(
    data: ClienteCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "comercial")),
):
    block_readonly_write(current_user)
    if data.nit:
        exists = await db.execute(select(Cliente).where(Cliente.nit == data.nit))
        if exists.scalar_one_or_none():
            raise HTTPException(status_code=400, detail="NIT ya registrado")
    cliente = Cliente(**data.model_dump())
    db.add(cliente)
    await db.commit()
    await db.refresh(cliente)
    return ClienteOut.model_validate(cliente)


@router.get("/{cliente_id}", response_model=ClienteOut)
async def get_cliente(
    cliente_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "comercial", "readonly", "tecnico")),
):
    result = await db.execute(select(Cliente).where(Cliente.id == cliente_id))
    cliente = result.scalar_one_or_none()
    if not cliente:
        raise HTTPException(status_code=404, detail="Cliente no encontrado")
    return ClienteOut.model_validate(cliente)
