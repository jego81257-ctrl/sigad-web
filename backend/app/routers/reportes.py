from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, extract
from datetime import datetime
import io

from app.core.database import get_db
from app.core.permissions import require_roles
from app.models.all_models import (
    Requerimiento, EquipoLote, ChecklistQC, Despacho, AuditLog,
    Usuario, NoConformidad, InsumoInventario,
)
from app.schemas.schemas import DashboardKPIs
from app.services.historial_service import calcular_avance, evaluar_sla
from app.services.excel_service import generar_reporte_excel

router = APIRouter()


@router.get("/dashboard", response_model=DashboardKPIs)
async def get_dashboard(
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "comercial", "tecnico", "qc", "logistica", "readonly")),
):
    total_reqs = (await db.execute(select(func.count()).select_from(Requerimiento))).scalar() or 0
    reqs_activos = (await db.execute(
        select(func.count()).where(Requerimiento.estado.notin_(["Despachado", "Cancelado"]))
    )).scalar() or 0
    total_equipos = (await db.execute(select(func.count()).select_from(EquipoLote))).scalar() or 0
    clonados_ok = (await db.execute(
        select(func.count()).where(EquipoLote.estado_clonado == "OK")
    )).scalar() or 0
    pendientes = (await db.execute(
        select(func.count()).where(EquipoLote.estado_clonado == "Pendiente")
    )).scalar() or 0
    fallidos = (await db.execute(
        select(func.count()).where(EquipoLote.estado_clonado == "Fallido")
    )).scalar() or 0
    qc_aprobados = (await db.execute(
        select(func.count()).where(ChecklistQC.resultado == "Aprobado")
    )).scalar() or 0
    qc_total = (await db.execute(select(func.count()).select_from(ChecklistQC))).scalar() or 0
    despachados = (await db.execute(
        select(func.count()).where(Requerimiento.estado == "Despachado")
    )).scalar() or 0
    tecnicos = (await db.execute(
        select(func.count(EquipoLote.tecnico.distinct())).where(EquipoLote.tecnico != "Sin Asignar")
    )).scalar() or 0

    mes = datetime.utcnow().month
    anio = datetime.utcnow().year
    equipos_mes = (await db.execute(
        select(func.count()).where(
            extract("month", EquipoLote.fecha_registro) == mes,
            extract("year", EquipoLote.fecha_registro) == anio,
        )
    )).scalar() or 0

    nc_total = (await db.execute(select(func.count()).select_from(NoConformidad))).scalar() or 0
    tasa_retrabajo = round((nc_total / max(total_equipos, 1)) * 100, 1)

    reqs_res = await db.execute(select(Requerimiento))
    en_riesgo = 0
    cumplidos_sla = 0
    for r in reqs_res.scalars().all():
        eq_res = await db.execute(select(EquipoLote).where(EquipoLote.id_req == r.id_req))
        avance = calcular_avance(eq_res.scalars().all())
        sla = evaluar_sla(r.fecha_limite, avance, r.sla_dias or 5, r.created_at)
        if sla["en_riesgo"]:
            en_riesgo += 1
        if sla["cumplido"]:
            cumplidos_sla += 1

    cumplimiento_sla = round((cumplidos_sla / max(total_reqs, 1)) * 100, 1)

    ultimo_req_result = await db.execute(
        select(Requerimiento.id_req).order_by(Requerimiento.created_at.desc()).limit(1)
    )
    ultimo_requerimiento = ultimo_req_result.scalar_one_or_none()

    despacho_rows = await db.execute(
        select(Requerimiento.created_at, Despacho.fecha_despacho)
        .join(Despacho, Despacho.id_req == Requerimiento.id_req)
        .where(Despacho.fecha_despacho.isnot(None))
    )
    tiempo_promedio = None
    fechas = despacho_rows.all()
    if fechas:
        total_dias = sum(abs((c.date() - f).days) for c, f in fechas if c and f)
        if fechas:
            tiempo_promedio = f"{round(total_dias / len(fechas), 1)} días"

    tasa = round((qc_aprobados / qc_total * 100), 1) if qc_total > 0 else 0.0

    return DashboardKPIs(
        total_requerimientos=total_reqs,
        reqs_activos=reqs_activos,
        total_equipos=total_equipos,
        equipos_clonados_ok=clonados_ok,
        equipos_pendientes=pendientes,
        equipos_fallidos=fallidos,
        tasa_qc_aprobados=tasa,
        lotes_despachados=despachados,
        tecnicos_activos=tecnicos,
        ultimo_requerimiento=ultimo_requerimiento,
        tiempo_medio_despacho=tiempo_promedio,
        proyectos_en_riesgo=en_riesgo,
        tasa_retrabajo=tasa_retrabajo,
        cumplimiento_sla=cumplimiento_sla,
        equipos_mes_actual=equipos_mes,
    )


@router.get("/dashboard-ejecutivo")
async def dashboard_ejecutivo(
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "comercial", "readonly")),
):
    kpis = await get_dashboard(db, current_user)
    rendimiento = await rendimiento_tecnicos(db, current_user)
    riesgo = await proyectos_riesgo(db, current_user)
    return {"kpis": kpis, "rendimiento_tecnicos": rendimiento, "proyectos_riesgo": riesgo}


