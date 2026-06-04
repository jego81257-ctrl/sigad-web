@echo off
REM Script para inicializar PostgreSQL para SIGAD OS
REM Requiere: PostgreSQL instalado y accesible desde línea de comandos

setlocal enabledelayedexpansion

echo.
echo ======================================
echo  SIGAD OS - Inicializador PostgreSQL
echo ======================================
echo.

REM Verificar si psql está disponible
where psql >nul 2>nul
if %ERRORLEVEL% NEQ 0 (
    echo [ERROR] PostgreSQL no está instalado o no está en el PATH
    echo.
    echo Instrucciones:
    echo 1. Descarga PostgreSQL desde https://www.postgresql.org/download/windows/
    echo 2. Instala PostgreSQL
    echo 3. Añade C:\Program Files\PostgreSQL\16\bin al PATH del sistema
    echo 4. Reinicia esta ventana
    pause
    exit /b 1
)

echo [✓] PostgreSQL detectado

REM Solicitar contraseña
setlocal disabledelayedexpansion
echo.
echo Ingresa la contraseña de PostgreSQL (usuario: postgres)
set /p PGPASSWORD="Contraseña: "
setlocal enabledelayedexpansion

echo.
echo [Iniciando] Creando base de datos SIGAD OS...
echo.

REM Ejecutar script SQL
psql -U postgres -f backend\init_postgres.sql

if %ERRORLEVEL% EQU 0 (
    echo.
    echo ======================================
    echo  [✓] Base de datos inicializada
    echo ======================================
    echo.
    echo Datos de conexión:
    echo   Host: localhost
    echo   Puerto: 5432
    echo   Base de datos: sigad_db
    echo   Usuario: postgres
    echo   Contraseña: (la que ingresaste)
    echo.
    echo Usuario admin:
    echo   Email: admin@sigad.local
    echo   Contraseña: admin123
    echo.
    echo Próximos pasos:
    echo 1. Instala dependencias Python:
    echo    cd backend ^&^& pip install -r requirements.txt
    echo.
    echo 2. Inicia el backend:
    echo    uvicorn app.main:app --reload
    echo.
    echo 3. En otra terminal, inicia el frontend:
    echo    cd frontend ^&^& npm install ^&^& npm run dev
    echo.
) else (
    echo.
    echo [ERROR] Falló la inicialización de la base de datos
    echo Verifica:
    echo   1. PostgreSQL está corriendo
    echo   2. La contraseña es correcta
    echo   3. El archivo init_postgres.sql existe en backend/
    echo.
)

pause
endlocal
