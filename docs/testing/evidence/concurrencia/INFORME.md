# Experimento de concurrencia y escalamiento horizontal — backend SentriX

**Fecha:** 30-10-2026 · **Responsable:** Valentino (backend y base de datos) · **Código probado:** fase 1 del
escalamiento (`archivo_local/prueba_escalamiento`, roles `all` / `api` / `worker`), sin cambios.

## 1. Objetivo
Responder con mediciones lo que pidió el docente el 28-10: si el backend escala horizontalmente al separar la
API de los procesos que infieren, cuántas cámaras soporta y cómo se recupera si un proceso se cae.

## 2. Entorno
| Elemento | Detalle |
|---|---|
| Máquina | PC de Valentino: AMD Ryzen 7 7435HS (8 núcleos / 16 hilos), 24 GB RAM, RTX 4060 Laptop 8 GB |
| Modelo | VideoMAE ONNX (`videomae_crime5_continuous`), CUDA, una ventana de 16 frames cada 64 (2,13 s a 30 fps) |
| Cámaras | 7 cámaras simuladas: MediaMTX 1.21.3 local + ffmpeg publicando en bucle por RTSP, H.264 1280×720 a 30 fps |
| Base de datos | Neon (AWS us-east-2), esquema temporal por escenario, borrado al terminar; las tablas de operación no se tocaron |
| Software | Python 3.14, onnxruntime-gpu 1.26, PyAV 17.1 |

## 3. Metodología
- Cada escenario: 15 s de línea base (solo cámaras), arranque de procesos, asignación de cámaras, 20 s de
  calentamiento y **3 minutos medidos**.
- **Latencia por ventana** = desde que llega el último frame muestreado de la ventana hasta que su detección
  queda guardada en Neon. Se descompone en espera en cola + inferencia (incluye preprocesar los 16 frames) +
  guardado. No incluye el sondeo del panel (0–3 s) ni el transporte RTSP.
- **Ventanas procesadas** frente a las esperadas (cámaras × segundos × 30 / 64). Las faltantes se descartaron
  porque la cola de 2 ventanas por cámara se llenó.
- Recursos cada 2 s: CPU y RAM por proceso (API de Windows), uso de GPU y VRAM total (`nvidia-smi`; Windows no
  informa la VRAM por proceso).
- La instrumentación (`exp_server.py`) envuelve el backend sin modificar su código.

| Escenario | Configuración |
|---|---|
| A1, A2, A4, A7 | Un proceso `all` (como hoy) con 1, 2, 4 y 7 cámaras |
| B4x2, B7x2 | API + 2 workers, 4 y 7 cámaras |
| B4x3, B7x3 | API + 3 workers, 4 y 7 cámaras |
| C6x3 | API + 3 workers, 6 cámaras; a los 90 s se termina de golpe el worker con más cámaras (equivalente a `kill -9`) |

## 4. Resultados

| Escenario | Cámaras | Procesos | Ventanas procesadas | Descartadas | Latencia p50 | Latencia p95 | Inferencia p50 | Guardado p50 | VRAM total* | RAM backend | Uso GPU |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | 1 | 1 all | 100 % | 0 | 0,73 s | 0,79 s | 356 ms | 344 ms | 3,5 GB | 1,1 GB | 12 % |
| A2 | 2 | 1 all | 100 % | 0 | 0,58 s | 0,65 s | 216 ms | 341 ms | 3,5 GB | 1,2 GB | 12 % |
| A4 | 4 | 1 all | 100 % | 0 | 0,56 s | 0,62 s | 189 ms | 348 ms | 5,6 GB | 1,6 GB | 16 % |
| **A7** | 7 | 1 all | **100 %** | 0 | 0,72 s | **2,84 s** | 187 ms | 349 ms | 6,6 GB | 2,4 GB | 23 % |
| **B4x2** | 4 | API + 2 | **100 %** | 0 | 0,58 s | 0,64 s | 214 ms | 341 ms | 7,0 GB | 2,7 GB | 14 % |
| B7x2 | 7 | API + 2 | 87 % | 81 | 4,17 s | 5,80 s | 1.258 ms | 344 ms | 7,5 GB | 7,4 GB | 40 % |
| B4x3 | 4 | API + 3 | 87 % | 50 | 3,96 s | 6,27 s | 1.019 ms | 341 ms | 7,6 GB | 11,9 GB | 46 % |
| **B7x3** | 7 | API + 3 | **49 %** | 300 | 6,32 s | **9,59 s** | 2.682 ms | 345 ms | 7,6 GB | 13,9 GB | 44 % |
| C6x3 | 6 | API + 3 → 2 | 88 % | 56 | 1,64 s | 5,96 s | 213 ms | 346 ms | 7,5 GB | 12,0 GB | 39 % |

\* VRAM usada en toda la GPU (de 8 GB); incluye 0,5–1,3 GB de otras aplicaciones, medidos en la línea base.
La CPU de la máquina nunca superó el 26 % de promedio, salvo en B7x3 (57 %).

![Latencia y ventanas procesadas](resultados/latencia_y_ventanas.png)

### Caída abrupta de un worker (C6x3)
| Medida | Resultado |
|---|---|
| Worker terminado | `w3`, con 2 cámaras (cam02, cam05) |
| Reasignación completa (otro worker ya recibiendo video) | **29,3 s** (lease de 15 s + ciclos de 2 s + reconexión RTSP) |
| Alertas abiertas de esas cámaras | 1, cerrada como `interrupted` / `worker_lost`; ningún dato quedó colgado |
| Latencia con 3 workers (antes de la caída) | p50 4,0 s · p95 6,3 s |
| Latencia con 2 workers y las mismas 6 cámaras (después) | **p50 0,57 s · p95 1,58 s** |

