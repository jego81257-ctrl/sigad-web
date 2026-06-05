from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import date, datetime


# ── Auth ──────────────────────────────────────────────
class LoginRequest(BaseModel):
    username: str
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: "UsuarioOut"


class UsuarioCreate(BaseModel):
    nombre: str
    email: EmailStr
    username: str
    password: str
    rol: str = "tecnico"


class UsuarioOut(BaseModel):
    id: int
    nombre: str
    email: str
    username: str
    rol: str
    activo: bool
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


# ── Requerimientos ────────────────────────────────────
class RequerimientoCreate(BaseModel):
    id_req: str
    cliente: str
    id_cliente: Optional[int] = None
    id_comercial: Optional[int] = None
    orden_compra: Optional[str] = None
    prioridad: str = "Normal"
    sla_dias: int = 5
    cantidad: int
    modelo: str
    ram_gb: int
    ssd_gb: int
    requiere_backup: bool = False
    metodo_clonado: str
    fecha_limite: date
    observaciones: Optional[str] = None

    @field_validator("id_req")
    @classmethod
    def upper_req(cls, v):
        return v.strip().upper()


class RequerimientoUpdate(BaseModel):
    cliente: Optional[str] = None
    id_cliente: Optional[int] = None
    id_comercial: Optional[int] = None
    orden_compra: Optional[str] = None
    prioridad: Optional[str] = None
    sla_dias: Optional[int] = None
    cantidad: Optional[int] = None
    modelo: Optional[str] = None
    ram_gb: Optional[int] = None
    ssd_gb: Optional[int] = None
    requiere_backup: Optional[bool] = None
    metodo_clonado: Optional[str] = None
    fecha_limite: Optional[date] = None
    estado: Optional[str] = None
    observaciones: Optional[str] = None


class RequerimientoOut(BaseModel):
    id_req: str
    cliente: str
    id_cliente: Optional[int] = None
    id_comercial: Optional[int] = None
    orden_compra: Optional[str] = None
    prioridad: Optional[str] = "Normal"
    avance_pct: Optional[float] = 0.0
    sla_dias: Optional[int] = 5
    cantidad: int
    modelo: str
    ram_gb: int
    ssd_gb: int
    requiere_backup: bool
    metodo_clonado: str
    fecha_limite: date
    estado: str
    observaciones: Optional[str]
    created_at: Optional[datetime]
    equipos_count: Optional[int] = 0
    equipos_ok: Optional[int] = 0
    sla_alerta: Optional[str] = None
    en_riesgo: Optional[bool] = False

    class Config:
        from_attributes = True


class RecepcionCreate(BaseModel):
    id_req: Optional[str] = None
    cliente: str
    referencia: Optional[str] = None
    tipo_recepcion: str
    estado_inicial: str
    fecha_ingreso: datetime
    observaciones: Optional[str] = None

    @field_validator("id_req")
    @classmethod
    def upper_req(cls, v):
        return v.strip().upper() if v else v


class RecepcionOut(BaseModel):
    id: int
    id_req: Optional[str] = None
    cliente: str
    referencia: Optional[str] = None
    tipo_recepcion: str
    estado_inicial: str
    fecha_ingreso: datetime
    observaciones: Optional[str]
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class RecepcionFotoOut(BaseModel):
    id: int
    recepcion_id: int
    filename: str
    path: str
    uploaded_by: Optional[str] = None
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class RecepcionObservacionCreate(BaseModel):
    condicion_material: Optional[str] = None
    incidencias_detectadas: Optional[str] = None
    acciones_propuestas: Optional[str] = None
    etiqueta: Optional[str] = None
    observacion: Optional[str] = None


class RecepcionObservacionOut(BaseModel):
    id: int
    recepcion_id: int
    condicion_material: Optional[str] = None
    incidencias_detectadas: Optional[str] = None
    acciones_propuestas: Optional[str] = None
    etiqueta: Optional[str] = None
    observacion: Optional[str] = None
    autor: str
    fecha: Optional[datetime] = None

    class Config:
        from_attributes = True


