from dataclasses import dataclass

from numpy.random import Generator

from .agents import Agent


@dataclass(frozen=True)
class Environment:
    agents: tuple[Agent, ...]

    @classmethod
    def synthetic(cls, size: int, rng: Generator) -> "Environment":
        return cls(tuple(Agent(i, bool(draw < 0.5)) for i, draw in enumerate(rng.random(size))))
