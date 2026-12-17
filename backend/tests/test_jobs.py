from unittest.mock import patch

import pytest
from apps.simulations.services import dispatch_after_commit, smoke_result
from apps.simulations.tasks import add, smoke
from config.celery import app
from django.conf import settings
from django.db import transaction


def test_routes_and_validated_jobs():
    assert app.conf.accept_content == ["json"]
    assert set(app.amqp.queues) == {"default", "simulation", "research"}
    assert app.amqp.router.route({}, smoke.name)["queue"].name == "simulation"
    assert app.conf.task_time_limit > app.conf.task_soft_time_limit
    assert add.run(40, 2) == 42
    with pytest.raises(ValueError):
        add.run("x", "y")
    with pytest.raises(ValueError):
        smoke.run(0, 0, 0)


@pytest.mark.django_db(transaction=True)
def test_dispatch_follows_commit_and_not_rollback():
    with patch("apps.simulations.services.dispatch_smoke") as dispatch:
        with transaction.atomic():
            dispatch_after_commit()
            assert not dispatch.called
        dispatch.assert_called_once()
        with transaction.atomic():
            dispatch_after_commit()
            transaction.set_rollback(True)
        dispatch.assert_called_once()


@pytest.mark.skipif(not settings.CELERY_TASK_ALWAYS_EAGER, reason="Eager mode is disabled")
def test_eager_synthetic_pipeline():
    assert app.conf.task_always_eager
    result = smoke_result()
    assert result == smoke_result()
    assert result["event"] == "SimulationCompleted"
    assert result["simulation"]["run_id"] == result["analysis"]["run"]["run_id"]
    assert result["analysis"]["summary"]["n"] == settings.SIMULATION_DEFAULT_STEPS


@pytest.mark.infrastructure
@pytest.mark.django_db
@pytest.mark.skipif(
    settings.CELERY_TASK_ALWAYS_EAGER, reason="Set RUN_INFRA_TESTS=True with live workers"
)
def test_real_redis_and_workers(client):
    assert not app.conf.task_always_eager
    assert client.get("/api/v1/ready/").status_code == 200
    assert add.delay(41, 1).get(timeout=30) == 42
    result = smoke_result()
    assert result["analysis"]["summary"]["n"] == settings.SIMULATION_DEFAULT_STEPS
    assert result["simulation"]["status"] == "completed"
