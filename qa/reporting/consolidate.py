"""Consolida únicamente observaciones reales producidas por las suites QA."""
from __future__ import annotations

import csv
import json
from pathlib import Path

from qa.instrumentation.metrics import summary

ROOT = Path(__file__).resolve().parents[2]
ARTIFACTS = ROOT / "qa" / "artifacts"
REPORTS = ROOT / "qa" / "reports"


def main() -> int:
    rows = []
    for source in ARTIFACTS.glob("*/observations.jsonl"):
        rows.extend(json.loads(line) for line in source.read_text(encoding="utf-8").splitlines() if line.strip())
    REPORTS.mkdir(parents=True, exist_ok=True)
    (REPORTS / "timing-observations.json").write_text(json.dumps(rows, ensure_ascii=False, indent=2), encoding="utf-8")
    successful = [row for row in rows if row["status"] == "passed"]
    aggregate = summary(successful)
    (REPORTS / "timing-summary.json").write_text(json.dumps(aggregate, ensure_ascii=False, indent=2), encoding="utf-8")
    fields = ["operation", "observations", "min_ms", "max_ms", "mean_ms", "median_ms", "stdev_ms", "p90_ms", "p95_ms", "p99_ms"]
    with (REPORTS / "timing-summary.csv").open("w", newline="", encoding="utf-8") as output:
        writer = csv.DictWriter(output, fieldnames=fields)
        writer.writeheader(); writer.writerows(aggregate)
    total = len(rows)
    html = "<html><body><h1>SentriX — métricas QA</h1><p>Observaciones reales: %d. Correctas: %d. Fallidas: %d.</p><pre>%s</pre></body></html>" % (total, len(successful), total - len(successful), json.dumps(aggregate, ensure_ascii=False, indent=2))
    (REPORTS / "index.html").write_text(html, encoding="utf-8")
    print(f"Consolidadas {total} observaciones en {REPORTS}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
