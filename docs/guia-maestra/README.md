# Guía Maestra — Centro de Servicios Tecnológicos SIGAD

## 1. Visión y Misión

**Visión:** Ser el centro de servicios tecnológicos de referencia en la región, garantizando alistamiento de equipos con calidad, trazabilidad y cumplimiento SLA.

**Misión:** Recibir requerimientos comerciales y ejecutar el alistamiento completo de equipos tecnológicos antes de su entrega al cliente, con procesos auditables y escalables.

## 2. Organigrama

- Director Servicios TI
  - Jefe Operaciones → Supervisores Turno → Técnicos / Logística
  - Jefe Calidad → Inspectores QC
  - Jefe TI/Automatización → Ingeniero Automatización
  - Liaison Comercial

## 3. Matriz RACI

| Actividad | Comercial | Jefe Ops | Técnico | QC | Logística | Admin |
|-----------|-----------|----------|---------|-----|-----------|-------|
| Crear proyecto | R/A | C | I | I | I | C |
| Validar compatibilidad HW | I | A | R | C | I | C |
| Clonado/configuración | I | A | R | I | I | C |
| Control calidad | I | A | C | R/A | I | C |
| Empaque/despacho | I | A | C | C | R/A | C |
| Cierre y acta | C | A | I | C | R | C |

## 4. Flujo Operativo

1. **Recepción** — Comercial crea proyecto en SIGAD con cliente, OC, cantidad y specs.
2. **Validación HW** — Jefe Ops valida compatibilidad RAM/SSD/backup.
3. **Recepción física** — Logística registra equipos (serie, lote, asset tag).
4. **Alistamiento** — Técnico: BIOS, RAM, SSD, clonado, red, hostname.
5. **QC** — Inspector valida checklist 6 categorías (obligatorios bloquean despacho).
6. **Empaque** — Logística empaqueta y etiqueta.
7. **Despacho** — Registro transportista, guía, acta entrega.
8. **Cierre** — Acta firmada, proyecto marcado Despachado.

## 5. SLA y KPIs

| KPI | Meta 100 eq/mes | Meta 1000+ eq/mes |
|-----|-----------------|-------------------|
| Lead time req → despacho | ≤ 5 días hábiles | ≤ 3 días |
| QC 1er intento | ≥ 95% | ≥ 98% |
| Retrabajos | ≤ 5% | ≤ 2% |
| Cumplimiento SLA | ≥ 90% | ≥ 95% |
| Productividad técnico | ≥ 8 eq/día | ≥ 12 eq/día |

**Semáforo SLA:** Verde (>72h), Amarillo (24-72h), Rojo (<24h o vencido).

## 6. Gestión de Riesgos

| Riesgo | Impacto | Mitigación |
|--------|---------|------------|
| Retraso por falta insumos | Alto | Alertas stock mínimo SIGAD |
| QC fallido masivo | Alto | Checklist obligatorio, no conformidades |
| Pérdida trazabilidad | Medio | Historial por equipo, audit log |
| Sobrecarga operativa | Alto | Planilla producción, asignación por turno |

## 7. Procedimientos Clave

Ver anexos en `/docs/guia-maestra/procedimientos/`:
- PO-001 Recepción de equipos
- PO-002 Alistamiento y clonado
- PO-003 Control de calidad
- PO-004 Empaque y despacho
- PO-005 No conformidades

## 8. Manual SIGAD por Rol

- **Comercial:** Crear proyectos, ver dashboard ejecutivo, clientes.
- **Técnico:** Planilla producción, lotes, actualizar equipos.
- **QC:** Checklist 6 categorías, no conformidades, evidencias.
- **Logística:** Despachos, actas, empaque.
- **Admin:** Usuarios, catálogos, auditoría, gobierno documental.

## 9. Plan de Escalabilidad

- **100 eq/mes:** Excel import, alertas, QC digital.
- **1.000 eq/mes:** Colas async, barcode, webhooks comercial.
- **10.000 eq/mes:** Integración MDT/Intune/GLPI, réplicas BD.

## 10. Integraciones Futuras

API REST documentada en `/docs` para: CRM comercial, GLPI/Snipe-IT, Power Automate, MDT/WDS, Active Directory/Intune.
