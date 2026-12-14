r"""Mide una etapa de la prueba con el híbrido en Azure: cámaras, VMs, GPU, red, latencia y alertas. Neon solo lectura.

Uso (con el .venv del repo): python medir_etapa.py E4 180   → guarda resultados_hibrido/E4.json
"""
import json
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

from azure_comun import HERE, load_nodes, ssh
import workers_azure as w

OUT = HERE / "resultados_hibrido"
BLOCKS_PER_SECOND = 30 / 16
UNITS = {"B": 1e-6, "kB": 1e-3, "KiB": 1 / 1024, "MB": 1, "MiB": 1, "GB": 1e3, "GiB": 1024}


def size_mb(text):
    text = text.strip()
    number = "".join(c for c in text if c in "0123456789.")
    return float(number) * UNITS.get(text[len(number):].strip(), 1)


def status(c):
    rows = {}
    for source, worker, payload in c.execute("SELECT source_id, worker_id, status_json FROM source_status").fetchall():
        data = json.loads(payload)
        rows[source] = {"worker": worker, "status": data.get("status"), **{k: data.get(k) or 0 for k in ("windows_processed", "windows_dropped", "processing_errors")}}
    return rows


def sample_node(user, node, out):
    r = ssh(user, node, "sudo docker stats --no-stream --format '{{.CPUPerc}};{{.MemUsage}};{{.NetIO}}' sx-worker", check=False, timeout=30)
    try:
        cpu, memory, net = r.stdout.strip().split(";")
        out[node["name"]].append({"cpu": float(cpu.rstrip("%")) / 100, "mem": size_mb(memory.split("/")[0]), "tx": size_mb(net.split("/")[1])})
    except (ValueError, IndexError):
        pass


def gpu():
    output = subprocess.run(["nvidia-smi", "--query-gpu=utilization.gpu,memory.used", "--format=csv,noheader,nounits"], capture_output=True, text=True).stdout.strip()
    return [int(v) for v in output.split(", ")]


def main():
    name, duration = sys.argv[1], float(sys.argv[2])
    nodes, user = load_nodes()
    c = w.read_only_connection()
    since = c.execute("SELECT to_char(now() at time zone 'utc', 'YYYY-MM-DD\"T\"HH24:MI:SS')").fetchone()[0]
    first, t0 = status(c), time.time()
    samples, gpus = {n["name"]: [] for n in nodes}, []
    while time.time() - t0 < duration:
        vms = w.az_vms() if not gpus or len(gpus) % 6 == 0 else vms
        threads = [threading.Thread(target=sample_node, args=(user, n, samples)) for n in nodes if vms.get("sx-" + n["name"]) == "VM running"]
        [t.start() for t in threads]
        [t.join() for t in threads]
        gpus.append(gpu())
        time.sleep(8)
    last, elapsed = status(c), time.time() - t0
    active = {s: r for s, r in last.items() if s in first}
    cameras = {s: {"worker": r["worker"], "bloques": r["windows_processed"] - first[s]["windows_processed"],
                   "descartados": r["windows_dropped"] - first[s]["windows_dropped"],
                   "errores": r["processing_errors"] - first[s]["processing_errors"], "estado": r["status"]} for s, r in active.items()}
    expected = elapsed * BLOCKS_PER_SECOND
    for row in cameras.values():
        row["pct"] = round(100 * row["bloques"] / expected, 1)
    q = """SELECT count(*), percentile_cont(.5) WITHIN GROUP (ORDER BY inference_ms), percentile_cont(.95) WITHIN GROUP (ORDER BY inference_ms),
           percentile_cont(.5) WITHIN GROUP (ORDER BY processing_ms), percentile_cont(.95) WITHIN GROUP (ORDER BY processing_ms)
           FROM inference_logs WHERE event_type='inference_completed' AND fecha_hora > %s"""
    n, *pcts = c.execute(q, (since,)).fetchone()
    node_rows = {}
    for node, rows in samples.items():
        if len(rows) > 1:
            node_rows[node] = {"cpu_media": round(statistics.fmean(r["cpu"] for r in rows), 3), "cpu_max": round(max(r["cpu"] for r in rows), 3),
                               "ram_max_mb": round(max(r["mem"] for r in rows)), "enviado_mb": round(rows[-1]["tx"] - rows[0]["tx"], 1), "muestras": len(rows)}
    report = {"nombre": name, "segundos": round(elapsed, 1), "vms": w.az_vms(), "camaras": cameras, "nodos": node_rows,
              "reparto": dict(c.execute("SELECT worker_id, count(*) FROM camera_leases WHERE expires_at > now() GROUP BY 1").fetchall()),
              "total": {"camaras": len(cameras), "bloques": sum(r["bloques"] for r in cameras.values()), "esperados": round(expected * len(cameras)),
                        "pct": round(100 * sum(r["bloques"] for r in cameras.values()) / (expected * len(cameras)), 1) if cameras else None,
                        "descartados": sum(r["descartados"] for r in cameras.values()), "errores": sum(r["errores"] for r in cameras.values())},
              "latencia_ms": {"n": n, "inf_p50": round(pcts[0], 1) if pcts[0] else None, "inf_p95": round(pcts[1], 1) if pcts[1] else None,
                              "proc_p50": round(pcts[2], 1) if pcts[2] else None, "proc_p95": round(pcts[3], 1) if pcts[3] else None},
              "gpu": {"uso_medio": round(statistics.fmean(g[0] for g in gpus), 1), "vram_max_mib": max(g[1] for g in gpus)},
              "eventos": dict((f"{a}/{b}", int(n)) for a, b, n in c.execute("SELECT event_type, level, count(*) FROM inference_logs WHERE fecha_hora > %s AND event_type <> 'inference_completed' GROUP BY 1,2", (since,)).fetchall()),
              "alertas": [list(map(str, r)) for r in c.execute("SELECT status, coalesce(interruption_reason,''), count(*) FROM alerts WHERE fecha_hora > %s GROUP BY 1,2", (since,)).fetchall()]}
    c.close()
    OUT.mkdir(exist_ok=True)
    (OUT / f"{name}.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: report[k] for k in ("nombre", "segundos", "vms", "reparto", "total", "latencia_ms", "gpu", "nodos", "eventos", "alertas")}, ensure_ascii=False))
    for source, row in sorted(cameras.items()):
        print(" ", source, row)


if __name__ == "__main__":
    main()
