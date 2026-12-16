"""Lanza el backend de prueba_escalamiento con instrumentación del experimento, sin tocar su código.

- Usa los pesos de entrega_backend/modelo (la copia no los tiene).
- Anota la hora en que se completa cada ventana (llega su último frame muestreado) y, cuando
  la detección ya se guardó en la base, escribe una fila en ventanas.csv con la latencia.
- Escribe en eventos.csv todos los eventos que el backend registra en inference_logs.

Variables: EXP_BACKEND, EXP_MODEL_ROOT, EXP_OUT, EXP_NAME, EXP_PORT.
"""
import csv
import os
import sys
import threading
import time
from pathlib import Path

backend = Path(os.environ["EXP_BACKEND"])
sys.path.insert(0, str(backend))
os.chdir(backend)

from app.infrastructure.inference import videomae  # noqa: E402

model_root = Path(os.environ["EXP_MODEL_ROOT"])
# Los valores por defecto se fijaron al definir las funciones; se reemplazan para usar los pesos reales.
videomae.load_metadata.__defaults__ = (model_root,)
videomae.VideoMAEPredictor.__init__.__defaults__ = (model_root, "cuda")

from app.domain import pipeline  # noqa: E402
from app.infrastructure.streaming import webrtc  # noqa: E402

name = os.environ["EXP_NAME"]
out = Path(os.environ["EXP_OUT"])
out.mkdir(parents=True, exist_ok=True)
# python.exe del venv es un lanzador: el orquestador mide y termina este PID, el del intérprete real.
(out / f"pid_{name}.txt").write_text(str(os.getpid()))
lock = threading.Lock()
completed_at = {}


def writer(filename, header):
    handle = open(out / f"{filename}_{name}.csv", "w", newline="", encoding="utf-8")
    rows = csv.writer(handle)
    rows.writerow(header)
    handle.flush()
    return handle, rows


windows_file, windows_csv = writer("ventanas", [
    "wall", "process", "source_id", "window", "latency_ms", "processing_ms", "inference_ms",
    "queue_wait_ms", "created", "dropped", "resets"])
events_file, events_csv = writer("eventos", ["wall", "process", "source_id", "event_type", "level", "message"])

original_push = pipeline.VideoMAEBuffer.push


def push(self, frame, timestamp):
    before = self.created
    original_push(self, frame, timestamp)
    if self.created != before:
        completed_at[(id(self), self.created)] = time.monotonic()


pipeline.VideoMAEBuffer.push = push
original_log_event = webrtc.WebRTCReceiver.log_event


async def log_event(self, event_type, message, *, session=None, **kwargs):
    now = time.monotonic()
    wall = time.time()
    source_id = session.source_id if session is not None else kwargs.get("camera")
    with lock:
        if event_type == "inference_completed" and session is not None:
            number = int(str(kwargs.get("window_id", "")).rsplit(":", 1)[-1])
            started = completed_at.pop((id(session.buffer), number), None)
            if started is not None:
                latency = (now - started) * 1000
                processing = kwargs.get("processing_ms") or 0
                windows_csv.writerow([
                    round(wall, 3), name, source_id, number, round(latency, 1), processing,
                    kwargs.get("inference_ms"), round(latency - processing, 1),
                    session.buffer.created, session.buffer.dropped, session.buffer.resets])
                windows_file.flush()
        else:
            events_csv.writerow([round(wall, 3), name, source_id, event_type,
                                 kwargs.get("level", "INFO"), message])
            events_file.flush()
    return await original_log_event(self, event_type, message, session=session, **kwargs)


webrtc.WebRTCReceiver.log_event = log_event

import uvicorn  # noqa: E402
from app.main import app  # noqa: E402

uvicorn.run(app, host="127.0.0.1", port=int(os.environ["EXP_PORT"]), log_level="warning")
