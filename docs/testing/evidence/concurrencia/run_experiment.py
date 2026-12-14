"""Orquesta un escenario del experimento de concurrencia sobre un esquema temporal de Neon.

Ejemplos (desde esta carpeta, con el .venv del repo):
  python run_experiment.py --name A4 --cameras 4 --workers 0
  python run_experiment.py --name B7x3 --cameras 7 --workers 3
  python run_experiment.py --name C6x3 --cameras 6 --workers 3 --kill-at 90

--workers 0 = un proceso con SENTRIX_ROLE=all. Con N>0: una API y N workers.
--inference agrega el servidor de inferencia compartido (fase 2); requiere --backend prueba_inferencia.
Requiere las cámaras simuladas encendidas (camaras.ps1). El esquema se borra al terminar.
"""
import argparse
import ctypes
import ctypes.wintypes as wt
import csv
import json
import os
import secrets
import signal
import subprocess
import sys
import threading
import time
import urllib.request
from datetime import datetime
from pathlib import Path
from urllib.parse import quote

HERE = Path(__file__).resolve().parent
TI = HERE.parents[1]
MODEL_ROOT = TI / "entrega_backend" / "modelo"
ENV_FILE = TI / "entrega_backend" / "backend" / ".env"
API_PORT = 8100
INFERENCE_PORT = 8099


def database_url():
    from dotenv import dotenv_values
    url = dotenv_values(ENV_FILE)["SENTRIX_DATABASE_URL"]
    # El pooler de Neon no acepta search_path en las opciones de arranque.
    return url.replace("-pooler.", ".", 1)


def isolated(url, schema):
    options = f"-csearch_path={schema} -clock_timeout=30000 -cstatement_timeout=60000"
    return url + ("&" if "?" in url else "?") + "options=" + quote(options)


def request(port, path, key, method="GET", body=None, timeout=10):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(f"http://127.0.0.1:{port}{path}", data=data, method=method,
                                 headers={"X-API-Key": key, "Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as response:
        return json.loads(response.read())


# --- Muestreo de CPU y memoria con la API de Windows (sin dependencias extra) ---
class FILETIME(ctypes.Structure):
    _fields_ = [("low", wt.DWORD), ("high", wt.DWORD)]


class MEMORY(ctypes.Structure):
    _fields_ = [("cb", wt.DWORD), ("PageFaultCount", wt.DWORD), ("PeakWorkingSetSize", ctypes.c_size_t),
                ("WorkingSetSize", ctypes.c_size_t), ("QuotaPeakPagedPoolUsage", ctypes.c_size_t),
                ("QuotaPagedPoolUsage", ctypes.c_size_t), ("QuotaPeakNonPagedPoolUsage", ctypes.c_size_t),
                ("QuotaNonPagedPoolUsage", ctypes.c_size_t), ("PagefileUsage", ctypes.c_size_t),
                ("PeakPagefileUsage", ctypes.c_size_t)]


kernel32, psapi = ctypes.windll.kernel32, ctypes.windll.psapi
ticks = lambda t: (t.high << 32) | t.low  # unidades de 100 ns


def process_sample(pid):
    handle = kernel32.OpenProcess(0x1000 | 0x0400, False, pid)
    if not handle:
        return None
    try:
        times = [FILETIME() for _ in range(4)]
        memory = MEMORY(cb=ctypes.sizeof(MEMORY))
        if not kernel32.GetProcessTimes(handle, *[ctypes.byref(t) for t in times]):
            return None
        psapi.GetProcessMemoryInfo(handle, ctypes.byref(memory), memory.cb)
        return (ticks(times[2]) + ticks(times[3])) / 1e7, memory.WorkingSetSize / 2**20
    finally:
        kernel32.CloseHandle(handle)


def system_sample():
    idle, kernel, user = FILETIME(), FILETIME(), FILETIME()
    kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kernel), ctypes.byref(user))
    return ticks(idle), ticks(kernel) + ticks(user)


