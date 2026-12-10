# BB-ALT-03 — busqueda-vacia — Eventos y alertas · empty_search · .event-filters input

## Escenario y descripción

BB-ALT-03 busqueda-vacia — Eventos y alertas · empty_search · .event-filters input. Se comprueba el comportamiento observable descrito por el catálogo: **busqueda-vacia**, en el módulo **Alertas**. La expectativa concreta de este caso es: No hay eventos para estos filtros

## Datos técnicos

- **Módulo:** `Alertas`
- **Requisito:** `HU-3.2`
- **Técnica:** `use_case`
- **Elemento evaluado:** `busqueda-vacia`
- **Entorno del catálogo:** `readonly`
- **Vista:** `Eventos y alertas`
- **Acción:** `empty_search`
- **Selector:** `.event-filters input`
- **Automatización:** Python, Selenium 4.38.0, Pytest 9.0.2, pytest-bdd 8.1.0 y Allure 2.15.3 según `qa/requirements.txt`.
- **Entorno de la campaña del informe:** Windows 11 y Chrome; panel publicado y roles operador/administrador según corresponda. Esto describe la campaña histórica y no certifica una ejecución de este caso en ese entorno.
- **Precondiciones del caso:** Sesión QA y vista accesible

## Datos de entrada

```json
"Eventos y alertas · empty_search · .event-filters input"
```

Parámetros expandidos del esquema Gherkin:

```json
{}
```

## Paso a paso

1. Dado el caso BB-ALT-03 con acceso readonly
2. Cuando Eventos y alertas · empty_search · .event-filters input
3. Entonces No hay eventos para estos filtros

## Salida esperada

No hay eventos para estos filtros

El resultado esperado no es un resultado obtenido. Los pasos `Entonces` y las aserciones del archivo Python determinan la validación real.

## Código de prueba

- [Escenario original en GitHub](https://github.com/picantitooo/sentryx-surveillance/blob/1475b96daa77b8d61feb66dfbf2668d79d9b16c0/qa/features/contracts.feature#L137).
- [Implementación Python vinculada](https://github.com/picantitooo/sentryx-surveillance/blob/1475b96daa77b8d61feb66dfbf2668d79d9b16c0/qa/tests/test_contracts.py).
- [Archivo Python completo incluido](../../codigo_fuente/qa/tests/test_contracts.py).
- [Fixtures y registro de evidencias](../../codigo_fuente/qa/conftest.py).
- [Objetos de página](../../codigo_fuente/qa/pages/) y [catálogo completo](../../codigo_fuente/qa/specifications/campaign.json).

## Cómo prepararlo y ejecutarlo

1. Trabajar desde la raíz del repositorio completo, usando el commit indicado en el índice.
2. Crear un entorno Python e instalar `python -m pip install -r qa/requirements.txt`.
3. Configurar `QA_BASE_URL` explícitamente para el entorno acordado y las variables que exige este caso en los fixtures. Los casos `staging` o con operaciones de escritura requieren QA aislado; los roles y datos necesarios están en el código vinculado. No incluir contraseñas en el README ni en evidencias compartidas.
4. Confirmar primero el nombre y los parámetros que recoge Pytest:

```sh
python -m pytest --collect-only -q qa/tests/test_contracts.py -k "bb_alt_03 or BB-ALT-03"
```

5. Si la colección corresponde al ID de este README, ejecutar:

```sh
python -m pytest qa/tests/test_contracts.py -k "bb_alt_03 or BB-ALT-03" --alluredir=qa/allure-results/BB-ALT-03
```

La selección se deriva del título Gherkin o del parámetro del esquema; no se verificó ejecutando Pytest en esta entrega. Si la colección no devuelve el caso, usar su node ID exacto. No ejecutar otros casos para suplirlo.

## Salidas que deben adjuntarse

Se adjuntan el JSON individual del reporte Allure y el log original del caso, enlazados en «Resultado y evidencias». El ZIP recibido no contiene capturas PNG ni videos; no se añaden evidencias gráficas inexistentes. Para una nueva ejecución, conservar sus propios archivos con fecha y commit.

## Ubicación en el informe técnico

Secciones **5.3.1–5.3.3**, **5.4.11**, **5.7.8** y **Anexo F**: ambiente, campaña y consolidado de caja negra. Este ID pertenece a los **82 aprobados** de la campaña histórica de **110 casos** y está vinculado aquí a su resultado individual. Esta entrega documenta únicamente la selección aprobada y no presenta la campaña completa como aprobada.

La definición y el código enlazados corresponden al commit de referencia actual. Mantener separados el resultado histórico y cualquier ejecución posterior.

## Resultado y evidencias

**APROBADA (`passed`) en la campaña Allure del 8 de diciembre de 2026.**

- Inicio del caso (hora de Perú): `2026-12-08T00:15:55.982000-05:00`.
- Duración registrada: **3.104 segundos**.
- Nombre registrado: BB-ALT-03 · BB-ALT-03 busqueda-vacia — Eventos y alertas · empty_search · .event-filters input.
- [Resultado individual original de Allure](evidencias/resultado-allure.json).
- [Log original del caso](evidencias/74a3ecd75fe08925.txt).

Este resultado corresponde a la ejecución histórica del panel en Windows 11 y Chrome, no a una repetición realizada para esta entrega. El commit exacto de aquella ejecución no figura en la evidencia recibida. [Registro estructurado](resultado.json).

## Archivos de esta entrega

- [Datos y referencia de la prueba](datos.json).
- [Registro del resultado](resultado.json).
- [Fragmento del código original](caso.feature). Es una referencia: utiliza dependencias y preparación del archivo completo.
- [Volver al índice general](../../README.md).
