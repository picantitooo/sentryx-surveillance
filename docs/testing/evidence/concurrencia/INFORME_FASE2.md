# Fase 2 del escalamiento: servidor de inferencia compartido

**Fechas:** 30 y 31-10-2026 · **Responsable:** Valentino (backend y base de datos) · **Código:**
`archivo_local/prueba_inferencia` (copia del repo con la fase 1 incluida).

## Resumen
| Punto | Resultado principal |
|---|---|
| 1. Servidor de inferencia compartido | Con 3 workers y 7 cámaras: ventanas procesadas 49 % → **100 %**, VRAM 7,6 → **3,2 GB** |
| 2. Caída de un worker | Sus cámaras pasan a otro en **31 s**; el resto no se altera |
| 3. Caída del servidor de inferencia | 23 s sin detecciones; los workers **retoman solos** en ≤ 1,2 s |
| 4. Espera en cola | Causa: bloqueo de la tabla `alerts`. Corregido: p95 1,61 → **0,62 s** |
| 5. Modelo con lote variable | Correcto, pero **no acelera** en esta GPU |
| 6. VideoMAE en FP16 | Mismas decisiones; con la corrección, p95 **0,58 s** y ~1 GB menos de VRAM |

**Entorno común a todas las pruebas:** PC de Valentino (Ryzen 7 7435HS, 24 GB de RAM, RTX 4060 Laptop de
8 GB), 7 cámaras simuladas con MediaMTX y ffmpeg (720p a 30 fps), Neon en un esquema temporal que se borra
al terminar, y 3 minutos medidos por escenario. La latencia se mide desde que llega el último frame de una
ventana hasta que su detección queda guardada en Neon.

---

## 1. Servidor de inferencia compartido

**Objetivo.** El primer experimento mostró que, con una sola GPU, cada worker carga su propia copia de
VideoMAE y llena la VRAM: con 3 workers y 7 cámaras se perdía la mitad de las ventanas. Se busca separar la
**inferencia** del resto del backend, como sugirió el docente, y comprobar si así el sistema escala.

**Qué se hizo.**

| Antes (fase 1) | Ahora (fase 2) |
|---|---|
| Cada worker recibe video, infiere con su propio modelo y guarda | Los workers reciben video, recortan los frames y guardan; **la inferencia la hace un solo servidor** |
| N workers = N modelos en la GPU | N workers = **1 modelo** en la GPU |

![Arquitectura antes y después](resultados/graficos_fase2/1_arquitectura.png)

- **Nuevo rol `inference`:** un proceso con VideoMAE en la GPU, sin base de datos ni cámaras. Recibe los
  clips en `POST /infer`, protegido con la API key.
- **Workers con `SENTRIX_INFERENCE_URL`:** no cargan el modelo. Recortan los 16 frames a 224×224 en CPU y
  envían el clip (2,4 MB). El resultado es **idéntico** al del preprocesamiento original; una prueba
  automática lo comprueba.
- Suite de pruebas: 92/92.
- Se repitieron los escenarios del primer experimento: API con 2 o 3 workers, con 4 y 7 cámaras.

**Resultados.**

| Escenario | Ventanas procesadas | Latencia p50 | Latencia p95 | VRAM total* | RAM backend |
|---|---|---|---|---|---|
| 2 workers, 4 cámaras | 100 % → 100 % | 0,58 → 0,55 s | 0,64 → 0,67 s | 7,0 → **3,2 GB** | 2,7 → 2,0 GB |
| 2 workers, 7 cámaras | 87 % → **99 %** | 4,17 → **0,54 s** | 5,80 → **2,15 s** | 7,5 → **3,2 GB** | 7,4 → 2,3 GB |
| 3 workers, 4 cámaras | 87 % → **100 %** | 3,96 → **0,54 s** | 6,27 → **0,59 s** | 7,6 → **3,2 GB** | 11,9 → 2,1 GB |
| **3 workers, 7 cámaras** | **49 % → 100 %** | **6,32 → 0,54 s** | **9,59 → 1,83 s** | 7,6 → **3,2 GB** | 13,9 → 2,7 GB |

\* VRAM usada en toda la GPU (de 8 GB), incluida ~1 GB de otras aplicaciones.

En la fase 2 **no se descartó ninguna ventana** en ningún escenario (en la fase 1, hasta 300).

![VRAM por escenario](resultados/graficos_fase2/1b_vram_por_escenario.png)

![Fase 1 frente a fase 2](resultados/fase1_vs_fase2.png)

