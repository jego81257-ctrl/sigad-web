from sqlalchemy import Column, Integer, String, Boolean, Date, DateTime, Text, Float, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base
import enum


class RolEnum(str, enum.Enum):
    admin = "admin"
    tecnico = "tecnico"
    comercial = "comercial"
    ejecutivo = "ejecutivo"
    qc = "qc"
    logistica = "logistica"
    readonly = "readonly"


class EstadoReqEnum(str, enum.Enum):
    en_proceso = "En Proceso"
    qc_pendiente = "QC Pendiente"
    listo_despacho = "Listo Despacho"
    despachado = "Despachado"
    cancelado = "Cancelado"


class EstadoEquipoEnum(str, enum.Enum):
    recibido = "Recibido"
    en_config = "EnConfig"
    clonado = "Clonado"
    en_qc = "EnQC"
    aprobado = "Aprobado"
    empacado = "Empacado"
    despachado = "Despachado"
    entregado = "Entregado"


class Usuario(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False, index=True)
    username = Column(String(50), unique=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    rol = Column(String(20), default="tecnico", nullable=False)
    activo = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_login = Column(DateTime(timezone=True), nullable=True)


class Cliente(Base):
    __tablename__ = "clientes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    razon_social = Column(String(200), nullable=False)
    nit = Column(String(30), unique=True, nullable=True)
    contacto_nombre = Column(String(100), nullable=True)
    contacto_email = Column(String(150), nullable=True)
    contacto_telefono = Column(String(30), nullable=True)
    sla_dias_default = Column(Integer, default=5)
    activo = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    requerimientos = relationship("Requerimiento", back_populates="cliente_rel")


class Requerimiento(Base):
    __tablename__ = "requerimientos"

    id_req = Column(String(20), primary_key=True, index=True)
    cliente = Column(String(150), nullable=False)
    id_cliente = Column(Integer, ForeignKey("clientes.id"), nullable=True)
    id_comercial = Column(Integer, ForeignKey("usuarios.id"), nullable=True)
    orden_compra = Column(String(50), nullable=True)
    prioridad = Column(String(20), default="Normal")
    avance_pct = Column(Float, default=0.0)
    sla_dias = Column(Integer, default=5)
    cantidad = Column(Integer, nullable=False)
    modelo = Column(String(150), nullable=False)
    ram_gb = Column(Integer, nullable=False)
    ssd_gb = Column(Integer, nullable=False)
    requiere_backup = Column(Boolean, default=False)
    metodo_clonado = Column(String(80), nullable=False)
    fecha_limite = Column(Date, nullable=False)
    estado = Column(String(30), default="En Proceso")
    observaciones = Column(Text, nullable=True)
    usuario_creador_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    cliente_rel = relationship("Cliente", back_populates="requerimientos")
    equipos = relationship("EquipoLote", back_populates="requerimiento", cascade="all, delete-orphan")
    actas = relationship("Acta", back_populates="requerimiento")
    lotes = relationship("LoteProduccion", back_populates="requerimiento")
    configs = relationship("ConfiguracionMasiva", back_populates="requerimiento")
    recepciones = relationship("Recepcion", back_populates="requerimiento", cascade="all, delete-orphan")


class Recepcion(Base):
    __tablename__ = "recepciones"

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_req = Column(String(20), ForeignKey("requerimientos.id_req", ondelete="CASCADE"), nullable=True)
    cliente = Column(String(150), nullable=False)
    referencia = Column(String(200), nullable=True)
    tipo_recepcion = Column(String(50), nullable=False)
    estado_inicial = Column(String(50), nullable=False)
    fecha_ingreso = Column(DateTime(timezone=True), nullable=False)
    observaciones = Column(Text, nullable=True)
    usuario_creador_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    requerimiento = relationship("Requerimiento", back_populates="recepciones")
    fotos = relationship("RecepcionFoto", back_populates="recepcion", cascade="all, delete-orphan")
    observaciones_structuradas = relationship("RecepcionObservacion", back_populates="recepcion", cascade="all, delete-orphan")


class RecepcionFoto(Base):
    __tablename__ = "recepcion_fotos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recepcion_id = Column(Integer, ForeignKey("recepciones.id", ondelete="CASCADE"), nullable=False)
    filename = Column(String(200), nullable=False)
    path = Column(String(255), nullable=False)
    uploaded_by = Column(String(100), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    recepcion = relationship("Recepcion", back_populates="fotos")


class RecepcionObservacion(Base):
    __tablename__ = "recepcion_observaciones"

    id = Column(Integer, primary_key=True, autoincrement=True)
    recepcion_id = Column(Integer, ForeignKey("recepciones.id", ondelete="CASCADE"), nullable=False)
    condicion_material = Column(String(200), nullable=True)
    incidencias_detectadas = Column(Text, nullable=True)
    acciones_propuestas = Column(Text, nullable=True)
    etiqueta = Column(String(100), nullable=True)
    observacion = Column(Text, nullable=True)
    autor = Column(String(100), nullable=False)
    fecha = Column(DateTime(timezone=True), server_default=func.now())

    recepcion = relationship("Recepcion", back_populates="observaciones_structuradas")


class LoteProduccion(Base):
    __tablename__ = "lotes_produccion"

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_req = Column(String(20), ForeignKey("requerimientos.id_req", ondelete="CASCADE"), nullable=False)
    num_lote = Column(String(30), nullable=False, index=True)
    descripcion = Column(String(200), nullable=True)
    cantidad = Column(Integer, default=0)
    estado = Column(String(30), default="Activo")
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    requerimiento = relationship("Requerimiento", back_populates="lotes")
    equipos = relationship("EquipoLote", back_populates="lote")


class EquipoLote(Base):
    __tablename__ = "equipos_lote"

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_req = Column(String(20), ForeignKey("requerimientos.id_req", ondelete="CASCADE"), nullable=False)
    lote_id = Column(Integer, ForeignKey("lotes_produccion.id"), nullable=True)
    num_item = Column(String(5), nullable=False)
    num_lote = Column(String(30), nullable=True)
    num_serie = Column(String(100), unique=True, nullable=True)
    num_serie_caja = Column(String(100), nullable=True)
    asset_tag = Column(String(50), nullable=True)
    marca = Column(String(80), nullable=True)
    modelo = Column(String(150), nullable=True)
    hostname = Column(String(100), nullable=True)
    dominio = Column(String(100), nullable=True)
    ip_asignada = Column(String(45), nullable=True)
    vlan = Column(String(20), nullable=True)
    mac_address = Column(String(17), nullable=True)
    mac_wifi = Column(String(17), nullable=True)
    mac_lan = Column(String(17), nullable=True)
    tecnico = Column(String(100), default="Sin Asignar")
    tecnico_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)
    turno = Column(String(20), nullable=True)
    estado_general = Column(String(30), default="Recibido")
    estado_clonado = Column(String(30), default="Pendiente")
    metodo_instalacion = Column(String(80), nullable=True)
    imagen_aplicada = Column(String(150), nullable=True)
    version_so = Column(String(80), nullable=True)
    qc_visual = Column(String(30), default="—")
    estado_qc = Column(String(30), default="Pendiente")
    inspector_qc_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)
    intentos_qc = Column(Integer, default=0)
    empacado = Column(String(50), default="Pendiente")
    fecha_empaque = Column(DateTime(timezone=True), nullable=True)
    peso = Column(Float, nullable=True)
    dimensiones_caja = Column(String(50), nullable=True)
    etiqueta_path = Column(String(255), nullable=True)
    ubicacion_bodega = Column(String(80), nullable=True)
    costo_insumos = Column(Float, nullable=True)
    observaciones = Column(Text, nullable=True)
    fecha_registro = Column(DateTime(timezone=True), server_default=func.now())
    fecha_recepcion = Column(DateTime(timezone=True), nullable=True)
    fecha_inicio_config = Column(DateTime(timezone=True), nullable=True)
    fecha_clonado = Column(DateTime(timezone=True), nullable=True)
    fecha_qc = Column(DateTime(timezone=True), nullable=True)
    fecha_despacho = Column(DateTime(timezone=True), nullable=True)

    requerimiento = relationship("Requerimiento", back_populates="equipos")
    lote = relationship("LoteProduccion", back_populates="equipos")
    checklist = relationship("ChecklistQC", back_populates="equipo", uselist=False)
    historial = relationship("HistorialEquipo", back_populates="equipo", cascade="all, delete-orphan")
    produccion_registros = relationship("ProduccionRegistro", back_populates="equipo")


