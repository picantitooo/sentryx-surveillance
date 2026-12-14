# H3: escalamiento horizontal en Azure

12 cámaras, capacidad 4 por worker, rutas camera03. Latencia: desde que se completa la ventana hasta que se guarda la detección.

| Fase | Nodos | Cámaras esperadas | Ventanas | Completadas | p50 (s) | p95 (s) | Máx (s) | Cola p95 (s) |
|---|---|---|---|---|---|---|---|---|
| 3 nodos | 3 | 12 | 1352 | 100 % | 0.86 | 1.27 | 5.07 | 0.0 |

## Por nodo (toda la medición)

| Nodo | Ventanas | p50 (s) | p95 (s) | CPU media (núcleos) | CPU p95 | RAM máx (MB) | Enviado (GB) |
|---|---|---|---|---|---|---|---|
| w1 | 451 | 0.66 | 1.27 | 0.29 | 0.34 | 890 | 1.09 |
| w2 | 451 | 0.96 | 1.26 | 0.29 | 0.35 | 794 | 1.08 |
| w3 | 450 | 0.99 | 1.24 | 0.29 | 0.34 | 812 | 1.09 |