## 5. Análisis
1. **Con una sola GPU, agregar workers empeora el sistema.** Cada worker carga su propia copia de VideoMAE,
   así que la VRAM se llena (~7,5 de 8 GB). Desde ese punto la inferencia pasa de ~0,2 s a 1–2,7 s y se pierden
   hasta la mitad de las ventanas (B7x3). Lo más probable es que, con la VRAM llena, el controlador de Windows
   use memoria compartida del sistema; eso explicaría que la RAM de los workers suba a 7–14 GB. La prueba más
   clara es C6x3: al caer un worker, los otros dos atienden las mismas 6 cámaras **siete veces más rápido**.
2. **En este PC, el mejor resultado es un proceso o 2 workers con hasta 4 cámaras.** Un solo proceso aguanta
   7 cámaras sin perder ventanas, pero el p95 sube a 2,8 s porque las 7 cámaras se turnan para usar el único
   modelo (espera en cola de hasta 2,3 s).
3. **El guardado no es el cuello de botella.** Se mantiene en ~345 ms con 1 o 7 cámaras: depende de la
   distancia a Neon, no de la carga. Publicar el resultado antes de guardarlo (pendiente 5) quitaría esos
   ~0,35 s de la latencia que ve el panel.
4. **La coordinación de la fase 1 funciona con carga real:** reparto equilibrado (2/1/1, 3/4, 2/3/2),
   reasignación en ~29 s y alertas interrumpidas correctamente. Escalar con workers sí tiene sentido cuando
   **cada worker tiene su propia GPU o máquina**.
5. Con 1 cámara la inferencia es más lenta (356 ms) que con 4 (189 ms): con poca carga la GPU baja su
   frecuencia para ahorrar energía.

## 6. Hallazgo adicional: falla al arrancar con una base vacía
En el primer intento de B4x2, la API se cayó al iniciar (`Registro de camaras no disponible`). Al repetirlo
funcionó. Fue un fallo **ocasional**: ocurrió en 1 de 7 arranques distribuidos y solo puede darse con dos
condiciones a la vez, un esquema vacío (la tabla `cameras` aún no existe) y varios procesos arrancando al mismo
tiempo. En la base de operación la tabla ya existe y con un solo proceso `all` no hay competencia, así que no
afectaba al uso normal; sí afectaría al desplegar API y workers contra una base nueva.

El backend oculta la excepción original, así que la causa **se dedujo del código**: `CameraStore.connect()`
ejecuta `CREATE TABLE IF NOT EXISTS cameras` en **cada conexión** y sin el candado `pg_advisory_xact_lock` que
sí usan las demás tablas, y el fallo ocurrió justo al crear esa tabla. Si varios procesos arrancan a la vez
contra un esquema nuevo, pueden competir por crearla y uno falla. Además, y esto sí ocurría siempre, cada
operación con cámaras hacía un viaje extra a Neon. **Corregido el 30-10 en `prueba_escalamiento`:** el esquema se crea una
sola vez por proceso y con el mismo candado que `DetectionStore`. Se agregaron dos pruebas de regresión, una
de ellas con 6 hilos guardando cámaras a la vez contra un esquema vacío de PostgreSQL. Suite: 86/86. Como el
fallo es una condición de carrera, no se reprodujo a voluntad con el código anterior; las pruebas confirman que
el arranque concurrente funciona con la corrección.

## 7. Conclusiones
- La separación por roles (API / worker) es correcta y tolera caídas. Para que escale en la misma GPU hay que
  **separar la inferencia en un servidor propio con un único modelo cargado** (fase 2), al que los workers
  envíen las ventanas, idealmente agrupadas en lotes. Así la VRAM no crece con la cantidad de workers.
- Con la arquitectura actual en este PC, la capacidad práctica es **4 cámaras con p95 < 0,7 s** o **7 cámaras
  con p95 ≈ 2,8 s**, sin perder ventanas.

## 8. Limitaciones
- Todo corre en una máquina: los workers comparten CPU y GPU. No se probó un worker por máquina.
- Una sola repetición de 3 minutos por escenario.
- Los videos de prueba son de 320×240 y se escalaron a 720p. La carga de decodificar es realista, pero las
  clases detectadas no se evaluaron.
- Windows no informa la VRAM por proceso. Que el controlador use memoria compartida es una inferencia a partir
  de la VRAM total, la RAM y los tiempos.

## 9. Próximos pasos
1. Fase 2: servidor de inferencia compartido (un modelo, cola y lotes) y repetir B7x3 para comparar.
2. Publicar el resultado antes de guardarlo (−0,35 s).
3. Evaluar servicios cloud: desplegar la API, los workers y la inferencia en la nube (por ejemplo, una
   instancia con GPU cerca de Neon, en us-east). Así se podría repetir el escenario B con un worker por máquina
   y medir el escalamiento horizontal real, sin depender de una sola GPU local.

## Reproducción
```powershell
cd archivo_local\experimento_concurrencia
.\preparar_videos.ps1                 # una vez: videos/cam01..cam07.mp4
.\camaras.ps1 -Cantidad 7             # MediaMTX + 7 cámaras en bucle
.\serie.ps1                           # 9 escenarios, ~45 min; usa la URL de entrega_backend\backend\.env
..\..\entrega_backend\.venv\Scripts\python.exe analizar.py   # resultados\resumen.md y latencia_y_ventanas.svg
.\camaras.ps1 -Detener
```
Datos crudos por escenario en `resultados/<escenario>/`: `ventanas_*.csv`, `eventos_*.csv`,
`recursos.csv`, `gpu.csv`, `meta.json` y logs de cada proceso.
