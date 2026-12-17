# Pruebas de SentriX

Última ejecución completa: **14-12-2026**, sobre `main` con los ajustes de reproducibilidad descritos abajo.
Equipo: Windows 11, Python 3.14, Node 24, PostgreSQL 18 local y temporal. Ninguna prueba escribe en la base de operación.

## Dónde están las pruebas

| Carpeta | Lenguaje y herramienta | Qué prueba |
| --- | --- | --- |
| `backend/tests/` | Python, pytest | API e inferencia: `unit`, `black-box`, `integration`, `e2e` |
| `tests/vitest/` | JavaScript, Vitest | Unitarias y de componentes del panel |
| `tests/black-box/`, `tests/integration/`, `tests/e2e/` | JavaScript, node:test y Playwright | Panel contra la API |
| `tests/smoke/`, `tests/load/` | Node y Locust | Despliegue publicado y carga |
| `qa/` | Python, Selenium + BDD | Caja negra del panel en el navegador |

## Qué tipos aplican y por qué

| Tipo | ¿Aplica? | Justificación | Dónde está el código | Log |
| --- | --- | --- | --- | --- |
| Funcionales (casos de uso) | Sí | El panel y la API tienen flujos que un operador usa | `funcionales/Casos_de_prueba_SentriX.xlsx` (plantilla del curso) | Resultados dentro de la plantilla |
| Unitarias | Sí | Reglas de alertas, permisos, roles y servicios del panel | `backend/tests/unit`, `tests/vitest` | `logs/backend-unit.log`, `logs/frontend-vitest.log` |
| Caja negra | Sí | Contratos HTTP, validación y seguridad vistos desde fuera | `backend/tests/black-box`, `tests/black-box`, `qa/` | `logs/backend-black-box.log`, `logs/frontend-black-box.log`, `logs/qa-selenium-public.log` |
| Caja blanca | Sí | Cobertura de sentencias y ramas sobre el código | pytest-cov y cobertura V8 de Vitest | `logs/backend-pytest.log`, `logs/frontend-vitest.log` |
| Integración | Sí | PostgreSQL, streaming, clips, autenticación e inferencia remota | `backend/tests/integration`, `tests/integration` | `logs/backend-integration.log`, `logs/frontend-integration.log` |
| Extremo a extremo | Sí | Flujos completos por HTTP y disponibilidad del video | `backend/tests/e2e`, `tests/e2e` | `logs/backend-e2e.log`, `logs/frontend-e2e-api.log` |
| Humo | Sí | Comprobar en segundos que el despliegue responde | `tests/smoke` | `logs/smoke-produccion.log` |
| Carga | Sí | Varios operadores consultando el panel a la vez | `tests/load` (Locust) | `logs/carga-local.log`, `tests/load/results` |
| Rendimiento y concurrencia | Sí | El análisis de video es en tiempo real y escala por cámaras | [`evidence/`](evidence/README.md) | `evidence/{rendimiento,concurrencia,escalamiento}` |
| Accesibilidad y rendimiento web | Sí | Panel usado en navegador | Lighthouse | `evidence/lighthouse` |
| Agentes de IA | **No** | SentriX no usa agentes ni modelos de lenguaje: los modelos son clasificadores de video con salida numérica, que se validan con métricas (sección de modelos del informe) | — | — |

La lista de casos aprobados en las campañas anteriores está en [`casos_aprobados.md`](casos_aprobados.md).

## Documentos de casos de prueba

Un documento por tipo, con escenarios, entradas, condiciones y resultados (Word y PDF en [`documentos/`](documentos/)):

| Tipo | Documento |
| --- | --- |
| Unitaria | `documentos/Documento Unitaria` |
| Caja negra | `documentos/Documento Caja Negra` |
| Caja blanca | `documentos/Documento Caja Blanca` |
| Carga | `documentos/Documento Carga` |
| Humo | `documentos/Documento Humo` |
| Integración | `documentos/Documento Integración` |

