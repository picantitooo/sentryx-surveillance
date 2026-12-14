# H2: escalamiento horizontal en Azure

8 cámaras, capacidad 4 por worker, rutas camera03. Latencia: desde que se completa la ventana hasta que se guarda la detección.

| Fase | Nodos | Cámaras esperadas | Ventanas | Completadas | p50 (s) | p95 (s) | Máx (s) | Cola p95 (s) |
|---|---|---|---|---|---|---|---|---|
| 2 nodos | 2 | 8 | 897 | 100 % | 1.07 | 1.17 | 1.94 | 0.0 |

## Por nodo (toda la medición)

| Nodo | Ventanas | p50 (s) | p95 (s) | CPU media (núcleos) | CPU p95 | RAM máx (MB) | Enviado (GB) |
|---|---|---|---|---|---|---|---|
| w1 | 448 | 1.09 | 1.17 | 0.29 | 0.37 | 762 | 1.1 |
| w2 | 449 | 0.93 | 1.18 | 0.29 | 0.34 | 789 | 1.09 |
