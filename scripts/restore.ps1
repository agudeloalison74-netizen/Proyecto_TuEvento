param(
    [Parameter(Mandatory=$true)][string]$BackupFile,
    [string]$DatabaseUrl = $env:DATABASE_URL
)

$ErrorActionPreference = "Stop"
if ([string]::IsNullOrWhiteSpace($DatabaseUrl)) {
    throw "DATABASE_URL no está configurada."
}
if (-not (Test-Path $BackupFile)) {
    throw "No existe el archivo de respaldo."
}

$plain = [System.IO.Path]::GetTempFileName()
$plain += ".sql"
Add-Type -AssemblyName System.IO.Compression
Add-Type -AssemblyName System.IO.Compression.FileSystem
$inputStream = [System.IO.File]::OpenRead($BackupFile)
$gzipStream = New-Object System.IO.Compression.GZipStream(
    $inputStream,
    [System.IO.Compression.CompressionMode]::Decompress
)
$outputStream = [System.IO.File]::Create($plain)
$gzipStream.CopyTo($outputStream)
$gzipStream.Dispose()
$outputStream.Dispose()
$inputStream.Dispose()
psql --dbname="$DatabaseUrl" --file="$plain"
if ($LASTEXITCODE -ne 0) { throw "psql falló durante la restauración." }
Write-Output "Restauración completada."
