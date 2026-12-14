"""Gráficos del informe de la fase 2 a partir de los datos de resultados/ (PNG para Notion).

Uso (con matplotlib, por ejemplo en %TEMP%\\sx16): python graficos_fase2.py
"""
import csv
import glob
import json
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

HERE = Path(__file__).resolve().parent
RESULTS = HERE / "resultados"
OUT = RESULTS / "graficos_fase2"
OUT.mkdir(exist_ok=True)

# Paleta validada (scripts/validate_palette.js, modo claro): azul, naranja, verde agua; gris para "antes".
SURFACE, INK, INK2, GRID = "#fcfcfb", "#0b0b0b", "#52514e", "#e6e5e0"
BLUE, ORANGE, AQUA, GRAY = "#2a78d6", "#eb6834", "#1baf7a", "#a3a29c"

plt.rcParams.update({
    "font.family": "Segoe UI", "font.size": 11, "text.color": INK, "axes.labelcolor": INK2,
    "axes.edgecolor": GRID, "xtick.color": INK2, "ytick.color": INK2, "axes.facecolor": SURFACE,
    "figure.facecolor": SURFACE, "axes.grid": True, "grid.color": GRID, "grid.linewidth": 0.8,
    "axes.spines.top": False, "axes.spines.right": False, "axes.titleweight": "semibold",
    "axes.titlesize": 13, "axes.titlelocation": "left", "axes.axisbelow": True,
})


def rows(path):
    with open(path, encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def windows(name):
    folder = RESULTS / name
    meta = json.loads((folder / "meta.json").read_text(encoding="utf-8"))
    data = [row for path in folder.glob("ventanas_w*.csv") for row in rows(path)]
    return meta, data


def events(name):
    return [row for path in (RESULTS / name).glob("eventos_w*.csv") for row in rows(path)]


summary = {row["escenario"]: row for row in rows(RESULTS / "resumen.csv")}


def es(value, decimals=2):
    """Número con coma decimal, como el informe."""
    return f"{value:.{decimals}f}".replace(".", ",")


COMMA = FuncFormatter(lambda v, _: f"{v:g}".replace(".", ","))


def save(fig, name):
    for ax in fig.axes:
        if ax.axison and ax.get_yscale() == "linear":
            ax.yaxis.set_major_formatter(COMMA)
    fig.savefig(OUT / name, dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("Guardado", name)


def label_bars(ax, bars, fmt):
    for bar in bars:
        ax.annotate(fmt(bar.get_height()), (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                    xytext=(0, 4), textcoords="offset points", ha="center", va="bottom", fontsize=10, color=INK)


# 1. Arquitectura antes y después ------------------------------------------------------------------
def box(ax, x, y, w, h, text, color, fill="#ffffff", bold=False):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                linewidth=1.6, edgecolor=color, facecolor=fill))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=10.5,
            fontweight="semibold" if bold else "normal", color=INK)


def arrow(ax, start, end, color=INK2):
    ax.add_patch(FancyArrowPatch(start, end, arrowstyle="-|>", mutation_scale=12, linewidth=1.3, color=color))


fig, axes = plt.subplots(1, 2, figsize=(13, 5.2))
for ax, title in zip(axes, ("Fase 1: cada worker carga su modelo",
                            "Fase 2: un solo servidor de inferencia")):
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 8.6)
    ax.axis("off")
    ax.set_title(title)
for ax, phase2 in ((axes[0], False), (axes[1], True)):
    # Cámaras a la izquierda, workers al centro y, a la derecha, el servidor (fase 2) y Neon.
    box(ax, 0.1, 3.5, 1.9, 1.4, "Cámaras\n(MediaMTX)", GRAY)
    box(ax, 7.3, 0.4, 2.5, 1.3, "Neon\n(PostgreSQL)", GRAY)
    width = 3.0 if phase2 else 3.6
    for i, y in enumerate((5.9, 3.6, 1.3)):
        text = f"Worker {i + 1}\nrecorta y guarda" if phase2 else f"Worker {i + 1}\n+ VideoMAE (~2 GB)"
        box(ax, 2.9, y, width, 1.2, text, BLUE if phase2 else ORANGE, bold=not phase2)
        arrow(ax, (2.0, 4.2), (2.9, y + 0.6))
        arrow(ax, (2.9 + width, y + 0.45), (7.3, 1.05))
        if phase2:
            arrow(ax, (2.9 + width, y + 0.75), (7.3, 6.6))
    if phase2:
        box(ax, 7.3, 5.6, 2.5, 2.0, "Servidor de\ninferencia\n(1 VideoMAE,\nen la GPU)", AQUA, bold=True)
        caption = "VRAM total: 3,2 GB (fija)  ·  7 cámaras: 100 % de ventanas"
    else:
        caption = "VRAM total: 7,6 de 8 GB  ·  7 cámaras: 49 % de ventanas"
    ax.text(5, -0.5, caption, ha="center", fontsize=11, color=INK)
