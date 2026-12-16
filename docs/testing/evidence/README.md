# Evidencia de mediciones

Resultados crudos y los scripts que los producen. No son pruebas automáticas: se corren a mano.

| Carpeta | Qué contiene | Por dónde empezar |
| --- | --- | --- |
| `rendimiento/` | Latencia e inferencia del sistema | `campana.py`, `resultados/` |
| `concurrencia/` | Varias cámaras y workers en un equipo | `run_experiment.py`, una carpeta por escenario en `resultados/` |
| `escalamiento/` | Workers en máquinas de Azure y caída de una de ellas | `INFORME_AZURE.md` |
| `lighthouse/` | Métricas web del panel | los dos `.json` (antes y después) |

Los archivos que se generan al correr los scripts (como `pid_*.txt`) no se versionan.