@router.get("/dashboard-operativo")
async def dashboard_operativo(
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "tecnico", "qc", "logistica")),
):
    pendientes = await db.execute(
        select(EquipoLote).where(EquipoLote.estado_clonado == "Pendiente").limit(20)
    )
    alertas = await db.execute(
        select(InsumoInventario).where(InsumoInventario.stock_actual <= InsumoInventario.stock_minimo)
    )
    return {
        "cola_pendientes": [
            {"id": e.id, "id_req": e.id_req, "hostname": e.hostname, "tecnico": e.tecnico}
            for e in pendientes.scalars().all()
        ],
        "alertas_stock": [
            {"nombre": i.nombre, "stock": i.stock_actual, "minimo": i.stock_minimo}
            for i in alertas.scalars().all()
        ],
    }


@router.get("/audit-log")
async def get_audit_log(
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "readonly")),
):
    result = await db.execute(select(AuditLog).order_by(AuditLog.fecha.desc()).limit(limit))
    return [{"id": l.id, "usuario": l.usuario, "accion": l.accion,
             "entidad": l.entidad, "entidad_id": l.entidad_id,
             "detalle": l.detalle, "fecha": l.fecha} for l in result.scalars().all()]


@router.get("/rendimiento-tecnicos")
async def rendimiento_tecnicos(
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "comercial", "readonly", "tecnico")),
):
    result = await db.execute(
        select(EquipoLote.tecnico, func.count().label("total"))
        .where(EquipoLote.tecnico != "Sin Asignar")
        .group_by(EquipoLote.tecnico)
        .order_by(func.count().desc())
    )
    rows = result.all()
    out = []
    for tecnico, total in rows:
        ok_res = await db.execute(
            select(func.count()).where(EquipoLote.tecnico == tecnico, EquipoLote.estado_clonado == "OK")
        )
        ok = ok_res.scalar() or 0
        out.append({"tecnico": tecnico, "total": total, "ok": ok,
                    "tasa": round(ok / total * 100, 1) if total else 0})
    return out


@router.get("/proyectos-riesgo")
async def proyectos_riesgo(
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "comercial", "readonly")),
):
    result = await db.execute(
        select(Requerimiento).where(Requerimiento.estado.notin_(["Despachado", "Cancelado"]))
    )
    riesgo = []
    for r in result.scalars().all():
        eq_res = await db.execute(select(EquipoLote).where(EquipoLote.id_req == r.id_req))
        avance = calcular_avance(eq_res.scalars().all())
        sla = evaluar_sla(r.fecha_limite, avance, r.sla_dias or 5, r.created_at)
        if sla["en_riesgo"] or sla["nivel_alerta"] != "verde":
            riesgo.append({
                "id_req": r.id_req, "cliente": r.cliente, "avance_pct": avance,
                "fecha_limite": r.fecha_limite, "nivel": sla["nivel_alerta"],
                "dias_restantes": sla["dias_restantes"],
            })
    return riesgo


@router.get("/equipos-por-mes")
async def equipos_por_mes(
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "comercial", "readonly")),
):
    result = await db.execute(
        select(
            extract("year", EquipoLote.fecha_registro).label("anio"),
            extract("month", EquipoLote.fecha_registro).label("mes"),
            func.count().label("total"),
        )
        .group_by("anio", "mes")
        .order_by("anio", "mes")
    )
    return [{"anio": int(r[0]), "mes": int(r[1]), "total": r[2]} for r in result.all()]


@router.get("/errores-retrabajos")
async def errores_retrabajos(
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "qc", "readonly")),
):
    result = await db.execute(
        select(NoConformidad.categoria, func.count().label("total"))
        .group_by(NoConformidad.categoria)
    )
    return [{"categoria": r[0], "total": r[1]} for r in result.all()]


@router.get("/inventario-estado")
async def inventario_estado(
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "tecnico", "readonly")),
):
    result = await db.execute(
        select(EquipoLote.estado_general, func.count().label("total"))
        .group_by(EquipoLote.estado_general)
    )
    return [{"estado": r[0] or "Sin estado", "total": r[1]} for r in result.all()]


@router.get("/export/{tipo}")
async def export_reporte(
    tipo: str,
    db: AsyncSession = Depends(get_db),
    current_user: Usuario = Depends(require_roles("admin", "comercial", "readonly")),
):
    data = {}
    if tipo == "tecnicos":
        data["rows"] = await rendimiento_tecnicos(db, current_user)
        data["titulo"] = "Productividad por Técnico"
    elif tipo == "riesgo":
        data["rows"] = await proyectos_riesgo(db, current_user)
        data["titulo"] = "Proyectos en Riesgo"
    elif tipo == "mes":
        data["rows"] = await equipos_por_mes(db, current_user)
        data["titulo"] = "Equipos por Mes"
    else:
        data["rows"] = await errores_retrabajos(db, current_user)
        data["titulo"] = "Errores y Retrabajos"

    output = generar_reporte_excel(data)
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={"Content-Disposition": f"attachment; filename=reporte_{tipo}.xlsx"},
    )
