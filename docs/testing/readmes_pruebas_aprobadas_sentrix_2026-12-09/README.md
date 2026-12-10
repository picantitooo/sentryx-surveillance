# Pruebas aprobadas del frontend de SentriX

Entrega para el compañero: **261 README individuales** — **179 pruebas Vitest** y **82 casos de caja negra** aprobados según las evidencias recibidas. No se documentan aquí los otros estados de caja negra ni las pruebas Vitest sin resultado en la ejecución enviada.

## Cómo leer esta entrega

Cada carpeta contiene escenario y descripción, datos técnicos, entradas, pasos, salidas esperadas, código original o referencia al archivo completo, resultado y evidencia. [Ver dos ejemplos explicados](EJEMPLOS_PARA_ENTENDER.md).

- **Vitest:** 179/179 aprobadas en 19 archivos, 8,54 segundos. La evidencia de aprobación está desglosada por archivo en la consola. Los README separan las declaraciones y variantes del código; no se inventan tiempos ni resultados JSON individuales que no se recibieron.
- **Caja negra:** 82 casos `passed` seleccionados de la campaña de 110 del 8 de diciembre de 2026. Cada carpeta incluye su resultado individual Allure y log original. Esta selección no representa el resultado completo de la campaña.
- **Cobertura de Vitest:** 95,23 % de sentencias, 80,69 % de ramas, 92,39 % de funciones y 95,92 % de líneas. El PDF está fechado el 5 de diciembre de 2026; esos porcentajes son globales.

Una prueba que comprueba el rechazo de una entrada inválida sí puede estar aprobada: se incluye cuando logró el resultado esperado. El criterio de selección es su resultado de ejecución, no que el título contenga «rechaza».

## Código y reproducción