**Conclusión.** Con un solo modelo cargado, la VRAM queda fija en ~3,2 GB sin importar cuántos workers haya,
y agregar workers ya no empeora el sistema. Con 7 cámaras quedaba un p95 cercano a 2 s, que se explica y se
corrige en el punto 4. Además, los workers ya no necesitan GPU: solo el servidor de inferencia la usa.

---

## 2. Caída abrupta de un worker

**Objetivo.** Comprobar que el sistema sigue disponible si un worker se apaga de golpe, ahora con el servidor
de inferencia compartido.

**Qué se hizo.** 6 cámaras y 3 workers. A los 90 s se terminó de golpe el worker con más cámaras
(equivalente a `kill -9`) y se midió cuánto tardaban otros workers en tomarlas.

**Resultados.**

| Medida | Fase 1 | Fase 2 |
|---|---|---|
| Reasignación de sus cámaras | 29,3 s | 31,3 s |
| Alertas abiertas de esas cámaras | 1 cerrada como `worker_lost` | 2 cerradas como `worker_lost` |
| Latencia p50 / p95 antes de la caída | 4,0 / 6,3 s | **0,54 / 0,68 s** |
| Latencia p50 / p95 después de la caída | 0,57 / 1,58 s | **0,53 / 0,56 s** |
| Ventanas procesadas | 88 % | 96 %* |

\* El 4 % faltante corresponde a las 2 cámaras del worker caído durante los 31 s de la reasignación; no se
descartó ninguna ventana por saturación.

![Caída de un worker](resultados/graficos_fase2/2_caida_worker.png)

**Conclusión.** La caída de un worker se tolera: sus cámaras pasan a otro en ~31 s (el lease dura 15 s), las
alertas abiertas se cierran correctamente y la latencia de las demás cámaras no se altera.

---

## 3. Caída abrupta del servidor de inferencia

**Objetivo.** Con la fase 2 aparece un componente nuevo del que dependen todas las cámaras. Se busca saber
qué pasa si se cae y si el sistema se recupera solo.

**Qué se hizo.** 6 cámaras y 3 workers. A los 60 s se terminó de golpe el servidor de inferencia y se relanzó
20 s después.

**Resultados.**

| Medida | Resultado |
|---|---|
| Tiempo sin inferencia | **22,9 s** (20 s de espera + 2,1 s de arranque con los pesos en caché) |
| Workers | No se cayeron: siguieron recibiendo video y no hubo que reiniciarlos |
| Ventanas durante la caída | 42 fallaron con error de inferencia; ninguna cámara detectó en ese lapso |
| Alertas abiertas | 3, cerradas como `interrupted` / `processing_error`; ningún dato quedó colgado |
| Vuelta a inferir | **Automática**: cada cámara volvió entre 0 y 1,2 s después de que el servidor estuvo listo |
| Primeros 20 s después | Latencia p50 de 3,4 s y luego 2,0 s, mientras se procesan las ventanas atrasadas |
| Desde los 20 s | Normal: p50 0,53 s |
| Ventanas procesadas en total | 449 de 507 (89 %); las faltantes corresponden al tiempo sin servidor |

![Caída del servidor de inferencia](resultados/graficos_fase2/3_caida_servidor.png)

La segunda subida de latencia, hacia los 135 s, no tiene que ver con la caída: esta prueba se hizo antes de
la corrección del punto 4, y lo más probable es que sea la cola de alertas que ahí se describe.

**Conclusión.** El servidor de inferencia es un punto único de falla: mientras está caído, ninguna cámara
detecta. Pero el sistema se recupera solo, sin intervención y sin perder datos. Si el servidor se reinicia
automáticamente, la interrupción se reduce a su tiempo de arranque (~2 s).

---

## 4. Espera en cola: causa y corrección

**Objetivo.** En el punto 1, con 7 cámaras, el p95 quedaba cerca de 2 s porque algunas ventanas esperaban
hasta 1,3 s en cola. Se busca la causa y corregirla.

**Qué se hizo.** Primero se descartó la GPU: trabajaba solo al ~20 %, y ni el lote variable (punto 5) ni FP16
(punto 6) reducían la espera. Luego se cruzó la espera de cada ventana con la cantidad de cámaras que tenían
una alerta activa en ese momento.

| Cámaras con alerta a la vez | Espera en cola (p95) | Inferencia + guardado de la detección (p50) |
|---|---|---|
| 2–3 | 17–107 ms | ~500 ms |
| 4 | 446 ms | ~504 ms |
| 5 | 956 ms | ~503 ms |
| 6 | 1.282 ms | ~505 ms |

