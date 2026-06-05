from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.core.database import get_db
from app.core.security import get_current_user
from app.models.all_models import ModeloCompatibilidad, Usuario
from app.schemas.schemas import CompatibilidadCreate, CompatibilidadOut, ValidacionCompatibilidad, ResultadoValidacion

router = APIRouter()


@router.get("/", response_model=List[CompatibilidadOut])
async def list_modelos(db: AsyncSession = Depends(get_db),
                        current_user: Usuario = Depends(get_current_user)):
    result = await db.execute(
        select(ModeloCompatibilidad).where(ModeloCompatibilidad.activo == True).order_by(ModeloCompatibilidad.marca)
    )
    return [CompatibilidadOut.model_validate(m) for m in result.scalars().all()]


@router.post("/", response_model=CompatibilidadOut, status_code=201)
async def create_modelo(data: CompatibilidadCreate, db: AsyncSession = Depends(get_db),
                         current_user: Usuario = Depends(get_current_user)):
    if current_user.rol != "admin":
        raise HTTPException(status_code=403, detail="Solo admin puede gestionar la BD de modelos")
    modelo = ModeloCompatibilidad(**data.model_dump())
    db.add(modelo)
    await db.commit()
    await db.refresh(modelo)
    return CompatibilidadOut.model_validate(modelo)


@router.post("/validar", response_model=ResultadoValidacion)
async def validar_compatibilidad(data: ValidacionCompatibilidad,
                                   db: AsyncSession = Depends(get_db),
                                   current_user: Usuario = Depends(get_current_user)):
    """Valida si la configuración del requerimiento es compatible con el modelo seleccionado.
    Llamar ANTES de crear el requerimiento para evitar errores."""
    result = await db.execute(
        select(ModeloCompatibilidad).where(
            ModeloCompatibilidad.modelo.ilike(f"%{data.modelo}%"),
            ModeloCompatibilidad.activo == True
        )
    )
    modelo_db = result.scalar_one_or_none()

    alertas = []

    if not modelo_db:
        return ResultadoValidacion(
            compatible=False,
            alertas=[f"Modelo '{data.modelo}' no encontrado en la base de compatibilidad. Verifique con el área técnica."],
            modelo_encontrado=None,
        )

    if data.ram_gb > modelo_db.ram_max_gb:
        alertas.append(f"RAM solicitada ({data.ram_gb}GB) supera el máximo soportado por {modelo_db.modelo} ({modelo_db.ram_max_gb}GB).")

    if data.ssd_gb > modelo_db.ssd_max_gb:
        alertas.append(f"SSD solicitado ({data.ssd_gb}GB) supera el máximo soportado ({modelo_db.ssd_max_gb}GB).")

    if data.requiere_backup and not modelo_db.soporta_backup:
        alertas.append(f"El modelo {modelo_db.modelo} no es compatible con el agente de backup corporativo.")

    return ResultadoValidacion(
        compatible=len(alertas) == 0,
        alertas=alertas,
        modelo_encontrado=CompatibilidadOut.model_validate(modelo_db),
    )


@router.delete("/{modelo_id}", status_code=204)
async def delete_modelo(modelo_id: int, db: AsyncSession = Depends(get_db),
                         current_user: Usuario = Depends(get_current_user)):
    if current_user.rol != "admin":
        raise HTTPException(status_code=403, detail="Sin permisos")
    result = await db.execute(select(ModeloCompatibilidad).where(ModeloCompatibilidad.id == modelo_id))
    m = result.scalar_one_or_none()
    if not m:
        raise HTTPException(status_code=404, detail="No encontrado")
    m.activo = False  # soft delete
    await db.commit()