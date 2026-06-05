# Mejoras Futuras

## 1. Objetivos
- Mejorar la gestión de recepciones y el seguimiento de entregas.
- Permitir adjuntar evidencias visuales en procesos críticos.
- Registrar observaciones clave en cada etapa del flujo.
- Controlar el acceso y acciones mediante permisos basados en roles.
- Integrar el ciclo de orden ejecutiva / factura con el proceso de recepción.
- Notificar a clientes sobre eventos relevantes y estado de sus solicitudes.

## 2. Características detalladas

### 2.1 Registro de recepción
- ~~Formulario de recepción con:~~
  - ~~Fecha y hora de ingreso.~~
  - ~~Referencia de cliente o proyecto.~~
  - ~~Tipo de recepción (material, equipo, documento, etc.).~~
  - ~~Estado inicial del ítem recibido.~~
- ~~Validaciones de datos obligatorios y formatos.~~
- ~~Historial de recepciones por número de orden o cliente.~~
- Estado: implementado parcialmente.
  - Registro de recepción en `frontend/src/pages/RecepcionDetailPage.jsx`.
  - Almacenamiento de recepciones en `backend/app/routers/recepcion.py` y `backend/app/models/all_models.py`.

### 2.2 Adjuntos de fotos
- ~~Soporte para cargar múltiples fotos en cada recepción.~~
- ~~Almacenamiento organizado por carpeta de cliente/recepción.~~
- ~~Visualización de miniaturas en la vista de detalles.~~
- ~~Permitir el reemplazo o eliminación de fotos con control de versiones.~~
- ~~Integración con el sistema de uploads existente bajo `backend/uploads`.~~
- Fotos almacenadas en `backend/uploads/recepciones` y expuestas como recursos estáticos.
- Estado: implementado.

### 2.3 Campos de observación
- ~~Campo de texto libre para observaciones generales.~~
- ~~Campos estructurados para:~~
  - ~~Condición del material.~~
  - ~~Incidencias detectadas.~~
  - ~~Acciones propuestas.~~
- ~~Etiquetas de observación para clasificar el tipo de nota.~~
- ~~Registro de autor y fecha de cada observación.~~
- Estado: implementado.

### 2.4 Permisos basados en roles
- Roles implementados para recepción:
  - Administrador.
  - Comercial.
  - Técnico.
  - Logística.
  - QC.
  - Lectura parcial para `readonly`.
- Permisos aplicados:
  - `recepcion_read` para ver recepciones.
  - `recepcion_write` para crear recepciones.
  - `recepcion_fotos_write` para subir/reemplazar/eliminar fotos.
  - `recepcion_observaciones_write` para agregar observaciones.
- Verificación en backend con `require_permission(...)`.
- Rutas frontend protegidas con `ProtectedRoute` y roles.
- Estado: implementado.

### 2.5 Flujo de orden ejecutiva / factura
- Gestión de estado para:
  - Orden creada.
  - Orden ejecutiva generada.
  - Factura emitida.
  - Pendiente de aprobación.
  - Completada.
- Enlazar recepciones con órdenes ejecutivas y facturas existentes.
- Generar alertas internas cuando una recepción requiere facturación o aprobación.
- Soporte para documentación adjunta adicional (órdenes, facturas, guías).

### 2.6 Notificaciones a clientes
- Eventos a notificar:
  - Recepción registrada.
  - Fotos adjuntadas.
  - Observaciones añadidas.
  - Orden ejecutiva/factura actualizada.
  - Estado finalizado.
- Canales sugeridos:
  - Correo electrónico.
  - Notificaciones internas del sistema.
- Plantillas básicas de mensajes con:
  - Referencia de recepción.
  - Resumen de observaciones.
  - Enlace al registro.
  - Estado actual.

## 3. Notas de integración

### 3.1 Backend
- Revisar `backend/app/routers` y `schemas` para extender el modelo de recepciones.
- Añadir nuevos endpoints o ampliar `clientes`, `inventario`, `qc` según corresponda.
- Utilizar `backend/app/services` para lógica de archivos (`pdf_service`, `excel_service`) y notificaciones.
- Asegurar el almacenamiento de archivos en `backend/uploads` con rutas claras y accesibles.

