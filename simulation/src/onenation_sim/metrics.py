from typing import Protocol

from .environments import Environment


class Metric(Protocol):
    name: str

    def measure(self, state: Environment) -> float: ...


class ActiveShare:
    name = "active_share"

    def measure(self, state: Environment) -> float:
        return sum(agent.active for agent in state.agents) / len(state.agents)