save(fig, "1_arquitectura.png")

# 1b. VRAM por escenario -----------------------------------------------------------------------------
labels = ["2 workers\n4 cámaras", "2 workers\n7 cámaras", "3 workers\n4 cámaras", "3 workers\n7 cámaras"]
keys = ["B4x2", "B7x2", "B4x3", "B7x3"]
before = [float(summary[k]["vram_mb"]) / 1000 for k in keys]
after = [float(summary["F2-" + k]["vram_mb"]) / 1000 for k in keys]
fig, ax = plt.subplots(figsize=(10, 4.6))
x = range(len(keys))
b1 = ax.bar([i - 0.19 for i in x], before, 0.36, color=GRAY, edgecolor=SURFACE, linewidth=2, label="Fase 1")
b2 = ax.bar([i + 0.19 for i in x], after, 0.36, color=BLUE, edgecolor=SURFACE, linewidth=2, label="Fase 2")
ax.axhline(8, color=ORANGE, linewidth=1.5, linestyle="--")
ax.text(3.55, 8.1, "límite de la GPU (8 GB)", ha="right", va="bottom", color=INK2, fontsize=10)
for bar in b1:  # dentro de la barra: arriba está la línea del límite
    ax.annotate(es(bar.get_height(), 1), (bar.get_x() + bar.get_width() / 2, bar.get_height()),
                xytext=(0, -6), textcoords="offset points", ha="center", va="top", fontsize=10, color=INK)
label_bars(ax, b2, lambda v: es(v, 1))
ax.set_xticks(list(x), labels)
ax.set_ylim(0, 10)
ax.set_ylabel("VRAM usada en la GPU (GB)")
ax.set_title("VRAM: con un solo modelo queda fija")
ax.legend(frameon=False, loc="upper left", ncol=2)
ax.grid(axis="x", visible=False)
save(fig, "1b_vram_por_escenario.png")


# Línea de tiempo de latencia por ventana ------------------------------------------------------------
def timeline(name, highlight=(), title="", spans=(), marks=(), errors=None, filename=""):
    meta, data = windows(name)
    start = meta["measure_start"]
    fig, ax = plt.subplots(figsize=(11, 4.4))
    for index, (label, color, a, b) in enumerate(spans):
        ax.axvspan(a - start, b - start, color=color, alpha=0.13, linewidth=0)
        ax.text((a + b) / 2 - start, 0.98 - 0.08 * index, label, transform=ax.get_xaxis_transform(),
                ha="center", va="top", fontsize=10, color=INK)
    rest = [r for r in data if r["source_id"] not in highlight and start <= float(r["wall"]) <= meta["measure_end"]]
    ax.scatter([float(r["wall"]) - start for r in rest], [float(r["latency_ms"]) / 1000 for r in rest],
               s=14, color=BLUE, alpha=0.55, linewidths=0,
               label="Otras cámaras" if highlight else "Ventanas de las 6 cámaras")
    if highlight:
        hot = [r for r in data if r["source_id"] in highlight and start <= float(r["wall"]) <= meta["measure_end"]]
        ax.scatter([float(r["wall"]) - start for r in hot], [float(r["latency_ms"]) / 1000 for r in hot],
                   s=22, color=ORANGE, linewidths=0, label="Cámaras del worker caído")
    if errors:
        ax.scatter([t - start for t in errors], [0.05] * len(errors), marker="|", s=90, color="#e34948",
                   label="Ventana con error (sin servidor)")
    for label, t in marks:
        ax.axvline(t - start, color=INK2, linewidth=1.2, linestyle="--")
        ax.text(t - start + 1.5, 0.80, label, transform=ax.get_xaxis_transform(), fontsize=10, color=INK)
    ax.set_xlim(0, meta["measure_end"] - start)
    ax.set_ylim(bottom=0)
    ax.set_xlabel("Segundos desde el inicio de la medición")
    ax.set_ylabel("Latencia por ventana (s)")
    ax.set_title(title)
    ax.legend(frameon=False, loc="upper right", bbox_to_anchor=(1, 0.88))
    save(fig, filename)