# ── Equipos ───────────────────────────────────────────
class EquipoCreate(BaseModel):
    id_req: str
    num_item: str
    num_serie: Optional[str] = None
    hostname: Optional[str] = None
    mac_address: Optional[str] = None
    tecnico: str = "Sin Asignar"


class EquipoUpdate(BaseModel):
    num_serie: Optional[str] = None
    num_serie_caja: Optional[str] = None
    num_lote: Optional[str] = None
    asset_tag: Optional[str] = None
    marca: Optional[str] = None
    modelo: Optional[str] = None
    hostname: Optional[str] = None
    dominio: Optional[str] = None
    ip_asignada: Optional[str] = None
    mac_address: Optional[str] = None
    mac_wifi: Optional[str] = None
    mac_lan: Optional[str] = None
    tecnico: Optional[str] = None
    turno: Optional[str] = None
    estado_general: Optional[str] = None
    estado_clonado: Optional[str] = None
    metodo_instalacion: Optional[str] = None
    imagen_aplicada: Optional[str] = None
    version_so: Optional[str] = None
    qc_visual: Optional[str] = None
    estado_qc: Optional[str] = None
    empacado: Optional[str] = None
    ubicacion_bodega: Optional[str] = None
    observaciones: Optional[str] = None


class EquipoOut(BaseModel):
    id: int
    id_req: str
    lote_id: Optional[int] = None
    num_item: str
    num_lote: Optional[str] = None
    num_serie: Optional[str] = None
    num_serie_caja: Optional[str] = None
    asset_tag: Optional[str] = None
    marca: Optional[str] = None
    modelo: Optional[str] = None
    hostname: Optional[str] = None
    dominio: Optional[str] = None
    ip_asignada: Optional[str] = None
    mac_address: Optional[str] = None
    mac_wifi: Optional[str] = None
    mac_lan: Optional[str] = None
    tecnico: str
    turno: Optional[str] = None
    estado_general: Optional[str] = "Recibido"
    estado_clonado: str
    metodo_instalacion: Optional[str] = None
    imagen_aplicada: Optional[str] = None
    version_so: Optional[str] = None
    qc_visual: str
    estado_qc: Optional[str] = None
    empacado: str
    ubicacion_bodega: Optional[str] = None
    observaciones: Optional[str] = None
    fecha_registro: Optional[datetime] = None
    fecha_recepcion: Optional[datetime] = None
    fecha_clonado: Optional[datetime] = None
    fecha_qc: Optional[datetime] = None
    fecha_despacho: Optional[datetime] = None

    class Config:
        from_attributes = True


class EquipoBulkUpdate(BaseModel):
    ids: List[int]
    estado_clonado: Optional[str] = None
    tecnico: Optional[str] = None
    empacado: Optional[str] = None


# ── Checklist QC ──────────────────────────────────────
class ChecklistCreate(BaseModel):
    id_req: str
    equipo_id: int
    num_serie: str
    chasis_ok: bool = False
    puertos_ok: bool = False
    pantalla_ok: bool = False
    ram_ok: bool = False
    ssd_ok: bool = False
    bateria_ok: bool = False
    so_ok: bool = False
    hostname_ok: bool = False
    drivers_ok: bool = False
    software_corp_ok: bool = False
    licencias_ok: bool = False
    disco_ok: bool = False
    red_ok: bool = False
    ip_ok: bool = False
    dns_ok: bool = False
    dominio_ok: bool = False
    vpn_ok: bool = False
    backup_ok: bool = False
    antivirus_ok: bool = False
    bitlocker_ok: bool = False
    gpo_ok: bool = False
    cargador_ok: bool = False
    accesorios_ok: bool = False
    manual_ok: bool = False
    caja_sellada_ok: bool = False
    etiqueta_ext_ok: bool = False
    acta_ok: bool = False
    lista_equipos_ok: bool = False
    certificado_qc_ok: bool = False
    items_opcionales: Optional[dict] = None
    resultado: str
    observaciones: Optional[str] = None
    tecnico_qc: str


