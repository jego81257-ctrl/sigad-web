# SIGAD OS — Centro de Servicios Tecnológicos v3.0.0

Plataforma integral para gestión de alistamiento, control de calidad, producción y despacho de equipos.

**Repositorio GitHub:** [github.com/jego81257-ctrl/sigad-web](https://github.com/jego81257-ctrl/sigad-web)  
*(En la interfaz en español puede aparecer como «web de Siad»; la rama `main` se muestra como «principal».)*

## Cómo ejecutar SIGAD (Windows — desarrollo local)

### Requisitos

| Componente | Versión |
|------------|---------|
| Python | 3.11+ |
| PostgreSQL | 16+ (servicio `postgresql-x64-*` en ejecución) |
| Node.js | 18+ (incluye `npm`, instalado en `C:\Program Files\nodejs`) |

### Inicio con un solo archivo (recomendado)

En la **raíz del proyecto**, ejecuta **`Iniciar_SIGAD.bat`**:

| Forma | Comando |
|-------|---------|
| Explorador de archivos | Doble clic en `Iniciar_SIGAD.bat` |
| CMD | `Iniciar_SIGAD.bat` |
| PowerShell | `.\Iniciar_SIGAD.bat` o `cmd /c Iniciar_SIGAD.bat` |

El script hace automáticamente:

1. Configura PostgreSQL (`sigad_db`, usuario `postgres`)
2. Libera los puertos **8000** y **5173** si quedaron ocupados
3. Abre **SIGAD Backend** (API en puerto 8000)
4. Abre **SIGAD Frontend** (app web en puerto 5173)

**Importante:** deben permanecer abiertas las **dos ventanas** (Backend y Frontend). Si cierras la del frontend, el navegador mostrará error en el puerto 5173.

### URLs y credenciales

| Uso | URL |
|-----|-----|
| **Aplicación web** | http://localhost:5173 |
| **API / Swagger** | http://localhost:8000/docs |
| **Health check** | http://localhost:8000/api/health |

| Recurso | Usuario | Contraseña |
|---------|---------|------------|
| Aplicación SIGAD | `admin` | `admin123` |
| PostgreSQL | `postgres` | `Proyectos` |
| Base de datos | `sigad_db` | — |

> El puerto **8000** es solo la API. La interfaz de trabajo está en **5173**.

### Configuración (`backend/.env`)

Copia `.env.example` a `backend/.env` o déjalo que lo cree el lanzador:

```env
DB_HOST=localhost
DB_NAME=sigad_db
DB_USER=postgres
DB_PASSWORD=Proyectos
DB_PORT=5432
ENVIRONMENT=development
SECRET_KEY=dev-secret-key-change-in-production
```

### Inicio manual (si no usas el `.bat`)

```powershell
# 1. PostgreSQL
.\scripts\setup_postgres.ps1

# 2. Backend (dejar ventana abierta)
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000

# 3. Frontend (otra ventana, dejar abierta)
cd ..\frontend
npm install
npm run dev
```

### Problemas frecuentes

| Síntoma | Solución |
|---------|----------|
| `ExecutionPolicy` al ejecutar `.ps1` | Usa `Iniciar_SIGAD.bat`, no `start_sigad.ps1` directo |
| `Iniciar_SIGAD.bat` no se reconoce en PowerShell | Escribe `.\Iniciar_SIGAD.bat` |
| `WinError 10013` en puerto 8000 | Puerto ocupado; vuelve a ejecutar `Iniciar_SIGAD.bat` (libera puertos) o cierra ventanas SIGAD anteriores |
| `ERR_CONNECTION_REFUSED` en 5173 | El frontend no está corriendo; abre ventana **SIGAD Frontend** o `npm run dev` en `frontend/` |
| `{"detalle":"No encontrado"}` en http://localhost:8000 | Normal en `/`; usa http://localhost:5173 o http://localhost:8000/docs |
| `npm` no reconocido | Asegura `C:\Program Files\nodejs` al inicio del PATH; reinicia la terminal |
| PostgreSQL no conecta | `Get-Service postgresql-x64-*` → `Start-Service postgresql-x64-17` y `.\scripts\setup_postgres.ps1` |

Guía extendida: [`INICIO_RAPIDO.md`](INICIO_RAPIDO.md)

### Docker (producción / equipo completo)

```bash
docker-compose up -d
```

- Frontend: http://localhost:5173 (o según `docker-compose.yml`)
- API: http://localhost:8000/docs

## Módulos v3

- Dashboard ejecutivo y operativo con KPIs, SLA y alertas
- Proyectos (kanban), clientes, lotes/equipos ITAM ampliado
- Planilla de producción industrial
- QC 6 categorías con controles obligatorios
- No conformidades, trazabilidad timeline por equipo
- Configuración masiva (imágenes, scripts, software)
- Despachos (bloqueo si QC incompleto), actas, inventario
- 8+ reportes exportables Excel
- Gobierno documental y bitácoras de turno
- 6 roles: admin, comercial, tecnico, qc, logistica, readonly

## Documentación

- Guía maestra: `docs/guia-maestra/`
- Integraciones: `docs/integraciones.md`
- Variables: `.env.example`

## Tests

```bash
cd backend && python -m pytest tests/ -v
```

## 🏗️ Estructura del Proyecto

```
sigad_web/
├── backend/
│   ├── app/
│   │   ├── core/          # Configuración, seguridad, base de datos
│   │   ├── models/        # Modelos SQLAlchemy
│   │   ├── routers/       # Endpoints FastAPI
│   │   ├── schemas/       # Esquemas Pydantic
│   │   ├── services/      # Lógica de negocio y reportes
│   │   └── main.py        # Aplicación FastAPI
│   ├── requirements.txt   # Dependencias Python
│   ├── init.sql          # Datos iniciales
│   └── Dockerfile        # Imagen Docker backend
├── frontend/
│   ├── src/
│   │   ├── pages/        # Componentes de páginas
│   │   ├── components/   # Componentes reutilizables
│   │   ├── services/     # Servicios HTTP
│   │   ├── App.jsx       # Componente principal
│   │   ├── index.css     # Estilos globales
│   │   └── main.jsx      # Punto de entrada
│   ├── package.json      # Dependencias Node.js
│   ├── vite.config.js    # Configuración Vite
│   └── Dockerfile        # Imagen Docker frontend
├── nginx/
│   └── nginx.conf        # Reverse proxy
├── docker-compose.yml    # Orquestación de servicios
├── .env                  # Variables de entorno
└── README.md            # Este archivo
```

## 🚀 Inicio Rápido

### Opción 1: Docker Compose (Recomendado)

#### Requisitos
- Docker >= 20.0
- Docker Compose >= 2.0

#### Pasos

1. **Clonar el repositorio**
   ```bash
   cd sigad_web
   ```

2. **Configurar variables de entorno**
   ```bash
   # El archivo .env ya está configurado, pero puedes editarlo:
   cat .env
   ```

3. **Iniciar los servicios**
   ```bash
   docker-compose up -d
   ```

4. **Esperar a que los servicios arranquen**
   ```bash
   # Verificar estado
   docker-compose ps
   
   # Ver logs
   docker-compose logs -f backend
   ```

5. **Acceder a la aplicación**
   - Frontend: http://localhost:3000
   - API: http://localhost:8000
   - Docs API: http://localhost:8000/docs
   - Nginx (proxy): http://localhost

### Opción 2: Desarrollo Local

Ver sección **[Cómo ejecutar SIGAD](#cómo-ejecutar-sigad-windows--desarrollo-local)** al inicio de este README.

#### Requisitos
- Python 3.11+
- Node.js 18+
- PostgreSQL 16+ (servicio local o Docker)

#### Backend

1. **Instalar dependencias**
   ```bash
   cd backend
   python -m venv venv
   source venv/bin/activate  # Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configurar PostgreSQL**
   ```powershell
   # Desde la raíz del proyecto (Windows)
   .\scripts\setup_postgres.ps1
   # Credenciales por defecto: postgres / Proyectos, base sigad_db
   ```

3. **Iniciar servidor**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

#### Frontend

1. **Instalar dependencias**
   ```bash
   cd frontend
   npm install
   ```

2. **Iniciar servidor de desarrollo**
   ```bash
   npm run dev
   ```

3. **Acceder**
   - Frontend: http://localhost:5173

## 🔑 Credenciales por Defecto

El sistema viene pre-cargado con un usuario administrativo:

```
Usuario: admin
Contraseña: admin123
Email: admin@sigad.local
Rol: admin
```

**IMPORTANTE**: Cambiar credenciales en producción.

## 📡 API Endpoints

### Autenticación
- `POST /api/auth/login` — Obtener token JWT
- `POST /api/auth/logout` — Cerrar sesión
- `GET /api/auth/me` — Datos del usuario actual

### Requerimientos
- `GET /api/requerimientos` — Listar todos
- `POST /api/requerimientos` — Crear nuevo
- `GET /api/requerimientos/{id_req}` — Obtener detalles
- `PUT /api/requerimientos/{id_req}` — Actualizar
- `DELETE /api/requerimientos/{id_req}` — Eliminar

### Lotes
- `GET /api/lotes` — Listar lotes
- `POST /api/lotes` — Crear lote
- `GET /api/lotes/{id_req}` — Equipos del lote
- `POST /api/lotes/{id_req}/exportar` — Exportar Excel

### Control de Calidad (QC)
- `GET /api/qc/equipo/{equipo_id}` — Checklist del equipo
- `POST /api/qc` — Crear checklist
- `POST /api/qc/{qc_id}/firma` — Subir firma técnico
- `GET /api/qc/{qc_id}/pdf` — Descargar acta PDF

### Despachos
- `GET /api/despachos` — Listar despachos
- `POST /api/despachos` — Registrar despacho
- `PUT /api/despachos/{id}` — Actualizar estado

### Reportes
- `GET /api/reportes/dashboard` — Métricas principales
- `GET /api/reportes/audit-log` — Log de auditoría
- `GET /api/reportes/rendimiento-tecnicos` — Desempeño de técnicos

### Documentación Interactiva
- `GET /docs` — Swagger UI (local)
- `GET /redoc` — ReDoc (local)

## 🛠️ Configuración

### Variables de Entorno (.env)

```env
# Base de datos (PostgreSQL)
DB_HOST=localhost
DB_NAME=sigad_db
DB_USER=postgres
DB_PASSWORD=Proyectos
DB_PORT=5432

# Autenticación
SECRET_KEY=supersecretkey_change_in_production_2024
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=480

# Entorno
ENVIRONMENT=development

# Frontend
VITE_API_URL=http://localhost:8000
```

## 📊 Dashboard Profesional

El dashboard muestra:
- **KPIs**: Requerimientos, equipos, tasas de QC
- **Estado general**: Equipos en verificación, tiempos de despacho
- **Gráficos**: Desempeño de técnicos y tendencias
- **Acciones rápidas**: Enlaces a creación de requerimientos y lotes

## 📄 Funcionalidades Clave

### 1. Gestión de Requerimientos
- Crear solicitudes con especificaciones técnicas (RAM, SSD, OS, etc.)
- Seguimiento de estados (En Proceso → QC Pendiente → Listo Despacho → Despachado)
- Observaciones y historial de cambios

### 2. Control de Lotes
- Agrupar equipos por requerimiento
- Asignar técnicos
- Exportar reportes en Excel con estilos profesionales
- Validaciones de integridad

### 3. QC Visual y Lógico
- Checklist de 4 fases: Físico, Lógico, Seguridad, Empaque
- Captura de fotos y firmas digitales
- Generación de actas PDF
- Trazabilidad completa

### 4. Gestión de Despachos
- Registro de transportista y guía
- Seguimiento de entrega
- Firmas de recepción
- Estados: En Tránsito, Entregado, Problemas

### 5. Actas y Firmas
- Actas de recepción/entrega con firma electrónica
- Conversión a PDF
- Almacenamiento seguro
- Auditoría de firmas

### 6. Reportes y Analítica
- Dashboard en tiempo real
- Log de auditoría (usuario, acción, fecha, entidad)
- Rendimiento por técnico
- Exportación de datos

## 🔒 Seguridad

- **Autenticación**: JWT con `python-jose` y `cryptography`
- **Contraseñas**: Hashing con `bcrypt` (passlib)
- **CORS**: Configurado para desarrollo
- **HTTPS**: Preparado con Nginx
- **Base de datos**: Contraseñas encriptadas en producción
- **Auditoría**: Registro de todas las operaciones

## 📱 Responsivo

La interfaz es completamente responsiva:
- Desktop: Diseño completo con sidebar
- Tablet: Navegación optimizada
- Móvil: Interfaz táctil simplificada

## 🧪 Testing

Para ejecutar tests (cuando estén disponibles):

```bash
cd backend
pytest
```

## 🐛 Troubleshooting

### Error de conexión a BD
```bash
# Verificar PostgreSQL está corriendo
Get-Service postgresql-x64-*
.\scripts\setup_postgres.ps1
```

### El frontend no carga
```bash
# Verificar backend está activo
curl http://localhost:8000/api/health

# Logs del frontend
docker-compose logs frontend
```

### Puerto ya en uso
```bash
# Cambiar puerto en docker-compose.yml
ports:
  - "8001:8000"  # Nuevo puerto: 8001
```

## 📞 Soporte

Para reportar problemas o sugerencias, contactar al equipo de desarrollo.

## 📜 Licencia

SIGAD OS © 2024. Todos los derechos reservados.

---

**Última actualización**: 2024 | **Versión**: 2.4.0
