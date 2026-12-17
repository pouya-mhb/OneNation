"""Application boundary for the single approved Phase 0 scenario."""

from dataclasses import asdict
from typing import Any

from celery.result import AsyncResult
from django.conf import settings
from django.db import transaction
from onenation_sim import SimulationConfig

from .tasks import smoke


def dispatch_smoke() -> AsyncResult:
    """This demonstration has no database inputs and can return a result immediately."""
    config = SimulationConfig(
        seed=settings.SIMULATION_DEFAULT_SEED,
        population=settings.SIMULATION_DEFAULT_POPULATION,
        steps=settings.SIMULATION_DEFAULT_STEPS,
    )
    return smoke.delay(**asdict(config))


def dispatch_after_commit() -> None:
    """Use this entry point when scheduling from a transaction that owns records."""
    transaction.on_commit(dispatch_smoke)


def smoke_result(timeout: int = 60) -> dict[str, Any]:
    return dispatch_smoke().get(timeout=timeout)
