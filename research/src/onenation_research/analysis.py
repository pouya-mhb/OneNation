import math
import statistics
from collections.abc import Iterable, Mapping
from typing import Any

from .contracts import ExperimentResult, ExperimentRun, StatisticalSummary


def summarize(values: Iterable[float]) -> StatisticalSummary:
    """Describe the observed series using population standard deviation (ddof=0)."""
    data = list(values)
    if not data:
        raise ValueError("At least one measurement is required.")
    if any(type(x) not in (int, float) or not math.isfinite(x) for x in data):
        raise ValueError("Only finite numeric values are supported.")
    return StatisticalSummary(
        len(data), statistics.mean(data), statistics.pstdev(data), min(data), max(data)
    )


def analyze(result: Mapping[str, Any]) -> ExperimentResult:
    """Consume only the v1 aggregate contract. No engine import is required."""
    if result.get("schema_version") != 1 or result.get("status") != "completed":
        raise ValueError("Expected a completed v1 simulation.")
    metrics = result.get("metrics")
    config = result.get("configuration")
    if not isinstance(metrics, dict) or not isinstance(config, dict):
        raise ValueError("Missing simulation metrics or configuration.")
    series = metrics.get("active_share")
    if not isinstance(series, list) or len(series) != config.get("steps"):
        raise ValueError("Expected one observation per step.")
    summary = summarize(series)
    if summary.minimum < 0 or summary.maximum > 1:
        raise ValueError("Activity shares must be between zero and one.")
    if not all(isinstance(result.get(k), str) and result[k] for k in ("run_id", "model_version")):
        raise ValueError("Run identifier and model version are required.")
    run = ExperimentRun(result["run_id"], result["model_version"], "completed")
    return ExperimentResult(run, "active_share", summary)