def sample_resources(processes, out, stop):
    cores = os.cpu_count()
    previous, previous_system = {}, system_sample()
    with open(out / "recursos.csv", "w", newline="", encoding="utf-8") as handle:
        rows = csv.writer(handle)
        rows.writerow(["wall", "process", "cpu_pct_machine", "rss_mb"])
        while not stop.wait(2):
            now, system = time.time(), system_sample()
            idle, total = system[0] - previous_system[0], system[1] - previous_system[1]
            previous_system = system
            rows.writerow([round(now, 3), "_sistema", round(100 * (1 - idle / total), 1) if total else "", ""])
            for label, pid in list(processes.items()):
                sample = process_sample(pid)
                if sample is None:
                    continue
                cpu, rss = sample
                last = previous.get(label)
                previous[label] = (now, cpu)
                if last:
                    pct = 100 * (cpu - last[1]) / (now - last[0]) / cores
                    rows.writerow([round(now, 3), label, round(pct, 1), round(rss)])
            handle.flush()


def stop_process(process, timeout=25):
    if process.poll() is not None:
        return
    process.send_signal(signal.CTRL_BREAK_EVENT)  # apagado ordenado: los workers liberan sus cámaras
    try:
        process.wait(timeout)
    except subprocess.TimeoutExpired:
        process.kill()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--name", required=True)
    parser.add_argument("--cameras", type=int, required=True)
    parser.add_argument("--workers", type=int, default=0)
    parser.add_argument("--duration", type=int, default=180, help="segundos medidos")
    parser.add_argument("--warmup", type=int, default=20)
    parser.add_argument("--kill-at", type=int, default=None, help="segundo de la medición en que se mata un worker")
    parser.add_argument("--backend", default="prueba_escalamiento", help="carpeta de archivo_local con el backend")
    parser.add_argument("--inference", action="store_true", help="servidor de inferencia compartido")
    parser.add_argument("--kill-inference-at", type=int, default=None,
                        help="segundo de la medición en que se mata el servidor de inferencia")
    parser.add_argument("--restart-after", type=int, default=20, help="segundos hasta relanzarlo")
    parser.add_argument("--model-root", default=str(MODEL_ROOT), help="carpeta con metadata.json y los pesos")
    args = parser.parse_args()
    backend = TI / "archivo_local" / args.backend / "backend"
    model_root = Path(args.model_root)

    import psycopg
    from psycopg import sql
    out = HERE / "resultados" / args.name
    out.mkdir(parents=True, exist_ok=True)
    key = secrets.token_urlsafe(24)
    url = database_url()
    schema = "exp_" + datetime.now().strftime("%Y%m%d%H%M%S") + "_" + args.name.lower()
    log = open(out / "orquestador.log", "w", encoding="utf-8")

    def note(message):
        line = f"{datetime.now():%H:%M:%S} {message}"
        print(line, flush=True)
        log.write(line + "\n")
        log.flush()

    meta = {"name": args.name, "cameras": args.cameras, "workers": args.workers, "duration": args.duration,
            "warmup": args.warmup, "kill_at": args.kill_at, "schema": schema, "backend": args.backend,
            "inference": args.inference, "model_root": str(model_root)}
    processes, labels = {}, {}
    stop = threading.Event()
    gpu = None
    with psycopg.connect(url, autocommit=True, connect_timeout=10) as admin:
        admin.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(schema)))
        note(f"Esquema temporal {schema} creado")
        try:
            base_env = {k: v for k, v in os.environ.items() if not k.startswith(("SENTRIX_", "TA2_"))}
            base_env.update({
                "SENTRIX_DATABASE_URL": isolated(url, schema), "SENTRIX_PREDICTOR": "videomae",
                "SENTRIX_PROVIDER": "cuda", "SENTRIX_VIDEO_TRANSPORT": "rtsp", "SENTRIX_CONTROL_API_KEY": key,
                "SENTRIX_RTSP_HOST": "127.0.0.1", "SENTRIX_RTSP_PORT": "8554", "SENTRIX_RTSP_USER": "viewer",
                "SENTRIX_SOURCE_ID": "cam01", "SENTRIX_STREAM_PATH": "cam01", "SENTRIX_CAMERA_NAME": "cam01",
                "SENTRIX_WORKER_CAPACITY": str(args.cameras), "SENTRIX_LEASE_TTL": "15",
                "SENTRIX_COORDINATION_INTERVAL": "2", "TA2_QUEUE_SIZE": "2",
                "EXP_BACKEND": str(backend), "EXP_MODEL_ROOT": str(model_root), "EXP_OUT": str(out),
                "SENTRIX_MODEL_ROOT": str(model_root), "PYTHONUNBUFFERED": "1"})
            plan = []
            if args.inference:
                base_env["SENTRIX_INFERENCE_URL"] = f"http://127.0.0.1:{INFERENCE_PORT}"
                plan.append(("inference", "inf", INFERENCE_PORT))
            plan += [("all" if args.workers == 0 else "api", "api" if args.workers else "all", API_PORT)]
            plan += [("worker", f"w{i}", API_PORT + i) for i in range(1, args.workers + 1)]
            gpu_file = open(out / "gpu.csv", "w", encoding="utf-8")
            gpu = subprocess.Popen(["nvidia-smi", "--query-gpu=timestamp,utilization.gpu,memory.used,power.draw",
                                    "--format=csv,noheader,nounits", "-lms", "1000"], stdout=gpu_file)
            pids = {}
            threading.Thread(target=sample_resources, daemon=True, args=(pids, out, stop)).start()
            # Línea base: CPU y GPU de la máquina con las cámaras publicando y sin backend.
            meta["baseline_start"] = time.time()
            time.sleep(15)
            started = meta["baseline_end"] = time.time()

            def launch(role, label, port, mode="w"):
                env = {**base_env, "SENTRIX_ROLE": role, "EXP_NAME": label, "EXP_PORT": str(port)}
                if role == "worker":
                    env["SENTRIX_WORKER_ID"] = label
                (out / f"pid_{label}.txt").unlink(missing_ok=True)
                stdout = open(out / f"proceso_{label}.log", mode, encoding="utf-8")
                processes[label] = subprocess.Popen([sys.executable, str(HERE / "exp_server.py")], env=env,
                                                    stdout=stdout, stderr=subprocess.STDOUT,
                                                    creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
                labels[label] = port

            def resolve_pid(label):
                pid_file = out / f"pid_{label}.txt"
                while not pid_file.exists():
                    if processes[label].poll() is not None:
                        raise RuntimeError(f"El proceso {label} terminó al arrancar; ver proceso_{label}.log")
                    time.sleep(0.2)
                pids[label] = int(pid_file.read_text())

            for role, label, port in plan:
                launch(role, label, port)
            for label in labels:
                resolve_pid(label)
            for label, port in labels.items():
                while True:
                    if processes[label].poll() is not None:
                        raise RuntimeError(f"El proceso {label} terminó al arrancar; ver proceso_{label}.log")
                    try:
                        health = request(port, "/health", key, timeout=3)
                        if health.get("status") == "ok":
                            break
                    except Exception:
                        pass
                    time.sleep(1)
            meta["startup_seconds"] = round(time.time() - started, 1)
            note(f"Procesos listos en {meta['startup_seconds']} s")
            cameras = [f"cam{i:02d}" for i in range(1, args.cameras + 1)]
            for camera in cameras:
                request(API_PORT, "/sources/start", key, "POST", {"source_id": camera, "stream_path": camera})
            requested = time.time()
            while True:
                sources = {s["source_id"]: s for s in request(API_PORT, "/sources", key)}
                if all(sources.get(c, {}).get("status") == "receiving" for c in cameras):
                    break
                if time.time() - requested > 180:
                    raise RuntimeError("Las cámaras no llegaron a 'receiving' en 180 s")
                time.sleep(1)
            meta["assign_seconds"] = round(time.time() - requested, 1)
            meta["owners_initial"] = {c: sources[c].get("worker_id") for c in cameras}
            note(f"{len(cameras)} cámaras recibiendo en {meta['assign_seconds']} s: {meta['owners_initial']}")
            time.sleep(args.warmup)
            meta["measure_start"] = time.time()
            meta["snapshot_start"] = request(API_PORT, "/sources", key)
            note(f"Midiendo {args.duration} s")
            killed = None
            end = meta["measure_start"] + args.duration
            while time.time() < end:
                if args.kill_at is not None and killed is None and time.time() >= meta["measure_start"] + args.kill_at:
                    owners = [s.get("worker_id") for s in request(API_PORT, "/sources", key)]
                    killed = max(set(o for o in owners if o), key=owners.count)
                    lost = [s["source_id"] for s in request(API_PORT, "/sources", key) if s.get("worker_id") == killed]
                    os.kill(pids[killed], signal.SIGTERM)  # en Windows es TerminateProcess: equivalente a kill -9
                    processes[killed].kill()
                    meta["killed"] = {"worker": killed, "at": time.time(), "cameras": lost}
                    note(f"Worker {killed} terminado de golpe; tenía {lost}")
                if killed is not None and "recovery_seconds" not in meta["killed"]:
                    sources = {s["source_id"]: s for s in request(API_PORT, "/sources", key)}
                    if all(sources[c].get("status") == "receiving" and sources[c].get("worker_id") not in (None, killed)
                           for c in cameras):
                        meta["killed"]["recovery_seconds"] = round(time.time() - meta["killed"]["at"], 1)
                        meta["killed"]["new_owners"] = {c: sources[c]["worker_id"] for c in meta["killed"]["cameras"]}
                        note(f"Cámaras reasignadas en {meta['killed']['recovery_seconds']} s")
                outage = meta.get("inference_killed")
                if args.kill_inference_at is not None and outage is None \
                        and time.time() >= meta["measure_start"] + args.kill_inference_at:
                    os.kill(pids["inf"], signal.SIGTERM)  # TerminateProcess, como kill -9
                    processes["inf"].kill()
                    outage = meta["inference_killed"] = {"at": time.time()}
                    note("Servidor de inferencia terminado de golpe")
                if outage and "restarted_at" not in outage and time.time() >= outage["at"] + args.restart_after:
                    launch("inference", "inf", INFERENCE_PORT, mode="a")
                    resolve_pid("inf")
                    outage["restarted_at"] = time.time()
                    note("Servidor de inferencia relanzado")
                if outage and "restarted_at" in outage and "ready_at" not in outage:
                    try:
                        if request(INFERENCE_PORT, "/health", key, timeout=0.5).get("status") == "ok":
                            outage["ready_at"] = time.time()
                            note(f"Servidor de inferencia listo {outage['ready_at'] - outage['restarted_at']:.1f} s "
                                 "después de relanzarlo")
                    except Exception:
                        pass
                time.sleep(0.5)
            meta["measure_end"] = time.time()
            meta["snapshot_end"] = request(API_PORT, "/sources", key)
            note("Medición terminada; apagando")
        finally:
            for label in reversed(list(processes)):
                stop_process(processes[label])
            stop.set()
            if gpu is not None:
                gpu.terminate()
            try:
                counts = {}
                for table, query in {
                    "detections": "SELECT camera, count(*) FROM {}.detections GROUP BY 1 ORDER BY 1",
                    "alerts": "SELECT status, coalesce(interruption_reason, ''), count(*) FROM {}.alerts GROUP BY 1, 2 ORDER BY 1, 2",
                    "inference_logs": "SELECT event_type, level, count(*) FROM {}.inference_logs GROUP BY 1, 2 ORDER BY 1, 2",
                }.items():
                    rows = admin.execute(sql.SQL(query).format(sql.Identifier(schema))).fetchall()
                    counts[table] = [list(row) for row in rows]
                meta["database"] = counts
            except Exception as error:
                meta["database_error"] = type(error).__name__
            admin.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(schema)))
            note(f"Esquema {schema} borrado")
            (out / "meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
