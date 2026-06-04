from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from datetime import datetime

from app.core.database import get_db
from app.core.security import verify_password, create_access_token, hash_password, get_current_user
from app.core.permissions import require_roles
from app.models.all_models import Usuario, AuditLog
from app.schemas.schemas import LoginRequest, TokenResponse, UsuarioCreate, UsuarioOut

router = APIRouter()


@router.post("/login", response_model=TokenResponse)
async def login(data: LoginRequest, request: Request, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(Usuario).where(Usuario.username == data.username))
    user = result.scalar_one_or_none()

    if not user or not verify_password(data.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Usuario o contraseña incorrectos")

    if not user.activo:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Usuario desactivado")

    await db.execute(update(Usuario).where(Usuario.id == user.id).values(last_login=datetime.utcnow()))

    log = AuditLog(usuario=user.username, accion="LOGIN", entidad="usuario",
                   entidad_id=str(user.id), ip=request.client.host if request.client else None)
    db.add(log)
    await db.commit()

    token = create_access_token({"sub": str(user.id), "rol": user.rol, "nombre": user.nombre})
    return TokenResponse(access_token=token, user=UsuarioOut.model_validate(user))


@router.post("/register", response_model=UsuarioOut)
async def register(data: UsuarioCreate, db: AsyncSession = Depends(get_db),
                   current_user: Usuario = Depends(require_roles("admin"))):

    exists = await db.execute(select(Usuario).where(Usuario.username == data.username))
    if exists.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Username ya existe")

    user = Usuario(
        nombre=data.nombre,
        email=data.email,
        username=data.username,
        hashed_password=hash_password(data.password),
        rol=data.rol,
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return UsuarioOut.model_validate(user)


@router.get("/me", response_model=UsuarioOut)
async def me(current_user: Usuario = Depends(get_current_user)):
    return UsuarioOut.model_validate(current_user)


@router.get("/usuarios", response_model=list[UsuarioOut])
async def list_users(db: AsyncSession = Depends(get_db),
                     current_user: Usuario = Depends(require_roles("admin"))):
    result = await db.execute(select(Usuario).order_by(Usuario.nombre))
    return [UsuarioOut.model_validate(u) for u in result.scalars().all()]


@router.post("/seed-admin")
async def seed_admin(db: AsyncSession = Depends(get_db)):
    """Crea el usuario admin inicial. Solo funciona si no hay usuarios."""
    result = await db.execute(select(Usuario))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="Ya existen usuarios en el sistema")

    admin = Usuario(
        nombre="Administrador SIGAD",
        email="admin@sigad.local",
        username="admin",
        hashed_password=hash_password("Admin2024!"),
        rol="admin",
    )
    db.add(admin)
    await db.commit()
    return {"message": "Admin creado. Usuario: admin / Contraseña: Admin2024! — Cambie la contraseña inmediatamente."}
