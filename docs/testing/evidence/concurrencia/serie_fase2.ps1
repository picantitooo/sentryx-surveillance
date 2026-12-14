# Repite los escenarios B y C con el servidor de inferencia compartido (fase 2, prueba_inferencia).
# Requiere las cámaras publicando (.\camaras.ps1 -Cantidad 7).
$python = Join-Path $PSScriptRoot '..\..\entrega_backend\.venv\Scripts\python.exe'
$escenarios = @(
    @('F2-B4x2', 4, 2), @('F2-B7x2', 7, 2), @('F2-B4x3', 4, 3), @('F2-B7x3', 7, 3),
    @('F2-C6x3', 6, 3, 90)
)
Push-Location $PSScriptRoot
try {
    foreach ($e in $escenarios) {
        $argumentos = @('run_experiment.py', '--name', $e[0], '--cameras', $e[1], '--workers', $e[2],
                        '--backend', 'prueba_inferencia', '--inference')
        if ($e.Count -gt 3) { $argumentos += @('--kill-at', $e[3]) }
        Write-Host "=== $($e[0]) ==="
        & $python @argumentos
        if ($LASTEXITCODE -ne 0) { Write-Host "!!! $($e[0]) terminó con código $LASTEXITCODE" }
        Start-Sleep -Seconds 10
    }
} finally {
    Pop-Location
}
