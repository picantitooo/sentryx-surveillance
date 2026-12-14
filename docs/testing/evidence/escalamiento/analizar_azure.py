"""Resume resultados/<escenario>/ por fase y por nodo: ventanas, latencia, CPU, red y tiempos de reasignación.

Uso: python analizar_azure.py H3      (genera resultados/H3/resumen.md)
"""
import csv
import json
import statistics
import sys
from pathlib import Path

WINDOW_SECONDS = 64 / 30
UNITS = {"B": 1e-6, "kB": 1e-3, "KiB": 1 / 1024, "MB": 1, "MiB": 1, "GB": 1e3, "GiB": 1024}


def read(path):
    with open(path, encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def pct(values, q):
    if not values:
        return None
    values = sorted(values)
    k = (len(values) - 1) * q
    low, high = int(k), min(int(k) + 1, len(values) - 1)
    return round(values[low] + (values[high] - values[low]) * (k - low), 2)


def size_mb(text):
    text = text.strip()
    number = "".join(c for c in text if c in "0123456789.")
    return float(number) * UNITS.get(text[len(number):].strip(), 1)


def load_windows(folder, offsets):
    windows = []
    for file in sorted(folder.glob("w*/ventanas_w*.csv")):
        node = file.parent.name
        for row in read(file):
            windows.append({"wall": float(row["wall"]) - offsets.get(node, 0), "node": node,
                            "latency": float(row["latency_ms"]) / 1000, "queue": float(row["queue_wait_ms"]) / 1000})
    return windows


def load_resources(folder, offsets):
    usage = []
    for file in sorted(folder.glob("w*/recursos_w*.csv")):
        node = file.parent.name
        for row in read(file):
            try:
                cpu, memory, net = row["stats"].split(";")
                usage.append({"wall": float(row["wall"]) - offsets.get(node, 0), "node": node,
                              "cores": float(cpu.rstrip("%")) / 100, "mem": size_mb(memory.split("/")[0]),
                              "tx": size_mb(net.split("/")[1])})
            except (AttributeError, ValueError, IndexError, KeyError):
                continue  # la última muestra de un contenedor muerto viene vacía
    return usage


def transition_times(folder, meta):
    """Segundos desde cada evento hasta que las cámaras afectadas vuelven a 'receiving' en otro worker o en el nuevo."""
    results = []
    path = folder / "fuentes.csv"
    if not path.exists():
        return results
    rows = [(float(r["wall"]), r["source_id"], r["status"], r["worker_id"]) for r in read(path)]
    for event in meta["events"]:
        wall, node = event["wall"], event["node"]
        latest = {}
        for row in rows:
            if row[0] <= wall:
                latest[row[1]] = row
        if event["kind"] == "kill":
            affected = {source for source, row in latest.items() if row[3] == node}
            done = lambda row: row[2] == "receiving" and row[3] not in (node, "", None)  # noqa: E731
        else:
            affected = {source for source, row in latest.items() if row[2] != "receiving"}
            done = lambda row: row[2] == "receiving" and row[3] == node  # noqa: E731
        recovered = {}
        for row in rows:
            if row[0] > wall and row[1] in affected and row[1] not in recovered and done(row):
                recovered[row[1]] = row[0] - wall
        results.append({"event": event["kind"], "node": node, "affected": len(affected), "recovered": len(recovered),
                        "seconds": round(max(recovered.values()), 1) if recovered else None})
    return results


def main(name):
    folder = Path(__file__).resolve().parent / "resultados" / name
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    offsets = meta.get("clock_offset", {})
    windows, usage = load_windows(folder, offsets), load_resources(folder, offsets)
    lines = [f"# {name}: escalamiento horizontal en Azure", "",
             f"{meta['cameras']} cámaras, capacidad {meta['capacity']} por worker, rutas {', '.join(meta['paths'])}. "
             "Latencia: desde que se completa la ventana hasta que se guarda la detección.", "",
             "| Fase | Nodos | Cámaras esperadas | Ventanas | Completadas | p50 (s) | p95 (s) | Máx (s) | Cola p95 (s) |",
             "|---|---|---|---|---|---|---|---|---|"]
    for phase in meta["phases"]:
        inside = [w for w in windows if phase["start"] <= w["wall"] < phase["end"]]
        expected = phase["expected_cameras"] * (phase["end"] - phase["start"]) / WINDOW_SECONDS
        latency = [w["latency"] for w in inside]
        lines.append(f"| {phase['label']} | {len(phase['active'])} | {phase['expected_cameras']} | {len(inside)} | "
                     f"{100 * len(inside) / expected:.0f} % | {pct(latency, .5)} | {pct(latency, .95)} | "
                     f"{round(max(latency), 2) if latency else None} | {pct([w['queue'] for w in inside], .95)} |")
    start, end = meta["phases"][0]["start"], meta["phases"][-1]["end"]
    lines += ["", "## Por nodo (toda la medición)", "",
              "| Nodo | Ventanas | p50 (s) | p95 (s) | CPU media (núcleos) | CPU p95 | RAM máx (MB) | Enviado (GB) |",
              "|---|---|---|---|---|---|---|---|"]
    for node in sorted({w["node"] for w in windows} | {u["node"] for u in usage}):
        latency = [w["latency"] for w in windows if w["node"] == node and start <= w["wall"] < end]
        rows = [u for u in usage if u["node"] == node and start <= u["wall"] < end]
        live = [u["cores"] for u in rows if u["mem"] > 0]
        # Tras un `docker kill` el contador vuelve a 0: se usa la última muestra del contenedor vivo.
        alive = [u for u in rows if u["mem"] > 0]
        sent = round((alive[-1]["tx"] - alive[0]["tx"]) / 1000, 2) if len(alive) > 1 else None
        lines.append(f"| {node} | {len(latency)} | {pct(latency, .5)} | {pct(latency, .95)} | "
                     f"{round(statistics.fmean(live), 2) if live else None} | {pct(live, .95)} | "
                     f"{round(max(u['mem'] for u in rows)) if rows else None} | {sent} |")
    transitions = transition_times(folder, meta)
    if transitions:
        lines += ["", "## Reasignación", "", "| Evento | Nodo | Cámaras afectadas | Recuperadas | Tiempo hasta la última (s) |",
                  "|---|---|---|---|---|"]
        lines += [f"| {t['event']} | {t['node']} | {t['affected']} | {t['recovered']} | {t['seconds']} |"
                  for t in transitions]
    (folder / "resumen.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("\n".join(lines))


if __name__ == "__main__":
    main(sys.argv[1])
