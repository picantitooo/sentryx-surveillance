r"""Campaña de aceptación del Sprint 2 (RN-1, SP-6, RN-6, TA-6, TA-7), en una sola máquina.

MediaMTX local + videos en bucle (fuentes simuladas) → API + 2 workers sin modelos → servidor de inferencia en GPU con
VideoMAE FP16 → Neon en un esquema temporal que se borra al terminar. Sin clips. Usa el código de entrega_backend tal
como está en disco. Cada fase guarda resultados/<fase>.json.

Uso (con el .venv del repo): python campana.py
"""
import json
import re
import subprocess
import sys
import threading
import time
from datetime import datetime
from pathlib import Path
from urllib.parse import quote
from uuid import uuid4

import httpx
import numpy as np
import psycopg
from psycopg import sql

HERE = Path(__file__).resolve().parent
TI = HERE.parents[1]
REPO = TI / "entrega_backend"
BACKEND = REPO / "backend"
EXPERIMENT = TI / "archivo_local" / "experimento_concurrencia"
OUT = HERE / "resultados"
KEY = "clave-campana-sprint2"
API, INFERENCE = 8020, 8099
WORKERS = {"c1": 8021, "c2": 8022}
FUENTES = {"fuente1": "cam07", "fuente2": "cam02", "fuente3": "cam01", "fuente4": "cam03"}  # hurto, robo, agresión, vandalismo
BLOCKS_PER_SECOND = 30 / 16
META_P95_TOTAL_MS = 2000  # Meta propuesta y fijada antes del ensayo (RN-1): total de backend, con 2 fuentes.
DURACION, CALENTAMIENTO = 600, 30
PATTERN = re.compile(r"fuente (\w+) · cola ([\d.]+) ms · detección ([\d.]+) ms · clasificación ([\d.]+) ms · guardado ([\d.]+) ms")


def database_url():
    for line in (BACKEND / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("SENTRIX_DATABASE_URL="):
            return line.split("=", 1)[1].strip().strip("\"'").replace("-pooler.", ".", 1)
    raise RuntimeError("Falta SENTRIX_DATABASE_URL")


def pct(values):
    if not values:
        return {"n": 0}
    array = np.asarray(values, dtype=float)
    return {"n": int(array.size), "media": round(float(array.mean()), 1), "p50": round(float(np.percentile(array, 50)), 1),
            "p95": round(float(np.percentile(array, 95)), 1), "max": round(float(array.max()), 1)}


def gpu():
    out = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout
    return [int(v) for v in out.strip().split(", ")]


def proc_stats(pids):
    script = "Get-Process -Id " + ",".join(map(str, pids)) + " -ErrorAction SilentlyContinue | ForEach-Object { \"$($_.Id) $($_.CPU) $($_.WorkingSet64)\" }"
    out = subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, text=True).stdout
    return {int(a): (float(b), int(c)) for a, b, c in (line.split() for line in out.strip().splitlines() if len(line.split()) == 3)}