**Causa.** Mientras una alerta estaba activa, **cada ventana** llamaba a `AlertStore.apply`, que bloquea las
tablas `alerts` y `closed_alert_sessions` en modo exclusivo **para todas las cámaras** y hace varios viajes a
Neon (~500 ms), aunque la alerta no cambiara. Con 6 alertas activas se pedían ~3 s de bloqueo cada 2,13 s:
más de lo disponible, así que se formaba fila.

**Corrección.** La base se toca solo cuando la alerta **se abre o se cierra**. En las ventanas intermedias se
usa la fila guardada al abrirla, y cualquier interrupción (corte de video, ventana perdida, error) la olvida.
Se agregó una prueba de regresión.

**Resultados** (7 cámaras, 3 workers, mismas condiciones):

| | Antes | Con la corrección |
|---|---|---|
| Latencia p95 | 1,61 s | **0,62 s** |
| Latencia máxima | 2,37 s | **1,31 s** |
| Espera en cola (p95) | 1.098 ms | **25 ms** |
| Ventanas procesadas | 100 % | 100 % |
| Alertas abiertas / cerradas | 21 / 21 | 23 / 23 |

![Espera en cola y corrección](resultados/graficos_fase2/4_cola_alertas.png)

**Conclusión.** El límite no estaba en la GPU sino en la base de datos. Con la corrección, la cola
prácticamente desaparece. La corrección también beneficia al backend actual (un proceso con varias cámaras) y
ya está en el repo (commit `dbc0c51`, suite 87/87).

---

## 5. Modelo con lote variable

**Objetivo.** Comprobar si inferir varias cámaras en una sola pasada (en lote) acelera el servidor de
inferencia.

**Qué se hizo.** Piero exportó VideoMAE con el tamaño de lote variable, desde el mismo checkpoint. Se verificó
en la RTX 4060 que diera los mismos resultados y se midió el tiempo con lotes de 1 a 7 clips.

**Resultados.**

| Verificación | Resultado |
|---|---|
| Lote 1 frente al modelo actual (8 clips reales) | Misma clase en los 8; diferencia máxima de logits ≈ 0,001 |
| Cada fila de un lote de 8 frente a inferir ese clip solo | Misma clase; diferencia máxima de probabilidades ≈ 0,00002 |

| Lote | Tiempo | Por clip | VRAM total |
|---|---|---|---|
| 1 | 59 ms | 59 ms | 1,5 GB |
| 2 | 117 ms | 59 ms | 2,6 GB |
| 4 | 253 ms | 63 ms | 4,7 GB |
| 6 | 1.160 ms | 193 ms | 7,8 GB (llena) |
| 7 | 9.366 ms | 1.338 ms | 7,8 GB (llena) |

![Lote variable](resultados/graficos_fase2/5_lote_variable.png)

**Conclusión.** El modelo es correcto, pero **en esta GPU agrupar no acelera**: la RTX 4060 ya está al máximo
con un solo clip, y cada clip adicional del lote suma ~1 GB de VRAM, hasta llenarla con 6. El servidor se
mantiene con lote 1. El lote variable puede servir en una GPU más grande en la nube.

---

## 6. VideoMAE en precisión mixta FP16

**Objetivo.** Reducir el tiempo de inferencia y la VRAM ejecutando el modelo en media precisión (FP16) en lugar
de FP32, sin cambiar sus decisiones.

**Qué se hizo.** Se convirtió el modelo a FP16 y se comparó con FP32 en tres niveles: el modelo solo, los 7
videos de prueba completos y el servidor de inferencia con 7 cámaras.

La conversión directa a FP16 no sirve: devuelve `NaN` en 37 de 84 clips. La causa es el promedio final de los
1.568 tokens del video (`ReduceMean`), cuya suma supera el valor máximo de FP16 (65.504). Se dejó solo esa
operación en FP32; dejar otras en FP32 (normalización, sumas, multiplicaciones) no evitaba los `NaN` o hacía
el modelo más lento. El modelo convertido pesa 167 MB (antes 350 MB).

**Resultados: modelo solo** (84 clips reales de las 7 cámaras):

