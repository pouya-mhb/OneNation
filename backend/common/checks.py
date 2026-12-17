"""Bounded dependency probes. Never return connection strings or server exceptions."""

from django.conf import settings
from django.db import DatabaseError, connection
from redis import Redis
from redis.backoff import NoBackoff
from redis.exceptions import RedisError
from redis.retry import Retry

HEARTBEAT = "onenation:worker:default"


def redis_client(url: str) -> Redis:
    return Redis.from_url(
        url, socket_timeout=1, socket_connect_timeout=1, retry=Retry(NoBackoff(), 0)
    )


def dependencies() -> dict[str, bool | None]:
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT 1")
            database = cursor.fetchone() == (1,)
    except DatabaseError:
        database = False
    worker = None
    try:
        with redis_client(settings.REDIS_URL) as cache:
            cache.ping()
            worker = bool(cache.exists(HEARTBEAT)) or None
        with redis_client(settings.CELERY_BROKER_URL) as broker:
            broker.ping()
        redis_ok = True
    except (RedisError, OSError, ValueError):
        redis_ok = False
    return {"database": database, "redis": redis_ok, "worker": worker}