[GitHub: commit de referencia 1475b96d](https://github.com/picantitooo/sentryx-surveillance/tree/1475b96daa77b8d61feb66dfbf2668d79d9b16c0). Se cotejaron los nombres y cantidades de los 19 archivos Vitest y los IDs aprobados de Allure con el código. El commit exacto ejecutado no figura en los archivos recibidos.

Los comandos de cada README se usan desde un clon completo del proyecto. `codigo_fuente/` contiene una copia de referencia de pruebas/configuración y no sustituye la aplicación. Las tablas parametrizadas se expanden como README individuales, conservando su fila de entrada. El comando de Vitest indicado por archivo puede ejecutar varias variantes: registrar cada resultado con su nombre.

Antes de repetir Vitest, resolver las dependencias que el manifiesto actual no declara (Vitest, jsdom y Testing Library) y fijar sus versiones. `test:unit` invoca Node aunque los archivos importan Vitest; utilizar la configuración Vitest correspondiente. No se corrigió el repositorio ni se ejecutaron pruebas para generar esta documentación.

## Para incorporarlo a GitHub y al informe

1. Copiar esta carpeta conservando su estructura, por ejemplo dentro de `docs/pruebas/frontend/`.
2. Revisar cada README; el código completo está en `codigo_fuente/` y enlazado al commit. Se pueden reemplazar las copias por enlaces a los archivos originales, actualizando las rutas.
3. Conservar las evidencias incluidas. Para Vitest, adjuntar después `execution.json`/`junit.xml` si están disponibles; para caja negra ya se incluye el JSON/log individual aprobado.
4. En el informe, presentar por separado el consolidado Vitest y el de caja negra. Al referirse a la campaña completa de 110, mantener su resultado original; no afirmar que los 110 aprobaron por haber seleccionado 82 para esta entrega.
5. Para cualquier repetición futura registrar fecha, entorno, commit, comando y salidas nuevas, sin sobrescribir silenciosamente la evidencia histórica.

## Trazabilidad con el informe

| Material | Ubicación |
| --- | --- |
| Estrategia, ambientes y casos | 5.1 y 5.3.1–5.3.3 |
| Casos de caja negra y consolidado histórico | 5.4.11 |
| Interpretación de caja negra | 5.7.8 |
| Evidencias y referencias de campañas | Anexo F |
| Vitest y cobertura aportados | Incorporar su consolidado separado en resultados; no atribuir sus cifras a Selenium |

## Índice individual

### Vitest: 179 aprobadas

| ID | Escenario | Módulo o archivo de código |
| --- | --- | --- |
| [FE-VITEST-001](02_pruebas_js_ts/FE-VITEST-001/README.md) | persiste en el repositorio y usa el ID de la cámara registrada | tests/unit/application/camera-service.test.js |
| [FE-VITEST-002](02_pruebas_js_ts/FE-VITEST-002/README.md) | mantiene la cámara registrada por el backend aunque inferencia no esté disponible | tests/unit/application/camera-service.test.js |
| [FE-VITEST-003](02_pruebas_js_ts/FE-VITEST-003/README.md) | recalcula source_id una vez cuando otra sesión registra la cámara primero | tests/unit/application/camera-service.test.js |
| [FE-VITEST-004](02_pruebas_js_ts/FE-VITEST-004/README.md) | start informa cuando la cámara no existe | tests/unit/application/camera-service.test.js |
| [FE-VITEST-005](02_pruebas_js_ts/FE-VITEST-005/README.md) | actualiza nombre y fuente a través del registro remoto | tests/unit/application/camera-service.test.js |
| [FE-VITEST-006](02_pruebas_js_ts/FE-VITEST-006/README.md) | detiene y reinicia una cámara activa al editarla | tests/unit/application/camera-service.test.js |
| [FE-VITEST-007](02_pruebas_js_ts/FE-VITEST-007/README.md) | remove no llama al backend cuando la cámara no existe | tests/unit/application/camera-service.test.js |
| [FE-VITEST-008](02_pruebas_js_ts/FE-VITEST-008/README.md) | devuelve estado saludable cuando todavía no existen cámaras | tests/unit/application/monitoring-service.test.js |
| [FE-VITEST-009](02_pruebas_js_ts/FE-VITEST-009/README.md) | filtra detecciones anteriores al registro de la cámara | tests/unit/application/monitoring-service.test.js |
| [FE-VITEST-010](02_pruebas_js_ts/FE-VITEST-010/README.md) | informa indisponibilidad cuando falla health | tests/unit/application/monitoring-service.test.js |
| [FE-VITEST-011](02_pruebas_js_ts/FE-VITEST-011/README.md) | consulta salud, alertas y todas las fuentes una vez por ciclo | tests/unit/application/monitoring-service.test.js |
| [FE-VITEST-012](02_pruebas_js_ts/FE-VITEST-012/README.md) | alertas normaliza límites y filtros antes de consultar la API | tests/unit/application/pagination-services.test.js |
| [FE-VITEST-013](02_pruebas_js_ts/FE-VITEST-013/README.md) | alertas transmite clase al backend junto a cámara y estado | tests/unit/application/pagination-services.test.js |
| [FE-VITEST-014](02_pruebas_js_ts/FE-VITEST-014/README.md) | detecciones evita NaN y trunca valores decimales | tests/unit/application/pagination-services.test.js |
| [FE-VITEST-015](02_pruebas_js_ts/FE-VITEST-015/README.md) | detecciones transmite filtros y conserva paginación en el backend | tests/unit/application/pagination-services.test.js |
| [FE-VITEST-016](02_pruebas_js_ts/FE-VITEST-016/README.md) | detecciones usa el total enviado en la cabecera sin cambiar la lista | tests/unit/application/pagination-services.test.js |
| [FE-VITEST-017](02_pruebas_js_ts/FE-VITEST-017/README.md) | resumen diario solicita el endpoint de agregados | tests/unit/application/pagination-services.test.js |
| [FE-VITEST-018](02_pruebas_js_ts/FE-VITEST-018/README.md) | detecciones descarta fechas inválidas y respeta el total del formato legado | tests/unit/application/pagination-services.test.js |
| [FE-VITEST-019](02_pruebas_js_ts/FE-VITEST-019/README.md) | detecciones admite objetos sin filas y usa la cabecera cuando falta el total del cuerpo | tests/unit/application/pagination-services.test.js |
| [FE-VITEST-020](02_pruebas_js_ts/FE-VITEST-020/README.md) | construye filtros y normaliza una respuesta con items | tests/unit/application/service-log-service.test.js |
| [FE-VITEST-021](02_pruebas_js_ts/FE-VITEST-021/README.md) | acepta una lista directa de logs | tests/unit/application/service-log-service.test.js |
| [FE-VITEST-022](02_pruebas_js_ts/FE-VITEST-022/README.md) | obtiene el número desde identificadores camera y camara | tests/unit/domain/camera.test.js |
| [FE-VITEST-023](02_pruebas_js_ts/FE-VITEST-023/README.md) | selecciona el primer número disponible | tests/unit/domain/camera.test.js |
| [FE-VITEST-024](02_pruebas_js_ts/FE-VITEST-024/README.md) | permite reutilizar el número de una cámara deshabilitada | tests/unit/domain/camera.test.js |
| [FE-VITEST-025](02_pruebas_js_ts/FE-VITEST-025/README.md) | el sondeo de monitoreo se ejecuta cada tres segundos | tests/unit/presentation/source-status.test.js |
| [FE-VITEST-026](02_pruebas_js_ts/FE-VITEST-026/README.md) | distingue fuente activa, sin señal, estados de worker y datos vencidos | tests/unit/presentation/source-status.test.js |
| [FE-VITEST-027](02_pruebas_js_ts/FE-VITEST-027/README.md) | espera los dos ciclos del worker con el temporizador predeterminado antes de reactivar | tests/vitest/application/camera-failures.test.js |
| [FE-VITEST-028](02_pruebas_js_ts/FE-VITEST-028/README.md) | propaga un fallo de registro que no es conflicto y no inicia inferencia | tests/vitest/application/camera-failures.test.js |
| [FE-VITEST-029](02_pruebas_js_ts/FE-VITEST-029/README.md) | retiene el error original al restaurar la fuente activa (true) | tests/vitest/application/camera-failures.test.js |
| [FE-VITEST-030](02_pruebas_js_ts/FE-VITEST-030/README.md) | retiene el error original al restaurar la fuente activa (false) | tests/vitest/application/camera-failures.test.js |
| [FE-VITEST-031](02_pruebas_js_ts/FE-VITEST-031/README.md) | conserva una edición persistida si falla el reinicio posterior | tests/vitest/application/camera-failures.test.js |
| [FE-VITEST-032](02_pruebas_js_ts/FE-VITEST-032/README.md) | protege el inventario si no se pudo detener la cámara | tests/vitest/application/camera-failures.test.js |
| [FE-VITEST-033](02_pruebas_js_ts/FE-VITEST-033/README.md) | compone el panel con la forma de workers y fuentes recibida | tests/vitest/application/dashboard.test.js |
| [FE-VITEST-034](02_pruebas_js_ts/FE-VITEST-034/README.md) | compone el panel con la forma de workers y fuentes recibida | tests/vitest/application/dashboard.test.js |
| [FE-VITEST-035](02_pruebas_js_ts/FE-VITEST-035/README.md) | compone el panel con la forma de workers y fuentes recibida | tests/vitest/application/dashboard.test.js |
| [FE-VITEST-036](02_pruebas_js_ts/FE-VITEST-036/README.md) | diferencia una caída de salud de un fallo parcial durante el sondeo | tests/vitest/application/dashboard.test.js |
| [FE-VITEST-037](02_pruebas_js_ts/FE-VITEST-037/README.md) | normaliza y transmite filtros de alertas mediante su puerto HTTP | tests/vitest/application/services.test.js |
| [FE-VITEST-038](02_pruebas_js_ts/FE-VITEST-038/README.md) | conserva paginación y total recibido al consultar detecciones | tests/vitest/application/services.test.js |
| [FE-VITEST-039](02_pruebas_js_ts/FE-VITEST-039/README.md) | rechaza iniciar análisis de una cámara inexistente sin invocar infraestructura | tests/vitest/application/services.test.js |
| [FE-VITEST-040](02_pruebas_js_ts/FE-VITEST-040/README.md) | normaliza una URL de reproducción válida ( https://media.example/camera01/// ) | tests/vitest/domain/camera.test.js |
| [FE-VITEST-041](02_pruebas_js_ts/FE-VITEST-041/README.md) | normaliza una URL de reproducción válida () | tests/vitest/domain/camera.test.js |
| [FE-VITEST-042](02_pruebas_js_ts/FE-VITEST-042/README.md) | normaliza una URL de reproducción válida (null) | tests/vitest/domain/camera.test.js |
| [FE-VITEST-043](02_pruebas_js_ts/FE-VITEST-043/README.md) | clasifica protocolos para stream path (https://media.example/live/CAMERA_01/) | tests/vitest/domain/camera.test.js |
| [FE-VITEST-044](02_pruebas_js_ts/FE-VITEST-044/README.md) | clasifica protocolos para stream path (http://media.example/camera01) | tests/vitest/domain/camera.test.js |
| [FE-VITEST-045](02_pruebas_js_ts/FE-VITEST-045/README.md) | clasifica protocolos para stream path (rtsp://media.example/camera01) | tests/vitest/domain/camera.test.js |
| [FE-VITEST-046](02_pruebas_js_ts/FE-VITEST-046/README.md) | clasifica protocolos para stream path (no-es-url) | tests/vitest/domain/camera.test.js |
| [FE-VITEST-047](02_pruebas_js_ts/FE-VITEST-047/README.md) | extrae solamente identificadores permitidos (camara1) | tests/vitest/domain/camera.test.js |
| [FE-VITEST-048](02_pruebas_js_ts/FE-VITEST-048/README.md) | extrae solamente identificadores permitidos (camera12) | tests/vitest/domain/camera.test.js |
| [FE-VITEST-049](02_pruebas_js_ts/FE-VITEST-049/README.md) | extrae solamente identificadores permitidos (camara0) | tests/vitest/domain/camera.test.js |
| [FE-VITEST-050](02_pruebas_js_ts/FE-VITEST-050/README.md) | extrae solamente identificadores permitidos (entrada) | tests/vitest/domain/camera.test.js |
| [FE-VITEST-051](02_pruebas_js_ts/FE-VITEST-051/README.md) | extrae solamente identificadores permitidos () | tests/vitest/domain/camera.test.js |
| [FE-VITEST-052](02_pruebas_js_ts/FE-VITEST-052/README.md) | asigna el primer número ausente entre cámaras activas | tests/vitest/domain/camera.test.js |
| [FE-VITEST-053](02_pruebas_js_ts/FE-VITEST-053/README.md) | normaliza el inventario remoto y aplica la política de cámaras deshabilitadas | tests/vitest/infrastructure/camera-adapters.test.js |
| [FE-VITEST-054](02_pruebas_js_ts/FE-VITEST-054/README.md) | adapta altas, cambios y bajas al contrato FastAPI y propaga fallos | tests/vitest/infrastructure/camera-adapters.test.js |
| [FE-VITEST-055](02_pruebas_js_ts/FE-VITEST-055/README.md) | migra el inventario legado, persiste cambios y conserva el error de un archivo corrupto | tests/vitest/infrastructure/camera-adapters.test.js |
| [FE-VITEST-056](02_pruebas_js_ts/FE-VITEST-056/README.md) | usa la clave de servicio cuando el consumidor interno carece de autorización | tests/vitest/infrastructure/fastapi-http.test.js |
| [FE-VITEST-057](02_pruebas_js_ts/FE-VITEST-057/README.md) | conserva el código HTTP si el servicio entrega una página de error no JSON | tests/vitest/infrastructure/fastapi-http.test.js |
| [FE-VITEST-058](02_pruebas_js_ts/FE-VITEST-058/README.md) | preserva cuerpo, cabeceras de paginación y autenticación de la solicitud | tests/vitest/infrastructure/fastapi-http.test.js |
| [FE-VITEST-059](02_pruebas_js_ts/FE-VITEST-059/README.md) | aplica la política de reintento ante timeout (true) | tests/vitest/infrastructure/fastapi-http.test.js |
| [FE-VITEST-060](02_pruebas_js_ts/FE-VITEST-060/README.md) | aplica la política de reintento ante timeout (false) | tests/vitest/infrastructure/fastapi-http.test.js |
| [FE-VITEST-061](02_pruebas_js_ts/FE-VITEST-061/README.md) | mantiene las credenciales de los servicios aisladas entre solicitudes concurrentes | tests/vitest/infrastructure/fastapi-http.test.js |
| [FE-VITEST-062](02_pruebas_js_ts/FE-VITEST-062/README.md) | muestra interrupciones y delega detalle, filtros y paginación | tests/vitest/presentation/alerts-view.test.ts |
| [FE-VITEST-063](02_pruebas_js_ts/FE-VITEST-063/README.md) | deshabilita actualizar mientras la consulta está en curso | tests/vitest/presentation/alerts-view.test.ts |
| [FE-VITEST-064](02_pruebas_js_ts/FE-VITEST-064/README.md) | muestra un estado vacío distinguible de un error de consulta | tests/vitest/presentation/alerts-view.test.ts |
| [FE-VITEST-065](02_pruebas_js_ts/FE-VITEST-065/README.md) | notifica el filtro seleccionado al contenedor, sin filtrar solo la página actual | tests/vitest/presentation/alerts-view.test.ts |
| [FE-VITEST-066](02_pruebas_js_ts/FE-VITEST-066/README.md) | presenta el mensaje de error suministrado por la ruta | tests/vitest/presentation/alerts-view.test.ts |
| [FE-VITEST-067](02_pruebas_js_ts/FE-VITEST-067/README.md) | comparte una única carga e inicializa Clerk antes de solicitar el token | tests/vitest/presentation/clerk-client.test.js |
| [FE-VITEST-068](02_pruebas_js_ts/FE-VITEST-068/README.md) | reintenta la configuración después de un fallo de red y devuelve sesión vacía sin clave | tests/vitest/presentation/clerk-client.test.js |
| [FE-VITEST-069](02_pruebas_js_ts/FE-VITEST-069/README.md) | rechaza una clave mal formada antes de insertar scripts externos | tests/vitest/presentation/clerk-client.test.js |
| [FE-VITEST-070](02_pruebas_js_ts/FE-VITEST-070/README.md) | representa la disponibilidad de evidencia {"loading":true} | tests/vitest/presentation/dialog-and-icons.test.ts |
| [FE-VITEST-071](02_pruebas_js_ts/FE-VITEST-071/README.md) | representa la disponibilidad de evidencia {"clip":{"status":"recording"}} | tests/vitest/presentation/dialog-and-icons.test.ts |
| [FE-VITEST-072](02_pruebas_js_ts/FE-VITEST-072/README.md) | representa la disponibilidad de evidencia {"clip":{"status":"partial"}} | tests/vitest/presentation/dialog-and-icons.test.ts |
| [FE-VITEST-073](02_pruebas_js_ts/FE-VITEST-073/README.md) | representa la disponibilidad de evidencia {"clip":{"status":"partial","url":"/evidence.mp4"}} | tests/vitest/presentation/dialog-and-icons.test.ts |
| [FE-VITEST-074](02_pruebas_js_ts/FE-VITEST-074/README.md) | representa la disponibilidad de evidencia {"clip":{"status":"ready"},"error":"503"} | tests/vitest/presentation/dialog-and-icons.test.ts |
| [FE-VITEST-075](02_pruebas_js_ts/FE-VITEST-075/README.md) | representa la disponibilidad de evidencia {"clip":{"status":"ready","url":"/evidence.mp4"}} | tests/vitest/presentation/dialog-and-icons.test.ts |
| [FE-VITEST-076](02_pruebas_js_ts/FE-VITEST-076/README.md) | muestra metadatos de interrupción y conserva el foco dentro del diálogo | tests/vitest/presentation/dialog-and-icons.test.ts |
| [FE-VITEST-077](02_pruebas_js_ts/FE-VITEST-077/README.md) | mantiene distinguibles las seis secciones y oculta sus iconos decorativos a lectores de pantalla | tests/vitest/presentation/dialog-and-icons.test.ts |
| [FE-VITEST-078](02_pruebas_js_ts/FE-VITEST-078/README.md) | POST camera aplica su respuesta de validación frente a JSON mal formado | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-079](02_pruebas_js_ts/FE-VITEST-079/README.md) | PUT camera aplica su respuesta de validación frente a JSON mal formado | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-080](02_pruebas_js_ts/FE-VITEST-080/README.md) | POST camera/start aplica su respuesta de validación frente a JSON mal formado | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-081](02_pruebas_js_ts/FE-VITEST-081/README.md) | POST auth/invitations aplica su respuesta de validación frente a JSON mal formado | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-082](02_pruebas_js_ts/FE-VITEST-082/README.md) | PATCH users/[id]/role aplica su respuesta de validación frente a JSON mal formado | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-083](02_pruebas_js_ts/FE-VITEST-083/README.md) | PATCH users/[id]/status aplica su respuesta de validación frente a JSON mal formado | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-084](02_pruebas_js_ts/FE-VITEST-084/README.md) | GET alerts usa solo los parámetros predeterminados al omitir filtros | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-085](02_pruebas_js_ts/FE-VITEST-085/README.md) | GET detections usa solo los parámetros predeterminados al omitir filtros | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-086](02_pruebas_js_ts/FE-VITEST-086/README.md) | GET service-logs usa solo los parámetros predeterminados al omitir filtros | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-087](02_pruebas_js_ts/FE-VITEST-087/README.md) | GET detections/summary usa solo los parámetros predeterminados al omitir filtros | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-088](02_pruebas_js_ts/FE-VITEST-088/README.md) | GET users usa solo los parámetros predeterminados al omitir filtros | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-089](02_pruebas_js_ts/FE-VITEST-089/README.md) | GET alerts requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-090](02_pruebas_js_ts/FE-VITEST-090/README.md) | GET alerts/[id] requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-091](02_pruebas_js_ts/FE-VITEST-091/README.md) | GET alerts/[id]/clip requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-092](02_pruebas_js_ts/FE-VITEST-092/README.md) | POST auth/invitations requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-093](02_pruebas_js_ts/FE-VITEST-093/README.md) | GET auth/me requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-094](02_pruebas_js_ts/FE-VITEST-094/README.md) | GET camera requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-095](02_pruebas_js_ts/FE-VITEST-095/README.md) | POST camera requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-096](02_pruebas_js_ts/FE-VITEST-096/README.md) | PUT camera requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-097](02_pruebas_js_ts/FE-VITEST-097/README.md) | DELETE camera requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-098](02_pruebas_js_ts/FE-VITEST-098/README.md) | POST camera/start requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-099](02_pruebas_js_ts/FE-VITEST-099/README.md) | GET detections requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-100](02_pruebas_js_ts/FE-VITEST-100/README.md) | GET detections/summary requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-101](02_pruebas_js_ts/FE-VITEST-101/README.md) | GET inference requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-102](02_pruebas_js_ts/FE-VITEST-102/README.md) | GET monitoring requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-103](02_pruebas_js_ts/FE-VITEST-103/README.md) | GET service-logs requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-104](02_pruebas_js_ts/FE-VITEST-104/README.md) | GET users requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-105](02_pruebas_js_ts/FE-VITEST-105/README.md) | PATCH users/[id]/role requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-106](02_pruebas_js_ts/FE-VITEST-106/README.md) | PATCH users/[id]/status requiere una sesión antes de consultar FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-107](02_pruebas_js_ts/FE-VITEST-107/README.md) | publica únicamente la clave publicable | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-108](02_pruebas_js_ts/FE-VITEST-108/README.md) | GET alerts conserva filtros y traduce fallos de FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-109](02_pruebas_js_ts/FE-VITEST-109/README.md) | GET alerts/[id] conserva filtros y traduce fallos de FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-110](02_pruebas_js_ts/FE-VITEST-110/README.md) | GET alerts/[id]/clip conserva filtros y traduce fallos de FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-111](02_pruebas_js_ts/FE-VITEST-111/README.md) | GET detections conserva filtros y traduce fallos de FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-112](02_pruebas_js_ts/FE-VITEST-112/README.md) | GET detections/summary conserva filtros y traduce fallos de FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-113](02_pruebas_js_ts/FE-VITEST-113/README.md) | GET service-logs conserva filtros y traduce fallos de FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-114](02_pruebas_js_ts/FE-VITEST-114/README.md) | GET users conserva filtros y traduce fallos de FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-115](02_pruebas_js_ts/FE-VITEST-115/README.md) | GET auth/me conserva filtros y traduce fallos de FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-116](02_pruebas_js_ts/FE-VITEST-116/README.md) | GET auth/me convierte un error de transporte en 502 | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-117](02_pruebas_js_ts/FE-VITEST-117/README.md) | GET users convierte un error de transporte en 502 | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-118](02_pruebas_js_ts/FE-VITEST-118/README.md) | PATCH users/[id]/role convierte un error de transporte en 502 | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-119](02_pruebas_js_ts/FE-VITEST-119/README.md) | PATCH users/[id]/status convierte un error de transporte en 502 | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-120](02_pruebas_js_ts/FE-VITEST-120/README.md) | POST auth/invitations convierte un error de transporte en 502 | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-121](02_pruebas_js_ts/FE-VITEST-121/README.md) | POST auth/invitations valida el cuerpo y conserva el rechazo del servicio | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-122](02_pruebas_js_ts/FE-VITEST-122/README.md) | PATCH users/[id]/role valida el cuerpo y conserva el rechazo del servicio | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-123](02_pruebas_js_ts/FE-VITEST-123/README.md) | PATCH users/[id]/status valida el cuerpo y conserva el rechazo del servicio | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-124](02_pruebas_js_ts/FE-VITEST-124/README.md) | impide editar con un nombre vacío o una ruta incompatible antes de contactar con FastAPI | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-125](02_pruebas_js_ts/FE-VITEST-125/README.md) | recibe una invitación de administrador y rechaza un nombre que solo tiene espacios | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-126](02_pruebas_js_ts/FE-VITEST-126/README.md) | GET camera traduce fallos sin inventar un resultado exitoso | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-127](02_pruebas_js_ts/FE-VITEST-127/README.md) | PUT camera traduce fallos sin inventar un resultado exitoso | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-128](02_pruebas_js_ts/FE-VITEST-128/README.md) | DELETE camera traduce fallos sin inventar un resultado exitoso | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-129](02_pruebas_js_ts/FE-VITEST-129/README.md) | conserva la cámara cuando el análisis no se puede detener | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-130](02_pruebas_js_ts/FE-VITEST-130/README.md) | propaga el conflicto del segundo intento de alta sin iniciar el análisis | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-131](02_pruebas_js_ts/FE-VITEST-131/README.md) | devuelve indisponibilidad al intentar iniciar una cámara existente | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-132](02_pruebas_js_ts/FE-VITEST-132/README.md) | conecta inventario, alta, edición, arranque y baja con sus contratos | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-133](02_pruebas_js_ts/FE-VITEST-133/README.md) | GET monitoring distingue datos frescos de indisponibilidad | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-134](02_pruebas_js_ts/FE-VITEST-134/README.md) | GET inference distingue datos frescos de indisponibilidad | tests/vitest/presentation/endpoints.test.js |
| [FE-VITEST-141](02_pruebas_js_ts/FE-VITEST-141/README.md) | reintenta errores transitorios de perfil y permite recuperar la sesión manualmente | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-142](02_pruebas_js_ts/FE-VITEST-142/README.md) | cierra la sesión cuando el perfil devuelve 401 y no carga datos del panel | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-143](02_pruebas_js_ts/FE-VITEST-143/README.md) | informa el fallo de invitación, conserva el formulario y restaura el botón | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-144](02_pruebas_js_ts/FE-VITEST-144/README.md) | mantiene oculto el formulario de usuarios si falla la consulta del perfil | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-145](02_pruebas_js_ts/FE-VITEST-145/README.md) | recarga detecciones si la caché está caducada | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-146](02_pruebas_js_ts/FE-VITEST-146/README.md) | recarga detecciones si la caché está corrupta | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-147](02_pruebas_js_ts/FE-VITEST-147/README.md) | mantiene operativa la consulta cuando el navegador impide guardar la caché | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-148](02_pruebas_js_ts/FE-VITEST-148/README.md) | cierra el formulario con Escape y devuelve el foco a la acción que lo abrió | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-149](02_pruebas_js_ts/FE-VITEST-149/README.md) | previene registros duplicados e inseguros y conserva campos ante un fallo del servidor | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-150](02_pruebas_js_ts/FE-VITEST-150/README.md) | registra la cámara aunque el análisis no arranque y permite reintentar | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-151](02_pruebas_js_ts/FE-VITEST-151/README.md) | distingue carga, vacío y fallo de detecciones y transmite filtros | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-152](02_pruebas_js_ts/FE-VITEST-152/README.md) | consulta alertas, abre evidencias y muestra un clip parcial | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-153](02_pruebas_js_ts/FE-VITEST-153/README.md) | reutiliza la consulta de alertas al volver y permite ignorar la caché al actualizar | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-154](02_pruebas_js_ts/FE-VITEST-154/README.md) | permite editar la misma transmisión y muestra el fallo de reinicio sin deshacer la edición | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-155](02_pruebas_js_ts/FE-VITEST-155/README.md) | persiste el contraste reforzado y restaura la preferencia al montar de nuevo | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-156](02_pruebas_js_ts/FE-VITEST-156/README.md) | pagina fuentes y permite ocultar y recuperar el reproductor de la cámara seleccionada | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-157](02_pruebas_js_ts/FE-VITEST-157/README.md) | distingue el cierre de un incidente de un receptor conectado sin fotogramas | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-158](02_pruebas_js_ts/FE-VITEST-158/README.md) | permite filtrar alertas por cámara y clase, paginar y mostrar el fallo de la consulta | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-159](02_pruebas_js_ts/FE-VITEST-159/README.md) | mantiene la cámara si el borrado falla y permite descartar el aviso | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-160](02_pruebas_js_ts/FE-VITEST-160/README.md) | restablece tamaño de texto, espaciado y ayudas de lectura | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-161](02_pruebas_js_ts/FE-VITEST-161/README.md) | respeta la cancelación del borrado y elimina la fuente tras confirmación y éxito | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-162](02_pruebas_js_ts/FE-VITEST-162/README.md) | resume incidencias por clase y hora y abre los eventos desde una alerta prioritaria | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-163](02_pruebas_js_ts/FE-VITEST-163/README.md) | actualiza el estado de la cámara al sondear y se recupera después de una caída | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-164](02_pruebas_js_ts/FE-VITEST-164/README.md) | mantiene el evento visible cuando la consulta del clip falla | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-165](02_pruebas_js_ts/FE-VITEST-165/README.md) | pagina el historial técnico, mantiene sus métricas y vuelve al inicio al buscar por sesión | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-166](02_pruebas_js_ts/FE-VITEST-166/README.md) | usa el total del servidor y vuelve a la página anterior conservando el resultado | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-167](02_pruebas_js_ts/FE-VITEST-167/README.md) | filtra registros por nivel y cámara y recupera la lista tras un error | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-168](02_pruebas_js_ts/FE-VITEST-168/README.md) | monta el ingreso por invitación y desmonta el widget al salir | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-169](02_pruebas_js_ts/FE-VITEST-169/README.md) | muestra un error de Clerk en el ingreso | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-170](02_pruebas_js_ts/FE-VITEST-170/README.md) | rechaza una invitación sin ticket antes de cargar el SDK | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-171](02_pruebas_js_ts/FE-VITEST-171/README.md) | monta y limpia el alta cuando la URL contiene un ticket | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-172](02_pruebas_js_ts/FE-VITEST-172/README.md) | impide que un operador vea el formulario o consulte el inventario de usuarios | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-173](02_pruebas_js_ts/FE-VITEST-173/README.md) | envía la invitación del administrador y actualiza el inventario | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-174](02_pruebas_js_ts/FE-VITEST-174/README.md) | mantiene el panel bloqueado si no existe configuración de acceso | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-175](02_pruebas_js_ts/FE-VITEST-175/README.md) | permite cerrar la sesión desde el bloqueo de una cuenta rechazada | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-176](02_pruebas_js_ts/FE-VITEST-176/README.md) | muestra las acciones de inventario permitidas al rol admin | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-177](02_pruebas_js_ts/FE-VITEST-177/README.md) | muestra las acciones de inventario permitidas al rol operator | tests/vitest/presentation/pages.test.ts |
| [FE-VITEST-178](02_pruebas_js_ts/FE-VITEST-178/README.md) | aplica encabezados y controla caché según la ruta /api/auth/me | tests/vitest/presentation/server-contracts.test.js |
| [FE-VITEST-179](02_pruebas_js_ts/FE-VITEST-179/README.md) | aplica encabezados y controla caché según la ruta /sign-in | tests/vitest/presentation/server-contracts.test.js |
| [FE-VITEST-180](02_pruebas_js_ts/FE-VITEST-180/README.md) | corta la consulta de perfil sin sesión antes de contactar al puerto HTTP | tests/vitest/presentation/server-contracts.test.js |
| [FE-VITEST-181](02_pruebas_js_ts/FE-VITEST-181/README.md) | integra el controlador con el adaptador HTTP para una respuesta 200 | tests/vitest/presentation/server-contracts.test.js |
| [FE-VITEST-182](02_pruebas_js_ts/FE-VITEST-182/README.md) | integra el controlador con el adaptador HTTP para una respuesta 403 | tests/vitest/presentation/server-contracts.test.js |
| [FE-VITEST-183](02_pruebas_js_ts/FE-VITEST-183/README.md) | integra el controlador con el adaptador HTTP para una respuesta 422 | tests/vitest/presentation/server-contracts.test.js |
| [FE-VITEST-184](02_pruebas_js_ts/FE-VITEST-184/README.md) | identifica una fuente en análisis con frames recientes | tests/vitest/presentation/source-status.test.js |
| [FE-VITEST-185](02_pruebas_js_ts/FE-VITEST-185/README.md) | no presenta señal cuando el estado está vencido | tests/vitest/presentation/source-status.test.js |