class HistorialEquipo(Base):
    __tablename__ = "historial_equipo"

    id = Column(Integer, primary_key=True, autoincrement=True)
    equipo_id = Column(Integer, ForeignKey("equipos_lote.id", ondelete="CASCADE"), nullable=False)
    evento = Column(String(50), nullable=False)
    usuario = Column(String(100), nullable=False)
    detalle = Column(Text, nullable=True)
    evidencia_path = Column(String(255), nullable=True)
    fecha = Column(DateTime(timezone=True), server_default=func.now())

    equipo = relationship("EquipoLote", back_populates="historial")


class ChecklistQC(Base):
    __tablename__ = "checklist_qc"

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_req = Column(String(20), ForeignKey("requerimientos.id_req", ondelete="CASCADE"))
    equipo_id = Column(Integer, ForeignKey("equipos_lote.id", ondelete="CASCADE"))
    num_serie = Column(String(100))

    chasis_ok = Column(Boolean, default=False)
    puertos_ok = Column(Boolean, default=False)
    pantalla_ok = Column(Boolean, default=False)
    ram_ok = Column(Boolean, default=False)
    ssd_ok = Column(Boolean, default=False)
    bateria_ok = Column(Boolean, default=False)
    so_ok = Column(Boolean, default=False)
    hostname_ok = Column(Boolean, default=False)
    drivers_ok = Column(Boolean, default=False)
    software_corp_ok = Column(Boolean, default=False)
    licencias_ok = Column(Boolean, default=False)
    disco_ok = Column(Boolean, default=False)
    red_ok = Column(Boolean, default=False)
    ip_ok = Column(Boolean, default=False)
    dns_ok = Column(Boolean, default=False)
    dominio_ok = Column(Boolean, default=False)
    vpn_ok = Column(Boolean, default=False)
    backup_ok = Column(Boolean, default=False)
    antivirus_ok = Column(Boolean, default=False)
    bitlocker_ok = Column(Boolean, default=False)
    gpo_ok = Column(Boolean, default=False)
    cargador_ok = Column(Boolean, default=False)
    accesorios_ok = Column(Boolean, default=False)
    manual_ok = Column(Boolean, default=False)
    caja_sellada_ok = Column(Boolean, default=False)
    etiqueta_ext_ok = Column(Boolean, default=False)
    acta_ok = Column(Boolean, default=False)
    lista_equipos_ok = Column(Boolean, default=False)
    certificado_qc_ok = Column(Boolean, default=False)
    items_opcionales = Column(JSON, nullable=True)

    resultado = Column(String(20), default="Pendiente")
    observaciones = Column(Text, nullable=True)
    tecnico_qc = Column(String(100))
    firma_tecnico_path = Column(String(255), nullable=True)
    foto_qc_path = Column(String(255), nullable=True)
    fecha_qc = Column(DateTime(timezone=True), server_default=func.now())
    pdf_acta_path = Column(String(255), nullable=True)

    equipo = relationship("EquipoLote", back_populates="checklist")


