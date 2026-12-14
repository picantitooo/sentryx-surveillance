"""Ventanas y frames por segundo del worker en cada etapa de la rampa.

    python analizar_muestreo.py out/completo_muestreo.csv <inicio_rampa_unix> [segundos_por_etapa] [usuarios...]
"""
import csv
import sys
from collections import defaultdict


def main(path, start, stage_seconds=120, users=(10, 25, 50, 100)):
    samples = defaultdict(list)
    with open(path, encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            if row["fuente"] == "ERROR" or not row["respuesta"]:
                continue
            moment = (float(row["pedido"]) + float(row["respuesta"])) / 2
            samples[row["fuente"]].append((moment, int(row["frames"]), int(row["ventanas"]), row["estado"],
                                           float(row["respuesta"]) - float(row["pedido"])))
    phases = [("Sin carga", float("-inf"), start)]
    phases += [(f"{count} usuarios", start + i * stage_seconds, start + (i + 1) * stage_seconds)
               for i, count in enumerate(users)]
    print("| Etapa | Cámaras recibiendo | Ventanas/s por cámara | Frames/s por cámara | Respuesta de /sources (s) |")
    print("| --- | ---: | ---: | ---: | ---: |")
    for name, begin, end in phases:
        window_rates, frame_rates, delays, receiving = [], [], [], 0
        for source, rows in sorted(samples.items()):
            inside = [r for r in rows if begin <= r[0] < end]
            if len(inside) < 2 or inside[-1][1] == inside[0][1]:
                continue
            receiving += 1
            span = inside[-1][0] - inside[0][0]
            frame_rates.append((inside[-1][1] - inside[0][1]) / span)
            window_rates.append((inside[-1][2] - inside[0][2]) / span)
            delays += [r[4] for r in inside]
        if not window_rates:
            continue
        print(f"| {name} | {receiving} | {min(window_rates):.2f}–{max(window_rates):.2f} "
              f"| {min(frame_rates):.1f}–{max(frame_rates):.1f} | {sum(delays) / len(delays):.2f} |")


if __name__ == "__main__":
    args = sys.argv[1:]
    main(args[0], float(args[1]), int(args[2]) if len(args) > 2 else 120,
         tuple(int(v) for v in args[3:]) or (10, 25, 50, 100))