### Caja negra: 82 aprobadas

| ID | Escenario | Módulo o archivo de código |
| --- | --- | --- |
| [BB-ACC-01](01_caja_negra_selenium/BB-ACC-01/README.md) | dialogo-abierto-cerrado — Diálogo abierto en panel de prueba y tecla Escape | Accesibilidad |
| [BB-ACC-02](01_caja_negra_selenium/BB-ACC-02/README.md) | contraste-reversible — Alternar contraste dos veces | Accesibilidad |
| [BB-ACC-03](01_caja_negra_selenium/BB-ACC-03/README.md) | tamano-ciclico — / · cycle · Agrandar texto | Accesibilidad |
| [BB-ACC-04](01_caja_negra_selenium/BB-ACC-04/README.md) | espaciado — / · toggle · Separar letras | Accesibilidad |
| [BB-ACC-05](01_caja_negra_selenium/BB-ACC-05/README.md) | dislexia — / · toggle · Lectura para dislexia | Accesibilidad |
| [BB-ACC-06](01_caja_negra_selenium/BB-ACC-06/README.md) | alineacion — / · toggle · Alinear lectura | Accesibilidad |
| [BB-ACC-07](01_caja_negra_selenium/BB-ACC-07/README.md) | movimiento — / · toggle · Reducir movimiento | Accesibilidad |
| [BB-ACC-08](01_caja_negra_selenium/BB-ACC-08/README.md) | saltar-contenido — / · focuslink · a.skip-link | Accesibilidad |
| [BB-ACC-09](01_caja_negra_selenium/BB-ACC-09/README.md) | cerrar-menu — / · close_a11y · #accessibility-panel | Accesibilidad |
| [BB-ACC-10](01_caja_negra_selenium/BB-ACC-10/README.md) | foco-inicial — Cámaras · modal_focus · #name | Accesibilidad |
| [BB-ALT-02](01_caja_negra_selenium/BB-ALT-02/README.md) | estado-clase — Combinar interrumpido y robo | Alertas |
| [BB-ALT-03](01_caja_negra_selenium/BB-ALT-03/README.md) | busqueda-vacia — Eventos y alertas · empty_search · .event-filters input | Alertas |
| [BB-ALT-04](01_caja_negra_selenium/BB-ALT-04/README.md) | estados-ofrecidos — Eventos y alertas · options · .event-filters label:nth-child(2) select | Alertas |
| [BB-ALT-05](01_caja_negra_selenium/BB-ALT-05/README.md) | Filtrar estado active | Alertas |
| [BB-ALT-06](01_caja_negra_selenium/BB-ALT-06/README.md) | Filtrar estado closed | Alertas |
| [BB-ALT-07](01_caja_negra_selenium/BB-ALT-07/README.md) | Restablecer filtro de estado | Alertas |
| [BB-ALT-08](01_caja_negra_selenium/BB-ALT-08/README.md) | Actualizar eventos conserva filtro | Alertas |
| [BB-ALT-09](01_caja_negra_selenium/BB-ALT-09/README.md) | Paginación inicial de eventos | Alertas |
| [BB-ALT-10](01_caja_negra_selenium/BB-ALT-10/README.md) | Resumen abre eventos | Alertas |
| [BB-ALT-11](01_caja_negra_selenium/BB-ALT-11/README.md) | Filtro de cámara conserva selección | Alertas |
| [BB-ALT-12](01_caja_negra_selenium/BB-ALT-12/README.md) | Restablecer búsqueda de clase | Alertas |
| [BB-AUTH-04](01_caja_negra_selenium/BB-AUTH-04/README.md) | ingreso-con-sesion — /sign-in · redirect · nav[aria-label='Navegación principal'] | Autenticación |
| [BB-AUTH-05](01_caja_negra_selenium/BB-AUTH-05/README.md) | recarga-autenticada — / · reload · nav[aria-label='Navegación principal'] | Autenticación |
| [BB-AUTH-09](01_caja_negra_selenium/BB-AUTH-09/README.md) | Cerrar sesión y volver al ingreso | Autenticación |
| [BB-CAM-10](01_caja_negra_selenium/BB-CAM-10/README.md) | cancelar-alta — Cámaras · cancel · main .page-head button | Cámaras |
| [BB-CAM-11](01_caja_negra_selenium/BB-CAM-11/README.md) | limite-texto-nativo — Cámaras · maxlength · #name | Cámaras |
| [BB-CAM-15](01_caja_negra_selenium/BB-CAM-15/README.md) | URL obligatoria | Cámaras |
| [BB-CAM-16](01_caja_negra_selenium/BB-CAM-16/README.md) | URL HTTP rechazada por patrón | Cámaras |
| [BB-CAM-17](01_caja_negra_selenium/BB-CAM-17/README.md) | Cancelar edición conserva nombre | Cámaras |
| [BB-CAM-18](01_caja_negra_selenium/BB-CAM-18/README.md) | Nombre obligatorio en alta | Cámaras |
| [BB-COMP-01](01_caja_negra_selenium/BB-COMP-01/README.md) | Flujo de navegación chrome Cámaras | Compatibilidad |
| [BB-COMP-02](01_caja_negra_selenium/BB-COMP-02/README.md) | Flujo de navegación chrome Detecciones | Compatibilidad |
| [BB-DET-03](01_caja_negra_selenium/BB-DET-03/README.md) | fechas-invertidas — Detecciones · dates · .filters input[type=date] | Detecciones |
| [BB-DET-04](01_caja_negra_selenium/BB-DET-04/README.md) | busqueda-vacia — Detecciones · empty_search · .filters input[placeholder] | Detecciones |
| [BB-DET-05](01_caja_negra_selenium/BB-DET-05/README.md) | Filtrar clasificación normal | Detecciones |
| [BB-DET-06](01_caja_negra_selenium/BB-DET-06/README.md) | Filtrar clasificación hurto | Detecciones |
| [BB-DET-08](01_caja_negra_selenium/BB-DET-08/README.md) | Filtrar clasificación vandalismo | Detecciones |
| [BB-DET-09](01_caja_negra_selenium/BB-DET-09/README.md) | Primera página sin retroceso | Detecciones |
| [BB-DET-10](01_caja_negra_selenium/BB-DET-10/README.md) | Resumen abre historial | Detecciones |
| [BB-EVI-02](01_caja_negra_selenium/BB-EVI-02/README.md) | Detalle identifica evento | Evidencias |
| [BB-EVI-03](01_caja_negra_selenium/BB-EVI-03/README.md) | Detalle identifica cámara | Evidencias |
| [BB-EVI-04](01_caja_negra_selenium/BB-EVI-04/README.md) | Cerrar evidencia con botón | Evidencias |
| [BB-EVI-05](01_caja_negra_selenium/BB-EVI-05/README.md) | Cerrar evidencia con Escape | Evidencias |
| [BB-EVI-06](01_caja_negra_selenium/BB-EVI-06/README.md) | Foco inicial del detalle | Evidencias |
| [BB-EVI-07](01_caja_negra_selenium/BB-EVI-07/README.md) | Estado de evidencia visible | Evidencias |
| [BB-EVI-08](01_caja_negra_selenium/BB-EVI-08/README.md) | Detalle presenta tiempos | Evidencias |
| [BB-LOG-01](01_caja_negra_selenium/BB-LOG-01/README.md) | nivel-error — Filtro ERROR con registros sembrados | Logs |
| [BB-LOG-02](01_caja_negra_selenium/BB-LOG-02/README.md) | nivel-busqueda — Combinar nivel ERROR y una búsqueda sintética | Logs |
| [BB-LOG-03](01_caja_negra_selenium/BB-LOG-03/README.md) | niveles-soportados — Registros del servicio · has_options · .log-filters select | Logs |
| [BB-LOG-04](01_caja_negra_selenium/BB-LOG-04/README.md) | Filtrar nivel INFO | Logs |
| [BB-LOG-08](01_caja_negra_selenium/BB-LOG-08/README.md) | Actualizar conserva nivel seleccionado | Logs |
| [BB-MON-02](01_caja_negra_selenium/BB-MON-02/README.md) | ocultar-video — Monitoreo en vivo · player · Ocultar | Monitoreo e inferencia |
| [BB-MON-03](01_caja_negra_selenium/BB-MON-03/README.md) | restaurar-video — Monitoreo en vivo · player · Mostrar | Monitoreo e inferencia |
| [BB-MON-04](01_caja_negra_selenium/BB-MON-04/README.md) | origen-reproductor — Monitoreo en vivo · player · Abrir original | Monitoreo e inferencia |
| [BB-MON-05](01_caja_negra_selenium/BB-MON-05/README.md) | Resumen abre monitor | Monitoreo e inferencia |
| [BB-MON-06](01_caja_negra_selenium/BB-MON-06/README.md) | Monitor abre detalle de fuente autorizada | Monitoreo e inferencia |
| [BB-MON-07](01_caja_negra_selenium/BB-MON-07/README.md) | Regresar del monitor ampliado | Monitoreo e inferencia |
| [BB-MON-09](01_caja_negra_selenium/BB-MON-09/README.md) | Enlace original protege ventana de origen | Monitoreo e inferencia |
| [BB-NAV-01](01_caja_negra_selenium/BB-NAV-01/README.md) | regreso-resumen — Cambiar a cámaras y regresar al resumen | Navegación |
| [BB-NAV-02](01_caja_negra_selenium/BB-NAV-02/README.md) | abre Cámaras desde el menú | Navegación |
| [BB-NAV-03](01_caja_negra_selenium/BB-NAV-03/README.md) | abre Detecciones desde el menú | Navegación |
| [BB-NAV-04](01_caja_negra_selenium/BB-NAV-04/README.md) | abre Registros del servicio desde el menú | Navegación |
| [BB-NAV-05](01_caja_negra_selenium/BB-NAV-05/README.md) | abre Eventos y alertas desde el menú | Navegación |
| [BB-NAV-06](01_caja_negra_selenium/BB-NAV-06/README.md) | abre Monitoreo en vivo desde el menú | Navegación |
| [BB-REC-01](01_caja_negra_selenium/BB-REC-01/README.md) | Recuperar navegación después de recarga: Cámaras | Recuperación |
| [BB-REC-02](01_caja_negra_selenium/BB-REC-02/README.md) | Recuperar navegación después de recarga: Monitoreo en vivo | Recuperación |
| [BB-REC-03](01_caja_negra_selenium/BB-REC-03/README.md) | Recuperar navegación después de recarga: Detecciones | Recuperación |
| [BB-REC-04](01_caja_negra_selenium/BB-REC-04/README.md) | Recuperar navegación después de recarga: Eventos y alertas | Recuperación |
| [BB-REC-05](01_caja_negra_selenium/BB-REC-05/README.md) | Recuperar navegación después de recarga: Registros del servicio | Recuperación |
| [BB-REC-06](01_caja_negra_selenium/BB-REC-06/README.md) | Recuperar formulario tras cancelar | Recuperación |
| [BB-REC-07](01_caja_negra_selenium/BB-REC-07/README.md) | Recuperar listado al limpiar búsqueda | Recuperación |
| [BB-REC-08](01_caja_negra_selenium/BB-REC-08/README.md) | Recuperar logs al limpiar búsqueda | Recuperación |
| [BB-USER-01](01_caja_negra_selenium/BB-USER-01/README.md) | admin-permitido — Sesión administrador de pruebas, /users | Usuarios |
| [BB-USER-02](01_caja_negra_selenium/BB-USER-02/README.md) | operador-denegado — Sesión operador de pruebas, /users | Usuarios |
| [BB-USR-03](01_caja_negra_selenium/BB-USR-03/README.md) | volver-panel — /users · link · a[href='/'] | Usuarios |
| [BB-USR-04](01_caja_negra_selenium/BB-USR-04/README.md) | correo-malformado — /users · native · input[type=email] | Usuarios |
| [BB-USR-05](01_caja_negra_selenium/BB-USR-05/README.md) | nombre-obligatorio — /users · native · form input[maxlength] | Usuarios |
| [BB-USR-06](01_caja_negra_selenium/BB-USR-06/README.md) | rol-predeterminado — /users · value · form select | Usuarios |
| [BB-USR-07](01_caja_negra_selenium/BB-USR-07/README.md) | roles-ofrecidos — /users · options · form select | Usuarios |
| [BB-USR-08](01_caja_negra_selenium/BB-USR-08/README.md) | Nombre visible limitado a 100 caracteres | Usuarios |
| [BB-USR-09](01_caja_negra_selenium/BB-USR-09/README.md) | Correo obligatorio vacío | Usuarios |
| [BB-USR-10](01_caja_negra_selenium/BB-USR-10/README.md) | Selección de rol administrador reversible | Usuarios |
