# H1: escalamiento horizontal en Azure

4 cámaras, capacidad 4 por worker, rutas camera03. Latencia: desde que se completa la ventana hasta que se guarda la detección.

| Fase | Nodos | Cámaras esperadas | Ventanas | Completadas | p50 (s) | p95 (s) | Máx (s) | Cola p95 (s) |
|---|---|---|---|---|---|---|---|---|
| 1 nodos | 1 | 4 | 451 | 100 % | 1.09 | 1.41 | 2.0 | 0.0 |

## Por nodo (toda la medición)

| Nodo | Ventanas | p50 (s) | p95 (s) | CPU media (núcleos) | CPU p95 | RAM máx (MB) | Enviado (GB) |
|---|---|---|---|---|---|---|---|
| w1 | 451 | 1.09 | 1.41 | 0.28 | 0.37 | 770 | 1.09 |
