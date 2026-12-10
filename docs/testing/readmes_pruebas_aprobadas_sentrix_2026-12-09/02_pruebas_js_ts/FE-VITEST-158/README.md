# FE-VITEST-158 — permite filtrar alertas por cámara y clase, paginar y mostrar el fallo de la consulta

## Escenario y descripción

**permite filtrar alertas por cámara y clase, paginar y mostrar el fallo de la consulta**

Grupo original: Caso sin bloque describe. Este README corresponde a la declaración de prueba de `tests/vitest/presentation/pages.test.ts` en la línea 353. La prueba aplica las entradas descritas abajo y comprueba las aserciones de salida extraídas del código. Su implementación completa conserva fixtures, mocks y preparación compartida.

## Datos técnicos

- **Runner real según imports:** vitest.
- **Origen:** `tests/vitest/presentation/pages.test.ts:353`.
- **Título de la declaración:** `permite filtrar alertas por cámara y clase, paginar y mostrar el fallo de la consulta`.
- **Identificador de entrega:** `FE-VITEST-158`; se asignó para organizar estos README, no es un ID original del repositorio.
- **Dependencias importadas:** `@testing-library/svelte`, `vitest`, `../../../src/routes/+page.svelte`, `../../../src/routes/sign-in/+page.svelte`, `../../../src/routes/accept-invitation/+page.svelte`, `../../../src/routes/users/+page.svelte`, `../../../src/lib/auth/clerk-client.js`.
- **Entorno y servicios:** los definidos por el archivo y sus fixtures; no se presume que sea el mismo entorno del consolidado Selenium.

## Datos de entrada

Los parámetros y variables que se muestran son valores o **expresiones del código**, no salidas observadas. En las pruebas parametrizadas, este bloque identifica la fila de este README.

```json
{
  "parametros": {},
  "variables_de_bucle": {},
  "expresiones_locales": [
    {
      "name": "request",
      "expression": "dashboardApi((url) => {\n    if (url.pathname !== '/api/alerts') return;\n    if (url.searchParams.has('clase')) return Response.json({ error: 'Eventos no disponibles' }, { status: 502 });\n    const offset = Number(url.searchParams.get('offset'));\n    return Response.json({ total: 100, items: [{ id: 'evt-' + offset, camera: offset ? 'Patio QA' : 'Entrada QA',\n      status: 'closed', clase: 'hurto' }] });\n  })"
    },
    {
      "name": "nav",
      "expression": "await screen.findByRole('navigation', { name: 'Paginación de eventos' })"
    },
    {
      "name": "urls",
      "expression": "request.mock.calls.map(([path]) => new URL(path, location.origin))"
    }
  ]
}
```

## Paso a paso

1. Preparar el repositorio completo y las dependencias indicadas en el apartado de ejecución.
2. Aplicar los hooks y fixtures del archivo original; para este caso corresponden al grupo «Caso sin bloque describe».
3. Ejecutar el bloque [caso.ts](caso.ts) con los parámetros de este README. Las llamadas y acciones exactas están en ese fragmento; las funciones auxiliares permanecen en el archivo completo.
4. Comparar el comportamiento con cada aserción de la siguiente sección.
5. Guardar el resultado real, log del runner y evidencias pertinentes; vincularlos con este ID y con la fila de parámetros.

## Salidas esperadas y validación

```typescript
expect(await screen.findByText('Entrada QA')).toBeVisible();
```

```typescript
expect(await screen.findByText('Patio QA')).toBeVisible();
```

```typescript
expect(await screen.findByRole('alert')).toHaveTextContent('Eventos no disponibles');
```

```typescript
expect(urls.some(({ searchParams }) => searchParams.get('camera') === 'camara1'
    && searchParams.get('clase') === 'robo' && searchParams.get('offset') === '0')).toBe(true);
```

## Código de prueba

- [Declaración original en GitHub](https://github.com/picantitooo/sentryx-surveillance/blob/1475b96daa77b8d61feb66dfbf2668d79d9b16c0/tests/vitest/presentation/pages.test.ts#L353).
- [Archivo completo incluido](../../codigo_fuente/tests/vitest/presentation/pages.test.ts).
- [Fragmento de este caso](caso.ts).

La referencia por línea permite localizar el caso aunque cambie el formato del nombre al expandir parámetros.

## Cómo ejecutarlo

Vitest ejecuta este archivo con `vitest.config.ts`; incluye preparación en `tests/vitest/setup.ts`. El manifiesto actual no declara todas las dependencias importadas (Vitest, jsdom y Testing Library). El compañero debe resolver y fijar esas versiones antes de ejecutar. Los scripts `test:unit` usan Node aunque esos archivos importan Vitest; usar el runner del archivo y corregir el script en el repositorio si corresponde.

Desde la raíz del repositorio completo:

```sh
npx --no-install vitest run tests/vitest/presentation/pages.test.ts
```

**Alcance del comando:** ejecuta el archivo completo, incluidos otros casos y variantes. Para una sola prueba, utilizar el filtro por título de vitest y confirmar en la salida que se seleccionó esta declaración y esta fila. No se proporciona un filtro automático cuando podría confundir títulos iguales. Registrar el nombre exacto que muestre el runner.

## Salidas que deben adjuntarse

Se adjuntan la consola original, el resumen por archivo y el PDF de cobertura. El JSON/JUnit individual de Vitest todavía puede añadirse para precisar el nombre y duración de cada variante. Los parámetros y aserciones están en este README y su fragmento de código; la evidencia disponible de aprobación es el resumen completo del archivo, no un JSON individual recuperado.

## Relación con el informe técnico

Las secciones **5.1** y **5.3.2** describen la estrategia y los casos. Esta prueba pertenece al consolidado Vitest de **179 aprobadas en 19 archivos** y debe documentarse como campaña separada dentro de los resultados de software. No forma parte de los 110 casos Selenium de **5.4.11**.

La cobertura asociada es 95,23 % de sentencias, 80,69 % de ramas, 92,39 % de funciones y 95,92 % de líneas. Es una medición global de la ejecución documentada, no una cobertura calculada individualmente para este caso. La cobertura está fechada el 5 de diciembre de 2026.

## Resultado y evidencias

**APROBADA en la ejecución Vitest aportada, según el resumen completo del archivo de origen.**

El log original indica **37/37 pruebas aprobadas** para `tests/vitest/presentation/pages.test.ts`; la suma de los 19 archivos es **179/179**. La declaración o variante de este README se identifica en el código actual de ese archivo.

- [Consola original de la ejecución](../../evidencias_vitest/salida-ejecucion-original.txt).
- [Resumen cotejado por archivo](../../evidencias_vitest/resumen-verificado.json).
- [Reporte original de cobertura](../../evidencias_vitest/cobertura-original.pdf).

**Detalle de trazabilidad:** la consola recibida acredita el resultado por archivo, pero no lista todos los nombres individuales ni sus duraciones. No se recibió `execution.json` o `junit.xml`, ni el commit ejecutado. Por ello no se inventa una duración individual ni un registro JSON original por caso. No se repitió la ejecución para esta entrega. [Registro estructurado](resultado.json).

## Archivos de esta entrega

- [Datos y referencia de la prueba](datos.json).
- [Registro del resultado](resultado.json).
- [Fragmento del código original](caso.ts). Es una referencia: utiliza dependencias y preparación del archivo completo.
- [Volver al índice general](../../README.md).
