"""Strict E001 raw contract and standard-library scientific analysis."""

import hashlib
import json
from collections.abc import Iterable
from math import fsum
from typing import Any

ARMS = ("uniform", "feedback", "rotation", "weak", "zero")
SEEDS = range(100, 130)
FIELDS = [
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
MEASURES = ["exposures", "flips", "blocks", "pivotal", "passed", "decisions_different"]
PATHS = [
    "attention.top1",
    "influence.top1",
    "influence.effective",
    "retained_share",
    "decisions_different",
    "author_rounds",
    "switches",
    "decisive.top1",
    "passed",
]
type Record = dict[str, Any]


def digest(data: Record) -> str:
    return hashlib.sha256(
        json.dumps(data, allow_nan=False, sort_keys=True, separators=(",", ":")).encode()
    ).hexdigest()


def validate(raw: Record) -> None:
    def check(ok: bool, field: str) -> None:
        if not ok:
            raise ValueError(f"invalid E001 {field}")

    check(
        type(raw) is dict and set(raw) == set(FIELDS + MEASURES + ["status", "run_id", "digest"]),
        "keys",
    )
    check(
        raw["status"] == "completed"
        and raw["model_version"] == "e001-v1"
        and type(raw["schema_version"]) is int
        and raw["schema_version"] == 1,
        "version/status",
    )
    n, t, s = raw["size"], raw["rounds"], raw["seed"]
    check(
        all(type(x) is int for x in (n, t, s, raw["window"])) and raw["window"] == 20, "dimensions"
    )
    if raw["profile"] == "canonical":
        check(n == 1000 and t == 100 and s in SEEDS, "canonical")
    else:
        check(
            raw["profile"] == "fixture"
            and 2 <= n < 1000
            and 20 <= t <= 100
            and t % 20 == 0
            and 0 <= s < 2**63,
            "fixture",
        )
    arm = raw["arm"]
    check(
        arm in ARMS and raw["rng"] == "PCG64/float64:p,preference,participation,copy,source",
        "arm/rng",
    )
    probability = 0 if arm == "zero" else 0.2
    check(type(raw["copy"]) is type(probability) and raw["copy"] == probability, "copy")
    for key in ("passed", "decisions_different"):
        check(type(raw[key]) is int and 0 <= raw[key] <= t, key)
    blocks = raw["blocks"]
    check(type(blocks) is list and len(blocks) == t // 20, "windows")
    x, f, p = raw["exposures"], raw["flips"], raw["pivotal"]
    for vec in (x, f, p, *blocks):
        check(
            type(vec) is list and len(vec) == n and all(type(i) is int and i >= 0 for i in vec),
            "vector",
        )
    check(sum(x) == t * n and max(x) <= t * (n - 1), "exposures")
    check(arm != "rotation" or all(i == t for i in x), "rotation")
    check(all(sum(b) <= 20 * n and max(b) <= 20 * (n - 1) for b in blocks), "block total")
    check(f == list(map(sum, zip(*blocks, strict=True))), "block sums")
    check(all(i <= j <= k and i <= t for i, j, k in zip(p, f, x, strict=True)), "author totals")
    check(raw["decisions_different"] <= sum(f) and (arm != "zero" or sum(f) == 0), "changes")
    check(raw["run_id"] == digest({k: raw[k] for k in FIELDS}), "run_id")
    check(raw["digest"] == digest({k: v for k, v in raw.items() if k != "digest"}), "digest")


def concentration(x: list[int]) -> Record | None:
    total = sum(x)
    if not total:
        return None
    k = max(1, len(x) // 100)
    return dict(
        top1=100 * sum(sorted(x)[-k:]) / total,
        effective=total**2 / sum(i * i for i in x),
        covered=sum(i > 0 for i in x),
    )


def retention(first: list[int], last: list[int]) -> float | None:
    ids = sorted(range(len(first)), key=first.__getitem__, reverse=True)
    leaders = ids[: max(1, len(first) // 100)]
    return 100 * sum(last[i] for i in leaders) / sum(last) if sum(last) else None


def analyze(raw: Record) -> Record:
    validate(raw)
    blocks = raw["blocks"]
    return dict(
        seed=raw["seed"],
        arm=raw["arm"],
        copy=raw["copy"],
        passed=raw["passed"],
        decisions_different=raw["decisions_different"],
        switches=sum(raw["flips"]),
        author_rounds=sum(raw["pivotal"]),
        attention=concentration(raw["exposures"]),
        influence=concentration(raw["flips"]),
        decisive=concentration(raw["pivotal"]),
        blocks=[concentration(b) for b in blocks],
        retained_share=retention(blocks[0], blocks[-1]),
    )


def distribution(values: list[float]) -> Record:
    xs = sorted(values)

    def quantile(q: float) -> float:
        i, f = divmod((len(xs) - 1) * q, 1)
        j = int(i)
        return (1 - f) * xs[j] + f * xs[min(j + 1, len(xs) - 1)]

    return dict(mean=fsum(xs) / len(xs), p05=quantile(0.05), p95=quantile(0.95))


def pairs(rows: list[Record]) -> dict[str, float]:
    lookup = {(r["seed"], r["arm"]): r["influence"] for r in rows}
    expected = {(s, a) for s in SEEDS for a in ARMS}
    if set(lookup) != expected or len(rows) != len(expected):
        raise ValueError("missing, duplicate or unexpected arm/seed")
    if any(lookup[s, a] is None for s in SEEDS for a in ("feedback", "uniform")):
        raise ValueError("undefined primary pair")
    return {str(s): lookup[s, "feedback"]["top1"] - lookup[s, "uniform"]["top1"] for s in SEEDS}


def summary(rows: list[Record]) -> Record:
    diffs = list(pairs(rows).values())
    output: Record = {"paired_pp": dict(distribution(diffs), positive=sum(v > 0 for v in diffs))}
    for arm in ARMS:
        group = [r for r in rows if r["arm"] == arm]
        stats: Record = {}
        for path in PATHS:
            field, _, sub = path.partition(".")
            values = [r[field][sub] if sub else r[field] for r in group if r[field] is not None]
            stats[path] = dict(distribution(values), n=len(values)) if values else None
        stats["trend"] = None
        if arm != "zero":
            if any(len(r["blocks"]) != 5 or None in r["blocks"] for r in group):
                raise ValueError("missing positive-copy block")
            stats["trend"] = [
                fsum(r["blocks"][i]["top1"] for r in group) / len(group) for i in range(5)
            ]
        output[arm] = stats
    return output


def projection(records: Iterable[Record], *, python: str, numpy: str) -> Record:
    rows = []
    for raw in records:
        if raw.get("profile") != "canonical":
            raise ValueError("canonical records required")
        rows.append(analyze(raw))
    rows.sort(key=lambda r: (r["seed"], ARMS.index(r["arm"])))
    return dict(
        size=1000,
        rounds=100,
        seeds=list(SEEDS),
        runs=rows,
        summary=summary(rows),
        python=python,
        numpy=numpy,
    )
