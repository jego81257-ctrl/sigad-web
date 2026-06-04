#!/usr/bin/env pwsh
# Script para inicializar PostgreSQL para SIGAD OS en PowerShell
# Uso: .\backend\init_db.ps1

Write-Host "`n======================================`n SIGAD OS - Inicializador PostgreSQL`n======================================`n" -ForegroundColor Cyan

# Verificar si psql está disponible
try {
    $psqlVersion = psql --version 2>&1
    Write-Host "[✓] PostgreSQL detectado: $psqlVersion`n" -ForegroundColor Green
} catch {
    Write-Host "[ERROR] PostgreSQL no está instalado o no está en el PATH`n" -ForegroundColor Red
    Write-Host @"
Instrucciones:
1. Descarga PostgreSQL desde https://www.postgresql.org/download/windows/
2. Instala PostgreSQL con:
   - Puerto: 5432
   - Usuario: postgres (por defecto)
   - Contraseña: (la que desees, por defecto 'Proyectos')
3. Durante la instalación, selecciona 'Stack Builder' para herramientas adicionales
4. Reinicia PowerShell y ejecuta este script nuevamente

"@ -ForegroundColor Yellow
    exit 1
}

# Solicitar contraseña
Write-Host "Ingresa la contraseña de PostgreSQL (usuario: postgres)`n" -ForegroundColor Yellow
$password = Read-Host "Contraseña" -AsSecureString
$passwordPlain = [System.Net.NetworkCredential]::new('', $password).Password

Write-Host "`n[Iniciando] Creando base de datos SIGAD OS...`n" -ForegroundColor Yellow

# Establecer variable de entorno para psql
$env:PGPASSWORD = $passwordPlain

try {
    # Ejecutar script SQL
    psql -U postgres -f backend\init_postgres.sql
    
    if ($LASTEXITCODE -eq 0) {
        Write-Host "`n======================================`n [✓] Base de datos inicializada`n======================================`n" -ForegroundColor Green
        Write-Host @"
Datos de conexión:
  Host: localhost
  Puerto: 5432
  Base de datos: sigad_db
  Usuario: postgres
  Contraseña: (la que ingresaste)

Usuario admin:
  Email: admin@sigad.local
  Contraseña: admin123

Próximos pasos:
1. Instala dependencias Python:
   cd backend
   python -m venv venv
   .\venv\Scripts\Activate.ps1
   pip install -r requirements.txt

2. Inicia el backend:
   uvicorn app.main:app --reload

3. En otra terminal, inicia el frontend:
   cd frontend
   npm install
   npm run dev

4. Accede a:
   - Frontend: http://localhost:5173
   - Backend: http://localhost:8000
   - Docs API: http://localhost:8000/docs

"@ -ForegroundColor Cyan
    } else {
        Write-Host "`n[ERROR] Falló la inicialización de la base de datos`n" -ForegroundColor Red
        Write-Host @"
Verifica:
  1. PostgreSQL está corriendo (Services)
  2. La contraseña es correcta
  3. El archivo init_postgres.sql existe en backend/
  4. Tienes permisos para crear bases de datos

"@ -ForegroundColor Yellow
    }
} finally {
    # Limpiar variable de entorno
    Remove-Item env:PGPASSWORD -ErrorAction SilentlyContinue
}

Read-Host "`nPresiona Enter para salir"
