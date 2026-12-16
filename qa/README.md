# QA automatizado de SentriX

## Campaña de caja negra en PowerShell

```powershell
python -m venv qa/.venv
.\qa\.venv\Scripts\python.exe -m pip install -r qa/requirements.txt
$env:SENTRIX_BASE_URL = 'https://www.sentrixsurveillance.tech'
$allureDir = "qa/allure-results/public-$(Get-Date -Format yyyyMMdd-HHmmss)"
.\qa\.venv\Scripts\python.exe -m pytest qa/tests -m production_safe --alluredir $allureDir
$run = Get-ChildItem qa/artifacts -Directory | Where-Object { Test-Path (Join-Path $_.FullName 'cases.jsonl') } | Sort-Object Name -Descending | Select-Object -First 1
.\qa\.venv\Scripts\python.exe -m qa.reporting.campaign $run.FullName
.\qa\Generate-Allure.ps1 -Results $allureDir -Output "qa/reports/$($run.Name)/allure"
```

La campaña pública cubre dos redirecciones sin sesión y el rechazo de una invitación sin ticket. Para staging, configurar `SENTRIX_ENV=staging`, `SENTRIX_ENABLE_MUTATIONS=1`, `SENTRIX_STAGING_HOST`, URL aislada, y las variables requeridas en `qa/pages/staging.py`. Los roles leen `SENTRIX_TEST_ADMIN_EMAIL`, `SENTRIX_TEST_ADMIN_PASSWORD`, `SENTRIX_TEST_OPERATOR_EMAIL` y `SENTRIX_TEST_OPERATOR_PASSWORD` desde el entorno del proceso. Usar cuentas y fixtures exclusivos de QA. La CLI puede especificarse con `-LocalCli`.

La carpeta `qa/` es infraestructura de pruebas y no forma parte de las capas productivas de Clean Architecture. Selenium y Pytest-BDD interactúan exclusivamente con las interfaces públicas; no importan `src/domain`, `src/application`, `src/infrastructure` ni `src/presentation`.

## Preparación

1. Crear el entorno virtual aislado: `python -m venv qa/.venv`.
2. Instalar dependencias: `qa/.venv/Scripts/python -m pip install -r qa/requirements.txt`.
3. Usar `qa/.env.example` como referencia y exportar las variables requeridas en la terminal. Pytest lee el entorno del proceso.

## Ejecución segura

`qa/.venv/Scripts/python.exe -m pytest qa/tests -m production_safe --alluredir qa/allure-results` ejecuta únicamente los escenarios marcados `production_safe`. Actualmente el único caso real comprueba la pantalla pública de ingreso, sin iniciar sesión ni crear, editar o borrar información.

Los casos `staging` se ejecutan con `qa/.venv/Scripts/python.exe -m pytest qa/tests -m staging --alluredir qa/allure-results`. Requieren `SENTRIX_ENV=staging`, `SENTRIX_ENABLE_MUTATIONS=1` y una `SENTRIX_BASE_URL` cuyo host coincida con `SENTRIX_STAGING_HOST`. Los dominios públicos conocidos quedan excluidos. Los escenarios de staging de la matriz están pendientes de automatización.

## Evidencias y métricas

Cada ejecución crea un directorio único en `qa/artifacts/<UTC-run-id>/` con capturas, consola del navegador, `observations.jsonl` y log de la campaña. `qa/.venv/Scripts/python.exe -m qa.reporting.consolidate` genera CSV, JSON y HTML en `qa/reports/` a partir de observaciones existentes; no rellena métricas sin pruebas ejecutadas.

Allure escribe resultados con `pytest --alluredir qa/allure-results`. Para el HTML se necesita además la CLI de Allure instalada en el equipo: `allure generate qa/allure-results -o qa/reports/allure --clean`.

## Grabación MP4

FFmpeg está previsto solo para una VM o estación dedicada. La captura del escritorio está desactivada por defecto porque un equipo compartido puede mostrar información ajena a las pruebas. La ejecución actual conserva capturas PNG y logs; integrar video exige un display dedicado o Selenium Grid con video.
