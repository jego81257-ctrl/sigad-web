# Inicio Rápido SIGAD OS v3

> Guía completa de ejecución y solución de problemas: **[README.md](README.md#cómo-ejecutar-sigad-windows--desarrollo-local)**

SIGAD usa **PostgreSQL** (no SQLite). La primera vez, el script de inicio configura la base `sigad_db` y la contraseña del usuario `postgres`.

## Requisitos

- Python 3.11+
- PostgreSQL 16+ (servicio en ejecución)
- Node.js 18+ (opcional, para el frontend)

## Inicio automático (recomendado)

**Doble clic** en el archivo:

```
Iniciar_SIGAD.bat
```

O desde la terminal:

```cmd
cd c:\xampp\htdocs\sigad-web-main
Iniciar_SIGAD.bat
```

En **PowerShell** usa una de estas formas (el directorio actual no se busca solo):

```powershell
.\Iniciar_SIGAD.bat
# o
cmd /c Iniciar_SIGAD.bat
# o
sigad
```

Abre dos ventanas: backend (8000) y frontend (5173). No requiere cambiar la política de ejecución de PowerShell.

> Si prefieres PowerShell: `powershell -ExecutionPolicy Bypass -File .\start_sigad.ps1`

## Solo backend

```powershell
cd c:\xampp\htdocs\sigad-web-main
.\scripts\setup_postgres.ps1
cd backend
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

- API: http://localhost:8000/docs
- Login: `admin` / `admin123`

## Credenciales

| Recurso   | Usuario | Contraseña |
|-----------|---------|------------|
| App SIGAD | admin   | admin123   |
| PostgreSQL| postgres| Proyectos  |
| Base datos| sigad_db| —          |

## Configuración (`backend/.env`)

```env
DB_HOST=localhost
DB_NAME=sigad_db
DB_USER=postgres
DB_PASSWORD=Proyectos
DB_PORT=5432
```

Si tu contraseña de PostgreSQL es otra, edita `DB_PASSWORD` o ejecuta de nuevo `.\scripts\setup_postgres.ps1`.

## Frontend manual

```powershell
cd frontend
npm install
npm run dev
```

Abre: http://localhost:5173

## Problemas frecuentes

**El servicio PostgreSQL no corre**

```powershell
Get-Service postgresql-x64-*
Start-Service postgresql-x64-17   # ajusta la versión
```

**Error de autenticación**

```powershell
.\scripts\setup_postgres.ps1
```

**Puerto 8000 ocupado**

Cierra la ventana anterior de uvicorn o termina el proceso que usa el puerto 8000.
