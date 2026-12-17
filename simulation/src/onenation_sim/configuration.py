from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class SimulationConfig:
    seed: int
    population: int = 100
    steps: int = 12
    behavior_seed: int | None = None

    def __post_init__(self) -> None:
        for name, value, lower, upper in (
            ("seed", self.seed, 0, 2**63 - 1),
            (
                "behavior_seed",
                self.seed if self.behavior_seed is None else self.behavior_seed,
                0,
                2**63 - 1,
            ),
            ("population", self.population, 1, 10000),
            ("steps", self.steps, 1, 1000),
        ):
            if type(value) is not int or not lower <= value <= upper:
                raise ValueError(f"{name} must be an integer in [{lower}, {upper}]")
        if self.population * self.steps > 1_000_000:
            raise ValueError("Synthetic run exceeds one million agent steps.")

    def streams(self) -> tuple[np.random.Generator, np.random.Generator]:
        behavior = self.seed if self.behavior_seed is None else self.behavior_seed
        return (
            np.random.Generator(np.random.PCG64([self.seed, 0])),
            np.random.Generator(np.random.PCG64([behavior, 1])),
        )
