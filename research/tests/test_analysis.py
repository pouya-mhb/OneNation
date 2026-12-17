import json
from dataclasses import asdict

import pytest
from onenation_research import analyze, summarize


def test_population_statistics():
    summary = summarize([2, 4, 4, 4, 5, 5, 7, 9])
    assert asdict(summary) == {"n": 8, "mean": 5, "stddev": 2, "minimum": 2, "maximum": 9}
    assert summarize([42]).stddev == 0


@pytest.mark.parametrize("bad", [[], [True], [None], ["1"], [float("nan")], [float("inf")]])
def test_invalid_or_empty_input(bad):
    with pytest.raises(ValueError):
        summarize(bad)


def test_replay_and_json():
    data = {
        "schema_version": 1,
        "run_id": "synthetic-run",
        "model_version": "v1",
        "status": "completed",
        "configuration": {"steps": 2},
        "metrics": {"active_share": [0.5, 1.0]},
    }
    result = analyze(data)
    assert result == analyze(data)
    assert json.loads(json.dumps(asdict(result), allow_nan=False))["summary"]["mean"] == 0.75
    for changes in (
        {"status": "failed"},
        {"schema_version": 2},
        {"configuration": {"steps": 3}},
        {"metrics": {"active_share": [-1, 2]}},
        {"metrics": {}},
    ):
        with pytest.raises(ValueError):
            analyze({**data, **changes})
