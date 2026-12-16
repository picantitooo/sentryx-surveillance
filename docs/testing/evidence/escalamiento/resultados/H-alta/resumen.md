# H-alta: escalamiento horizontal en Azure

12 cámaras, capacidad 4 por worker, rutas camera03. Latencia: desde que se completa la ventana hasta que se guarda la detección.

| Fase | Nodos | Cámaras esperadas | Ventanas | Completadas | p50 (s) | p95 (s) | Máx (s) | Cola p95 (s) |
|---|---|---|---|---|---|---|---|---|
| 2 nodos | 2 | 8 | 450 | 100 % | 1.09 | 1.21 | 1.69 | 0.0 |
| tras alta de w3 | 3 | 12 | 639 | 95 % | 1.07 | 1.18 | 1.83 | 0.0 |

## Por nodo (toda la medición)

| Nodo | Ventanas | p50 (s) | p95 (s) | CPU media (núcleos) | CPU p95 | RAM máx (MB) | Enviado (GB) |
|---|---|---|---|---|---|---|---|
| w1 | 449 | 1.08 | 1.17 | 0.28 | 0.37 | 767 | 1.1 |
| w2 | 449 | 1.09 | 1.17 | 0.29 | 0.35 | 814 | 1.1 |
| w3 | 191 | 1.04 | 1.39 | 0.27 | 0.36 | 742 | 0.47 |

## Reasignación

| Evento | Nodo | Cámaras afectadas | Recuperadas | Tiempo hasta la última (s) |
|---|---|---|---|---|
| join | w3 | 4 | 4 | 21.6 |