class ChecklistOut(BaseModel):
    id: int
    id_req: str
    equipo_id: int
    num_serie: str
    chasis_ok: bool = False
    puertos_ok: bool = False
    pantalla_ok: bool = False
    ram_ok: bool = False
    ssd_ok: bool = False
    bateria_ok: bool = False
    so_ok: bool = False
    hostname_ok: bool = False
    drivers_ok: bool = False
    software_corp_ok: bool = False
    licencias_ok: bool = False
    disco_ok: bool = False
    red_ok: bool = False
    ip_ok: bool = False
    dns_ok: bool = False
    dominio_ok: bool = False
    vpn_ok: bool = False
    backup_ok: bool = False
    antivirus_ok: bool = False
    bitlocker_ok: bool = False
    gpo_ok: bool = False
    cargador_ok: bool = False
    accesorios_ok: bool = False
    manual_ok: bool = False
    caja_sellada_ok: bool = False
    etiqueta_ext_ok: bool = False
    acta_ok: bool = False
    lista_equipos_ok: bool = False
    certificado_qc_ok: bool = False
    items_opcionales: Optional[dict] = None
    resultado: str
    observaciones: Optional[str]
    tecnico_qc: str
    firma_tecnico_path: Optional[str] = None
    foto_qc_path: Optional[str] = None
    pdf_acta_path: Optional[str] = None
    fecha_qc: Optional[datetime] = None

    class Config:
        from_attributes = True


# ── Despachos ─────────────────────────────────────────
class DespachoCreate(BaseModel):
    id_req: str
    transportadora: str
    guia: str
    conductor: str
    placa: str
    fecha_despacho: date
    observaciones: Optional[str] = None


class DespachoOut(BaseModel):
    id: int
    id_req: str
    transportadora: str
    guia: str
    conductor: str
    placa: str
    fecha_despacho: date
    estado: str
    observaciones: Optional[str]
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


# ── Actas ─────────────────────────────────────────────
class ActaCreate(BaseModel):
    id_req: str
    tipo: str  # recepcion / entrega
    firmante_nombre: str
    firmante_cargo: str
    cantidad_equipos: int
    observaciones: Optional[str] = None


class ActaOut(BaseModel):
    id: int
    id_req: str
    tipo: str
    firmante_nombre: str
    firmante_cargo: str
    cantidad_equipos: int
    firma_path: Optional[str]
    pdf_path: Optional[str]
    observaciones: Optional[str]
    fecha: Optional[datetime]

    class Config:
        from_attributes = True


# ── Compatibilidad ────────────────────────────────────
class CompatibilidadCreate(BaseModel):
    marca: str
    modelo: str
    ram_max_gb: int
    ram_slots: int = 2
    ssd_max_gb: int
    ssd_tipo: str
    soporta_backup: bool = True
    notas: Optional[str] = None


class CompatibilidadOut(BaseModel):
    id: int
    marca: str
    modelo: str
    ram_max_gb: int
    ram_slots: int
    ssd_max_gb: int
    ssd_tipo: str
    soporta_backup: bool
    notas: Optional[str]
    activo: bool

    class Config:
        from_attributes = True


class ValidacionCompatibilidad(BaseModel):
    modelo: str
    ram_gb: int
    ssd_gb: int
    requiere_backup: bool


class ResultadoValidacion(BaseModel):
    compatible: bool
    alertas: List[str]
    modelo_encontrado: Optional[CompatibilidadOut]


# ── Inventario ────────────────────────────────────────
class InsumoCreate(BaseModel):
    nombre: str
    categoria: str
    stock_actual: int = 0
    stock_minimo: int = 5
    unidad: str = "und"
    proveedor: Optional[str] = None
    costo_unitario: Optional[float] = None
    notas: Optional[str] = None


class InsumoOut(BaseModel):
    id: int
    nombre: str
    categoria: str
    stock_actual: int
    stock_minimo: int
    unidad: str
    proveedor: Optional[str]
    costo_unitario: Optional[float]
    notas: Optional[str]
    alerta_bajo_stock: bool = False

    class Config:
        from_attributes = True


class MovimientoCreate(BaseModel):
    insumo_id: int
    tipo: str  # entrada / salida
    cantidad: int
    id_req_ref: Optional[str] = None
    motivo: str