# 2. Caída de un worker
meta, _ = windows("F2-C6x3")
killed = meta["killed"]
timeline("F2-C6x3", highlight=set(killed["cameras"]),
         title="Caída de un worker: sus cámaras pasan a otro y el resto no se altera",
         spans=[("reasignación (31 s)", ORANGE, killed["at"], killed["at"] + killed["recovery_seconds"])],
         marks=[("worker terminado", killed["at"])], filename="2_caida_worker.png")

# 3. Caída del servidor de inferencia
meta, _ = windows("F2-D6x3")
outage = meta["inference_killed"]
errors = [float(e["wall"]) for e in events("F2-D6x3") if e["event_type"] == "inference_error"]
timeline("F2-D6x3", title="Caída del servidor de inferencia: 23 s sin detecciones y recuperación automática",
         spans=[("sin servidor (23 s)", "#e34948", outage["at"], outage["ready_at"]),
                ("ventanas atrasadas", ORANGE, outage["ready_at"], outage["ready_at"] + 20)],
         errors=errors, filename="3_caida_servidor.png")

# 4. Espera en cola según cámaras con alerta, y antes/después -------------------------------------
meta, data = windows("F2-B7x3-par-fp32")
data = [r for r in data if meta["measure_start"] <= float(r["wall"]) <= meta["measure_end"]]
evs = sorted(events("F2-B7x3-par-fp32"), key=lambda e: float(e["wall"]))
active, opened = {}, {}
for e in evs:
    if e["event_type"] == "alert_opened":
        opened[e["source_id"]] = float(e["wall"])
    elif e["event_type"] in ("alert_closed", "alert_interrupted") and e["source_id"] in opened:
        active.setdefault(e["source_id"], []).append((opened.pop(e["source_id"]), float(e["wall"])))
for camera, t in opened.items():
    active.setdefault(camera, []).append((t, float("inf")))
cameras = {r["source_id"] for r in data}


def alerts_at(t):
    return sum(any(a <= t <= b for a, b in active.get(c, [])) for c in cameras)


buckets = {}
for r in data:
    buckets.setdefault(alerts_at(float(r["wall"])), []).append(float(r["queue_wait_ms"]))
counts = [k for k in sorted(buckets) if len(buckets[k]) > 5]
p95 = [sorted(buckets[k])[int(.95 * (len(buckets[k]) - 1))] / 1000 for k in counts]

fig, axes = plt.subplots(1, 2, figsize=(13, 4.6), gridspec_kw={"width_ratios": [1.1, 1]})
ax = axes[0]
bars = ax.bar([str(k) for k in counts], p95, 0.6, color=ORANGE, edgecolor=SURFACE, linewidth=2)
label_bars(ax, bars, lambda v: es(v) + " s")
ax.set_xlabel("Cámaras con una alerta activa al mismo tiempo")
ax.set_ylabel("Espera en cola, p95 (s)")
ax.set_title("Antes: más alertas activas, más espera")
ax.grid(axis="x", visible=False)
ax.set_ylim(0, max(p95) * 1.2)
ax = axes[1]
metrics = [("p50", "latencia_p50_ms"), ("p95", "latencia_p95_ms"), ("máxima", "latencia_max_ms")]
old = [float(summary["F2-B7x3-par-fp32"][k]) / 1000 for _, k in metrics]
new = [float(summary["F2-B7x3-alertas"][k]) / 1000 for _, k in metrics]
x = range(len(metrics))
b1 = ax.bar([i - 0.19 for i in x], old, 0.36, color=GRAY, edgecolor=SURFACE, linewidth=2, label="Antes")
b2 = ax.bar([i + 0.19 for i in x], new, 0.36, color=BLUE, edgecolor=SURFACE, linewidth=2, label="Con la corrección")
label_bars(ax, b1, lambda v: es(v) + " s")
label_bars(ax, b2, lambda v: es(v) + " s")
ax.set_xticks(list(x), [m for m, _ in metrics])
ax.set_ylabel("Latencia por ventana (s)")
ax.set_title("7 cámaras: latencia antes y después")
ax.legend(frameon=False, loc="upper left")
ax.grid(axis="x", visible=False)
ax.set_ylim(0, max(old) * 1.25)
save(fig, "4_cola_alertas.png")

