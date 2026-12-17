"""Data-only research records. Review and publication require human action."""

from dataclasses import dataclass


@dataclass(frozen=True)
class ExperimentDefinition:
    question: str
    scenario: str
    seeds: tuple[int, ...]


@dataclass(frozen=True)
class ExperimentRun:
    run_id: str
    model_version: str
    status: str


@dataclass(frozen=True)
class StatisticalSummary:
    n: int
    mean: float
    stddev: float
    minimum: float
    maximum: float


@dataclass(frozen=True)
class ExperimentResult:
    run: ExperimentRun
    metric: str
    summary: StatisticalSummary


@dataclass(frozen=True)
class ModelValidation:
    assumptions: tuple[str, ...]
    limitations: tuple[str, ...]


@dataclass(frozen=True)
class ResearchReport:
    version: str
    result: ExperimentResult
    validation: ModelValidation
    evidence_strength: str
