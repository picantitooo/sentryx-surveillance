# Levanta MediaMTX y publica cam01..camN en bucle (rtsp://127.0.0.1:8554/camNN).
# Uso: .\camaras.ps1 -Cantidad 7      Detener: .\camaras.ps1 -Detener
param([int]$Cantidad = 7, [switch]$Detener)
$ErrorActionPreference = 'Stop'
$pids = Join-Path $PSScriptRoot 'camaras.pids'
if (Test-Path $pids) {
    Get-Content $pids | ForEach-Object { Stop-Process -Id $_ -Force -ErrorAction SilentlyContinue }
    Remove-Item $pids
}
if ($Detener) { return }
$videos = Join-Path $PSScriptRoot 'videos'
# Ejecutables reales: los shims de scoop crean un proceso extra y los PIDs no servirían para detenerlos.
$mediamtxExe = Join-Path (scoop prefix mediamtx) 'mediamtx.exe'
$ffmpegExe = Join-Path (scoop prefix ffmpeg) 'bin\ffmpeg.exe'
$mediamtx = Start-Process $mediamtxExe -ArgumentList (Join-Path $PSScriptRoot 'mediamtx.yml') -WindowStyle Hidden -PassThru
$lista = @($mediamtx.Id)
Start-Sleep -Seconds 2
for ($i = 1; $i -le $Cantidad; $i++) {
    $nombre = 'cam{0:D2}' -f $i
    $argumentos = "-hide_banner -loglevel error -re -stream_loop -1 -i `"$videos\$nombre.mp4`" -c copy -f rtsp -rtsp_transport tcp rtsp://127.0.0.1:8554/$nombre"
    $lista += (Start-Process $ffmpegExe -ArgumentList $argumentos -WindowStyle Hidden -PassThru).Id
}
$lista | Set-Content $pids
Write-Host "MediaMTX y $Cantidad cámaras publicando (PIDs en camaras.pids)"
