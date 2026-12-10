# BB-ACC-01 — dialogo-abierto-cerrado — Diálogo abierto en panel de prueba y tecla Escape

## Escenario y descripción

BB-ACC-01 dialogo-abierto-cerrado — Diálogo abierto en panel de prueba y tecla Escape. Se comprueba el comportamiento observable descrito por el catálogo: **dialogo-abierto-cerrado**, en el módulo **Accesibilidad**. La expectativa concreta de este caso es: Cierra el diálogo y devuelve el foco a su disparador.

## Datos técnicos

- **Módulo:** `Accesibilidad`
- **Requisito:** `HU-3.1`
- **Técnica:** `transition`
- **Elemento evaluado:** `dialogo-abierto-cerrado`
- **Automatización:** Python, Selenium 4.38.0, Pytest 9.0.2, pytest-bdd 8.1.0 y Allure 2.15.3 según `qa/requirements.txt`.
- **Entorno de la campaña del informe:** Windows 11 y Chrome; panel publicado y roles operador/administrador según corresponda. Esto describe la campaña histórica y no certifica una ejecución de este caso en ese entorno.
- **Precondiciones del caso:** El catálogo no consigna una precondición textual; revisar los pasos y fixtures vinculados.

## Datos de entrada

```json
"Diálogo abierto en panel de prueba y tecla Escape"
```

Parámetros expandidos del esquema Gherkin:

```json
{}
```

## Paso a paso

1. Dado el caso BB-ACC-01 con acceso operator
2. Cuando Diálogo abierto en panel de prueba y tecla Escape
3. Entonces Cierra el diálogo y devuelve el foco a su disparador.

## Salida esperada

Cierra el diálogo y devuelve el foco a su disparador.

El resultado esperado no es un resultado obtenido. Los pasos `Entonces` y las aserciones del archivo Python determinan la validación real.

## Código de prueba

- [Escenario original en GitHub](https://github.com/picantitooo/sentryx-surveillance/blob/1475b96daa77b8d61feb66dfbf2668d79d9b16c0/qa/features/staging.feature#L125).
- [Implementación Python vinculada](https://github.com/picantitooo/sentryx-surveillance/blob/1475b96daa77b8d61feb66dfbf2668d79d9b16c0/qa/tests/test_staging.py).
- [Archivo Python completo incluido](../../codigo_fuente/qa/tests/test_staging.py).
- [Fixtures y registro de evidencias](../../codigo_fuente/qa/conftest.py).
- [Objetos de página](../../codigo_fuente/qa/pages/) y [catálogo completo](../../codigo_fuente/qa/specifications/campaign.json).

## Cómo prepararlo y ejecutarlo

1. Trabajar desde la raíz del repositorio completo, usando el commit indicado en el índice.
2. Crear un entorno Python e instalar `python -m pip install -r qa/requirements.txt`.
3. Configurar `QA_BASE_URL` explícitamente para el entorno acordado y las variables que exige este caso en los fixtures. Los casos `staging` o con operaciones de escritura requieren QA aislado; los roles y datos necesarios están en el código vinculado. No incluir contraseñas en el README ni en evidencias compartidas.
4. Confirmar primero el nombre y los parámetros que recoge Pytest:

```sh
python -m pytest --collect-only -q qa/tests/test_staging.py -k "bb_acc_01 or BB-ACC-01"
```

5. Si la colección corresponde al ID de este README, ejecutar:

```sh
python -m pytest qa/tests/test_staging.py -k "bb_acc_01 or BB-ACC-01" --alluredir=qa/allure-results/BB-ACC-01
```

La selección se deriva del título Gherkin o del parámetro del esquema; no se verificó ejecutando Pytest en esta entrega. Si la colección no devuelve el caso, usar su node ID exacto. No ejecutar otros casos para suplirlo.

## Salidas que deben adjuntarse

Se adjuntan el JSON individual del reporte Allure y el log original del caso, enlazados en «Resultado y evidencias». El ZIP recibido no contiene capturas PNG ni videos; no se añaden evidencias gráficas inexistentes. Para una nueva ejecución, conservar sus propios archivos con fecha y commit.

## Ubicación en el informe técnico

Secciones **5.3.1–5.3.3**, **5.4.11**, **5.7.8** y **Anexo F**: ambiente, campaña y consolidado de caja negra. Este ID pertenece a los **82 aprobados** de la campaña histórica de **110 casos** y está vinculado aquí a su resultado individual. Esta entrega documenta únicamente la selección aprobada y no presenta la campaña completa como aprobada.

La definición y el código enlazados corresponden al commit de referencia actual. Mantener separados el resultado histórico y cualquier ejecución posterior.

## Definiciones anteriores del mismo caso

- [qa/features/accesibility.feature](https://github.com/picantitooo/sentryx-surveillance/blob/1475b96daa77b8d61feb66dfbf2668d79d9b16c0/qa/features/accesibility.feature#L17): definición Gherkin sin binding activo propio; no se cuenta como otra prueba ejecutable.


## Resultado y evidencias

**APROBADA (`passed`) en la campaña Allure del 8 de diciembre de 2026.**

- Inicio del caso (hora de Perú): `2026-12-08T00:19:43.697000-05:00`.
- Duración registrada: **1.898 segundos**.
- Nombre registrado: BB-ACC-01 · BB-ACC-01 dialogo-abierto-cerrado — Diálogo abierto en panel de prueba y tecla Escape.
- [Resultado individual original de Allure](evidencias/resultado-allure.json).
- [Log original del caso](evidencias/334c98fff8e9356b.txt).

Este resultado corresponde a la ejecución histórica del panel en Windows 11 y Chrome, no a una repetición realizada para esta entrega. El commit exacto de aquella ejecución no figura en la evidencia recibida. [Registro estructurado](resultado.json).

## Archivos de esta entrega

- [Datos y referencia de la prueba](datos.json).
- [Registro del resultado](resultado.json).
- [Fragmento del código original](caso.feature). Es una referencia: utiliza dependencias y preparación del archivo completo.
- [Volver al índice general](../../README.md).