# 5. Lote variable -----------------------------------------------------------------------------------
batch = [1, 2, 3, 4, 6, 7]
per_clip = [59.0, 58.5, 59.5, 63.2, 193.3, 1338.0]
vram = [1541, 2568, 3609, 4650, 7771, 7774]
fig, axes = plt.subplots(1, 2, figsize=(13, 4.4))
ax = axes[0]
ax.plot(batch, per_clip, color=BLUE, linewidth=2, marker="o", markersize=8, markeredgecolor=SURFACE)
ax.set_yscale("log")
ax.set_yticks([50, 100, 200, 500, 1000, 2000], ["50", "100", "200", "500", "1.000", "2.000"])
ax.minorticks_off()
ax.set_xlabel("Clips por lote")
ax.set_ylabel("Tiempo por clip (ms, escala logarítmica)")
ax.set_title("Agrupar no acelera: ~59 ms por clip hasta 4")
for b, v in zip(batch, per_clip):
    ax.annotate(f"{v:,.0f}".replace(",", "."), (b, v), xytext=(-10, 8), textcoords="offset points",
                ha="right" if b == 6 else "center", fontsize=10)
ax = axes[1]
ax.plot(batch, [v / 1024 for v in vram], color=BLUE, linewidth=2, marker="o", markersize=8, markeredgecolor=SURFACE)
ax.axhline(8, color=ORANGE, linewidth=1.5, linestyle="--")
ax.text(1, 8.1, "límite de la GPU (8 GB)", va="bottom", color=INK2, fontsize=10)
ax.set_ylim(0, 9)
ax.set_xlabel("Clips por lote")
ax.set_ylabel("VRAM usada (GB)")
ax.set_title("Cada clip del lote suma ~1 GB; con 6 se llena")
save(fig, "5_lote_variable.png")

# 6. FP16 --------------------------------------------------------------------------------------------
fig, axes = plt.subplots(1, 3, figsize=(14, 4.4), gridspec_kw={"width_ratios": [1, 1, 2]})
for ax, title, values, unit in ((axes[0], "Modelo solo: tiempo por clip", [72, 36.5], "ms"),
                                (axes[1], "Modelo solo: VRAM", [1.3, 0.5], "GB")):
    bars = ax.bar(["FP32", "FP16"], values, 0.55, color=[GRAY, BLUE], edgecolor=SURFACE, linewidth=2)
    label_bars(ax, bars, lambda v, u=unit: f"{v:g} {u}".replace(".", ","))
    ax.set_title(title)
    ax.set_ylim(0, max(values) * 1.25)
    ax.grid(axis="x", visible=False)
ax = axes[2]
combos = ["F2-B7x3-par-fp32", "F2-B7x3-par-fp16", "F2-B7x3-alertas", "F2-B7x3-alertas-fp16"]
names = ["FP32\nsin corrección", "FP16\nsin corrección", "FP32\ncon corrección", "FP16\ncon corrección"]
values = [float(summary[c]["latencia_p95_ms"]) / 1000 for c in combos]
bars = ax.bar(names, values, 0.55, color=[GRAY, GRAY, BLUE, AQUA], edgecolor=SURFACE, linewidth=2)
label_bars(ax, bars, lambda v: es(v) + " s")
ax.set_title("Servidor, 7 cámaras: latencia p95")
ax.set_ylim(0, max(values) * 1.25)
ax.grid(axis="x", visible=False)
save(fig, "6_fp16.png")