### 3.2 Frontend
- Añadir páginas o componentes nuevos en `frontend/src/pages`:
  - `RecepcionPage`
  - `RecepcionDetailPage`
  - `RecepcionFotosModal`
- Reusar `useApi.js` para consultar los nuevos endpoints.
- Actualizar `NavBar` y permisos en `AuthContext` para mostrar opciones según rol.
- Incluir validaciones en formularios y manejo de errores.

### 3.3 Base de datos
- Ampliar modelos y migraciones para:
  - Tabla de recepciones.
  - Tabla de fotos adjuntas.
  - Tabla de observaciones.
  - Tabla de estados de orden/factura.
  - Relaciones con clientes y proyectos.
- Considerar el uso de historiales para auditoría.

## 4. Recomendaciones de implementación
- Priorizar el flujo de recepción básico antes de agregar notificaciones.
- Diseñar el modelo de datos pensando en escalabilidad y trazabilidad.
- Aplicar permisos tanto en backend como en frontend para evitar brechas.
- Crear tests unitarios y de integración para:
  - Creación de recepciones.
  - Upload de fotos.
  - Persistencia de observaciones.
  - Restricciones de roles.
- Mantener la interfaz simple y centrada en el usuario operativo.

## 5. Próximos pasos
1. Definir el alcance inicial del módulo de recepción.
2. Diseñar las nuevas rutas API y los permisos asociados.
3. Implementar el formulario de recepción con adjuntos de fotos.
4. Agregar la lógica de orden ejecutiva / factura y el estado de flujo.
5. Crear el sistema de notificaciones al cliente.
6. Validar con un prototipo interno y recoger feedback.

## 6. Catálogo de servicios ofrecidos

El siguiente catálogo está alineado con el formato de servicio de referencia en `docs/guia-maestra/Copia de FORMATO SERVICIOS MPS.xlsx`. La intención es convertir esta lista en un módulo de orden ejecutiva / servicios dentro de SIGAD, donde el formulario ejecutivo se capture al inicio y se vincule a proyecto, recepción, producción, QC y despacho.

| Código | Servicio | Descripción | 
|--------|----------|-------------|
| SERVINSPAR | Instalación de partes | Instalación de componentes adicionales (memoria, discos, tarjetas, etc.). |
| SERVCAMHDD | Cambio de disco duro principal | Reemplazo del disco duro principal del equipo. |
| SERVINSSO | Instalación de sistemas operativos | Instalación del sistema operativo base. |
| SERVINTAPP | Instalación de aplicaciones | Instalación de aplicaciones requeridas por el cliente. |
| SERVCLON | Clonación | Copia exacta de configuración de un equipo a otros (clonación masiva). |
| SERVLOGYCONF | Instalación y configuración | Instalación, validación y configuración completa de equipos en sitio. |
| SERVLOGINV | Logística inversa | Recolección, traslado y disposición segura de equipos antiguos. |
| SERVMTTO | Mantenimiento preventivo | Servicio de mantenimiento preventivo programado. |
| SERVSTICKERSEG | Sticker de seguridad | Aplicación de sticker de seguridad en el empaque o equipo. |
| SERVSTICKERLOGO | Sticker logo | Etiqueta con logo corporativo para cada caja individual. |
| SERVSTICKERCAJA | Sticker caja contenedora | Sticker para control de inventario en la caja de transporte. |
| SERVMARCACION | Marcación Láser | Marcación láser de logos, códigos de barras, placas o serigrafía. |
| SERVCUSTODIA | Custodia y resguardo temporal | Almacenamiento controlado y seguro de equipos en bodega temporal. |
| SERVPERCINTO | Percinto x Caja | Sellado de seguridad de cada caja para transporte. |
| SERVDESPLIMAGEN | Desarrollo y despliegue de imagen | Creación y aplicación de imagen estándar corporativa. |
| SERVCJAX5 | Caja contenedora x 5 portátiles | Empaque especializado para transporte de múltiples laptops. |
| SERVMEDREST | Creación de medio de restauración | Unidad SSD 256GB para restaurar el sistema. |
| SERVGENERINSTRUC | Generación de instructivo | Guía paso a paso para recuperación del sistema. |
| SERVGNEBD | Generación de base de datos | Base de datos con información detallada de los equipos. |
| SERVALISTA | Servicio de alistamiento x unidad | Preparación, configuración, limpieza y empaque listo para entrega. |
| SERVBUNDLE | Bundle | Empaque final sellado que agrupa equipo y accesorios. |
| SERVIMAGEN | Instalación de imagen | Instalación de imagen corporativa en los equipos. |

