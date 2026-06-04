from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List

from app.core.database import get_db
from app.core.permissions import require_roles, block_readonly_write
from app.models.all_models import (
    ImagenMaestra, ConfiguracionMasiva, ConfigHistorial, Usuario, AuditLog,
)
from app.schemas.schemas import (
    ImagenMaestraCreate, ImagenMaestraOut,
    ConfigMasivaCreate, ConfigMasivaOut,
)

router = APIRouter()


@router.get("/imagenes", response_model=List[ImagenMaestraOut])
async def list_imagenes(
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "tecnico", "readonly")),
):
    result = await db.execute(select(ImagenMaestra).where(ImagenMaestra.activa == True))
    return [ImagenMaestraOut.model_validate(i) for i in result.scalars().all()]


@router.post("/imagenes", response_model=ImagenMaestraOut, status_code=201)
async def create_imagen(
    data: ImagenMaestraCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin")),
):
    img = ImagenMaestra(**data.model_dump())
    db.add(img)
    await db.commit()
    await db.refresh(img)
    return ImagenMaestraOut.model_validate(img)


@router.get("/proyecto/{id_req}", response_model=List[ConfigMasivaOut])
async def list_configs(
    id_req: str,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "tecnico", "readonly")),
):
    result = await db.execute(
        select(ConfiguracionMasiva).where(ConfiguracionMasiva.id_req == id_req)
    )
    return [ConfigMasivaOut.model_validate(c) for c in result.scalars().all()]


@router.post("/proyecto", response_model=ConfigMasivaOut, status_code=201)
async def create_config(
    data: ConfigMasivaCreate,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "tecnico")),
):
    block_readonly_write(current_user)
    cfg = ConfiguracionMasiva(**data.model_dump())
    db.add(cfg)
    await db.flush()
    hist = ConfigHistorial(
        config_id=cfg.id,
        usuario=current_user.username,
        cambio=f"Configuración creada v{data.version or '1.0'}",
    )
    db.add(hist)
    log = AuditLog(
        usuario=current_user.username, accion="CREATE_CONFIG",
        entidad="configuracion", entidad_id=data.id_req,
    )
    db.add(log)
    await db.commit()
    await db.refresh(cfg)
    return ConfigMasivaOut.model_validate(cfg)


@router.get("/{config_id}/historial")
async def config_historial(
    config_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "tecnico", "readonly")),
):
    result = await db.execute(
        select(ConfigHistorial).where(ConfigHistorial.config_id == config_id).order_by(ConfigHistorial.fecha.desc())
    )
    return [{"id": h.id, "usuario": h.usuario, "cambio": h.cambio, "fecha": h.fecha} for h in result.scalars().all()]
