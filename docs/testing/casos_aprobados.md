# Casos aprobados del panel

Lista de los casos que figuraban como aprobados el 9 de diciembre de 2026. Es un registro histórico:
la corrida vigente está en `README.md` y en `logs/`.

- **Caja negra (Selenium + BDD):** 82 aprobados de una campaña de 110 casos del 8 de diciembre; el resto falló,
  se rompió o quedó bloqueado. El código está en `qa/`. Los archivos originales del reporte Allure no están en el repositorio.
- **Vitest:** 179 de 179 aprobados (5 de diciembre). Las rutas son las actuales, dentro de `tests/vitest/`.

## Caja negra

| ID | Módulo | Caso |
| --- | --- | --- |
| BB-ACC-01 | Accesibilidad | dialogo-abierto-cerrado — Diálogo abierto en panel de prueba y tecla Escape |
| BB-ACC-02 | Accesibilidad | contraste-reversible — Alternar contraste dos veces |
| BB-ACC-03 | Accesibilidad | tamano-ciclico — / · cycle · Agrandar texto |
| BB-ACC-04 | Accesibilidad | espaciado — / · toggle · Separar letras |
| BB-ACC-05 | Accesibilidad | dislexia — / · toggle · Lectura para dislexia |
| BB-ACC-06 | Accesibilidad | alineacion — / · toggle · Alinear lectura |
| BB-ACC-07 | Accesibilidad | movimiento — / · toggle · Reducir movimiento |
| BB-ACC-08 | Accesibilidad | saltar-contenido — / · focuslink · a.skip-link |
| BB-ACC-09 | Accesibilidad | cerrar-menu — / · close_a11y · #accessibility-panel |
| BB-ACC-10 | Accesibilidad | foco-inicial — Cámaras · modal_focus · #name |
| BB-ALT-02 | Alertas | estado-clase — Combinar interrumpido y robo |
| BB-ALT-03 | Alertas | busqueda-vacia — Eventos y alertas · empty_search · .event-filters input |
| BB-ALT-04 | Alertas | estados-ofrecidos — Eventos y alertas · options · .event-filters label:nth-child(2) select |
| BB-ALT-05 | Alertas | Filtrar estado active |
| BB-ALT-06 | Alertas | Filtrar estado closed |
| BB-ALT-07 | Alertas | Restablecer filtro de estado |
| BB-ALT-08 | Alertas | Actualizar eventos conserva filtro |
| BB-ALT-09 | Alertas | Paginación inicial de eventos |
| BB-ALT-10 | Alertas | Resumen abre eventos |
| BB-ALT-11 | Alertas | Filtro de cámara conserva selección |
| BB-ALT-12 | Alertas | Restablecer búsqueda de clase |
| BB-AUTH-04 | Autenticación | ingreso-con-sesion — /sign-in · redirect · nav[aria-label='Navegación principal'] |
| BB-AUTH-05 | Autenticación | recarga-autenticada — / · reload · nav[aria-label='Navegación principal'] |
| BB-AUTH-09 | Autenticación | Cerrar sesión y volver al ingreso |
| BB-CAM-10 | Cámaras | cancelar-alta — Cámaras · cancel · main .page-head button |
| BB-CAM-11 | Cámaras | limite-texto-nativo — Cámaras · maxlength · #name |
| BB-CAM-15 | Cámaras | URL obligatoria |
| BB-CAM-16 | Cámaras | URL HTTP rechazada por patrón |
| BB-CAM-17 | Cámaras | Cancelar edición conserva nombre |
| BB-CAM-18 | Cámaras | Nombre obligatorio en alta |
| BB-COMP-01 | Compatibilidad | Flujo de navegación chrome Cámaras |
| BB-COMP-02 | Compatibilidad | Flujo de navegación chrome Detecciones |
| BB-DET-03 | Detecciones | fechas-invertidas — Detecciones · dates · .filters input[type=date] |
| BB-DET-04 | Detecciones | busqueda-vacia — Detecciones · empty_search · .filters input[placeholder] |
| BB-DET-05 | Detecciones | Filtrar clasificación normal |
| BB-DET-06 | Detecciones | Filtrar clasificación hurto |
| BB-DET-08 | Detecciones | Filtrar clasificación vandalismo |
| BB-DET-09 | Detecciones | Primera página sin retroceso |
| BB-DET-10 | Detecciones | Resumen abre historial |
| BB-EVI-02 | Evidencias | Detalle identifica evento |
| BB-EVI-03 | Evidencias | Detalle identifica cámara |
| BB-EVI-04 | Evidencias | Cerrar evidencia con botón |
| BB-EVI-05 | Evidencias | Cerrar evidencia con Escape |
| BB-EVI-06 | Evidencias | Foco inicial del detalle |
| BB-EVI-07 | Evidencias | Estado de evidencia visible |
| BB-EVI-08 | Evidencias | Detalle presenta tiempos |
| BB-LOG-01 | Logs | nivel-error — Filtro ERROR con registros sembrados |
| BB-LOG-02 | Logs | nivel-busqueda — Combinar nivel ERROR y una búsqueda sintética |
| BB-LOG-03 | Logs | niveles-soportados — Registros del servicio · has_options · .log-filters select |
| BB-LOG-04 | Logs | Filtrar nivel INFO |
| BB-LOG-08 | Logs | Actualizar conserva nivel seleccionado |
| BB-MON-02 | Monitoreo e inferencia | ocultar-video — Monitoreo en vivo · player · Ocultar |
| BB-MON-03 | Monitoreo e inferencia | restaurar-video — Monitoreo en vivo · player · Mostrar |
| BB-MON-04 | Monitoreo e inferencia | origen-reproductor — Monitoreo en vivo · player · Abrir original |
| BB-MON-05 | Monitoreo e inferencia | Resumen abre monitor |
| BB-MON-06 | Monitoreo e inferencia | Monitor abre detalle de fuente autorizada |
| BB-MON-07 | Monitoreo e inferencia | Regresar del monitor ampliado |
| BB-MON-09 | Monitoreo e inferencia | Enlace original protege ventana de origen |
| BB-NAV-01 | Navegación | regreso-resumen — Cambiar a cámaras y regresar al resumen |
| BB-NAV-02 | Navegación | abre Cámaras desde el menú |
| BB-NAV-03 | Navegación | abre Detecciones desde el menú |
| BB-NAV-04 | Navegación | abre Registros del servicio desde el menú |
| BB-NAV-05 | Navegación | abre Eventos y alertas desde el menú |
| BB-NAV-06 | Navegación | abre Monitoreo en vivo desde el menú |
| BB-REC-01 | Recuperación | Recuperar navegación después de recarga: Cámaras |
| BB-REC-02 | Recuperación | Recuperar navegación después de recarga: Monitoreo en vivo |
| BB-REC-03 | Recuperación | Recuperar navegación después de recarga: Detecciones |
| BB-REC-04 | Recuperación | Recuperar navegación después de recarga: Eventos y alertas |
| BB-REC-05 | Recuperación | Recuperar navegación después de recarga: Registros del servicio |
| BB-REC-06 | Recuperación | Recuperar formulario tras cancelar |
| BB-REC-07 | Recuperación | Recuperar listado al limpiar búsqueda |
| BB-REC-08 | Recuperación | Recuperar logs al limpiar búsqueda |
| BB-USER-01 | Usuarios | admin-permitido — Sesión administrador de pruebas, /users |
| BB-USER-02 | Usuarios | operador-denegado — Sesión operador de pruebas, /users |
| BB-USR-03 | Usuarios | volver-panel — /users · link · a[href='/'] |
| BB-USR-04 | Usuarios | correo-malformado — /users · native · input[type=email] |
| BB-USR-05 | Usuarios | nombre-obligatorio — /users · native · form input[maxlength] |
| BB-USR-06 | Usuarios | rol-predeterminado — /users · value · form select |
| BB-USR-07 | Usuarios | roles-ofrecidos — /users · options · form select |
| BB-USR-08 | Usuarios | Nombre visible limitado a 100 caracteres |
| BB-USR-09 | Usuarios | Correo obligatorio vacío |
| BB-USR-10 | Usuarios | Selección de rol administrador reversible |