| | FP32 | FP16 mixto |
|---|---|---|
| Tiempo por clip (GPU) | 72 ms | **36,5 ms (1,97× más rápido)** |
| VRAM del modelo | ~1,3 GB | **~0,5 GB** |
| Misma clase | — | **84 de 84** |
| Decisiones de alerta EN-4 distintas | — | **0 de 84** (32 candidatos en FP32) |
| Diferencia de probabilidad | — | máxima 0,003; media 0,0002 |

**Resultados: 7 videos de prueba completos** (una ventana cada 64 frames y la política EN-4 del repo):

| Video | Ventanas | Misma clase | Alertas EN-4 (FP32 = FP16) | Clase del video |
|---|---|---|---|---|
| brazo | 50 | 50/50 | Agresión física desde 25,6 s | Agresión física |
| prueba10 | 68 | 68/68 | Robo 12,8–21,3 s y desde 38,4 s | Robo |
| prueba5 | 46 | 46/46 | Vandalismo 8,5–21,3 s y desde 38,4 s | Vandalismo |
| prueba8 | 30 | 30/30 | Vandalismo 32,0–46,9 s | Normal |
| prueba9 | 29 | 29/29 | Robo 23,5–49,1 s | Normal |
| prueba11 | 27 | 27/27 | Agresión física desde 25,6 s | Agresión física |
| prueba6 | 21 | 21/21 | Hurto 23,5–36,3 s | Normal |

271 de 271 ventanas con la misma clase, las mismas alertas (inicio, clase y cierre) y la misma clase por
video. Las probabilidades varían como máximo 0,005.

**Resultados: en el servidor** (7 cámaras, 3 workers, FP32 y FP16 en corridas seguidas):

| | FP32 sin corrección | FP16 sin corrección | FP32 con corrección | **FP16 con corrección** |
|---|---|---|---|---|
| Latencia p50 | 0,53 s | 0,56 s | 0,59 s | **0,50 s** |
| Latencia p95 | 1,61 s | 1,80 s | 0,62 s | **0,58 s** |
| Latencia máxima | 2,37 s | 2,65 s | 1,31 s | **1,02 s** |
| VRAM total | 2,95 GB | 1,95 GB | 3,02 GB | **1,93 GB** |
| Ventanas procesadas | 100 % | 100 % | 100 % | 100 % |

Una primera corrida de FP16 hecha durante una descarga se descartó, porque la red retrasaba el guardado.

![FP32 frente a FP16](resultados/graficos_fase2/6_fp16.png)

**Conclusión.** FP16 toma las mismas decisiones que FP32. Antes de la corrección del punto 4 no mejoraba la
latencia, porque la cola de alertas ocultaba la ganancia. Con la corrección, ahorra unos 60–90 ms por ventana y
~1 GB de VRAM. Es una corrida por modelo, así que la cifra exacta tiene margen, pero coincide con lo medido en
el modelo solo (72 → 36 ms).

---

## 7. Conclusiones generales
- Separar la inferencia resuelve el problema del primer experimento: el backend **escala horizontalmente en
  una sola GPU**, al menos hasta 7 cámaras y 3 workers, sin perder ventanas.
- **Configuración recomendada: servidor de inferencia con VideoMAE en FP16 y la corrección de alertas.** Con
  7 cámaras y 3 workers: p50 0,50 s, p95 0,58 s, 100 % de ventanas procesadas y 1,9 GB de VRAM.
- El sistema tolera la caída de un worker y se recupera solo de la caída del servidor de inferencia.
- Los workers pueden ir en máquinas sin GPU; solo el servidor de inferencia la necesita. Es la base para
  desplegar por separado API, workers e inferencia.

## 8. Limitaciones
- Todo corre en una sola máquina, con una repetición de 3 minutos por escenario.
- Hay un solo servidor de inferencia: si se cae, ninguna cámara detecta hasta que vuelva (punto 3).
- Cada clip ocupa 2,4 MB (unos 9 Mbps por cámara). Está pensado para red local o Tailscale; para enviarlo por
  internet convendría comprimirlo.

## 9. Próximos pasos
1. Pasar el servidor de inferencia al repo, con la opción de usar el modelo FP16.
2. Publicar el resultado antes de guardarlo (−0,34 s de latencia visible).
3. Reducir el impacto de una caída del servidor de inferencia: reinicio automático, un segundo servidor en
   otra GPU y descartar las ventanas atrasadas al volver.
4. Integrar el híbrido VadCLIP + VideoMAE en el servidor de inferencia (FP16 deja VRAM libre para sus modelos).
5. Evaluar servicios cloud para desplegar los roles por separado (workers en CPU y la inferencia en GPU).
