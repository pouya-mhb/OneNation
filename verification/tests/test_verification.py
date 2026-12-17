import hashlib

import jsonschema
import numpy as np
import pytest
from onenation_sim.e001 import Config, simulate

from verification.e001 import cli
from verification.e001.checks import paired_inputs
from verification.e001.evidence import HERE, read, write
from verification.e001.scalar import choose, decide, metric


def test_hand_oracle():
    f = read(HERE / "fixtures.json")
    assert all(decide(*d[:4]) == d[4] for d in f["decisions"])
    assert metric(f["concentration"][0]) == f["concentration"][1]
    assert choose([1, 2, 3], 1, 0.25) == 2
    assert choose([1, 2, 3], 1, np.nextafter(0.25, 0)) == 0


def test_schema():
    schema = read(HERE / "raw-v1.schema.json")
    jsonschema.Draft202012Validator.check_schema(schema)
    validator = jsonschema.Draft202012Validator(schema)
    validator.validate(read(HERE / "fixture.json"))
    raw = simulate(Config(100, "zero"))
    validator.validate(raw)
    for field in (
        {"exposures": [1, 2]},
        {"blocks": []},
        {"model_version": "v2"},
        {"status": "failed"},
        {"arm": "bad"},
        {"passed": True},
        {"window": 19},
        {"copy": 0.2},
    ):
        assert not validator.is_valid(dict(raw, **field))


@pytest.mark.parametrize("bad", ["{", '{"x":1,"x":2}', "NaN", "-Infinity", "1e999"])
def test_json(bad, tmp_path):
    p = tmp_path / "broken.json"
    p.write_text(bad)
    with pytest.raises(ValueError):
        read(p)


def test_wrong_draw_order():
    # Keep every draw but exchange participation and copying before hashing.
    rng = np.random.Generator(np.random.PCG64(100))
    wrong = hashlib.sha256()
    for _ in range(100):
        p = rng.uniform(0.4, 0.6)
        a, b, c, d = rng.random((4, 1000))
        for v in (p, a, c, b, d):
            wrong.update(np.asarray(v, dtype="<f8").tobytes())
    checks = {}
    for arm in ("uniform", "feedback", "rotation", "weak", "zero"):
        check = {}
        simulate(Config(100, arm), checks=check)
        checks[f"100-{arm}"] = check
    checks["100-zero"]["tape"] = wrong.hexdigest()
    with pytest.raises(ValueError, match="draw drift 100"):
        paired_inputs(checks)


def test_interrupted_retry(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "BASE", tmp_path)
    monkeypatch.setattr(cli, "ROOT", tmp_path)
    monkeypatch.setattr(cli, "git", lambda *a: "ignored")
    monkeypatch.setattr(cli, "identity", lambda: {"config": 1})

    def interrupt(out):
        write(out / "first.json", {"id": 1})
        raise KeyboardInterrupt

    monkeypatch.setattr(cli, "candidate", interrupt)
    attempt = tmp_path / "one"
    with pytest.raises(KeyboardInterrupt):
        cli.perform(attempt, "run")
    before = cli.tree(attempt)
    with pytest.raises(FileExistsError):
        cli.perform(attempt, "run")
    assert before == cli.tree(attempt)
    with pytest.raises(FileNotFoundError):
        cli.perform(attempt, "verify")
    assert not (attempt / "manifest.json").exists()
    assert read(attempt / "run/failure.json")["status"] == "incomplete"
    retry = tmp_path / "two"
    monkeypatch.setattr(cli, "candidate", lambda out: write(out / "result.json", {"id": 1}))
    cli.perform(retry, "run")
    cli.prerequisite(retry, "run", {"config": 1})
    with pytest.raises(ValueError):
        cli.prerequisite(retry, "run", {"config": 2})
    (retry / "run/result.json").write_text("{}")
    with pytest.raises(ValueError):
        cli.prerequisite(retry, "run", {"config": 1})
    with pytest.raises(FileExistsError):
        write(attempt / "run/first.json", {})
    with pytest.raises(ValueError):
        cli.perform(tmp_path.parent / "outside", "run")
