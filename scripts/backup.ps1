param(
    [string]$DatabaseUrl = $env:DATABASE_URL,
    [string]$OutputDirectory = ".\backups"
)

$ErrorActionPreference = "Stop"
New-Item -ItemType Directory -Force -Path $OutputDirectory | Out-Null
$stamp = Get-Date -Format "yyyyMMdd-HHmmss"
$plain = Join-Path $OutputDirectory "tuevento-$stamp.sql"
$gzip = "$plain.gz"

if ([string]::IsNullOrWhiteSpace($DatabaseUrl)) {
    throw "DATABASE_URL no está configurada."
}

pg_dump --dbname="$DatabaseUrl" --format=plain --file="$plain"
if ($LASTEXITCODE -ne 0) { throw "pg_dump falló." }

Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$inputStream = [System.IO.File]::OpenRead($plain)
$outputStream = [System.IO.File]::Create($gzip)
$gzipStream = New-Object System.IO.Compression.GZipStream(
    $outputStream,
    [System.IO.Compression.CompressionMode]::Compress
)
$inputStream.CopyTo($gzipStream)
$gzipStream.Dispose()
$outputStream.Dispose()
$inputStream.Dispose()
Remove-Item -LiteralPath $plain

if ((Get-Item $gzip).Length -le 0) {
    throw "El respaldo comprimido está vacío."
}

Write-Output "Respaldo creado y verificado: $gzip"
