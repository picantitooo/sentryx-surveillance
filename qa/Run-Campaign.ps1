param(
    [ValidateSet('Public','Authenticated')][string]$Mode = 'Public',
    [ValidateSet('chrome','firefox','edge')][string[]]$Browsers = @('chrome')
)
$ErrorActionPreference = 'Stop'
Push-Location (Split-Path $PSScriptRoot -Parent)
try {
    $python = Join-Path $PSScriptRoot '.venv/Scripts/python.exe'
    if (!(Test-Path -LiteralPath $python)) { throw 'Falta el entorno virtual de QA.' }
    foreach ($browser in $Browsers) {
        $env:SENTRIX_BROWSER = $browser
        $env:QA_BASE_URL = 'https://www.sentrixsurveillance.tech'
        $results = "qa/allure-results/$($Mode.ToLower())-$browser-$([guid]::NewGuid().ToString('N'))"
        if ($Mode -eq 'Authenticated') {
            & (Join-Path $PSScriptRoot 'Run-AuthenticatedQa.ps1') -Results $results -Browser $browser
        } else {
            & $python -m pytest qa/tests -m production_safe --tb=short --alluredir $results
        }
        $testCode = $LASTEXITCODE
        $runFile = Join-Path $results 'sentrix-run.txt'
        if (!(Test-Path -LiteralPath $runFile)) { throw "No se encontró la ejecución de $browser (Pytest $testCode)." }
        $run = (Get-Content -Raw -LiteralPath $runFile).Trim()
        & $python -m qa.reporting.campaign "qa/artifacts/$run"
        if ($LASTEXITCODE -ne 0) { throw "No se pudo consolidar $browser." }
        & (Join-Path $PSScriptRoot 'Generate-Allure.ps1') -Results $results -Output "qa/reports/$run/allure"
        Write-Host "$browser | Pytest: $testCode | Informe: qa/reports/$run"
    }
} finally {
    Pop-Location
}
