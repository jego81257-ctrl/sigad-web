# Plan de Integraciones Externas — SIGAD OS v3

## API REST para sistemas comerciales

- `POST /api/requerimientos/` — Crear proyecto desde CRM
- Autenticación JWT Bearer
- Documentación: `/docs` (Swagger OpenAPI)

## Webhooks Power Automate (post-MVP)

| Evento | Payload |
|--------|---------|
| proyecto_creado | id_req, cliente, cantidad, fecha_limite |
| sla_alerta | id_req, nivel, dias_restantes |
| despacho_completado | id_req, guia, transportadora |

## GLPI / Snipe-IT / OCS Inventory

Conector Python planificado en `backend/app/integrations/`:
- Sync asset tags y números de serie bidireccional
- Import inventario recibido desde OCS

## Microsoft Active Directory / Intune

- Registro automático hostname/MAC post-clonado
- Provisioning de dispositivos en Intune tras QC aprobado

## MDT / WDS / Clonezilla / Acronis

- Registro automático de imagen aplicada vía script post-clonado
- API callback a `PATCH /api/lotes/equipos/{id}`

## Redis / Colas (escala 1000+ eq/mes)

- `REDIS_URL` en `.env` para cache KPIs y colas Celery
- Jobs async: cálculo avance, alertas SLA, exportaciones masivas

## Escalabilidad por volumen

| Volumen | Automatizaciones |
|---------|------------------|
| 100 eq/mes | Excel import, alertas, QC digital |
| 1.000 eq/mes | Redis, webhooks, barcode scanning |
| 10.000 eq/mes | MDT/Intune sync, réplicas BD, CDN |
