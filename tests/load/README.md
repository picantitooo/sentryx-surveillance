# Prueba de carga con Locust — API de SentriX (13-11)

## Qué se midió

Usuarios simultáneos del panel consultando la API desplegada (`sentrix-api`, Render, plan gratis), **solo lectura**.
Cada usuario simulado espera entre 1 y 3 s y consulta, con estos pesos: `/sources` 4, `/detections?limit=100` 4,
`/alerts` 3, `/detections/summary` 2, `/cameras` 2, `/alerts/{id}` 1, `/alerts/{id}/clip` 1, `/health` 1.

- Rampa: 10, 25, 50 y 100 usuarios, 2 min cada etapa (8 min en total).
- Generador de carga: un equipo local en Trujillo (la latencia de red hasta Render, ~140 ms, está incluida).
- Acceso con la clave interna (`X-API-Key`). La ruta con sesión de Clerk (verificar firma + buscar el perfil) no se midió.
- Percentiles exactos, calculados del registro por solicitud (`results/api_sola_raw.csv`), no los aproximados de Locust.

## Resultado 1: API sola (sin workers procesando)

| Usuarios | Solicitudes | Sol./s | p50 (ms) | p95 (ms) | p99 (ms) | Máx (ms) | Errores |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 522 | 4,4 | 151 | 184 | 258 | 440 | 0 |
| 25 | 1.355 | 11,4 | 150 | 176 | 257 | 360 | 0 |
| 50 | 2.678 | 22,4 | 153 | 258 | 1.850 | 3.279 | 0 |
| 100 | 2.269 | 18,7 | 3.092 | 5.240 | 6.175 | 7.911 | 0 |

Total: 6.824 solicitudes, 0 errores.

- Hasta 50 usuarios la API responde casi igual que sin carga: el p50 (~150 ms) es prácticamente la latencia de red.
- Con 50 usuarios aparece la primera cola (p99 1,85 s).
- Con 100 usuarios se satura: el caudal ya no sube (18,7 sol./s, menos que con 50) y el p50 pasa a 3,1 s. No hubo
  errores ni cortes: las solicitudes esperan, no fallan.
- Techo observado: ~22 solicitudes por segundo.
- `/health`, que no consulta la base, también sube a 2,4 s con 100 usuarios. Eso apunta a que el límite es la
  instancia de Render (CPU / hilos del servidor) y no Neon. Es una inferencia: no se midió CPU en Render.

Detalle por ruta: `uv run --no-project python resumir.py results/api_sola_raw.csv`. Informe de Locust: `results/api_sola.html`.

## Resultado 2: sistema completo (worker procesando 4 cámaras, 14-11)

Misma rampa, con el sistema trabajando a la vez: 4 videos 720p30 en bucle en un MediaMTX local, un worker local
(capacidad 8, clips desactivados) y el servidor de inferencia en la GPU (híbrido, VideoMAE FP16). Las 4 cámaras se
registraron en la base de operación como `locust_cam1..4` y se borraron al terminar. 2 min sin carga antes de la rampa.

| Usuarios | Solicitudes | Sol./s | p50 (ms) | p95 (ms) | p99 (ms) | Máx (ms) | Errores |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 10 | 532 | 4,4 | 156 | 211 | 262 | 387 | 0 |
| 25 | 1.361 | 11,4 | 154 | 223 | 369 | 1.031 | 0 |
| 50 | 2.665 | 22,3 | 164 | 406 | 1.302 | 3.376 | 0 |
| 100 | 1.589 | 13,3 | 4.266 | 11.681 | 13.093 | 15.037 | 0 |

Total: 6.147 solicitudes, 0 errores.

### Efecto de los usuarios sobre el worker

Muestreo de `GET /sources` cada 10 s (`results/completo_muestreo.csv`, `analizar_muestreo.py`):

| Etapa | Cámaras recibiendo | Ventanas/s por cámara | Frames/s por cámara | Respuesta de `/sources` (s) |
| --- | ---: | ---: | ---: | ---: |
| Sin carga | 4 | 1,83–1,84 | 29,5 | 0,21 |
| 10 usuarios | 4 | 1,84–1,86 | 29,6 | 0,20 |
| 25 usuarios | 4 | 1,84–1,86 | 29,7 | 0,19 |
| 50 usuarios | 4 | 1,83–1,87 | 29,7 | 0,33 |
| 100 usuarios | 4 | 1,79–1,96 | 28,6–31,1 | 9,13 |

- **El análisis de video no se afecta por la carga de usuarios.** El worker mantuvo ~1,84 ventanas/s por cámara
  (una cada 16 frames a 30 fps = 1,875) en todas las etapas y las 4 cámaras siguieron en `receiving`. La dispersión
  con 100 usuarios es del muestreo (la respuesta tardaba ~9 s), no del worker.
- **Lo que se degrada es lo que ve el usuario.** Con la API saturada, el panel recibe el estado con segundos de
  atraso aunque el worker vaya al día.
- **El trabajo del worker sí le cuesta a la API cerca del límite:** con 50 usuarios el p95 pasó de 258 a 406 ms, y
  con 100 el caudal bajó de 18,7 a 13,3 sol./s y el p95 de 5,2 a 11,7 s. Hasta 25 usuarios la diferencia es mínima
  (p95 176 → 223 ms). Son una corrida por caso: la diferencia con 50 y 100 es clara, la de 10 y 25 puede ser ruido.
- GPU al final de la prueba: 63 % de uso, 3,6 GB de VRAM (incluye lo demás que usa el equipo).

### Observaciones

- El worker registró 1 error en toda la corrida: `ValueError: Apertura de evento inválida`
  (`AlertStore.open_event`, "Error procesando bloque"). No se investigó la causa; puede venir del video en bucle.
- La prueba dejó en la base de operación 1.359 detecciones y 29 alertas de `locust_cam1..4` (25 cerradas y 4
  interrumpidas al detener las fuentes). Se borraron el 14-11, y el 15-11 también sus filas de `inference_logs` y
  `source_control`: no queda nada de esas cámaras en la base.
- No se midió con workers en Azure ni con sesión de Clerk.

## Cómo repetir

```powershell
cd tests\load
$env:SENTRIX_ENV_FILE = '..\..\backend\.env'
$env:LOCUST_RAW = 'results\<nombre>_raw.csv'
uv run --no-project --with locust locust -f locustfile.py --headless --host https://api.sentrixsurveillance.tech --csv results\<nombre> --html results\<nombre>.html --only-summary
uv run --no-project python resumir.py results\<nombre>_raw.csv
```

`LOCUST_STAGES` (por defecto `10,25,50,100`) y `LOCUST_STAGE_SECONDS` (120) cambian la rampa.