## 7. Propuesta de módulo de orden ejecutiva / servicios

### 7.1 Objetivo

Crear un módulo estructurado en SIGAD que permita capturar el formulario ejecutivo inicial y transformar esa información en una orden de servicio formal. Esta orden debe ser el punto de entrada para el flujo operativo y el nexo entre Comercial, Recepción, Producción, QC y Despachos.

### 7.2 Concepto del módulo

- `Orden de servicio` / `Solicitud de servicios`: entidad principal que agrupa cliente, proyecto, fecha, servicios solicitados, estado y responsable.
- `Detalle de servicio`: cada línea del formulario con código de servicio, cantidad, unidad, descripción y observaciones.
- `Proyecto` o `Recepción` vinculado: la orden de servicio debe asociarse a un proyecto existente o crear un proyecto operativo en SIGAD.
- `Historial` y `adjuntos`: permitir el registro de observaciones, fotos, resultados QC y documentos asociados.

### 7.3 Flujo operativo sugerido

1. Comercial / ejecutivo ingresa el formulario ejecutivo con los servicios solicitados.
2. El sistema genera la orden de servicio y la asocia a un proyecto/clasificación inicial.
3. Recepción registra equipos físicos y sincroniza con la orden de servicio.
4. Producción ejecuta tareas como instalación, clonado, configuración y alistamiento.
5. QC valida los servicios que requieren revisión y pone la orden en estado listo o retrabajo.
6. Logística empaqueta, etiqueta y despacha, actualizando el estado final de la orden.

### 7.4 Roles y permisos

- `ejecutivo`: ingresa el formulario MPS, entrega la orden de servicio a especialistas y monitorea el avance inicial.
- `comercial`: crea y consulta órdenes de servicio; visualiza estado y detalles.
- `admin`: administra catálogo de servicios, permisos y reglas del módulo.
- `tecnico`: actualiza tareas de servicio, marca etapas completadas y sube evidencia.
- `qc`: verifica calidad, registra no conformidades y aprueba el paso final.
- `logistica`: confirma embalaje, percintos, despacho y actas de entrega.

Puedes usar `frontend/src/layouts/AppLayout.jsx` como referencia para la navegación y `backend/app/core/permissions.py` para agregar nuevos permisos como `servicios_read`, `servicios_write`, `ordeneservicio_read` y `ordeneservicio_write`.

### 7.5 Implementación práctica

- En backend: crear nuevos routers en `backend/app/routers` y nuevos schemas/models para `orden_servicio`, `detalle_servicio` y `servicio_catalogo`.
- En frontend: crear páginas de `OrdenesServicioPage`, `OrdenServicioDetailPage` y componentes de formulario que recuperen el catálogo de servicios.
- Usar el Excel `Copia de FORMATO SERVICIOS MPS.xlsx` como guía de diseño del formulario y del catálogo de servicios.
- En el módulo, permitir filtros por cliente, proyecto, estado y tipo de servicio.

### 7.6 Beneficio técnico

Esta propuesta transforma un formulario operativo actual en una entidad gestionable en el sistema. De esta forma, el módulo de servicio queda integrado al proyecto y al flujo existente, evitando silos y facilitando trazabilidad, reportes y control de calidad.

