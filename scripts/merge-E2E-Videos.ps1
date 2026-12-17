
$ErrorActionPreference = "Stop"

$root = Split-Path $PSScriptRoot -Parent
$source = Join-Path $root "test-results-production"
$output = Join-Path $root "reports\e2e"

New-Item -ItemType Directory -Force -Path $output | Out-Null

$videos = @(Get-ChildItem $source -Recurse -Filter "*.webm" -File |
    Sort-Object @{Expression={
        if ($_.DirectoryName -match "chromium-admin") { 0 }
        else { 1 }
    }}, FullName)

if ($videos.Count -eq 0) {
    throw "No se encontraron videos de Playwright."
}

$list = Join-Path $output "videos.txt"
$final = Join-Path $output "SentriX_E2E_Completo.mp4"

$lines = $videos | ForEach-Object {
    "file '" + $_.FullName.Replace('\','/').Replace("'","'\''") + "'"
}

[System.IO.File]::WriteAllLines(
    $list,
    [string[]]$lines,
    [System.Text.UTF8Encoding]::new($false)
)

ffmpeg -y -f concat -safe 0 -i $list `
    -c:v libx264 -preset fast -crf 20 `
    -pix_fmt yuv420p -movflags +faststart -an $final

if ($LASTEXITCODE -ne 0) {
    throw "Error al consolidar los videos."
}

Write-Host "Videos consolidados: $($videos.Count)" -ForegroundColor Green
Write-Host "Video final: $final" -ForegroundColor Green

Invoke-Item $output