El informe Allure de la campaña de caja negra del 8-12-2026 (110 casos) está en [`evidence/allure-campana-2026-12-08/`](evidence/allure-campana-2026-12-08/). Es un sitio estático: se abre sirviendo la carpeta con un servidor web local (por ejemplo `python -m http.server` dentro de ella).

## Resultados

| Suite | Pasan / total | Cobertura |
| --- | ---: | --- |
| Backend (pytest), completa | 299 / 299 | 82 % (sentencias y ramas combinadas) |
| · unitarias | 105 / 105 | |
| · caja negra | 59 / 59 | |
| · integración | 132 / 132 | |
| · extremo a extremo | 3 / 3 | |
| Panel (Vitest) | 185 / 185 | 94,8 % sentencias · 81,4 % ramas · 92,3 % funciones · 95,8 % líneas |
| Panel, caja negra (node:test) | 8 / 8 | |
| Panel, integración con la API | 4 / 4 | |
| Panel, extremo a extremo por HTTP | 4 / 4 | |
| Selenium + BDD, casos públicos contra producción | 18 / 18 | 112 casos no se ejecutan: exigen un entorno aislado o sesión |
| Humo contra producción | 8 / 8 | |
| Carga local (10 y 25 usuarios, 30 s cada uno) | 431 solicitudes, 0 errores | |
| Carga contra la API desplegada (13-11, hasta 100 usuarios) | 6824 solicitudes, 0 errores | ver `tests/load/README.md` |
| Funcionales (plantilla del curso) | 28 PASE · 3 OBSERVADO de 31 | |

**No ejecutado en esta corrida:** el recorrido Playwright de navegador (`tests/e2e/playwright`) y los casos Selenium
autenticados (`qa/Run-AuthenticatedQa.ps1`), porque necesitan una sesión real de Clerk.

## Cómo reproducir (PowerShell, desde la raíz)

Backend:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r backend\requirements-test.txt pytest-cov
cd backend
..\.venv\Scripts\python.exe -m pytest tests -v --cov=app --cov-branch --cov-report=term
```

Las pruebas marcadas `postgres` se omiten si no existe `SENTRIX_TEST_DATABASE_URL` (usan un esquema temporal que borran).

Panel:

```powershell
npm ci
npm run test:vitest:coverage
npm run test:black-box
npm run test:smoke
```

`test:integration` y `test:e2e:api` necesitan la API en marcha y un `.env` con `INFERENCE_API_URL` e `INFERENCE_API_KEY`
(la clave de control). Selenium: `qa/requirements.txt` y `python -m pytest qa/tests -m production_safe`.
Carga: `tests/load/README.md`.

## Determinismo

- Las suites de backend y Vitest usan dobles en memoria, datos fijos y semilla fija; no dependen de la GPU ni de cámaras.
- La suite de backend se ejecutó tres veces seguidas con el mismo resultado (`logs/backend-repeticiones.log`).
- Las versiones quedan fijadas por `package-lock.json` y los `requirements`.
- **No son deterministas por naturaleza:** las latencias de carga, rendimiento y humo (dependen de la red y del servidor)
  y las pruebas que consultan el servidor de video externo.

No se usan cuadernos de Colab: todo se ejecuta con los comandos anteriores.

## Ajustes hechos el 14-12 para que las pruebas corran en un clon limpio

1. `package.json` declara Vitest, jsdom y Testing Library; `test:unit` corre toda la suite de `tests/vitest`.
2. `vitest.config.ts` y el servidor de pruebas de caja negra definen valores ficticios de entorno.
3. `backend/requirements-test.txt` agrega OpenCV y ONNX Runtime (CPU).
4. `qa/pytest.ini` desactiva un complemento de Allure duplicado.
5. Dos pruebas E2E del panel eran anteriores al inicio de sesión (esperaban 200); ahora comprueban el 401 sin sesión.
6. Se agregaron la prueba de humo, la de carga y la evidencia de rendimiento.