class NoConformidad(Base):
    __tablename__ = "no_conformidades"

    id = Column(Integer, primary_key=True, autoincrement=True)
    equipo_id = Column(Integer, ForeignKey("equipos_lote.id"), nullable=False)
    id_req = Column(String(20), ForeignKey("requerimientos.id_req"))
    categoria = Column(String(50), nullable=False)
    descripcion = Column(Text, nullable=False)
    causa = Column(String(200), nullable=True)
    responsable = Column(String(100), nullable=True)
    tiempo_perdido_min = Column(Integer, default=0)
    resuelto = Column(Boolean, default=False)
    fecha = Column(DateTime(timezone=True), server_default=func.now())
    fecha_resolucion = Column(DateTime(timezone=True), nullable=True)


class ProduccionRegistro(Base):
    __tablename__ = "produccion_registro"

    id = Column(Integer, primary_key=True, autoincrement=True)
    fecha = Column(Date, nullable=False)
    equipo_id = Column(Integer, ForeignKey("equipos_lote.id"), nullable=False)
    id_req = Column(String(20), ForeignKey("requerimientos.id_req"))
    metodo_instalacion = Column(String(80), nullable=True)
    estado = Column(String(30), nullable=False)
    tecnico = Column(String(100), nullable=False)
    tecnico_id = Column(Integer, ForeignKey("usuarios.id"), nullable=True)
    turno = Column(String(20), nullable=True)
    observaciones = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    equipo = relationship("EquipoLote", back_populates="produccion_registros")


