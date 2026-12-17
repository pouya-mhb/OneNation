import json
from pathlib import Path

import numpy as np
import pytest
from onenation_sim.e001 import Config, categories, digest, passes, resolve, simulate, sources

ROOT = Path(__file__).resolve().parents[2] / "verification/e001"
F = json.loads((ROOT / "fixtures.json").read_bytes())


@pytest.mark.parametrize(
    "args",
    [
        (True, "weak"),
        (99, "feedback"),
        (100, "fake"),
        (100, "weak", True),
        (100, "weak", 999),
        (100, "uniform", 1000, 20),
        (1, "uniform", 1, 100, "fixture"),
        (7, "zero", 40, 19, "fixture"),
        (7, "weak", 40, 100, "unknown"),
        (7, "weak", 40, 20.0, "fixture"),
    ],
)
def test_config(args):
    with pytest.raises(ValueError):
        Config(*args)


def test_contract_and_boundaries():
    raw = json.loads((ROOT / "fixture.json").read_bytes())
    assert digest(Config(7, "rotation", 2, 20, "fixture").inputs()) == raw["run_id"]
    for *args, out in F["decisions"]:
        assert passes(*args) is out
    assert categories(
        np.array([np.nextafter(0.72, 0), 0.72, np.nextafter(0.8, 0), 0.8])
    ).tolist() == [0, 1, 1, 2]
    h = np.array(F["boundary"]["weights"]) - 1
    assert sources(h, np.array([0, np.nextafter(0.25, 0), 0]), "feedback").tolist() == [1, 0, 0]
    high = np.nextafter(1.0, 0.0)
    assert sources(h, np.array([high, 0.25, high]), "feedback").tolist() == [2, 2, 1]
    with pytest.raises(ValueError):
        sources(h, np.ones(3), "unknown")


def test_synchronous_and_muting():
    f = F["rotation"]
    src = sources(np.zeros(2, dtype=int), np.array([0.7, 0.3]), "rotation")
    assert src.tolist() == f["sources"]
    result = resolve(np.array(f["initial"]), np.array([0, 0]), np.ones(2, bool), src)
    for k in ("final", "impact"):
        assert result[k].tolist() == f[k]
    # Two absent yes authors each cause one decisive switch. A third reader
    # abstains and a fourth already agrees. Muting either pivotal source fails.
    initial = np.zeros(40, bool)
    initial[2:14] = True
    initial[30:32] = True
    category = np.array([0] * 27 + [1] * 3 + [2] * 10)
    follow = np.isin(np.arange(40), [0, 1, 2, 27])
    src = np.roll(np.arange(40), 1)
    src[[0, 1, 2, 27]] = [30, 31, 30, 30]
    result = resolve(initial, category, follow, src)
    assert result["passed"] and not result["base"]
    assert np.flatnonzero(~result["muted"]).tolist() == [30, 31]
    assert result["impact"].sum() == 2 and result["impact"][30] == 1
    initial[0] = True
    initial[30] = False
    follow[:] = False
    follow[0] = True
    initial[1] = True
    result = resolve(initial, category, follow, src)
    assert not result["passed"] and result["muted"][30]
    with pytest.raises(ValueError):
        resolve(initial, category, follow, np.arange(40))
    with pytest.raises(ValueError):
        resolve(initial, category + 3, follow, src)


def test_stream_and_windows():
    checks = {}
    for arm in ("uniform", "zero", "weak", "feedback", "rotation"):
        trace = []
        diagnostics = {}
        raw = simulate(Config(100, arm, 40, 100, "fixture"), trace=trace, checks=diagnostics)
        assert len(trace) == 100 and len(raw["blocks"]) == 5
        assert sum(raw["exposures"]) == 4000
        checks[arm] = diagnostics
    assert len({c["tape"] for c in checks.values()}) == 1
    assert checks["zero"] == checks["feedback"]
    assert simulate(Config(100, "zero"))["passed"] >= 0
