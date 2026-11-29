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
psql -d $DatabaseName -v ON_ERROR_STOP=1 -f "database\01_esquema.sql"
psql -d $DatabaseName -v ON_ERROR_STOP=1 -f "database\02_funciones_disparadores.sql"
psql -d $DatabaseName -v ON_ERROR_STOP=1 -f "database\03_datos_iniciales.sql"
psql -d $DatabaseName -v ON_ERROR_STOP=1 -f "database\04_datos_demo.sql"

New-Item -ItemType Directory -Force "backend\uploads\muestras" | Out-Null
py -m pip install -r "backend\requirements.txt"
Set-Location "Frontend"
npm ci
npm run build
Set-Location $root
Write-Output "Setup completado. Ejecuta: cd backend; uvicorn main:app --reload"
