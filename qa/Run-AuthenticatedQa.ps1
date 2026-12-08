param(
    [string]$Case = '',

    [string]$Results = (
        'qa/allure-results/readonly-' +
        (Get-Date -Format yyyyMMdd-HHmmss)
    ),

    [ValidateSet('chrome', 'firefox', 'edge')]
    [string]$Browser = 'chrome',

    [switch]$IncludeAdmin,

    [switch]$StopOnFailure
)

$ErrorActionPreference = 'Stop'
$code = 1

$python = Join-Path $PSScriptRoot '.venv\Scripts\python.exe'
$projectRoot = Split-Path $PSScriptRoot -Parent

if (-not (Test-Path $python)) {
    throw 'No se encontró el entorno virtual de QA.'
}

if ($Case -and $Case -notmatch '^BB-[A-Z]+-\d{2}$') {
    throw 'Identificador de caso inválido.'
}

$credential = Get-Credential `
    -Message 'Cuenta de operador de QA de SentriX'

if (-not $credential) {
    return
}

$adminCredential = $null

if ($IncludeAdmin) {
    $adminCredential = Get-Credential `
        -Message 'Cuenta de administrador de QA de SentriX'

    if (-not $adminCredential) {
        return
    }
}

Push-Location $projectRoot

try {
    $env:QA_BASE_URL = 'https://www.sentrixsurveillance.tech'
    $env:QA_CAMERA_URL = 'https://184.194.94.182/camera02/'

    $env:QA_EMAIL = $credential.UserName
    $env:QA_PASSWORD = $credential.GetNetworkCredential().Password

    $env:QA_OPERATOR_EMAIL = $env:QA_EMAIL
    $env:QA_OPERATOR_PASSWORD = $env:QA_PASSWORD

    if ($adminCredential) {
        $env:QA_ADMIN_EMAIL = $adminCredential.UserName
        $env:QA_ADMIN_PASSWORD = (
            $adminCredential.GetNetworkCredential().Password
        )
    }

    $env:SENTRIX_HEADLESS = 'false'
    $env:SENTRIX_BROWSER = $Browser
    $env:SENTRIX_ENV = 'production'
    $env:SENTRIX_ENABLE_MUTATIONS = '0'
    $env:QA_DEPLOYED_READONLY = '1'

    # Evita heredar opciones de ejecuciones anteriores.
    $env:PYTEST_ADDOPTS = ''

    New-Item -ItemType Directory `
        -Path $Results `
        -Force | Out-Null

    $argsPy = @(
        '-m', 'pytest',
        'qa/tests',
        '-m', 'staging or (browser_contract and not production_safe)',
        '-vv',
        '-s',
        '-ra',
        '--tb=short',
        '--durations=10',
        '--alluredir', $Results
    )

    if ($Case) {
        $normalizedCase = $Case.Replace('-', '').ToLower()

        $argsPy += @(
            '-k',
            "$Case or $normalizedCase"
        )
    }

    if ($StopOnFailure) {
        $argsPy += @('-x', '--tb=long')
    }

    Write-Host ''
    Write-Host '========================================' -ForegroundColor Cyan
    Write-Host ' SENTRIX SURVEILLANCE - QA FUNCIONAL' -ForegroundColor Cyan
    Write-Host '========================================' -ForegroundColor Cyan
    Write-Host "URL: $env:QA_BASE_URL"
    Write-Host "Navegador: $Browser"
    Write-Host "Resultados: $Results"
    Write-Host "Modo: Producción no destructiva"
    Write-Host "Administrador incluido: $IncludeAdmin"

    if ($Case) {
        Write-Host "Caso seleccionado: $Case"
    }

    Write-Host ''

    & $python @argsPy

    $code = $LASTEXITCODE

    Write-Host ''
    Write-Host '========================================'
    Write-Host ' EJECUCIÓN FINALIZADA'
    Write-Host '========================================'
    Write-Host "Código de salida: $code"
    Write-Host "Resultados Allure: $Results"

} finally {

    $variables = @(
        'QA_EMAIL',
        'QA_PASSWORD',
        'QA_OPERATOR_EMAIL',
        'QA_OPERATOR_PASSWORD',
        'QA_ADMIN_EMAIL',
        'QA_ADMIN_PASSWORD',
        'QA_DEPLOYED_READONLY',
        'QA_BASE_URL',
        'QA_CAMERA_URL',
        'SENTRIX_HEADLESS',
        'SENTRIX_BROWSER',
        'SENTRIX_ENV',
        'SENTRIX_ENABLE_MUTATIONS',
        'PYTEST_ADDOPTS'
    )

    foreach ($variable in $variables) {
        Remove-Item "Env:$variable" `
            -ErrorAction SilentlyContinue
    }

    $credential = $null
    $adminCredential = $null

    Pop-Location
}

exit $code