# FP32 frente a FP16 en el servidor de inferencia, uno tras otro y en las mismas condiciones
# (7 cámaras, API + 3 workers). Requiere el modelo FP16 en %TEMP%\sx16\modelo_fp16 (ver convertir_fp16.py).
$python = Join-Path $PSScriptRoot '..\..\entrega_backend\.venv\Scripts\python.exe'
$modelos = @(
    @('F2-B7x3-par-fp32', (Join-Path $PSScriptRoot '..\..\entrega_backend\modelo')),
    @('F2-B7x3-par-fp16', (Join-Path $env:TEMP 'sx16\modelo_fp16'))
)
Push-Location $PSScriptRoot
try {
    & .\camaras.ps1 -Cantidad 7
    Start-Sleep -Seconds 3
    foreach ($m in $modelos) {
        Write-Host "=== $($m[0]) ==="
        & $python run_experiment.py --name $m[0] --cameras 7 --workers 3 --backend prueba_inferencia `
            --inference --model-root $m[1]
        if ($LASTEXITCODE -ne 0) { Write-Host "!!! $($m[0]) terminó con código $LASTEXITCODE" }
        Start-Sleep -Seconds 10
    }
} finally {
    & .\camaras.ps1 -Detener
    Pop-Location
}