## Vitest

| ID | Archivo | Caso |
| --- | --- | --- |
| FE-VITEST-001 | `application/camera-service.test.js` | persiste en el repositorio y usa el ID de la cámara registrada |
| FE-VITEST-002 | `application/camera-service.test.js` | mantiene la cámara registrada por el backend aunque inferencia no esté disponible |
| FE-VITEST-003 | `application/camera-service.test.js` | recalcula source_id una vez cuando otra sesión registra la cámara primero |
| FE-VITEST-004 | `application/camera-service.test.js` | start informa cuando la cámara no existe |
| FE-VITEST-005 | `application/camera-service.test.js` | actualiza nombre y fuente a través del registro remoto |
| FE-VITEST-006 | `application/camera-service.test.js` | detiene y reinicia una cámara activa al editarla |
| FE-VITEST-007 | `application/camera-service.test.js` | remove no llama al backend cuando la cámara no existe |
| FE-VITEST-008 | `application/monitoring-service.test.js` | devuelve estado saludable cuando todavía no existen cámaras |
| FE-VITEST-009 | `application/monitoring-service.test.js` | filtra detecciones anteriores al registro de la cámara |
| FE-VITEST-010 | `application/monitoring-service.test.js` | informa indisponibilidad cuando falla health |
| FE-VITEST-011 | `application/monitoring-service.test.js` | consulta salud, alertas y todas las fuentes una vez por ciclo |
| FE-VITEST-012 | `application/pagination-services.test.js` | alertas normaliza límites y filtros antes de consultar la API |
| FE-VITEST-013 | `application/pagination-services.test.js` | alertas transmite clase al backend junto a cámara y estado |
| FE-VITEST-014 | `application/pagination-services.test.js` | detecciones evita NaN y trunca valores decimales |
| FE-VITEST-015 | `application/pagination-services.test.js` | detecciones transmite filtros y conserva paginación en el backend |
| FE-VITEST-016 | `application/pagination-services.test.js` | detecciones usa el total enviado en la cabecera sin cambiar la lista |
| FE-VITEST-017 | `application/pagination-services.test.js` | resumen diario solicita el endpoint de agregados |
| FE-VITEST-018 | `application/pagination-services.test.js` | detecciones descarta fechas inválidas y respeta el total del formato legado |
| FE-VITEST-019 | `application/pagination-services.test.js` | detecciones admite objetos sin filas y usa la cabecera cuando falta el total del cuerpo |
| FE-VITEST-020 | `application/service-log-service.test.js` | construye filtros y normaliza una respuesta con items |
| FE-VITEST-021 | `application/service-log-service.test.js` | acepta una lista directa de logs |
| FE-VITEST-022 | `domain/camera-rules.test.js` | obtiene el número desde identificadores camera y camara |
| FE-VITEST-023 | `domain/camera-rules.test.js` | selecciona el primer número disponible |
| FE-VITEST-024 | `domain/camera-rules.test.js` | permite reutilizar el número de una cámara deshabilitada |
| FE-VITEST-025 | `presentation/source-status-labels.test.js` | el sondeo de monitoreo se ejecuta cada tres segundos |
| FE-VITEST-026 | `presentation/source-status-labels.test.js` | distingue fuente activa, sin señal, estados de worker y datos vencidos |
| FE-VITEST-027 | `application/camera-failures.test.js` | espera los dos ciclos del worker con el temporizador predeterminado antes de reactivar |
| FE-VITEST-028 | `application/camera-failures.test.js` | propaga un fallo de registro que no es conflicto y no inicia inferencia |
| FE-VITEST-029 | `application/camera-failures.test.js` | retiene el error original al restaurar la fuente activa (true) |
| FE-VITEST-030 | `application/camera-failures.test.js` | retiene el error original al restaurar la fuente activa (false) |
| FE-VITEST-031 | `application/camera-failures.test.js` | conserva una edición persistida si falla el reinicio posterior |
| FE-VITEST-032 | `application/camera-failures.test.js` | protege el inventario si no se pudo detener la cámara |
| FE-VITEST-033 | `application/dashboard.test.js` | compone el panel con la forma de workers y fuentes recibida |
| FE-VITEST-034 | `application/dashboard.test.js` | compone el panel con la forma de workers y fuentes recibida |
| FE-VITEST-035 | `application/dashboard.test.js` | compone el panel con la forma de workers y fuentes recibida |
| FE-VITEST-036 | `application/dashboard.test.js` | diferencia una caída de salud de un fallo parcial durante el sondeo |
| FE-VITEST-037 | `application/services.test.js` | normaliza y transmite filtros de alertas mediante su puerto HTTP |
| FE-VITEST-038 | `application/services.test.js` | conserva paginación y total recibido al consultar detecciones |
| FE-VITEST-039 | `application/services.test.js` | rechaza iniciar análisis de una cámara inexistente sin invocar infraestructura |
| FE-VITEST-040 | `domain/camera.test.js` | normaliza una URL de reproducción válida ( https://media.example/camera01/// ) |
| FE-VITEST-041 | `domain/camera.test.js` | normaliza una URL de reproducción válida () |
| FE-VITEST-042 | `domain/camera.test.js` | normaliza una URL de reproducción válida (null) |
| FE-VITEST-043 | `domain/camera.test.js` | clasifica protocolos para stream path (https://media.example/live/CAMERA_01/) |
| FE-VITEST-044 | `domain/camera.test.js` | clasifica protocolos para stream path (http://media.example/camera01) |
| FE-VITEST-045 | `domain/camera.test.js` | clasifica protocolos para stream path (rtsp://media.example/camera01) |
| FE-VITEST-046 | `domain/camera.test.js` | clasifica protocolos para stream path (no-es-url) |
| FE-VITEST-047 | `domain/camera.test.js` | extrae solamente identificadores permitidos (camara1) |
| FE-VITEST-048 | `domain/camera.test.js` | extrae solamente identificadores permitidos (camera12) |
| FE-VITEST-049 | `domain/camera.test.js` | extrae solamente identificadores permitidos (camara0) |
| FE-VITEST-050 | `domain/camera.test.js` | extrae solamente identificadores permitidos (entrada) |
| FE-VITEST-051 | `domain/camera.test.js` | extrae solamente identificadores permitidos () |
| FE-VITEST-052 | `domain/camera.test.js` | asigna el primer número ausente entre cámaras activas |
| FE-VITEST-053 | `infrastructure/camera-adapters.test.js` | normaliza el inventario remoto y aplica la política de cámaras deshabilitadas |
| FE-VITEST-054 | `infrastructure/camera-adapters.test.js` | adapta altas, cambios y bajas al contrato FastAPI y propaga fallos |
| FE-VITEST-055 | `infrastructure/camera-adapters.test.js` | migra el inventario legado, persiste cambios y conserva el error de un archivo corrupto |
| FE-VITEST-056 | `infrastructure/fastapi-http.test.js` | usa la clave de servicio cuando el consumidor interno carece de autorización |
| FE-VITEST-057 | `infrastructure/fastapi-http.test.js` | conserva el código HTTP si el servicio entrega una página de error no JSON |
| FE-VITEST-058 | `infrastructure/fastapi-http.test.js` | preserva cuerpo, cabeceras de paginación y autenticación de la solicitud |
| FE-VITEST-059 | `infrastructure/fastapi-http.test.js` | aplica la política de reintento ante timeout (true) |
| FE-VITEST-060 | `infrastructure/fastapi-http.test.js` | aplica la política de reintento ante timeout (false) |
| FE-VITEST-061 | `infrastructure/fastapi-http.test.js` | mantiene las credenciales de los servicios aisladas entre solicitudes concurrentes |
| FE-VITEST-062 | `presentation/alerts-view.test.ts` | muestra interrupciones y delega detalle, filtros y paginación |
| FE-VITEST-063 | `presentation/alerts-view.test.ts` | deshabilita actualizar mientras la consulta está en curso |
| FE-VITEST-064 | `presentation/alerts-view.test.ts` | muestra un estado vacío distinguible de un error de consulta |
| FE-VITEST-065 | `presentation/alerts-view.test.ts` | notifica el filtro seleccionado al contenedor, sin filtrar solo la página actual |
| FE-VITEST-066 | `presentation/alerts-view.test.ts` | presenta el mensaje de error suministrado por la ruta |
| FE-VITEST-067 | `presentation/clerk-client.test.js` | comparte una única carga e inicializa Clerk antes de solicitar el token |
| FE-VITEST-068 | `presentation/clerk-client.test.js` | reintenta la configuración después de un fallo de red y devuelve sesión vacía sin clave |
| FE-VITEST-069 | `presentation/clerk-client.test.js` | rechaza una clave mal formada antes de insertar scripts externos |
| FE-VITEST-070 | `presentation/dialog-and-icons.test.ts` | representa la disponibilidad de evidencia {"loading":true} |
| FE-VITEST-071 | `presentation/dialog-and-icons.test.ts` | representa la disponibilidad de evidencia {"clip":{"status":"recording"}} |
| FE-VITEST-072 | `presentation/dialog-and-icons.test.ts` | representa la disponibilidad de evidencia {"clip":{"status":"partial"}} |
| FE-VITEST-073 | `presentation/dialog-and-icons.test.ts` | representa la disponibilidad de evidencia {"clip":{"status":"partial","url":"/evidence.mp4"}} |
| FE-VITEST-074 | `presentation/dialog-and-icons.test.ts` | representa la disponibilidad de evidencia {"clip":{"status":"ready"},"error":"503"} |
| FE-VITEST-075 | `presentation/dialog-and-icons.test.ts` | representa la disponibilidad de evidencia {"clip":{"status":"ready","url":"/evidence.mp4"}} |
| FE-VITEST-076 | `presentation/dialog-and-icons.test.ts` | muestra metadatos de interrupción y conserva el foco dentro del diálogo |
| FE-VITEST-077 | `presentation/dialog-and-icons.test.ts` | mantiene distinguibles las seis secciones y oculta sus iconos decorativos a lectores de pantalla |
| FE-VITEST-078 | `presentation/endpoints.test.js` | POST camera aplica su respuesta de validación frente a JSON mal formado |
| FE-VITEST-079 | `presentation/endpoints.test.js` | PUT camera aplica su respuesta de validación frente a JSON mal formado |
| FE-VITEST-080 | `presentation/endpoints.test.js` | POST camera/start aplica su respuesta de validación frente a JSON mal formado |
| FE-VITEST-081 | `presentation/endpoints.test.js` | POST auth/invitations aplica su respuesta de validación frente a JSON mal formado |
| FE-VITEST-082 | `presentation/endpoints.test.js` | PATCH users/[id]/role aplica su respuesta de validación frente a JSON mal formado |
| FE-VITEST-083 | `presentation/endpoints.test.js` | PATCH users/[id]/status aplica su respuesta de validación frente a JSON mal formado |
| FE-VITEST-084 | `presentation/endpoints.test.js` | GET alerts usa solo los parámetros predeterminados al omitir filtros |
| FE-VITEST-085 | `presentation/endpoints.test.js` | GET detections usa solo los parámetros predeterminados al omitir filtros |
| FE-VITEST-086 | `presentation/endpoints.test.js` | GET service-logs usa solo los parámetros predeterminados al omitir filtros |
| FE-VITEST-087 | `presentation/endpoints.test.js` | GET detections/summary usa solo los parámetros predeterminados al omitir filtros |
| FE-VITEST-088 | `presentation/endpoints.test.js` | GET users usa solo los parámetros predeterminados al omitir filtros |
| FE-VITEST-089 | `presentation/endpoints.test.js` | GET alerts requiere una sesión antes de consultar FastAPI |
| FE-VITEST-090 | `presentation/endpoints.test.js` | GET alerts/[id] requiere una sesión antes de consultar FastAPI |
| FE-VITEST-091 | `presentation/endpoints.test.js` | GET alerts/[id]/clip requiere una sesión antes de consultar FastAPI |
| FE-VITEST-092 | `presentation/endpoints.test.js` | POST auth/invitations requiere una sesión antes de consultar FastAPI |
| FE-VITEST-093 | `presentation/endpoints.test.js` | GET auth/me requiere una sesión antes de consultar FastAPI |
| FE-VITEST-094 | `presentation/endpoints.test.js` | GET camera requiere una sesión antes de consultar FastAPI |
| FE-VITEST-095 | `presentation/endpoints.test.js` | POST camera requiere una sesión antes de consultar FastAPI |
| FE-VITEST-096 | `presentation/endpoints.test.js` | PUT camera requiere una sesión antes de consultar FastAPI |
| FE-VITEST-097 | `presentation/endpoints.test.js` | DELETE camera requiere una sesión antes de consultar FastAPI |
| FE-VITEST-098 | `presentation/endpoints.test.js` | POST camera/start requiere una sesión antes de consultar FastAPI |
| FE-VITEST-099 | `presentation/endpoints.test.js` | GET detections requiere una sesión antes de consultar FastAPI |
| FE-VITEST-100 | `presentation/endpoints.test.js` | GET detections/summary requiere una sesión antes de consultar FastAPI |
| FE-VITEST-101 | `presentation/endpoints.test.js` | GET inference requiere una sesión antes de consultar FastAPI |
| FE-VITEST-102 | `presentation/endpoints.test.js` | GET monitoring requiere una sesión antes de consultar FastAPI |
| FE-VITEST-103 | `presentation/endpoints.test.js` | GET service-logs requiere una sesión antes de consultar FastAPI |
| FE-VITEST-104 | `presentation/endpoints.test.js` | GET users requiere una sesión antes de consultar FastAPI |
| FE-VITEST-105 | `presentation/endpoints.test.js` | PATCH users/[id]/role requiere una sesión antes de consultar FastAPI |
| FE-VITEST-106 | `presentation/endpoints.test.js` | PATCH users/[id]/status requiere una sesión antes de consultar FastAPI |
| FE-VITEST-107 | `presentation/endpoints.test.js` | publica únicamente la clave publicable |
| FE-VITEST-108 | `presentation/endpoints.test.js` | GET alerts conserva filtros y traduce fallos de FastAPI |
| FE-VITEST-109 | `presentation/endpoints.test.js` | GET alerts/[id] conserva filtros y traduce fallos de FastAPI |
| FE-VITEST-110 | `presentation/endpoints.test.js` | GET alerts/[id]/clip conserva filtros y traduce fallos de FastAPI |
| FE-VITEST-111 | `presentation/endpoints.test.js` | GET detections conserva filtros y traduce fallos de FastAPI |
| FE-VITEST-112 | `presentation/endpoints.test.js` | GET detections/summary conserva filtros y traduce fallos de FastAPI |
| FE-VITEST-113 | `presentation/endpoints.test.js` | GET service-logs conserva filtros y traduce fallos de FastAPI |
| FE-VITEST-114 | `presentation/endpoints.test.js` | GET users conserva filtros y traduce fallos de FastAPI |
| FE-VITEST-115 | `presentation/endpoints.test.js` | GET auth/me conserva filtros y traduce fallos de FastAPI |
| FE-VITEST-116 | `presentation/endpoints.test.js` | GET auth/me convierte un error de transporte en 502 |
| FE-VITEST-117 | `presentation/endpoints.test.js` | GET users convierte un error de transporte en 502 |
| FE-VITEST-118 | `presentation/endpoints.test.js` | PATCH users/[id]/role convierte un error de transporte en 502 |
| FE-VITEST-119 | `presentation/endpoints.test.js` | PATCH users/[id]/status convierte un error de transporte en 502 |
| FE-VITEST-120 | `presentation/endpoints.test.js` | POST auth/invitations convierte un error de transporte en 502 |
| FE-VITEST-121 | `presentation/endpoints.test.js` | POST auth/invitations valida el cuerpo y conserva el rechazo del servicio |
| FE-VITEST-122 | `presentation/endpoints.test.js` | PATCH users/[id]/role valida el cuerpo y conserva el rechazo del servicio |
| FE-VITEST-123 | `presentation/endpoints.test.js` | PATCH users/[id]/status valida el cuerpo y conserva el rechazo del servicio |
| FE-VITEST-124 | `presentation/endpoints.test.js` | impide editar con un nombre vacío o una ruta incompatible antes de contactar con FastAPI |
| FE-VITEST-125 | `presentation/endpoints.test.js` | recibe una invitación de administrador y rechaza un nombre que solo tiene espacios |
| FE-VITEST-126 | `presentation/endpoints.test.js` | GET camera traduce fallos sin inventar un resultado exitoso |
| FE-VITEST-127 | `presentation/endpoints.test.js` | PUT camera traduce fallos sin inventar un resultado exitoso |
| FE-VITEST-128 | `presentation/endpoints.test.js` | DELETE camera traduce fallos sin inventar un resultado exitoso |
| FE-VITEST-129 | `presentation/endpoints.test.js` | conserva la cámara cuando el análisis no se puede detener |
| FE-VITEST-130 | `presentation/endpoints.test.js` | propaga el conflicto del segundo intento de alta sin iniciar el análisis |
| FE-VITEST-131 | `presentation/endpoints.test.js` | devuelve indisponibilidad al intentar iniciar una cámara existente |
| FE-VITEST-132 | `presentation/endpoints.test.js` | conecta inventario, alta, edición, arranque y baja con sus contratos |
| FE-VITEST-133 | `presentation/endpoints.test.js` | GET monitoring distingue datos frescos de indisponibilidad |
| FE-VITEST-134 | `presentation/endpoints.test.js` | GET inference distingue datos frescos de indisponibilidad |
| FE-VITEST-141 | `presentation/pages.test.ts` | reintenta errores transitorios de perfil y permite recuperar la sesión manualmente |
| FE-VITEST-142 | `presentation/pages.test.ts` | cierra la sesión cuando el perfil devuelve 401 y no carga datos del panel |
| FE-VITEST-143 | `presentation/pages.test.ts` | informa el fallo de invitación, conserva el formulario y restaura el botón |
| FE-VITEST-144 | `presentation/pages.test.ts` | mantiene oculto el formulario de usuarios si falla la consulta del perfil |
| FE-VITEST-145 | `presentation/pages.test.ts` | recarga detecciones si la caché está caducada |
| FE-VITEST-146 | `presentation/pages.test.ts` | recarga detecciones si la caché está corrupta |
| FE-VITEST-147 | `presentation/pages.test.ts` | mantiene operativa la consulta cuando el navegador impide guardar la caché |
| FE-VITEST-148 | `presentation/pages.test.ts` | cierra el formulario con Escape y devuelve el foco a la acción que lo abrió |
| FE-VITEST-149 | `presentation/pages.test.ts` | previene registros duplicados e inseguros y conserva campos ante un fallo del servidor |
| FE-VITEST-150 | `presentation/pages.test.ts` | registra la cámara aunque el análisis no arranque y permite reintentar |
| FE-VITEST-151 | `presentation/pages.test.ts` | distingue carga, vacío y fallo de detecciones y transmite filtros |
| FE-VITEST-152 | `presentation/pages.test.ts` | consulta alertas, abre evidencias y muestra un clip parcial |
| FE-VITEST-153 | `presentation/pages.test.ts` | reutiliza la consulta de alertas al volver y permite ignorar la caché al actualizar |
| FE-VITEST-154 | `presentation/pages.test.ts` | permite editar la misma transmisión y muestra el fallo de reinicio sin deshacer la edición |
| FE-VITEST-155 | `presentation/pages.test.ts` | persiste el contraste reforzado y restaura la preferencia al montar de nuevo |
| FE-VITEST-156 | `presentation/pages.test.ts` | pagina fuentes y permite ocultar y recuperar el reproductor de la cámara seleccionada |
| FE-VITEST-157 | `presentation/pages.test.ts` | distingue el cierre de un incidente de un receptor conectado sin fotogramas |
| FE-VITEST-158 | `presentation/pages.test.ts` | permite filtrar alertas por cámara y clase, paginar y mostrar el fallo de la consulta |
| FE-VITEST-159 | `presentation/pages.test.ts` | mantiene la cámara si el borrado falla y permite descartar el aviso |
| FE-VITEST-160 | `presentation/pages.test.ts` | restablece tamaño de texto, espaciado y ayudas de lectura |
| FE-VITEST-161 | `presentation/pages.test.ts` | respeta la cancelación del borrado y elimina la fuente tras confirmación y éxito |
| FE-VITEST-162 | `presentation/pages.test.ts` | resume incidencias por clase y hora y abre los eventos desde una alerta prioritaria |
| FE-VITEST-163 | `presentation/pages.test.ts` | actualiza el estado de la cámara al sondear y se recupera después de una caída |
| FE-VITEST-164 | `presentation/pages.test.ts` | mantiene el evento visible cuando la consulta del clip falla |
| FE-VITEST-165 | `presentation/pages.test.ts` | pagina el historial técnico, mantiene sus métricas y vuelve al inicio al buscar por sesión |
| FE-VITEST-166 | `presentation/pages.test.ts` | usa el total del servidor y vuelve a la página anterior conservando el resultado |
| FE-VITEST-167 | `presentation/pages.test.ts` | filtra registros por nivel y cámara y recupera la lista tras un error |
| FE-VITEST-168 | `presentation/pages.test.ts` | monta el ingreso por invitación y desmonta el widget al salir |
| FE-VITEST-169 | `presentation/pages.test.ts` | muestra un error de Clerk en el ingreso |
| FE-VITEST-170 | `presentation/pages.test.ts` | rechaza una invitación sin ticket antes de cargar el SDK |
| FE-VITEST-171 | `presentation/pages.test.ts` | monta y limpia el alta cuando la URL contiene un ticket |
| FE-VITEST-172 | `presentation/pages.test.ts` | impide que un operador vea el formulario o consulte el inventario de usuarios |
| FE-VITEST-173 | `presentation/pages.test.ts` | envía la invitación del administrador y actualiza el inventario |
| FE-VITEST-174 | `presentation/pages.test.ts` | mantiene el panel bloqueado si no existe configuración de acceso |
| FE-VITEST-175 | `presentation/pages.test.ts` | permite cerrar la sesión desde el bloqueo de una cuenta rechazada |
| FE-VITEST-176 | `presentation/pages.test.ts` | muestra las acciones de inventario permitidas al rol admin |
| FE-VITEST-177 | `presentation/pages.test.ts` | muestra las acciones de inventario permitidas al rol operator |
| FE-VITEST-178 | `presentation/server-contracts.test.js` | aplica encabezados y controla caché según la ruta /api/auth/me |
| FE-VITEST-179 | `presentation/server-contracts.test.js` | aplica encabezados y controla caché según la ruta /sign-in |
| FE-VITEST-180 | `presentation/server-contracts.test.js` | corta la consulta de perfil sin sesión antes de contactar al puerto HTTP |
| FE-VITEST-181 | `presentation/server-contracts.test.js` | integra el controlador con el adaptador HTTP para una respuesta 200 |
| FE-VITEST-182 | `presentation/server-contracts.test.js` | integra el controlador con el adaptador HTTP para una respuesta 403 |
| FE-VITEST-183 | `presentation/server-contracts.test.js` | integra el controlador con el adaptador HTTP para una respuesta 422 |
| FE-VITEST-184 | `presentation/source-status.test.js` | identifica una fuente en análisis con frames recientes |
| FE-VITEST-185 | `presentation/source-status.test.js` | no presenta señal cuando el estado está vencido |
