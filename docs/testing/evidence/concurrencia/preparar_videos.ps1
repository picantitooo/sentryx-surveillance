# Normaliza 7 videos de prueba a H.264 1280x720 a 30 fps, sin B-frames ni audio, para que
# todas las cámaras simuladas pesen lo mismo y ffmpeg pueda publicarlas sin recodificar.
$ErrorActionPreference = 'Stop'
$origen = Join-Path $PSScriptRoot '..\frontend\static\videos'
$destino = Join-Path $PSScriptRoot 'videos'
New-Item -ItemType Directory -Force $destino | Out-Null
$videos = 'brazo', 'prueba10', 'prueba5', 'prueba8', 'prueba9', 'prueba11', 'prueba6'
for ($i = 0; $i -lt $videos.Count; $i++) {
    $salida = Join-Path $destino ('cam{0:D2}.mp4' -f ($i + 1))
    if (Test-Path $salida) { continue }
    ffmpeg -hide_banner -loglevel error -y -i (Join-Path $origen "$($videos[$i]).mp4") `
        -vf 'scale=1280:720:flags=bicubic,fps=30' -c:v libx264 -preset veryfast -crf 23 `
        -g 60 -bf 0 -pix_fmt yuv420p -an $salida
    if ($LASTEXITCODE -ne 0) { throw "ffmpeg falló con $($videos[$i])" }
    Write-Host "$salida <- $($videos[$i]).mp4"
}
