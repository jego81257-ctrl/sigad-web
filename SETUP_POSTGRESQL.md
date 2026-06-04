# 🗄️ Configuración de PostgreSQL para SIGAD OS

## Datos de Conexión

```
Servidor: localhost
Puerto: 5432
Usuario: postgres
Contraseña: Proyectos
Base de datos: sigad_db
```

## Paso 1: Verificar PostgreSQL Instalado

Abre PowerShell y verifica que PostgreSQL esté instalado:

```powershell
psql --version
```

Deberías ver algo como: `psql (PostgreSQL) 16.3`

Si no funciona, [descarga PostgreSQL aquí](https://www.postgresql.org/download/windows/)

## Paso 2: Crear la Base de Datos

### Opción A: Con PowerShell (Recomendado)

```powershell
# Navega a la carpeta del proyecto
cd C:\Users\jegonzalez\Downloads\sigad_web

# Ejecuta el script de inicialización
.\backend\init_db.ps1
```

Ingresa la contraseña cuando se solicite.

### Opción B: Con CMD (Batch)

```cmd
cd C:\Users\jegonzalez\Downloads\sigad_web
backend\init_db.bat
```

### Opción C: Manual con psql

```powershell
# Navega a la carpeta del proyecto
cd C:\Users\jegonzalez\Downloads\sigad_web

# Ejecuta el script SQL
$env:PGPASSWORD = "Proyectos"
psql -U postgres -f backend\init_postgres.sql
```

## Paso 3: Verificar la Base de Datos

Conecta a PostgreSQL para verificar:

```powershell
$env:PGPASSWORD = "Proyectos"
psql -U postgres -d sigad_db
```

Deberías ver el prompt `sigad_db=>`

Dentro de psql, verifica las tablas:

```sql
\dt
```

Deberías ver todas las tablas creadas:
- usuarios
- requerimientos
- equipos_lote
- checklist_qc
- despachos
- actas
- compatibilidad
- insumos
- movimientos_inventario
- audit_log

Salir con:

```sql
\q
```

## Paso 4: Crear Base de Datos Manualmente (si falla el script)

Si el script automático falla, puedes crear todo manualmente:

```powershell
# Conectar a PostgreSQL como postgres
$env:PGPASSWORD = "Proyectos"
psql -U postgres

# Dentro de psql, ejecuta:
# 1. Crear base de datos
CREATE DATABASE sigad_db ENCODING 'UTF8';

# 2. Conectar a la base de datos
\c sigad_db

# 3. Crear el usuario admin (usuario tabla usuarios)
INSERT INTO usuarios (nombre, email, username, hashed_password, rol) 
VALUES (
    'Administrador',
    'admin@sigad.local',
    'admin',
    '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewY5hkJwrCfcKlGu',
    'admin'
);

# 4. Salir
\q
```

## Paso 5: Configuración del Proyecto

### 1. Instalar dependencias Python

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Inicia el Backend

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Deberías ver:
```
INFO:     Uvicorn running on http://0.0.0.0:8000
INFO:     Application startup complete
```

### 3. En otra terminal, Instala e Inicia Frontend

```powershell
cd frontend
npm install
npm run dev
```

Deberías ver:
```
  ➜  Local:   http://localhost:5173/
```

## Paso 6: Acceder a la Aplicación

Abre en tu navegador:

- **Frontend**: http://localhost:5173
- **Backend API**: http://localhost:8000
- **Documentación API**: http://localhost:8000/docs

## Credenciales de Acceso

```
Email: admin@sigad.local
Contraseña: admin123
```

## Solucionar Problemas

### "psql: No such file or directory"

PostgreSQL no está en el PATH. Sigue estos pasos:

1. Ve a **Control Panel > System > Advanced System Settings > Environment Variables**
2. Haz clic en **Path** > **Edit**
3. Añade: `C:\Program Files\PostgreSQL\16\bin` (o la versión que tengas)
4. Reinicia PowerShell

### Error de conexión a la base de datos

```
[ERROR] could not connect to server: No such file or directory
```

Asegúrate que PostgreSQL está corriendo:

```powershell
# Verificar servicio PostgreSQL
Get-Service postgresql-x64-* | Select-Object Name, Status

# Si no está corriendo, iniciar:
Start-Service postgresql-x64-16  # ajusta el número de versión
```

### Error de contraseña

```
FATAL: password authentication failed for user "postgres"
```

Verifica que la contraseña es correcta. Si olvidaste la contraseña:

```powershell
# Con cmd como administrador:
"C:\Program Files\PostgreSQL\16\bin\psql.exe" -U postgres
# Luego en SQL:
ALTER USER postgres PASSWORD 'Proyectos';
```

### Base de datos ya existe

```
ERROR:  database "sigad_db" already exists
```

Si necesitas reiniciar todo:

```powershell
# Eliminar la base de datos
$env:PGPASSWORD = "Proyectos"
psql -U postgres -c "DROP DATABASE IF EXISTS sigad_db;"

# Luego ejecutar el script de nuevo
.\backend\init_db.ps1
```

## Variables de Entorno (.env)

El archivo `.env` ya está configurado correctamente:

```env
DB_HOST=localhost
DB_NAME=sigad_db
DB_USER=postgres
DB_PASSWORD=Proyectos
DB_PORT=5432
```

No debes cambiar estos valores si usas PostgreSQL localmente con estos datos.

## Próximos Pasos

1. ✅ PostgreSQL configurado
2. ⏭️ Instala dependencias del backend
3. ⏭️ Inicia backend (puerto 8000)
4. ⏭️ Inicia frontend (puerto 5173)
5. ⏭️ Accede a http://localhost:5173

## Contacto

Si tienes problemas, verifica:
- PostgreSQL está corriendo
- La contraseña es "Proyectos"
- Puerto 5432 está disponible
- Los archivos `init_postgres.sql` existe en `backend/`

¡Listo! 🎉
