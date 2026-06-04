# Manual Operativo v1 — SIGAD OS

## Alcance
Proceso completo desde recepción comercial hasta entrega al cliente.

## Flujo detallado

### 1. Recepción comercial
- El comercial crea el proyecto con: código, cliente, cantidad, modelo, RAM, SSD, método clonado, fecha límite, OC.
- SIGAD genera automáticamente N equipos con hostname pre-asignado.

### 2. Recepción física
- Verificar cantidad vs. factura/remisión.
- Registrar número de serie por equipo.
- Generar acta de recepción firmada.

### 3. Alistamiento
- BIOS: boot order, secure boot según política cliente.
- Hardware: RAM/SSD según specs.
- Clonado: imagen maestra registrada en módulo Configuración Masiva.
- Red: hostname, IP, dominio.
- Actualizar planilla de producción diaria.

### 4. Control de Calidad
Checklist obligatorio (bloquea despacho):
- Hardware: chasis, puertos, SO
- Red: conectividad, IP
- Seguridad: antivirus
- Empaque: cargador, caja sellada

### 5. Empaque y Despacho
- Etiquetado asset tag.
- Registro transportista y guía.
- Acta de entrega firmada.

## Responsables
Ver matriz RACI en guía maestra.

## Evidencias requeridas
- Acta recepción, checklist QC, fotos QC, acta entrega, audit log SIGAD.
