from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.core.database import get_db
from app.core.permissions import require_roles, block_readonly_write
from app.models.all_models import InsumoInventario, MovimientoInventario, Usuario
from app.schemas.schemas import InsumoCreate, InsumoOut, MovimientoCreate

router = APIRouter()


@router.get("/", response_model=List[InsumoOut])
async def list_insumos(db: AsyncSession = Depends(get_db),
                        current_user: Usuario = Depends(require_roles("admin", "tecnico", "readonly"))):
    result = await db.execute(select(InsumoInventario).order_by(InsumoInventario.categoria, InsumoInventario.nombre))
    insumos = result.scalars().all()
    out = []
    for i in insumos:
        o = InsumoOut.model_validate(i)
        o.alerta_bajo_stock = i.stock_actual <= i.stock_minimo
        out.append(o)
    return out


@router.post("/", response_model=InsumoOut, status_code=201)
async def create_insumo(data: InsumoCreate, db: AsyncSession = Depends(get_db),
                         current_user: Usuario = Depends(require_roles("admin"))):
    insumo = InsumoInventario(**data.model_dump())
    db.add(insumo)
    await db.commit()
    await db.refresh(insumo)
    return InsumoOut.model_validate(insumo)


@router.post("/movimiento")
async def registrar_movimiento(data: MovimientoCreate,
                                db: AsyncSession = Depends(get_db),
                                current_user: Usuario = Depends(require_roles("admin", "tecnico"))):
    result = await db.execute(select(InsumoInventario).where(InsumoInventario.id == data.insumo_id))
    insumo = result.scalar_one_or_none()
    if not insumo:
        raise HTTPException(status_code=404, detail="Insumo no encontrado")

    if data.tipo == "salida" and insumo.stock_actual < data.cantidad:
        raise HTTPException(status_code=400, detail="Stock insuficiente")

    insumo.stock_actual += data.cantidad if data.tipo == "entrada" else -data.cantidad

    mov = MovimientoInventario(
        **data.model_dump(),
        usuario=current_user.username,
    )
    db.add(mov)
    await db.commit()
    return {"stock_nuevo": insumo.stock_actual, "alerta": insumo.stock_actual <= insumo.stock_minimo}


@router.get("/alertas")
async def get_alertas(db: AsyncSession = Depends(get_db),
                       current_user: Usuario = Depends(require_roles("admin", "tecnico", "readonly"))):
    result = await db.execute(
        select(InsumoInventario).where(InsumoInventario.stock_actual <= InsumoInventario.stock_minimo)
    )
    return [{"id": i.id, "nombre": i.nombre, "stock_actual": i.stock_actual,
             "stock_minimo": i.stock_minimo} for i in result.scalars().all()]