import json
from dataclasses import FrozenInstanceError

import numpy as np
import pytest
from onenation_sim import Agent, Environment, SimulationConfig, SimulationEngine
from onenation_sim.metrics import ActiveShare


@pytest.mark.parametrize(
    "changes",
    [
        {"population": 0},
        {"population": True},
        {"seed": -1},
        {"steps": 2.5},
        {"steps": 0},
        {"behavior_seed": -2},
        {"population": 5000, "steps": 1000},
        {"seed": 2**63},
    ],
)
def test_config_validation(changes):
    with pytest.raises(ValueError):
        SimulationConfig(**{"seed": 7, **changes})


def test_initialization_and_formal_equality():
    rng, _ = SimulationConfig(4).streams()
    agents = Environment.synthetic(40, rng).agents
    assert [a.identifier for a in agents] == list(range(40))
    assert {a.active for a in agents} == {True, False}
    assert {a.voting_power for a in agents} == {1}
    with pytest.raises((FrozenInstanceError, TypeError)):
        agents[0].voting_power = 2


def test_independent_streams():
    a, b = SimulationConfig(3).streams()
    c, d = SimulationConfig(3, behavior_seed=4).streams()
    assert np.array_equal(a.random(20), c.random(20))
    assert not np.array_equal(b.random(20), d.random(20))
    a, b = SimulationConfig(3, behavior_seed=7).streams()
    c, d = SimulationConfig(4, behavior_seed=7).streams()
    assert not np.array_equal(a.random(20), c.random(20))
    assert np.array_equal(b.random(20), d.random(20))


def test_same_seed_replays_even_on_same_engine():
    config = SimulationConfig(42, population=50, steps=8)
    engine = SimulationEngine(config)
    result = engine.run()
    assert result == engine.run() == SimulationEngine(config).run()
    assert result.metrics != SimulationEngine(SimulationConfig(41, 50, 8)).run().metrics
    assert len(result.metrics["active_share"]) == 8
    assert all(0 <= v <= 1 for v in result.metrics["active_share"])
    assert json.loads(json.dumps(result.to_dict(), allow_nan=False)) == result.to_dict()


def test_metric_is_independent_of_policy():
    assert ActiveShare().measure(Environment((Agent(0, True), Agent(1, False)))) == 0.5