# ── Dashboard KPIs ────────────────────────────────────
class DashboardKPIs(BaseModel):
    total_requerimientos: int
    reqs_activos: int
    total_equipos: int
    equipos_clonados_ok: int
    equipos_pendientes: int
    equipos_fallidos: int
    tasa_qc_aprobados: float
    lotes_despachados: int
    tecnicos_activos: int
    ultimo_requerimiento: Optional[str] = None
    tiempo_medio_despacho: Optional[str] = None
    proyectos_en_riesgo: int = 0
    tasa_retrabajo: float = 0.0
    cumplimiento_sla: float = 0.0
    equipos_mes_actual: int = 0


class ClienteCreate(BaseModel):
    razon_social: str
    nit: Optional[str] = None
    contacto_nombre: Optional[str] = None
    contacto_email: Optional[str] = None
    contacto_telefono: Optional[str] = None
    sla_dias_default: int = 5


class ClienteOut(BaseModel):
    id: int
    razon_social: str
    nit: Optional[str]
    contacto_nombre: Optional[str]
    contacto_email: Optional[str]
    contacto_telefono: Optional[str]
    sla_dias_default: int
    activo: bool

    class Config:
        from_attributes = True


class ProduccionRegistroCreate(BaseModel):
    fecha: date
    equipo_id: int
    id_req: Optional[str] = None
    metodo_instalacion: Optional[str] = None
    estado: str
    tecnico: str
    turno: Optional[str] = None
    observaciones: Optional[str] = None


class ProduccionRegistroOut(BaseModel):
    id: int
    fecha: date
    equipo_id: int
    id_req: Optional[str]
    metodo_instalacion: Optional[str]
    estado: str
    tecnico: str
    turno: Optional[str]
    observaciones: Optional[str]
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class ImagenMaestraCreate(BaseModel):
    nombre: str
    version: str
    sistema_operativo: str
    descripcion: Optional[str] = None
    hash_imagen: Optional[str] = None


class ImagenMaestraOut(BaseModel):
    id: int
    nombre: str
    version: str
    sistema_operativo: str
    descripcion: Optional[str]
    activa: bool

    class Config:
        from_attributes = True


class ConfigMasivaCreate(BaseModel):
    id_req: str
    imagen_id: Optional[int] = None
    software_instalado: Optional[list] = None
    scripts_ejecutados: Optional[list] = None
    configuraciones: Optional[dict] = None
    version: Optional[str] = None


class ConfigMasivaOut(BaseModel):
    id: int
    id_req: str
    imagen_id: Optional[int]
    software_instalado: Optional[list]
    scripts_ejecutados: Optional[list]
    configuraciones: Optional[dict]
    version: Optional[str]
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class HistorialOut(BaseModel):
    id: int
    equipo_id: int
    evento: str
    usuario: str
    detalle: Optional[str]
    evidencia_path: Optional[str]
    fecha: Optional[datetime]

    class Config:
        from_attributes = True


class NoConformidadCreate(BaseModel):
    equipo_id: int
    id_req: Optional[str] = None
    categoria: str
    descripcion: str
    causa: Optional[str] = None
    responsable: Optional[str] = None
    tiempo_perdido_min: int = 0


class NoConformidadOut(BaseModel):
    id: int
    equipo_id: int
    id_req: Optional[str]
    categoria: str
    descripcion: str
    causa: Optional[str]
    responsable: Optional[str]
    tiempo_perdido_min: int
    resuelto: bool
    fecha: Optional[datetime]

    class Config:
        from_attributes = True


class DocumentoGobiernoCreate(BaseModel):
    titulo: str
    tipo: str
    version: str = "1.0"
    contenido: Optional[str] = None


class DocumentoGobiernoOut(BaseModel):
    id: int
    titulo: str
    tipo: str
    version: str
    contenido: Optional[str]
    activo: bool
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class BitacoraCreate(BaseModel):
    fecha: date
    turno: str
    supervisor: str
    novedades: str
    equipos_procesados: int = 0
    incidentes: int = 0


class BitacoraOut(BaseModel):
    id: int
    fecha: date
    turno: str
    supervisor: str
    novedades: str
    equipos_procesados: int
    incidentes: int
    created_at: Optional[datetime]

    class Config:
        from_attributes = True


class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    page_size: int
    pages: int
