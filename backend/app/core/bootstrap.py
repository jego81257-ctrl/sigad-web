"""Inicialización de BD y usuario admin por defecto."""
from sqlalchemy import select
from app.core.database import AsyncSessionLocal
from app.core.security import hash_password
from app.models.all_models import Usuario


async def init_database():
    from app.core.database import engine, Base
    import app.models.all_models  # noqa: F401

    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def seed_default_admin():
    async with AsyncSessionLocal() as db:
        result = await db.execute(select(Usuario))
        if result.scalars().first():
            return
        admin = Usuario(
            nombre="Administrador SIGAD",
            email="admin@sigad.local",
            username="admin",
            hashed_password=hash_password("admin123"),
            rol="admin",
        )
        db.add(admin)
        await db.commit()
