# Escalamiento horizontal real: workers en Azure con cámaras en AWS e inferencia en GPU

Fecha: 2026-11-08. Datos en `resultados/H1`, `H2`, `H3`, `H3-caida` y `H-alta`. Una corrida por escenario.

## Objetivo

Comprobar en varias máquinas reales lo que el PC no puede mostrar: repartir cámaras entre nodos, mantener la latencia al
aumentar nodos y cámaras, sobrevivir a la caída abrupta de un nodo y sumar un nodo en caliente. Responde la observación
del docente del 04-11 (*el PC mide escalamiento vertical*).

## Montaje

| Pieza | Dónde | Detalle |
|---|---|---|
| Cámaras + MediaMTX | AWS us-east-2 | Ruta `camera03` (1364×768), leída por todas las cámaras de la prueba |
| Workers | 1 a 3 VMs `Standard_B2as_v2` (2 vCPU, 8 GB), North Central US | Docker, sin límite de CPU, RAM 4 GB, creadas con Terraform |
| Servidor de inferencia | PC (RTX 4060), VideoMAE FP32, un proceso | Recibe los recortes por Tailscale, conexión directa, ~147 ms ida y vuelta |
| API (rol `api`) | PC | Coordinación por Neon |
| Base de datos | Esquema temporal de Neon | Se borró al terminar cada corrida; sin clips ni retención |

Cada escenario mide 240 s tras 20 s de calentamiento. La latencia va desde que se completa la ventana hasta que se guarda
la detección en Neon. Una ventana cada 2,13 s por cámara.

## Resultados

| Escenario | Fase | Nodos | Cámaras | Ventanas | Completadas | p50 (s) | p95 (s) | Máx (s) | Cola p95 (s) |
|---|---|---|---|---|---|---|---|---|---|
| H1 | | 1 | 4 | 451 | 100 % | 1,09 | 1,41 | 2,00 | 0,00 |
| H2 | | 2 | 8 | 897 | 100 % | 1,07 | 1,17 | 1,94 | 0,00 |
| H3 | | 3 | 12 | 1.352 | 100 % | 0,86 | 1,27 | 5,07 | 0,00 |
| H3-caida | antes de la caída | 3 | 12 | 675 | 100 % | 1,06 | 1,36 | 1,55 | 0,00 |
| H3-caida | tras matar `w3` | 2 | 12 | 642 | 95 % | 0,79 | 1,11 | 1,54 | 0,01 |
| H-alta | antes del alta | 2 | 8 | 450 | 100 % | 1,09 | 1,21 | 1,69 | 0,00 |
| H-alta | tras sumar `w3` | 3 | 12 | 639 | 95 % | 1,07 | 1,18 | 1,83 | 0,00 |

### Recursos por worker

| Escenario | Cámaras por nodo | CPU media (núcleos) | CPU p95 | RAM máx (MB) |
|---|---|---|---|---|
| H1, H2, H3 | 4 | 0,28–0,29 | 0,34–0,37 | 762–890 |
| H3-caida, `w1` y `w2` (media de toda la corrida) | 4 y luego 6 | 0,36 | 0,47–0,48 | 878–889 |

Cada worker envió ~1,09 GB en 240 s con 4 cámaras, igual al cálculo teórico (~2,4 MB por ventana y cámara).

### Cambios en caliente

| Evento | Cámaras afectadas | Recuperadas | Tiempo hasta la última |
|---|---|---|---|
| `docker kill` de `w3` | 4 | 4 | 26,6 s |
| Alta de `w3` (cámaras en espera) | 4 | 4 | 21,6 s, incluido el arranque del proceso |

El 95 % de esas fases es coherente con el hueco de la transición: las cámaras afectadas no producen ventanas hasta ser
retomadas. Las demás cámaras siguieron procesando sin interrupción.

## Conclusiones

1. **El escalamiento horizontal funciona en máquinas separadas.** Con el triple de nodos y cámaras se completó el 100 % de
   las ventanas, sin subir la latencia. El p95 se mantuvo entre 1,17 y 1,41 s.
2. **Reparto correcto.** Con capacidad 4, cada worker tomó exactamente sus 4 cámaras y todos consumieron igual.
3. **Disponibilidad.** Ante la caída abrupta de un nodo, los otros absorbieron sus cámaras en 26,6 s sin intervención. Es
   coherente con los ~25–30 s medidos en local, que dependen del TTL de 15 s del lease y la coordinación.
4. **Escalamiento dinámico.** Un nodo nuevo tomó las cámaras en espera en 21,6 s desde su arranque, sin tocar a los demás.
5. **Costo por cámara bajo.** Un worker usó ~0,07 núcleo por cámara y menos de 900 MB de RAM. Con 2 vCPU quedó muy holgado.
6. **El servidor de inferencia no se saturó con 12 cámaras** (cola p95 ~0 s), aunque sigue siendo un único punto de falla.
7. **El costo de separar la GPU es la red.** p50 ~1,1 s frente a ~0,6 s en la misma máquina: incluye la ida y vuelta de
   ~147 ms y el envío de ~2,4 MB por ventana.

## Limitaciones

- Una corrida por escenario: no hay rangos. Las diferencias de décimas (p. ej. p50 0,86 vs 1,09 s) están dentro del ruido.
- Solo hubo una ruta de video: las 12 cámaras leen `camera03`. La carga de decodificación es real, pero todas ven el mismo
  contenido.
- No se buscó el punto de quiebre: 12 cámaras es el máximo probado. La cuota de la cuenta impide más de 3 nodos de 2 vCPU.
- API e inferencia corrieron en el PC, no en la nube. Solo se escaló el rol worker.
- Inferencia FP32, sin clips, retención ni el modelo híbrido VadCLIP.
- El ancho de banda hacia el PC es un límite real: con 12 cámaras son ~108 Mbit/s. No se midió cuánto soporta la conexión.
- H3 tuvo latencias aisladas de ~5 s: casi todas en los primeros segundos de la corrida y una cerca del final. El tiempo
  corresponde a la llamada de inferencia remota. No se determinó la causa.
- `mpv` estuvo abierto en el PC al menos durante H1, con la GPU al 25 % al arrancar.
- Las VM de serie B dependen de créditos de CPU: garantizan 0,8 núcleo y los workers usaron ≤0,48, así que no los
  gastaron. La métrica de `sx-w1` subió de 60 a 78 créditos durante las pruebas.

## Hallazgos del montaje

- La cuenta Azure for Students solo permite 5 regiones (`northcentralus`, `canadacentral`, `westus`, `westus2`,
  `chilecentral`), con 6 vCPU por región. En North Central US, los únicos tamaños x64 de 2 vCPU con cuota y disponibles
  son los B v2 (`B2as_v2`, `B2als_v2`, `B2ats_v2`).
- En Windows, enviar un secreto por stdin con `subprocess` en modo texto agrega `\r`: Tailscale rechazaba la clave.
- `MediaMTX` responde 404 si la cámara no publica: el orquestador lo comprueba antes de empezar.

## Cómo repetir

Ver `LEEME.md`. Con `terraform apply`, `preparar_nodos.py`, `run_azure.py` y `analizar_azure.py`. Terminar siempre con
`terraform destroy`.

## Pendiente sugerido

- Repetir cada escenario tres veces para dar rangos.
- Buscar el punto de quiebre del servidor de inferencia con más cámaras por nodo.
- Medir con varias rutas de video y con el híbrido VadCLIP + VideoMAE.
- Segundo servidor de inferencia para eliminar el punto único de falla.
