# Ejecuta todos los escenarios en orden. Requiere las cámaras publicando (.\camaras.ps1 -Cantidad 7).
# A: un proceso (all) · B: API + 2 o 3 workers · C: caída abrupta de un worker a los 90 s.
$python = Join-Path $PSScriptRoot '..\..\entrega_backend\.venv\Scripts\python.exe'
$escenarios = @(
    @('A1', 1, 0), @('A2', 2, 0), @('A4', 4, 0), @('A7', 7, 0),
    @('B4x2', 4, 2), @('B7x2', 7, 2), @('B4x3', 4, 3), @('B7x3', 7, 3),
    @('C6x3', 6, 3, 90)
)
Push-Location $PSScriptRoot
try {
    foreach ($e in $escenarios) {
        $argumentos = @('run_experiment.py', '--name', $e[0], '--cameras', $e[1], '--workers', $e[2])
        if ($e.Count -gt 3) { $argumentos += @('--kill-at', $e[3]) }
        Write-Host "=== $($e[0]) ==="
        & $python @argumentos
        if ($LASTEXITCODE -ne 0) { Write-Host "!!! $($e[0]) terminó con código $LASTEXITCODE" }
        Start-Sleep -Seconds 10  # deja que la GPU libere memoria entre corridas
    }
} finally {
    Pop-Location
}
