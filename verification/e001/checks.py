"""Cross-implementation checks. Only this layer sees both packages and the oracle."""

import hashlib
import json
import random

from onenation_research.e001 import analyze, pairs, summary
from onenation_research.e001.compare import compare
from onenation_sim.e001 import Config, simulate

from . import scalar
from .evidence import HERE, SPEC, read, require, write


def audit(out):
    frozen = read(HERE / "oracle.json")
    results = {}
    for key, expected_hash in frozen.items():
        n, s, arm = key.split("-")
        size, seed = int(n), int(s)
        oracle = scalar.scalar(size, seed, arm)
        fingerprint = hashlib.sha256(json.dumps(oracle, sort_keys=True).encode()).hexdigest()
        require(fingerprint == expected_hash, f"oracle drift {key}")
        trace = []
        raw = simulate(Config(seed, arm, size, 100, "fixture"), trace=trace)
        expected, counts = oracle
        for t, (a, b) in enumerate(zip(expected, trace, strict=True), 1):
            if json.dumps(a, sort_keys=True) != json.dumps(b, sort_keys=True):
                detail = compare(a, b, tolerance=0)
                write(out / "divergence.json", dict(run=key, round=t, **detail))
                raise ValueError(f"{key} round {t}")
        totals = compare(counts, {k: raw[k] for k in counts}, tolerance=0)
        metrics = compare(scalar.project(counts, seed, arm), analyze(raw))
        results[key] = dict(rounds=len(trace), totals=totals, metrics=metrics, oracle=fingerprint)
    write(out / "audit.json", results)
    require(
        set(results)
        == {
            f"{n}-{s}-{a}"
            for n in SPEC["audit"]["sizes"]
            for s in SPEC["audit"]["seeds"]
            for a in SPEC["arms"]
        },
        "audit matrix",
    )
    require(
        not any(r[k]["discrepancies"] for r in results.values() for k in ("totals", "metrics")),
        "audit mismatch",
    )


def paired_inputs(checks):
    for seed in range(100, 130):
        group = [checks[f"{seed}-{arm}"] for arm in SPEC["arms"]]
        require(len({x["tape"] for x in group}) == 1, f"draw drift {seed}")
        require(group[1]["assignments"] == group[4]["assignments"], f"history {seed}")


def batch(out, shuffle=False):
    jobs = [Config(s, a) for s in range(100, 130) for a in SPEC["arms"]]
    if shuffle:
        random.Random(41).shuffle(jobs)
    checks = {}
    for job in jobs:
        key = f"{job.seed}-{job.arm}"
        checks[key] = {}
        data = simulate(job, checks=checks[key])
        write(out / "raw" / f"{key}.json", data)
    write(out / "checks.json", checks)
    paired_inputs(checks)


def scientific(data, history, checks):
    paired_inputs(checks)
    independent, counts, old_pairs = scalar.reduce_history(history["runs"])
    rows = data["runs"].copy()
    random.Random(7).shuffle(rows)
    diffs = pairs(rows)
    stats = data["summary"]
    targets = {}
    for arm in SPEC["arms"]:
        group = [r for r in rows if r["arm"] == arm]
        share = stats[arm]["influence.top1"]
        targets[arm] = [
            share["mean"] if share else None,
            sum(r["switches"] for r in group),
            sum(r["decisive"] is None for r in group),
        ]
        for row in group:
            if arm == "rotation":
                require(
                    row["attention"] == dict(top1=1.0, effective=1000.0, covered=1000), "rotation"
                )
            if arm == "zero":
                require(
                    row["passed"] == checks[f"{row['seed']}-zero"]["initial_passed"]
                    and not any(
                        row[k] for k in ("switches", "decisions_different", "author_rounds")
                    )
                    and all(row[k] is None for k in ("influence", "decisive", "retained_share"))
                    and row["blocks"] == [None] * 5,
                    "zero control",
                )
    signs = dict(
        tied=sum(d == 0 for d in diffs.values()), negative=sum(d < 0 for d in diffs.values())
    )
    env = ("python", "numpy")
    reports = {
        "projection": compare(
            {k: v for k, v in history.items() if k not in env},
            {k: v for k, v in data.items() if k not in env},
        ),
        "reducer": compare(history["summary"], independent),
        "pairs": compare(old_pairs, diffs),
        "targets": compare(SPEC["expected"], targets),
        "paired_pp": compare(SPEC["paired_pp"], dict(stats["paired_pp"], **signs)),
        "shuffled_analysis": compare(stats, summary(rows), tolerance=0),
    }
    return dict(
        reports=reports,
        counts=counts,
        paired_pp=dict(stats["paired_pp"], **signs),
        pairs=diffs,
        arms=targets,
        empty_first=[f"{r['seed']}-{r['arm']}" for r in rows if r["blocks"][0] is None],
        environment={k: [history[k], data[k]] for k in env},
    )