class ImagenMaestra(Base):
    __tablename__ = "imagenes_maestras"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(150), nullable=False)
    version = Column(String(50), nullable=False)
    sistema_operativo = Column(String(80), nullable=False)
    descripcion = Column(Text, nullable=True)
    hash_imagen = Column(String(64), nullable=True)
    activa = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class ConfiguracionMasiva(Base):
    __tablename__ = "configuraciones_masivas"

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_req = Column(String(20), ForeignKey("requerimientos.id_req", ondelete="CASCADE"))
    imagen_id = Column(Integer, ForeignKey("imagenes_maestras.id"), nullable=True)
    software_instalado = Column(JSON, nullable=True)
    scripts_ejecutados = Column(JSON, nullable=True)
    configuraciones = Column(JSON, nullable=True)
    version = Column(String(50), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    requerimiento = relationship("Requerimiento", back_populates="configs")
    imagen = relationship("ImagenMaestra")


class ConfigHistorial(Base):
    __tablename__ = "config_historial"

    id = Column(Integer, primary_key=True, autoincrement=True)
    config_id = Column(Integer, ForeignKey("configuraciones_masivas.id", ondelete="CASCADE"))
    usuario = Column(String(100), nullable=False)
    cambio = Column(Text, nullable=False)
    fecha = Column(DateTime(timezone=True), server_default=func.now())


class Despacho(Base):
    __tablename__ = "despachos"

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_req = Column(String(20), ForeignKey("requerimientos.id_req"))
    transportadora = Column(String(100))
    guia = Column(String(100))
    conductor = Column(String(100))
    placa = Column(String(20))
    fecha_despacho = Column(Date)
    estado = Column(String(30), default="En Tránsito")
    observaciones = Column(Text, nullable=True)
    acta_entrega_path = Column(String(255), nullable=True)
    firma_receptor_path = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Acta(Base):
    __tablename__ = "actas"

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_req = Column(String(20), ForeignKey("requerimientos.id_req"))
    tipo = Column(String(30))
    firmante_nombre = Column(String(100))
    firmante_cargo = Column(String(100))
    firma_path = Column(String(255), nullable=True)
    pdf_path = Column(String(255), nullable=True)
    cantidad_equipos = Column(Integer)
    observaciones = Column(Text, nullable=True)
    fecha = Column(DateTime(timezone=True), server_default=func.now())

    requerimiento = relationship("Requerimiento", back_populates="actas")


class ModeloCompatibilidad(Base):
    __tablename__ = "modelos_compatibilidad"

    id = Column(Integer, primary_key=True, autoincrement=True)
    marca = Column(String(80), nullable=False)
    modelo = Column(String(150), nullable=False, unique=True)
    ram_max_gb = Column(Integer, nullable=False)
    ram_slots = Column(Integer, default=2)
    ssd_max_gb = Column(Integer, nullable=False)
    ssd_tipo = Column(String(30))
    soporta_backup = Column(Boolean, default=True)
    notas = Column(Text, nullable=True)
    activo = Column(Boolean, default=True)


class InsumoInventario(Base):
    __tablename__ = "insumos_inventario"

    id = Column(Integer, primary_key=True, autoincrement=True)
    nombre = Column(String(150), nullable=False)
    categoria = Column(String(80))
    stock_actual = Column(Integer, default=0)
    stock_minimo = Column(Integer, default=5)
    unidad = Column(String(20), default="und")
    proveedor = Column(String(150), nullable=True)
    costo_unitario = Column(Float, nullable=True)
    notas = Column(Text, nullable=True)
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class MovimientoInventario(Base):
    __tablename__ = "movimientos_inventario"

    id = Column(Integer, primary_key=True, autoincrement=True)
    insumo_id = Column(Integer, ForeignKey("insumos_inventario.id"))
    tipo = Column(String(20))
    cantidad = Column(Integer, nullable=False)
    id_req_ref = Column(String(20), nullable=True)
    motivo = Column(String(200))
    usuario = Column(String(100))
    fecha = Column(DateTime(timezone=True), server_default=func.now())


class SlaRegistro(Base):
    __tablename__ = "sla_registros"

    id = Column(Integer, primary_key=True, autoincrement=True)
    id_req = Column(String(20), ForeignKey("requerimientos.id_req"))
    sla_dias = Column(Integer, nullable=False)
    dias_transcurridos = Column(Integer, default=0)
    cumplido = Column(Boolean, default=True)
    nivel_alerta = Column(String(20), default="verde")
    fecha_evaluacion = Column(DateTime(timezone=True), server_default=func.now())


class DocumentoGobierno(Base):
    __tablename__ = "documentos_gobierno"

    id = Column(Integer, primary_key=True, autoincrement=True)
    titulo = Column(String(200), nullable=False)
    tipo = Column(String(50), nullable=False)
    version = Column(String(20), default="1.0")
    contenido = Column(Text, nullable=True)
    archivo_path = Column(String(255), nullable=True)
    activo = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class BitacoraTurno(Base):
    __tablename__ = "bitacoras_turno"

    id = Column(Integer, primary_key=True, autoincrement=True)
    fecha = Column(Date, nullable=False)
    turno = Column(String(20), nullable=False)
    supervisor = Column(String(100), nullable=False)
    novedades = Column(Text, nullable=False)
    equipos_procesados = Column(Integer, default=0)
    incidentes = Column(Integer, default=0)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class AuditLog(Base):
    __tablename__ = "audit_log"

    id = Column(Integer, primary_key=True, autoincrement=True)
    usuario = Column(String(100))
    accion = Column(String(100))
    entidad = Column(String(50))
    entidad_id = Column(String(50))
    detalle = Column(Text, nullable=True)
    ip = Column(String(45), nullable=True)
    fecha = Column(DateTime(timezone=True), server_default=func.now())
