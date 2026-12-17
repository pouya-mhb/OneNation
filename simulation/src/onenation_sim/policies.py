from typing import Protocol

from numpy.random import Generator

from .agents import Agent
from .environments import Environment


class Policy(Protocol):
    version: str

    def advance(self, state: Environment, rng: Generator) -> Environment: ...


class ActivityPolicy:
    """Independent 10% chance of switching activity each step. No social inference."""

    version = "independent-activity/1"

    def advance(self, state: Environment, rng: Generator) -> Environment:
        draws = rng.random(len(state.agents))
        return Environment(
            tuple(
                Agent(agent.identifier, agent.active != bool(draw < 0.1))
                for agent, draw in zip(state.agents, draws, strict=True)
            )
        )
