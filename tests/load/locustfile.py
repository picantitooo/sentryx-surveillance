"""Carga de usuarios del panel sobre la API de SentriX (solo lectura).

Cada usuario simulado repite lo que hace el panel: consulta fuentes, cámaras, detecciones,
resumen del día y alertas, y de vez en cuando abre el detalle de una alerta y su clip.

Uso (desde archivo_local/prueba_locust):
    uv run --no-project --with locust locust -f locustfile.py --headless --host https://<api> --csv out/<nombre>

Variables:
    SENTRIX_ENV_FILE   .env del backend, de donde se lee SENTRIX_CONTROL_API_KEY (no se imprime)
    LOCUST_STAGES      usuarios por etapa, por defecto "10,25,50,100"
    LOCUST_STAGE_SECONDS  duración de cada etapa, por defecto 120
    LOCUST_RAW         CSV con una fila por solicitud (para percentiles exactos por etapa)
"""
import csv
import os
import random
import time
from pathlib import Path

from locust import HttpUser, LoadTestShape, between, events, task

STAGES = [int(v) for v in os.environ.get("LOCUST_STAGES", "10,25,50,100").split(",")]
STAGE_SECONDS = int(os.environ.get("LOCUST_STAGE_SECONDS", "120"))
RAW_PATH = os.environ.get("LOCUST_RAW", "")


def api_key() -> str:
    key = os.environ.get("SENTRIX_CONTROL_API_KEY", "")
    env_file = os.environ.get("SENTRIX_ENV_FILE", "")
    if not key and env_file:
        for line in Path(env_file).read_text(encoding="utf-8").splitlines():
            if line.startswith("SENTRIX_CONTROL_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
    if not key:
        raise SystemExit("Falta SENTRIX_CONTROL_API_KEY o SENTRIX_ENV_FILE")
    return key


class Rampa(LoadTestShape):
    """Sube por etapas y termina sola al acabar la última."""

    def tick(self):
        stage = int(self.get_run_time() // STAGE_SECONDS)
        if stage >= len(STAGES):
            return None
        users = STAGES[stage]
        return users, max(1, users // 10)


class UsuarioPanel(HttpUser):
    wait_time = between(1, 3)

    def on_start(self):
        self.client.headers["X-API-Key"] = api_key()
        self.alert_ids: list[str] = []

    @task(4)
    def fuentes(self):
        self.client.get("/sources", name="/sources")

    @task(4)
    def detecciones(self):
        self.client.get("/detections?limit=100", name="/detections")

    @task(3)
    def alertas(self):
        with self.client.get("/alerts", name="/alerts", catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"HTTP {response.status_code}")
                return
            body = response.json()
            items = body.get("items", []) if isinstance(body, dict) else body
            self.alert_ids = [str(item.get("id") or item.get("alert_id")) for item in items[:50]
                              if item.get("id") or item.get("alert_id")]

    @task(2)
    def resumen(self):
        self.client.get("/detections/summary", name="/detections/summary")

    @task(2)
    def camaras(self):
        self.client.get("/cameras", name="/cameras")

    @task(1)
    def detalle_alerta(self):
        if self.alert_ids:
            self.client.get(f"/alerts/{random.choice(self.alert_ids)}", name="/alerts/{id}")

    @task(1)
    def clip(self):
        if not self.alert_ids:
            return
        with self.client.get(f"/alerts/{random.choice(self.alert_ids)}/clip", name="/alerts/{id}/clip",
                             catch_response=True) as response:
            # 404 = la alerta no tiene clip: respuesta válida de la API, no un fallo de carga.
            if response.status_code in (200, 404):
                response.success()
            else:
                response.failure(f"HTTP {response.status_code}")

    @task(1)
    def salud(self):
        self.client.get("/health", name="/health")


_raw = None
_writer = None


@events.test_start.add_listener
def _open_raw(environment, **_):
    global _raw, _writer
    if RAW_PATH:
        Path(RAW_PATH).parent.mkdir(parents=True, exist_ok=True)
        _raw = open(RAW_PATH, "w", newline="", encoding="utf-8")
        _writer = csv.writer(_raw)
        _writer.writerow(["t", "usuarios", "ruta", "ms", "ok", "estado"])


@events.request.add_listener
def _log_request(name, response_time, exception, response, context, **_):
    if _writer is None:
        return
    runner = _log_request.environment.runner
    status = getattr(response, "status_code", 0) if response is not None else 0
    _writer.writerow([f"{time.time():.3f}", runner.target_user_count if runner else 0, name,
                      f"{response_time:.1f}", int(exception is None), status])


@events.init.add_listener
def _keep_environment(environment, **_):
    _log_request.environment = environment


@events.test_stop.add_listener
def _close_raw(**_):
    if _raw:
        _raw.close()
