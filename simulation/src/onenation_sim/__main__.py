"""Run a reproducible synthetic activity model."""

import json

from . import SimulationConfig, SimulationEngine

engine = SimulationEngine(SimulationConfig(seed=42))
result = engine.run()
assert engine.run() == result
print(json.dumps(result.to_dict(), sort_keys=True, allow_nan=False))
