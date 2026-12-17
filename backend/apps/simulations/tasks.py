from dataclasses import asdict
from typing import Any

from celery import shared_task
from common.checks import HEARTBEAT, redis_client
from django.conf import settings
from onenation_research import analyze
from onenation_sim import SimulationConfig, SimulationEngine
from redis.exceptions import ConnectionError as RedisConnectionError
from redis.exceptions import TimeoutError as RedisTimeoutError


@shared_task(
    name="system.health",
    autoretry_for=(RedisConnectionError, RedisTimeoutError),
    retry_backoff=True,
    retry_kwargs={"max_retries": 2},
    ignore_result=True,
)
def heartbeat() -> str:
    with redis_client(settings.REDIS_URL) as cache:
        cache.set(HEARTBEAT, "ok", ex=65)
    return "ok"


@shared_task(name="system.add", max_retries=0)
def add(left: int, right: int) -> int:
    if type(left) is not int or type(right) is not int:
        raise ValueError("Integers required.")
    return left + right


@shared_task(name="simulation.smoke", max_retries=0)
def smoke(
    seed: int, population: int, steps: int, behavior_seed: int | None = None
) -> dict[str, Any]:
    config = SimulationConfig(seed, population, steps, behavior_seed)
    result = SimulationEngine(config).run().to_dict()
    return {
        "event": "SimulationCompleted",
        "simulation": result,
        "analysis": asdict(analyze(result)),
    }
