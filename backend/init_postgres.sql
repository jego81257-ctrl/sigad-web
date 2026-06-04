-- Script de inicialización de base de datos SIGAD OS
-- Ejecutar con: psql -U postgres -f backend/init_postgres.sql

-- Crear base de datos
CREATE DATABASE sigad_db
    ENCODING 'UTF8'
    LC_COLLATE 'C'
    LC_CTYPE 'C';

-- Conectar a la base de datos
\c sigad_db

-- Crear extensiones necesarias
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- ── Tabla de Usuarios ────────────────────────────────────
CREATE TABLE IF NOT EXISTS usuarios (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(150) UNIQUE NOT NULL,
    username VARCHAR(50) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    rol VARCHAR(20) DEFAULT 'tecnico' NOT NULL,
    activo BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_login TIMESTAMP WITH TIME ZONE
);

-- Crear usuario admin por defecto
INSERT INTO usuarios (nombre, email, username, hashed_password, rol) 
VALUES (
    'Administrador',
    'admin@sigad.local',
    'admin',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5hkJwrCfcKlGu', -- bcrypt de "admin123"
    'admin'
) ON CONFLICT DO NOTHING;

-- ── Tabla de Requerimientos ─────────────────────────────
CREATE TABLE IF NOT EXISTS requerimientos (
    id_req VARCHAR(20) PRIMARY KEY,
    cliente VARCHAR(150) NOT NULL,
    cantidad INTEGER NOT NULL,
    modelo VARCHAR(150) NOT NULL,
    ram_gb INTEGER NOT NULL,
    ssd_gb INTEGER NOT NULL,
    requiere_backup BOOLEAN DEFAULT FALSE,
    metodo_clonado VARCHAR(80) NOT NULL,
    fecha_limite DATE NOT NULL,
    estado VARCHAR(30) DEFAULT 'En Proceso',
    observaciones TEXT,
    usuario_creador_id INTEGER REFERENCES usuarios(id),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_requerimientos_estado ON requerimientos(estado);
CREATE INDEX idx_requerimientos_fecha_limite ON requerimientos(fecha_limite);

-- ── Tabla de Equipos Lote ──────────────────────────────
CREATE TABLE IF NOT EXISTS equipos_lote (
    id SERIAL PRIMARY KEY,
    id_req VARCHAR(20) NOT NULL REFERENCES requerimientos(id_req) ON DELETE CASCADE,
    num_item VARCHAR(5) NOT NULL,
    num_serie VARCHAR(100) UNIQUE,
    hostname VARCHAR(100),
    mac_address VARCHAR(17),
    tecnico VARCHAR(100) DEFAULT 'Sin Asignar',
    estado_clonado VARCHAR(30) DEFAULT 'Pendiente',
    qc_visual VARCHAR(30) DEFAULT '—',
    empacado VARCHAR(50) DEFAULT 'Pendiente',
    observaciones TEXT,
    fecha_registro TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    fecha_clonado TIMESTAMP WITH TIME ZONE,
    fecha_qc TIMESTAMP WITH TIME ZONE
);

CREATE INDEX idx_equipos_id_req ON equipos_lote(id_req);
CREATE INDEX idx_equipos_estado_clonado ON equipos_lote(estado_clonado);
CREATE INDEX idx_equipos_tecnico ON equipos_lote(tecnico);

-- ── Tabla de Checklist QC ──────────────────────────────
CREATE TABLE IF NOT EXISTS checklist_qc (
    id SERIAL PRIMARY KEY,
    id_req VARCHAR(20) NOT NULL REFERENCES requerimientos(id_req) ON DELETE CASCADE,
    equipo_id INTEGER NOT NULL REFERENCES equipos_lote(id) ON DELETE CASCADE,
    num_serie VARCHAR(100),
    
    -- Fase 1: Físico
    chasis_ok BOOLEAN DEFAULT FALSE,
    puertos_ok BOOLEAN DEFAULT FALSE,
    pantalla_ok BOOLEAN DEFAULT FALSE,
    
    -- Fase 2: Lógico
    hostname_ok BOOLEAN DEFAULT FALSE,
    disco_ok BOOLEAN DEFAULT FALSE,
    
    -- Fase 3: Seguridad
    backup_ok BOOLEAN DEFAULT FALSE,
    antivirus_ok BOOLEAN DEFAULT FALSE,
    
    -- Fase 4: Empaque
    cargador_ok BOOLEAN DEFAULT FALSE,
    accesorios_ok BOOLEAN DEFAULT FALSE,
    caja_sellada_ok BOOLEAN DEFAULT FALSE,
    
    resultado VARCHAR(20) DEFAULT 'Pendiente',
    observaciones TEXT,
    tecnico_qc VARCHAR(100),
    firma_tecnico_path VARCHAR(255),
    foto_qc_path VARCHAR(255),
    fecha_qc TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    pdf_acta_path VARCHAR(255)
);

CREATE INDEX idx_checklist_equipo_id ON checklist_qc(equipo_id);
CREATE INDEX idx_checklist_resultado ON checklist_qc(resultado);

-- ── Tabla de Despachos ─────────────────────────────────
CREATE TABLE IF NOT EXISTS despachos (
    id SERIAL PRIMARY KEY,
    id_req VARCHAR(20) NOT NULL REFERENCES requerimientos(id_req),
    transportadora VARCHAR(100),
    guia VARCHAR(100),
    conductor VARCHAR(100),
    placa VARCHAR(20),
    fecha_despacho DATE,
    estado VARCHAR(30) DEFAULT 'En Tránsito',
    observaciones TEXT,
    acta_entrega_path VARCHAR(255),
    firma_receptor_path VARCHAR(255),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_despachos_id_req ON despachos(id_req);
CREATE INDEX idx_despachos_estado ON despachos(estado);

-- ── Tabla de Actas ─────────────────────────────────────
CREATE TABLE IF NOT EXISTS actas (
    id SERIAL PRIMARY KEY,
    id_req VARCHAR(20) NOT NULL REFERENCES requerimientos(id_req),
    tipo VARCHAR(30),
    firmante_nombre VARCHAR(100),
    firmante_cargo VARCHAR(100),
    firma_path VARCHAR(255),
    pdf_path VARCHAR(255),
    fecha TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_actas_id_req ON actas(id_req);

-- ── Tabla de Compatibilidad ────────────────────────────
CREATE TABLE IF NOT EXISTS compatibilidad (
    id SERIAL PRIMARY KEY,
    modelo_equipo VARCHAR(150) NOT NULL,
    so VARCHAR(50) NOT NULL,
    ram_minima INTEGER,
    ssd_minimo INTEGER,
    compatibilidad_nivel VARCHAR(20),
    notas TEXT,
    UNIQUE(modelo_equipo, so)
);

-- Insertar datos iniciales de compatibilidad
INSERT INTO compatibilidad (modelo_equipo, so, ram_minima, ssd_minimo, compatibilidad_nivel, notas) 
VALUES
('Dell OptiPlex 7090', 'Windows 10 Pro', 8, 256, 'Excelente', 'Soporta hasta 64GB RAM'),
('Dell OptiPlex 7090', 'Windows 11 Pro', 8, 256, 'Excelente', 'TPM 2.0 incluido'),
('HP EliteDesk 800 G6', 'Windows 10 Pro', 8, 256, 'Excelente', 'Compatible con todas las configuraciones'),
('HP EliteDesk 800 G6', 'Windows 11 Pro', 8, 256, 'Excelente', 'TPM 2.0 incluido'),
('Lenovo ThinkCentre M80', 'Windows 10 Pro', 8, 256, 'Buena', 'Verificar BIOS para TPM'),
('Lenovo ThinkCentre M80', 'Windows 11 Pro', 8, 256, 'Buena', 'TPM puede requerir actualización')
ON CONFLICT DO NOTHING;

-- ── Tabla de Inventario (Insumos) ──────────────────────
CREATE TABLE IF NOT EXISTS insumos (
    id SERIAL PRIMARY KEY,
    nombre VARCHAR(150) NOT NULL,
    categoria VARCHAR(50),
    stock_actual INTEGER DEFAULT 0,
    stock_minimo INTEGER DEFAULT 5,
    unidad VARCHAR(20) DEFAULT 'und',
    proveedor VARCHAR(100),
    costo_unitario NUMERIC(10, 2),
    notas TEXT,
    alerta_bajo_stock BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- ── Tabla de Movimientos de Inventario ──────────────────
CREATE TABLE IF NOT EXISTS movimientos_inventario (
    id SERIAL PRIMARY KEY,
    insumo_id INTEGER NOT NULL REFERENCES insumos(id),
    tipo VARCHAR(20), -- 'entrada' o 'salida'
    cantidad INTEGER,
    id_req_ref VARCHAR(20),
    motivo VARCHAR(150),
    usuario_id INTEGER REFERENCES usuarios(id),
    fecha TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_movimientos_insumo_id ON movimientos_inventario(insumo_id);

-- ── Tabla de Auditoría ─────────────────────────────────
CREATE TABLE IF NOT EXISTS audit_log (
    id SERIAL PRIMARY KEY,
    usuario VARCHAR(100),
    accion VARCHAR(100),
    entidad VARCHAR(50),
    entidad_id VARCHAR(100),
    detalle TEXT,
    fecha TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX idx_audit_log_usuario ON audit_log(usuario);
CREATE INDEX idx_audit_log_accion ON audit_log(accion);
CREATE INDEX idx_audit_log_fecha ON audit_log(fecha);

-- Crear índices para mejor rendimiento
CREATE INDEX idx_usuarios_email ON usuarios(email);
CREATE INDEX idx_usuarios_username ON usuarios(username);

-- Mensajes finales
SELECT '✓ Base de datos SIGAD OS inicializada correctamente' as resultado;
SELECT '✓ Tablas creadas: usuarios, requerimientos, equipos_lote, checklist_qc, despachos, actas, compatibilidad, insumos, movimientos_inventario, audit_log' as tablas;
SELECT '✓ Usuario admin creado: admin@sigad.local / admin123' as usuario_admin;
