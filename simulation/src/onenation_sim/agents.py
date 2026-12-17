from dataclasses import dataclass
from typing import ClassVar


@dataclass(frozen=True, slots=True)
class Agent:
    """A synthetic observation unit with no human credentials."""

    identifier: int
    active: bool
    voting_power: ClassVar[int] = 1
