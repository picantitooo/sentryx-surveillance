"""Métricas reproducibles de QA; no mide latencia interna de FastAPI."""
from __future__ import annotations

import csv
import json
import os
import statistics
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterator


def utc_now() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="milliseconds")


@dataclass
class MetricsCollector:
    run_dir: Path
    observations: list[dict[str, Any]] = field(default_factory=list)

    def measure(self, case_id: str, operation: str) -> "OperationTimer":
        return OperationTimer(self, case_id, operation)

    def record(self, case_id: str, operation: str, duration_ns: int, status: str = "passed") -> None:
        self.observations.append({
            "timestamp": utc_now(), "case_id": case_id, "operation": operation,
            "duration_ns": duration_ns, "duration_ms": round(duration_ns / 1_000_000, 3), "status": status
        })

    def flush(self) -> None:
        self.run_dir.mkdir(parents=True, exist_ok=True)
        target = self.run_dir / "observations.jsonl"
        with target.open("a", encoding="utf-8") as stream:
            for observation in self.observations:
                stream.write(json.dumps(observation, ensure_ascii=False) + "\n")
        self.observations.clear()


@dataclass
class OperationTimer:
    collector: MetricsCollector
    case_id: str
    operation: str
    started_ns: int = 0

    def __enter__(self) -> "OperationTimer":
        self.started_ns = time.perf_counter_ns()
        return self

    def __exit__(self, exception_type: object, exception: object, traceback: object) -> None:
        self.collector.record(self.case_id, self.operation, time.perf_counter_ns() - self.started_ns, "failed" if exception else "passed")


def percentile(values: list[float], percentage: int) -> float | None:
    if not values:
        return None
    ordered = sorted(values)
    index = (len(ordered) - 1) * percentage / 100
    lower, upper = int(index), min(int(index) + 1, len(ordered) - 1)
    return ordered[lower] + (ordered[upper] - ordered[lower]) * (index - lower)


def summary(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    groups: dict[str, list[float]] = {}
    for row in rows:
        groups.setdefault(row["operation"], []).append(float(row["duration_ms"]))
    result = []
    for operation, values in sorted(groups.items()):
        result.append({
            "operation": operation, "observations": len(values), "min_ms": min(values), "max_ms": max(values),
            "mean_ms": statistics.fmean(values), "median_ms": statistics.median(values),
            "stdev_ms": statistics.stdev(values) if len(values) > 1 else None,
            "p90_ms": percentile(values, 90), "p95_ms": percentile(values, 95),
            "p99_ms": percentile(values, 99) if len(values) >= 100 else None
        })
    return result
