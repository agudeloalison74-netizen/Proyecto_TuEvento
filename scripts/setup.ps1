param(
    [string]$DatabaseName = "tuevento",
    [string]$DatabaseUser = "tuevento_app",
    [string]$DatabasePassword = "CambiarEnLocal"
)

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
Set-Location $root

if (-not (Test-Path ".env")) {
    $secret = -join ((1..64) | ForEach-Object {
        ('0123456789abcdef'[(Get-Random -Maximum 16)])
    })
    $template = Get-Content ".env.example" -Raw
    $template = $template.Replace("SECRET_KEY=", "SECRET_KEY=$secret")
    $template = $template.Replace(
        "postgresql://usuario:CAMBIAR@localhost:5432/tuevento",
        "postgresql://${DatabaseUser}:${DatabasePassword}@localhost:5432/${DatabaseName}"
    )
    Set-Content -Path ".env" -Value $template -NoNewline
}

$env:DATABASE_URL = "postgresql://${DatabaseUser}:${DatabasePassword}@localhost:5432/${DatabaseName}"
createdb --if-not-exists --owner=$DatabaseUser $DatabaseName 2>$null
psql -d $DatabaseName -v ON_ERROR_STOP=1 -f "database\1_CREAR_TABLAS.sql"
psql -d $DatabaseName -v ON_ERROR_STOP=1 -f "database\2_FUNCIONES_DISPARADORES.sql"
psql -d $DatabaseName -v ON_ERROR_STOP=1 -f "database\3_INSERCION DE DATOS.sql"
psql -d $DatabaseName -v ON_ERROR_STOP=1 -f "database\4_CONSULTAS_MULTI.TABLA.sql"
psql -d $DatabaseName -v ON_ERROR_STOP=1 -f "database\5_VERIFICAR_DATOS_INSERTADOS.sql"
psql -d $DatabaseName -v ON_ERROR_STOP=1 -f "database\6_VARIOS.SQL"
psql -d $DatabaseName -v ON_ERROR_STOP=1 -f "database\7_MIGRACION_LOGO_EMPRESA.sql"

New-Item -ItemType Directory -Force "backend\uploads\muestras" | Out-Null
New-Item -ItemType Directory -Force "backend\uploads\logos" | Out-Null
py -m pip install -r "backend\requirements.txt"
Set-Location "Frontend"
npm ci
npm run build
Set-Location $root
Write-Output "Setup completado. Ejecuta: cd backend; uvicorn main:app --reload"
