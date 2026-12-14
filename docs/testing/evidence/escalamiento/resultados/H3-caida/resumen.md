# H3-caida: escalamiento horizontal en Azure

12 cámaras, capacidad 6 por worker, rutas camera03. Latencia: desde que se completa la ventana hasta que se guarda la detección.

| Fase | Nodos | Cámaras esperadas | Ventanas | Completadas | p50 (s) | p95 (s) | Máx (s) | Cola p95 (s) |
|---|---|---|---|---|---|---|---|---|
| 3 nodos | 3 | 12 | 675 | 100 % | 1.06 | 1.36 | 1.55 | 0.0 |
| tras caída de w3 | 2 | 12 | 642 | 95 % | 0.79 | 1.11 | 1.54 | 0.01 |

## Por nodo (toda la medición)

| Nodo | Ventanas | p50 (s) | p95 (s) | CPU media (núcleos) | CPU p95 | RAM máx (MB) | Enviado (GB) |
|---|---|---|---|---|---|---|---|
| w1 | 543 | 0.79 | 1.32 | 0.36 | 0.48 | 878 | 1.32 |
| w2 | 546 | 0.79 | 1.19 | 0.36 | 0.47 | 889 | 1.33 |
| w3 | 228 | 1.07 | 1.36 | 0.29 | 0.36 | 780 | 0.55 |

## Reasignación

| Evento | Nodo | Cámaras afectadas | Recuperadas | Tiempo hasta la última (s) |
|---|---|---|---|---|
| kill | w3 | 4 | 4 | 26.6 |