class Run:
    def __init__(self):
        OUT.mkdir(exist_ok=True)
        self.direct = database_url()
        self.schema = "exp_s2_" + uuid4().hex[:10]
        self.isolated = self.direct + ("&" if "?" in self.direct else "?") + "options=" + quote(f"-csearch_path={self.schema} -clock_timeout=30000 -cstatement_timeout=60000")
        self.admin = psycopg.connect(self.direct, autocommit=True, connect_timeout=10)
        self.admin.execute(sql.SQL("CREATE SCHEMA {}").format(sql.Identifier(self.schema)))
        self.db = psycopg.connect(self.isolated, autocommit=True, connect_timeout=10)
        self.processes, self.logs, self.media = {}, [], []
        base = {k: v for k, v in __import__("os").environ.items() if not k.startswith(("SENTRIX_", "TA2_"))}
        base.update({"SENTRIX_CONTROL_API_KEY": KEY, "SENTRIX_PREDICTOR": "hybrid", "SENTRIX_PROVIDER": "cuda", "SENTRIX_VIDEO_TRANSPORT": "rtsp", "PYTHONIOENCODING": "utf-8",
                     "SENTRIX_CLIPS": "0", "SENTRIX_CLIPS_MAX_GB": "0", "SENTRIX_RETENTION_DAYS": "0", "SENTRIX_COMMIT": subprocess.run(["git", "-C", str(REPO), "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip() + "+local"})
        self.inference_env = {**base, "SENTRIX_ROLE": "inference", "SENTRIX_MODEL_ROOT": str(REPO / "modelo" / "fp16"), "SENTRIX_VADCLIP_ROOT": str(REPO / "modelo" / "vadclip")}
        self.app_env = {**base, "SENTRIX_DATABASE_URL": self.isolated, "SENTRIX_RTSP_HOST": "127.0.0.1", "SENTRIX_RTSP_PORT": "8554", "SENTRIX_RTSP_USER": "viewer", "SENTRIX_SOURCE_ID": "fuente1",
                        "SENTRIX_STREAM_PATH": "fuente1", "SENTRIX_CAMERA_NAME": "fuente1", "SENTRIX_WORKER_CAPACITY": "4", "SENTRIX_LEASE_TTL": "15", "SENTRIX_COORDINATION_INTERVAL": "2", "TA2_QUEUE_SIZE": "2"}
        self.client = httpx.Client(base_url=f"http://127.0.0.1:{API}", headers={"X-API-Key": KEY}, timeout=30)

    def start(self, name, env, port):
        log = open(OUT / f"{name}.log", "a", encoding="utf-8")
        self.logs.append(log)
        self.processes[name] = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--host", "127.0.0.1", "--port", str(port), "--log-level", "warning"],
                                                env=env, cwd=str(BACKEND), stdout=log, stderr=subprocess.STDOUT)

    def wait_health(self, port, needs_model=False, seconds=180):
        started = time.time()
        while time.time() - started < seconds:
            try:
                r = httpx.get(f"http://127.0.0.1:{port}/health", timeout=3)
                if r.status_code == 200 and (not needs_model or r.json().get("model_loaded")):
                    return r.json()
            except Exception:
                pass
            time.sleep(.5)
        raise RuntimeError(f"El puerto {port} no respondió")

    def media_up(self):
        def real(tool, exe):
            return str(Path(subprocess.run(["powershell", "-NoProfile", "-Command", f"scoop prefix {tool}"], capture_output=True, text=True).stdout.strip()) / exe)
        self.media.append(subprocess.Popen([real("mediamtx", "mediamtx.exe"), str(EXPERIMENT / "mediamtx.yml")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        time.sleep(2)
        ffmpeg = real("ffmpeg", "bin\\ffmpeg.exe")
        for path, video in FUENTES.items():
            self.media.append(subprocess.Popen([ffmpeg, "-hide_banner", "-loglevel", "error", "-re", "-stream_loop", "-1", "-i", str(EXPERIMENT / "videos" / f"{video}.mp4"), "-c", "copy",
                                                "-f", "rtsp", "-rtsp_transport", "tcp", f"rtsp://127.0.0.1:8554/{path}"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
        time.sleep(3)

    def add(self, *sources):
        for source in sources:
            self.client.post("/sources/start", json={"source_id": source, "stream_path": source}).raise_for_status()

    def status(self):
        return {s: {"worker": w, **json.loads(p)} for s, w, p in self.db.execute("SELECT source_id, worker_id, status_json FROM source_status").fetchall()}

    def leases(self):
        return dict(self.db.execute("SELECT source_id, worker_id FROM camera_leases WHERE expires_at > now()").fetchall())

    def now(self):
        return self.db.execute("SELECT to_char(now() at time zone 'utc', 'YYYY-MM-DD\"T\"HH24:MI:SS.US')").fetchone()[0]

    def wait_cameras(self, sources, seconds=120):
        end = time.time() + seconds
        while time.time() < end:
            rows, leases = self.status(), self.leases()
            if all(s in leases and rows.get(s, {}).get("status") == "receiving" and rows[s].get("worker") == leases[s] and rows[s].get("windows_processed", 0) > 0 for s in sources):
                return
            time.sleep(1)
        raise RuntimeError(f"No arrancaron {sources}: {self.status()}")

    def real_pid(self, pid):
        """El python.exe del .venv es un lanzador: el que trabaja es su proceso hijo."""
        script = f"(Get-CimInstance Win32_Process -Filter 'ParentProcessId={pid}' | Where-Object Name -eq 'python.exe' | Select-Object -First 1).ProcessId"
        out = subprocess.run(["powershell", "-NoProfile", "-Command", script], capture_output=True, text=True).stdout.strip()
        return int(out) if out else pid

    def resources(self, name, seconds):
        pids = {k: self.real_pid(p.pid) for k, p in self.processes.items() if p.poll() is None}
        first, t0, gpus, rams = proc_stats(pids.values()), time.time(), [], {}
        while time.time() - t0 < seconds:
            gpus.append(gpu())
            stats = proc_stats(pids.values())
            for proc, pid in pids.items():
                if pid in stats:
                    rams[proc] = max(rams.get(proc, 0), stats[pid][1])
            time.sleep(10)
        last, elapsed = proc_stats(pids.values()), time.time() - t0
        return {"cpu_nucleos": {p: round((last[pid][0] - first[pid][0]) / elapsed, 3) for p, pid in pids.items() if pid in first and pid in last},
                "ram_max_mb": {p: round(v / 1e6) for p, v in rams.items()}, "gpu_media": round(float(np.mean([g[0] for g in gpus])), 1), "vram_max_mib": max(g[1] for g in gpus)}

    def phase(self, name, sources, seconds):
        print(time.strftime("%H:%M:%S"), "midiendo", name, sources, flush=True)
        before, since, t0 = self.status(), self.now(), time.time()
        res = self.resources(name, seconds)
        after, elapsed, until = self.status(), time.time() - t0, self.now()
        cameras = {}
        for source in sources:
            b, a = before[source], after[source]
            processed, dropped, errors = (a.get(k, 0) - b.get(k, 0) for k in ("windows_processed", "windows_dropped", "processing_errors"))
            frames = a.get("frames_received", 0) - b.get("frames_received", 0)
            cameras[source] = {"video": FUENTES[source], "worker": a["worker"], "bloques": processed, "esperados": round(elapsed * BLOCKS_PER_SECOND), "pct": round(100 * processed / (elapsed * BLOCKS_PER_SECOND), 1), "descartados": dropped, "errores": errors, "fps": round(frames / elapsed, 1)}
            rows = self.db.execute("SELECT message, inference_ms, processing_ms FROM inference_logs WHERE event_type='inference_completed' AND camera=%s AND fecha_hora >= %s AND fecha_hora < %s", (source, since, until)).fetchall()
            parsed = [(PATTERN.search(m), inf, proc) for m, inf, proc in rows]
            parsed = [(p, inf, proc) for p, inf, proc in parsed if p]
            sources_count = {}
            for p, _, _ in parsed:
                sources_count[p.group(1)] = sources_count.get(p.group(1), 0) + 1
            cameras[source].update({"muestras": len(parsed), "por_fuente": sources_count,
                                    "cola_ms": pct([float(p.group(2)) for p, _, _ in parsed]),
                                    "inferencia_ms": pct([float(p.group(3)) + float(p.group(4)) for p, _, _ in parsed]),
                                    "persistencia_ms": pct([float(p.group(5)) for p, _, _ in parsed]),
                                    "total_backend_ms": pct([float(p.group(2)) + proc for p, _, proc in parsed])})
        report = {"fase": name, "segundos": round(elapsed, 1), "camaras": cameras, "recursos": res, "reparto": self.leases(),
                  "alertas": [list(map(str, r)) for r in self.db.execute("SELECT status, coalesce(interruption_reason,''), clase, count(*) FROM alerts WHERE fecha_hora >= %s GROUP BY 1,2,3 ORDER BY 1,2,3", (since,)).fetchall()],
                  "eventos": {f"{a}/{b}": int(c) for a, b, c in self.db.execute("SELECT event_type, level, count(*) FROM inference_logs WHERE fecha_hora >= %s AND event_type <> 'inference_completed' GROUP BY 1,2", (since,)).fetchall()}}
        (OUT / f"{name}.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps({k: report[k] for k in ("fase", "recursos", "reparto", "alertas", "eventos")}, ensure_ascii=False), flush=True)
        for source, row in cameras.items():
            print(" ", source, {k: row[k] for k in ("worker", "pct", "descartados", "errores", "fps", "muestras", "por_fuente")}, "total", row["total_backend_ms"], flush=True)
        return report

    def api_probe(self, stop, results):
        client = httpx.Client(base_url=f"http://127.0.0.1:{API}", headers={"X-API-Key": KEY}, timeout=5)
        while not stop.is_set():
            started = time.perf_counter()
            try:
                results.append((client.get("/sources").status_code == 200, time.perf_counter() - started))
            except Exception:
                results.append((False, time.perf_counter() - started))
            stop.wait(.5)

    def kill_trial(self, number, sources):
        leases = self.leases()
        owners = {}
        for source, worker in leases.items():
            owners.setdefault(worker, []).append(source)
        victim = max(owners, key=lambda w: len(owners[w]))
        affected = sorted(owners[victim])
        stop, probe = threading.Event(), []
        thread = threading.Thread(target=self.api_probe, args=(stop, probe), daemon=True)
        thread.start()
        time.sleep(5)
        last_before = {}
        kill_iso, t0 = self.now(), time.time()
        self.processes[victim].kill()
        self.processes[victim].wait()
        recovered, down = {}, set(affected)
        for source in affected:
            row = self.db.execute("SELECT max(fecha_hora) FROM detections WHERE camera=%s AND fecha_hora < %s", (source, kill_iso)).fetchone()[0]
            last_before[source] = row
        while down and time.time() - t0 < 180:
            rows = self.leases()
            status = self.status()
            for source in list(down):
                if rows.get(source) and rows[source] != victim and status.get(source, {}).get("worker") == rows[source] and status[source].get("status") == "receiving":
                    first = self.db.execute("SELECT min(fecha_hora) FROM detections WHERE camera=%s AND fecha_hora > %s", (source, kill_iso)).fetchone()[0]
                    if first:
                        recovered[source] = {"s": round(time.time() - t0, 1), "nuevo": rows[source], "primera_deteccion": first}
                        down.discard(source)
            time.sleep(1)
        time.sleep(5)
        stop.set()
        thread.join(5)
        gaps = {}
        for source in affected:
            if source in recovered and last_before[source]:
                a, b = (datetime.fromisoformat(v.replace("Z", "+00:00")) for v in (last_before[source], recovered[source]["primera_deteccion"]))
                gaps[source] = round((b - a).total_seconds(), 1)
        result = {"ensayo": number, "worker_terminado": victim, "afectadas": affected, "recuperadas": recovered, "recuperacion_ultima_s": max((r["s"] for r in recovered.values()), default=None), "no_recuperadas": sorted(down),
                  "hueco_detecciones_s": gaps, "detecciones_perdidas_estimadas": {s: round(g / (64 / 30)) for s, g in gaps.items()},
                  "api_peticiones": len(probe), "api_correctas": sum(1 for ok, _ in probe if ok), "api_disponibilidad_pct": round(100 * sum(1 for ok, _ in probe if ok) / max(len(probe), 1), 2),
                  "api_latencia_ms": pct([t * 1000 for ok, t in probe if ok]), "reparto_despues": self.leases()}
        print(json.dumps(result, ensure_ascii=False), flush=True)
        self.start(victim, {**self.app_env, "SENTRIX_ROLE": "worker", "SENTRIX_WORKER_ID": victim, "SENTRIX_INFERENCE_URL": f"http://127.0.0.1:{INFERENCE}"}, WORKERS[victim])
        self.wait_health(WORKERS[victim])
        time.sleep(30)
        return result

    def close(self, results):
        for name in reversed(list(self.processes)):
            self.processes[name].terminate()
            try:
                self.processes[name].wait(25)
            except subprocess.TimeoutExpired:
                self.processes[name].kill()
        for process in self.media:
            process.terminate()
        try:
            summary = {"meta_p95_total_ms": META_P95_TOTAL_MS, **results,
                       "alertas_integridad": {
                           "duplicadas_por_deteccion": self.db.execute("SELECT count(*) FROM (SELECT detection_id FROM alerts GROUP BY 1 HAVING count(*) > 1) x").fetchone()[0],
                           "cerradas_sin_fin": self.db.execute("SELECT count(*) FROM alerts WHERE status='closed' AND timestamp_fin IS NULL").fetchone()[0],
                           "fin_antes_de_inicio": self.db.execute("SELECT count(*) FROM alerts WHERE timestamp_fin < timestamp_inicio").fetchone()[0],
                           "por_clase_y_estado": [list(map(str, r)) for r in self.db.execute("SELECT clase, status, coalesce(interruption_reason,''), count(*) FROM alerts GROUP BY 1,2,3 ORDER BY 1,2,3").fetchall()],
                           "activas_por_sesion_max": self.db.execute("SELECT coalesce(max(c),0) FROM (SELECT session_id, count(*) c FROM alerts WHERE status='active' GROUP BY 1) x").fetchone()[0]},
                       "detecciones_solapadas_entre_sesiones": self.db.execute("""
                           WITH s AS (SELECT camera, session_id, min(fecha_hora) a, max(fecha_hora) b FROM detections WHERE session_id IS NOT NULL GROUP BY 1,2)
                           SELECT count(*) FROM s x JOIN s y ON x.camera=y.camera AND x.session_id<y.session_id AND x.a<y.b AND y.a<x.b""").fetchone()[0],
                       "pipeline_config": [m for (m,) in self.db.execute("SELECT DISTINCT message FROM inference_logs WHERE event_type='pipeline_config'").fetchall()]}
            (OUT / ("resumen_recursos.json" if "recursos" in sys.argv else "resumen.json")).write_text(json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8")
            print(json.dumps(summary, ensure_ascii=False)[:3000], flush=True)
        finally:
            self.db.close()
            self.admin.execute(sql.SQL("DROP SCHEMA {} CASCADE").format(sql.Identifier(self.schema)))
            self.admin.close()
            for log in self.logs:
                log.close()
            print("esquema temporal borrado", flush=True)


def main():
    run = Run()
    results = {}
    try:
        run.media_up()
        run.start("inference", run.inference_env, INFERENCE)
        results["health_inferencia"] = {k: v for k, v in run.wait_health(INFERENCE, needs_model=True).items() if k != "providers"}
        run.start("api", {**run.app_env, "SENTRIX_ROLE": "api"}, API)
        run.wait_health(API)
        worker_env = {**run.app_env, "SENTRIX_ROLE": "worker", "SENTRIX_INFERENCE_URL": f"http://127.0.0.1:{INFERENCE}"}
        for name, port in WORKERS.items():
            run.start(name, {**worker_env, "SENTRIX_WORKER_ID": name}, port)
            run.wait_health(port)
        print(time.strftime("%H:%M:%S"), "servicios listos", flush=True)
        if "recursos" in sys.argv:
            run.add("fuente1")
            run.wait_cameras(["fuente1"])
            time.sleep(CALENTAMIENTO)
            results["R1"] = run.phase("R1_recursos_una_fuente", ["fuente1"], 180)["recursos"]
            run.add("fuente2")
            run.wait_cameras(["fuente1", "fuente2"])
            time.sleep(CALENTAMIENTO)
            results["R2"] = run.phase("R2_recursos_dos_fuentes", ["fuente1", "fuente2"], 180)["recursos"]
            return
        run.add("fuente1")
        run.wait_cameras(["fuente1"])
        time.sleep(CALENTAMIENTO)
        results["F1"] = run.phase("F1_una_fuente", ["fuente1"], DURACION)["recursos"]
        run.add("fuente2")
        run.wait_cameras(["fuente1", "fuente2"])
        time.sleep(CALENTAMIENTO)
        results["F2"] = run.phase("F2_dos_fuentes", ["fuente1", "fuente2"], DURACION)["recursos"]
        results["caidas"] = [run.kill_trial(n, ["fuente1", "fuente2"]) for n in (1, 2, 3)]
        (OUT / "caidas.json").write_text(json.dumps(results["caidas"], indent=2, ensure_ascii=False), encoding="utf-8")
        run.add("fuente3", "fuente4")
        run.wait_cameras(list(FUENTES))
        time.sleep(CALENTAMIENTO)
        results["F4"] = run.phase("F4_clases", list(FUENTES), 300)["recursos"]
    finally:
        run.close(results)


if __name__ == "__main__":
    main()
