"""Resume resultados/<escenario>/ en resultados/resumen.csv y resumen.md (y gráficos si hay matplotlib).

Solo cuenta lo ocurrido entre measure_start y measure_end de cada escenario.
"""
import csv
import json
import statistics
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "resultados"
FPS, STRIDE = 30, 64  # una ventana VideoMAE cada 64 frames


def pct(values, q):
    if not values:
        return None
    values = sorted(values)
    k = (len(values) - 1) * q
    low, high = int(k), min(int(k) + 1, len(values) - 1)
    return round(values[low] + (values[high] - values[low]) * (k - low), 1)


def mean(values):
    return round(statistics.fmean(values), 1) if values else None


def read(path):
    with open(path, encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def gpu_rows(path):
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 3:
            continue
        try:
            wall = datetime.strptime(parts[0], "%Y/%m/%d %H:%M:%S.%f").timestamp()
            rows.append((wall, float(parts[1]), float(parts[2])))
        except ValueError:
            continue
    return rows


def summarize(folder):
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    if "measure_start" not in meta:
        return {"escenario": meta["name"], "error": "no llegó a medir"}
    start, end = meta["measure_start"], meta["measure_end"]
    seconds = end - start
    windows, before = [], {}
    for path in folder.glob("ventanas_*.csv"):
        for row in read(path):
            wall = float(row["wall"])
            key = (row["process"], row["source_id"])
            if wall < start:
                before[key] = int(row["dropped"])
            elif wall <= end:
                windows.append(row)
    last = {}
    for row in windows:
        last[(row["process"], row["source_id"])] = int(row["dropped"])
    dropped = sum(value - before.get(key, 0) for key, value in last.items())
    latency = [float(r["latency_ms"]) for r in windows]
    inference = [float(r["inference_ms"]) for r in windows if r["inference_ms"]]
    storage = [float(r["processing_ms"]) - float(r["inference_ms"]) for r in windows if r["inference_ms"]]
    wait = [float(r["queue_wait_ms"]) for r in windows]
    expected = meta["cameras"] * seconds * FPS / STRIDE
    events = []
    for path in folder.glob("eventos_*.csv"):
        events += [r for r in read(path) if start <= float(r["wall"]) <= end]
    interrupted = {}
    for event in events:
        if event["event_type"] == "alert_interrupted":
            reason = event["message"].split(": ", 1)[-1]
            interrupted[reason] = interrupted.get(reason, 0) + 1
    resources = read(folder / "recursos.csv")
    baseline = [float(r["cpu_pct_machine"]) for r in resources if r["process"] == "_sistema"
                and meta.get("baseline_start", 0) <= float(r["wall"]) <= meta.get("baseline_end", 0)
                and r["cpu_pct_machine"]]
    system = [float(r["cpu_pct_machine"]) for r in resources if r["process"] == "_sistema"
              and start <= float(r["wall"]) <= end and r["cpu_pct_machine"]]
    backend_cpu, rss = {}, {}
    for r in resources:
        if r["process"] != "_sistema" and start <= float(r["wall"]) <= end:
            backend_cpu.setdefault(r["process"], []).append(float(r["cpu_pct_machine"]))
            rss[r["process"]] = max(rss.get(r["process"], 0), float(r["rss_mb"]))
    gpu = gpu_rows(folder / "gpu.csv")
    gpu_base = [m for w, u, m in gpu if meta.get("baseline_start", 0) <= w <= meta.get("baseline_end", 0)]
    gpu_run = [(u, m) for w, u, m in gpu if start <= w <= end]
    per_process = {}
    for row in windows:
        per_process.setdefault(row["process"], set()).add(row["source_id"])
    killed = meta.get("killed") or {}
    return {
        "escenario": meta["name"], "camaras": meta["cameras"],
        "procesos": ("1 all" if meta["workers"] == 0 else f"api + {meta['workers']} workers")
                    + (" + inferencia" if meta.get("inference") else ""),
        "reparto": " / ".join(f"{p}:{len(s)}" for p, s in sorted(per_process.items())),
        "segundos": round(seconds),
        "ventanas_esperadas": round(expected), "ventanas_procesadas": len(windows),
        "procesadas_pct": round(100 * len(windows) / expected, 1) if expected else None,
        "descartadas_cola": dropped,
        "latencia_p50_ms": pct(latency, .5), "latencia_p95_ms": pct(latency, .95),
        "latencia_max_ms": pct(latency, 1),
        "inferencia_p50_ms": pct(inference, .5), "inferencia_p95_ms": pct(inference, .95),
        "guardado_p50_ms": pct(storage, .5), "guardado_p95_ms": pct(storage, .95),
        "espera_cola_p50_ms": pct(wait, .5), "espera_cola_p95_ms": pct(wait, .95),
        "cpu_maquina_base_pct": mean(baseline), "cpu_maquina_pct": mean(system),
        "cpu_backend_pct": round(sum(mean(v) for v in backend_cpu.values()), 1) if backend_cpu else None,
        "ram_backend_mb": round(sum(rss.values())),
        "gpu_uso_pct": mean([u for u, m in gpu_run]),
        "vram_base_mb": mean(gpu_base), "vram_mb": mean([m for u, m in gpu_run]),
        "arranque_s": meta.get("startup_seconds"), "asignacion_s": meta.get("assign_seconds"),
        "alertas_interrumpidas": "; ".join(f"{k}={v}" for k, v in sorted(interrupted.items())) or "0",
        "worker_caido": killed.get("worker", ""), "camaras_perdidas": len(killed.get("cameras", [])) or "",
        "recuperacion_s": killed.get("recovery_seconds", ""),
    }


SERIES = (("1 proceso (all)", "A", "#2f6db5"), ("API + 2 workers", "x2", "#d9822b"),
          ("API + 3 workers", "x3", "#3a9a5b"))


def svg_panel(x0, title, unit, ymax, values):
    """Un panel de líneas: values = [(color, etiqueta, [(cámaras, valor)], discontinua)]."""
    w, h, left, top = 420, 260, 56, 40
    px = lambda c: x0 + left + (c - 1) / 6 * (w - left - 20)
    py = lambda v: top + (1 - min(v, ymax) / ymax) * (h - top - 40)
    parts = [f'<text x="{x0 + w / 2}" y="20" text-anchor="middle" font-weight="600">{title}</text>']
    for i in range(5):
        v = ymax * i / 4
        parts.append(f'<line x1="{px(1)}" x2="{px(7)}" y1="{py(v)}" y2="{py(v)}" stroke="#ddd"/>'
                     f'<text x="{px(1) - 6}" y="{py(v) + 4}" text-anchor="end">{v:g}{unit}</text>')
    for c in range(1, 8):
        parts.append(f'<text x="{px(c)}" y="{h - 18}" text-anchor="middle">{c}</text>')
    parts.append(f'<text x="{x0 + w / 2}" y="{h - 2}" text-anchor="middle">cámaras</text>')
    for color, _, points, dashed in values:
        if not points:
            continue
        path = " ".join(f"{px(c):.1f},{py(v):.1f}" for c, v in points)
        dash = ' stroke-dasharray="5 4" opacity=".6"' if dashed else ""
        parts.append(f'<polyline points="{path}" fill="none" stroke="{color}" stroke-width="2.5"{dash}/>')
        parts += [f'<circle cx="{px(c):.1f}" cy="{py(v):.1f}" r="4" fill="{color}"/>' for c, v in points]
    return parts


def save_svg(parts, legend, filename):
    for i, (label, color, dashed) in enumerate(legend):
        x = 30 + i * (820 // len(legend))
        dash = ' stroke-dasharray="5 4"' if dashed else ""
        parts.append(f'<line x1="{x}" x2="{x + 18}" y1="278" y2="278" stroke="{color}" stroke-width="3"{dash}/>'
                     f'<text x="{x + 24}" y="282">{label}</text>')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" width="860" height="295" font-family="Segoe UI, sans-serif" '
           'font-size="12" fill="#222"><rect width="100%" height="100%" fill="#fff"/>' + "".join(parts) + "</svg>")
    (RESULTS / filename).write_text(svg, encoding="utf-8")


def plot_phases(rows):
    """Fase 1 (cada worker con su modelo) frente a fase 2 (servidor de inferencia compartido)."""
    ok = [r for r in rows if "error" not in r and "-B" in "-" + r["escenario"]]
    series = []
    for label, phase2, workers, color in (("Fase 1 · 2 workers", False, "x2", "#d9822b"),
                                          ("Fase 1 · 3 workers", False, "x3", "#3a9a5b"),
                                          ("Fase 2 · 2 workers", True, "x2", "#d9822b"),
                                          ("Fase 2 · 3 workers", True, "x3", "#3a9a5b")):
        selected = sorted((r for r in ok if r["escenario"].startswith("F2-") == phase2
                           and r["escenario"].endswith(workers)), key=lambda r: r["camaras"])
        series.append((label, color, not phase2, selected))
    if not any(s[3] for s in series if not s[2]):
        return False
    latency = [(c, l, [(r["camaras"], r["latencia_p95_ms"] / 1000) for r in rs], d) for l, c, d, rs in series]
    processed = [(c, l, [(r["camaras"], r["procesadas_pct"]) for r in rs], d) for l, c, d, rs in series]
    parts = svg_panel(0, "Latencia p95 (discontinua = fase 1)", " s", 10, latency)
    parts += svg_panel(440, "Ventanas procesadas / esperadas", "%", 100, processed)
    save_svg(parts, [(l, c, d) for l, c, d, _ in series], "fase1_vs_fase2.svg")
    return True


def plots(rows):
    ok = [r for r in rows if "error" not in r and r["escenario"][0] in "AB"]
    series = []
    for label, key, color in SERIES:
        selected = sorted((r for r in ok if (r["escenario"].startswith("A") if key == "A"
                                             else r["escenario"].endswith(key))), key=lambda r: r["camaras"])
        series.append((label, color, selected))
    latency = [(color, label, [(r["camaras"], r["latencia_p95_ms"] / 1000) for r in rows], False)
               for label, color, rows in series]
    latency += [(color, label, [(r["camaras"], r["latencia_p50_ms"] / 1000) for r in rows], True)
                for label, color, rows in series]
    processed = [(color, label, [(r["camaras"], r["procesadas_pct"]) for r in rows], False)
                 for label, color, rows in series]
    parts = svg_panel(0, "Latencia p95 (línea) y p50 (discontinua)", " s", 10, latency)
    parts += svg_panel(440, "Ventanas procesadas / esperadas", "%", 100, processed)
    save_svg(parts, [(label, color, False) for label, color, _ in series], "latencia_y_ventanas.svg")
    return True


def main():
    rows = [summarize(folder) for folder in sorted(RESULTS.iterdir())
            if folder.is_dir() and (folder / "meta.json").exists()]
    columns = list(dict.fromkeys(k for row in rows for k in row))
    with open(RESULTS / "resumen.csv", "w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, columns)
        writer.writeheader()
        writer.writerows(rows)
    table = ["| " + " | ".join(columns) + " |", "|" + "---|" * len(columns)]
    table += ["| " + " | ".join("" if row.get(c) is None else str(row.get(c)) for c in columns) + " |"
              for row in rows]
    (RESULTS / "resumen.md").write_text("\n".join(table) + "\n", encoding="utf-8")
    print("\n".join(table))
    print("gráficos:", plots(rows), plot_phases(rows))


if __name__ == "__main__":
    main()
