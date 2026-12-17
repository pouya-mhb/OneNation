import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np

from .configuration import SimulationConfig
from .environments import Environment
from .events import SimulationEvent
from .metrics import ActiveShare, Metric
from .policies import ActivityPolicy, Policy


@dataclass(frozen=True)
class SimulationResult:
    run_id: str
    model_version: str
    configuration: SimulationConfig
    metrics: dict[str, list[float]]
    reproducibility: dict[str, str]
    status: str = "completed"
    schema_version: int = 1

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class SimulationEngine:
    def __init__(
        self, config: SimulationConfig, policy: Policy | None = None, metric: Metric | None = None
    ) -> None:
        self.config = config
        self.policy = policy or ActivityPolicy()
        self.metric = metric or ActiveShare()

    def run(self) -> SimulationResult:
        population_rng, behavior_rng = self.config.streams()
        state = Environment.synthetic(self.config.population, population_rng)
        events = []
        for step in range(1, self.config.steps + 1):
            state = self.policy.advance(state, behavior_rng)
            events.append(SimulationEvent(step, self.metric.measure(state)))
        metadata = {"rng": "PCG64", "numpy": np.__version__, "engine": "0.1.0"}
        spec = [self.policy.version, self.metric.name, asdict(self.config), metadata]
        digest = hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()
        return SimulationResult(
            digest,
            self.policy.version,
            self.config,
            {self.metric.name: [event.value for event in events]},
            metadata,
        )
