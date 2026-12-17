from dataclasses import dataclass


@dataclass(frozen=True)
class SimulationEvent:
    """One aggregate observation after a completed step."""

    step: int
    value: float
