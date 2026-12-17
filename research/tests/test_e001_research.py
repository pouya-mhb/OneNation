import json
from copy import deepcopy
from pathlib import Path

import pytest
from onenation_research.e001 import (
    ARMS,
    SEEDS,
    analyze,
    concentration,
    digest,
    pairs,
    projection,
    retention,
    summary,
    validate,
)
from onenation_research.e001.compare import compare

ROOT = Path(__file__).resolve().parents[2] / "verification/e001"
RAW = json.loads((ROOT / "fixture.json").read_bytes())


def test_metrics():
    f = json.loads((ROOT / "fixtures.json").read_bytes())
    assert concentration(f["concentration"][0]) == f["concentration"][1]
    assert concentration([0, 0]) is None
    a, b, c = f["retention"]
    assert retention(a, b) == c
    assert retention(b, [0] * 4) is None
    assert retention([0, 0], [1, 0]) == 100
    assert analyze(RAW)["switches"] == 2
    with pytest.raises(ValueError):
        projection([RAW], python="x", numpy="x")


@pytest.mark.parametrize(
    ("key", "value"),
    [
        ("schema_version", True),
        ("model_version", "other"),
        ("profile", "canonical"),
        ("size", True),
        ("seed", -1),
        ("status", "failed"),
        ("digest", "bad"),
        ("rng", "wrong"),
        ("copy", float("inf")),
        ("passed", 21),
        ("decisions_different", 3),
        ("pivotal", [2, 0]),
        ("flips", [1, 0]),
        ("exposures", [19, 20]),
        ("exposures", [19, 21]),
        ("blocks", []),
        ("blocks", [[1]]),
        ("flips", [False, 1]),
        ("run_id", "wrong"),
        ("extra", 1),
        ("blocks", [[21, 0]]),
    ],
)
def test_corrupt(key, value):
    with pytest.raises(ValueError):
        validate({**RAW, key: value})


def matrix():
    for s in SEEDS:
        for a in ARMS:
            r = dict(
                RAW,
                profile="canonical",
                size=1000,
                rounds=100,
                seed=s,
                arm=a,
                exposures=[100] * 1000,
                pivotal=[0] * 1000,
                copy=0 if a == "zero" else 0.2,
            )
            v = [int(a != "zero")] + [0] * 999
            r.update(flips=[5 * v[0]] + v[1:], blocks=[v] * 5)
            r["run_id"] = digest(
                {
                    k: r[k]
                    for k in [
                        "schema_version",
                        "model_version",
                        "profile",
                        "arm",
                        "seed",
                        "size",
                        "rounds",
                        "window",
                        "copy",
                        "rng",
                    ]
                }
            )
            r.pop("digest")
            yield dict(r, digest=digest(r))


def test_pairs_and_nulls():
    data = projection(matrix(), python="3", numpy="2")
    rows = data["runs"]
    assert summary(rows[::-1]) == data["summary"]
    assert data["summary"]["rotation"]["trend"] == [100.0] * 5
    assert data["summary"]["zero"]["influence.top1"] is None
    for bad in (rows[:-1], rows + [rows[0]], [dict(rows[0], influence=None), *rows[1:]]):
        with pytest.raises(ValueError):
            pairs(bad)
    rows[0]["blocks"][0] = None
    with pytest.raises(ValueError):
        summary(rows)


def test_falsification():
    rows = [dict(analyze(RAW), seed=i, passed=i) for i in [1, 2]]
    expected = dict(runs=rows, summary={"mean": 1.5})
    for field in (
        "passed",
        "swap",
        "blocks",
        "duplicate",
        "decisive",
        "share",
        "summary",
        "key",
        "bool",
    ):
        changed = deepcopy(expected)
        row = changed["runs"][0]
        if field == "passed":
            row["passed"] += 1
        if field == "swap":
            row["seed"], changed["runs"][1]["seed"] = 2, 1
        if field == "blocks":
            row["blocks"].pop()
        if field == "duplicate":
            changed["runs"].append(row)
        if field == "decisive":
            row["decisive"] = 0
        if field == "share":
            row["attention"]["top1"] += 2e-10
        if field == "summary":
            changed["summary"]["mean"] += 1
        if field == "key":
            del row["copy"]
        if field == "bool":
            row["passed"] = True
        report = compare(expected, changed)
        assert report["discrepancies"] and all(
            e["path"].startswith("$.") for e in report["discrepancies"]
        )
    changed = deepcopy(expected)
    changed["runs"].reverse()
    changed["summary"]["mean"] += 9e-11
    assert not compare(expected, changed)["discrepancies"]
    assert compare("a", "b")["discrepancies"]
    with pytest.raises(ValueError):
        compare(1.0, float("nan"))
