from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.all_models import HistorialEquipo, EquipoLote


EVENTOS = [
    "Recepción", "Configuración", "Clonación", "Validación",
    "Empaque", "Despacho", "Entrega",
]

ESTADO_EVENTO_MAP = {
    "Recibido": "Recepción",
    "EnConfig": "Configuración",
    "Clonado": "Clonación",
    "EnQC": "Validación",
    "Aprobado": "Validación",
    "Empacado": "Empaque",
    "Despachado": "Despacho",
    "Entregado": "Entrega",
}


async def registrar_evento(
    db: AsyncSession,
    equipo_id: int,
    evento: str,
    usuario: str,
    detalle: str = None,
    evidencia_path: str = None,
):
    hist = HistorialEquipo(
        equipo_id=equipo_id,
        evento=evento,
        usuario=usuario,
        detalle=detalle,
        evidencia_path=evidencia_path,
    )
    db.add(hist)
    return hist


async def registrar_cambio_estado(
    db: AsyncSession,
    equipo: EquipoLote,
    nuevo_estado: str,
    usuario: str,
    detalle: str = None,
):
    evento = ESTADO_EVENTO_MAP.get(nuevo_estado, "Actualización")
    equipo.estado_general = nuevo_estado
    await registrar_evento(db, equipo.id, evento, usuario, detalle or f"Estado: {nuevo_estado}")


def calcular_avance(equipos) -> float:
    if not equipos:
        return 0.0
    pesos = {
        "Recibido": 10, "EnConfig": 25, "Clonado": 45, "EnQC": 60,
        "Aprobado": 75, "Empacado": 90, "Despachado": 95, "Entregado": 100,
    }
    total = sum(pesos.get(getattr(e, "estado_general", "Recibido"), 0) for e in equipos)
    return round(total / len(equipos), 1)


def evaluar_sla(fecha_limite, avance_pct, sla_dias, created_at) -> dict:
    hoy = datetime.utcnow().date()
    dias_restantes = (fecha_limite - hoy).days if fecha_limite else sla_dias
    if dias_restantes < 0:
        nivel = "rojo"
    elif dias_restantes <= 1:
        nivel = "rojo"
    elif dias_restantes <= 3:
        nivel = "amarillo"
    else:
        nivel = "verde"
    cumplido = avance_pct >= 100 or dias_restantes >= 0
    return {
        "dias_restantes": dias_restantes,
        "nivel_alerta": nivel,
        "cumplido": cumplido,
        "en_riesgo": nivel in ("rojo", "amarillo") and avance_pct < 80,
    }
