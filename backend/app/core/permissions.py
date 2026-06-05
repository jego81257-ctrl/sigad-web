from fastapi import Depends, HTTPException
from app.core.security import get_current_user
from app.models.all_models import Usuario

ROLE_PERMISSIONS = {
    "admin": {"*"},
    "comercial": {
        "dashboard", "dashboard_ejecutivo", "proyectos_read", "proyectos_write",
        "clientes_read", "clientes_write", "reportes_read",
        "recepcion_read", "recepcion_write", "recepcion_fotos_write", "recepcion_observaciones_write",
    },
    "ejecutivo": {
        "dashboard", "dashboard_ejecutivo", "proyectos_read", "proyectos_write",
        "clientes_read", "clientes_write", "reportes_read",
        "recepcion_read", "recepcion_write", "recepcion_fotos_write", "recepcion_observaciones_write",
    },
    "tecnico": {
        "dashboard", "dashboard_operativo", "proyectos_read", "produccion_write",
        "lotes_write", "qc_read", "inventario_read",
        "recepcion_read", "recepcion_write", "recepcion_fotos_write", "recepcion_observaciones_write",
    },
    "qc": {
        "dashboard", "dashboard_operativo", "proyectos_read", "lotes_read",
        "qc_write", "reportes_read",
        "recepcion_read", "recepcion_observaciones_write",
    },
    "logistica": {
        "dashboard", "dashboard_operativo", "proyectos_read", "lotes_read",
        "despachos_write", "actas_write",
        "recepcion_read", "recepcion_write", "recepcion_fotos_write", "recepcion_observaciones_write",
    },
    "readonly": {
        "dashboard", "dashboard_ejecutivo", "dashboard_operativo",
        "proyectos_read", "lotes_read", "qc_read", "reportes_read",
        "recepcion_read",
    },
}


def has_permission(user: Usuario, permission: str) -> bool:
    perms = ROLE_PERMISSIONS.get(user.rol, set())
    return "*" in perms or permission in perms


def require_permission(permission: str):
    async def _checker(current_user: Usuario = Depends(get_current_user)) -> Usuario:
        if not has_permission(current_user, permission):
            raise HTTPException(status_code=403, detail="Acceso denegado para este rol")
        return current_user
    return _checker


def require_roles(*roles: str):
    async def _checker(current_user: Usuario = Depends(get_current_user)) -> Usuario:
        if current_user.rol not in roles and current_user.rol != "admin":
            raise HTTPException(status_code=403, detail="Acceso denegado para este rol")
        return current_user
    return _checker


def block_readonly_write(current_user: Usuario):
    if current_user.rol == "readonly":
        raise HTTPException(status_code=403, detail="Usuario de solo lectura")
