"""Resume el CSV por solicitud de locustfile.py: tabla por etapa (usuarios) y por ruta.

    python resumir.py out/render_raw.csv
"""
import csv
import sys
from collections import defaultdict


def pct(values, q):
    values = sorted(values)
    return values[min(len(values) - 1, int(round(q * (len(values) - 1))))] if values else 0.0


def main(path):
    stages = defaultdict(list)
    routes = defaultdict(list)
    with open(path, encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            item = (float(row["t"]), float(row["ms"]), row["ok"] == "1", row["estado"])
            stages[int(row["usuarios"])].append(item)
            routes[(int(row["usuarios"]), row["ruta"])].append(item)

    print("| Usuarios | Solicitudes | Sol./s | p50 (ms) | p95 (ms) | p99 (ms) | Máx (ms) | Errores |")
    print("| ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |")
    for users in sorted(stages):
        rows = stages[users]
        times = [r[1] for r in rows]
        span = max(r[0] for r in rows) - min(r[0] for r in rows) or 1
        errors = sum(1 for r in rows if not r[2])
        print(f"| {users} | {len(rows)} | {len(rows) / span:.1f} | {pct(times, .5):.0f} | {pct(times, .95):.0f} "
              f"| {pct(times, .99):.0f} | {max(times):.0f} | {errors} ({100 * errors / len(rows):.1f} %) |")

    print()
    print("| Usuarios | Ruta | Solicitudes | p50 (ms) | p95 (ms) | Errores | Estados |")
    print("| ---: | --- | ---: | ---: | ---: | ---: | --- |")
    for users, route in sorted(routes):
        rows = routes[(users, route)]
        times = [r[1] for r in rows]
        states = defaultdict(int)
        for r in rows:
            states[r[3]] += 1
        text = ", ".join(f"{k}×{v}" for k, v in sorted(states.items()))
        print(f"| {users} | `{route}` | {len(rows)} | {pct(times, .5):.0f} | {pct(times, .95):.0f} "
              f"| {sum(1 for r in rows if not r[2])} | {text} |")


if __name__ == "__main__":
    main(sys.argv[1])
