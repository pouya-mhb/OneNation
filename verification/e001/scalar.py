"""Independent list-based oracle. NumPy supplies only the common random tape."""

from math import ceil, floor, fsum
from statistics import mean

import numpy as np


def decide(y, n, a, p):
    return y + n + a >= ceil(p / 2) and y >= ceil(p / 3) and y > n


def choose(weights, reader, u):
    target = u * sum(w for j, w in enumerate(weights) if j != reader)
    count = 0
    for j, w in enumerate(weights):
        if j != reader:
            count += w
            if count > target:
                return j
    raise ArithmeticError("source outside support")


def scalar(size, seed, arm):
    stream = np.random.Generator(np.random.PCG64(seed))
    attention = [0] * size
    pivotal = [0] * size
    blocks = []
    trace = []
    ids = range(size)
    for t in range(100):
        p = stream.uniform(0.4, 0.6)
        pref, participate, copy, u = [stream.random(size).tolist() for _ in range(4)]
        initial = [v < p for v in pref]
        category = [0 if x < 0.72 else 1 if x < 0.80 else 2 for x in participate]
        if arm == "rotation":
            order = sorted(ids, key=u.__getitem__)
            sources = [order[order.index(i) - 1] for i in ids]
        else:
            weights = [
                1 if arm == "uniform" else h + (10 if arm == "weak" else 1) for h in attention
            ]
            sources = [choose(weights, i, u[i]) for i in ids]
        final = initial.copy()
        impact = [0] * size
        if t % 20 == 0:
            blocks.append([0] * size)
        for i, j in enumerate(sources):
            attention[j] += 1
            if arm != "zero" and copy[i] < 0.2:
                final[i] = initial[j]
                if category[i] == 0 and initial[i] != final[i]:
                    impact[j] += 1
                    blocks[-1][j] += 1

        def recount(positions, categories=category):
            votes = [v for v, c in zip(positions, categories, strict=True) if c == 0]
            return decide(votes.count(True), votes.count(False), categories.count(1), size)

        outcome = recount(final)
        muted = []
        for j in ids:
            without = [initial[i] if sources[i] == j else final[i] for i in ids]
            muted.append(recount(without))
            pivotal[j] += muted[-1] != outcome
        trace.append(
            dict(
                initial=initial,
                category=category,
                sources=sources,
                final=final,
                impact=impact,
                passed=outcome,
                base=recount(initial),
                muted=muted,
                history=attention.copy(),
                window=blocks[-1].copy(),
            )
        )
    return trace, dict(
        exposures=attention,
        pivotal=pivotal,
        blocks=blocks,
        flips=list(map(sum, zip(*blocks, strict=True))),
        passed=sum(r["passed"] for r in trace),
        decisions_different=sum(r["base"] != r["passed"] for r in trace),
    )


def metric(x):
    if not sum(x):
        return None
    fractions = [v / sum(x) for v in sorted(x, reverse=True)]
    return dict(
        top1=100 * fsum(fractions[: max(1, len(x) // 100)]),
        effective=1 / fsum(v * v for v in fractions),
        covered=len(x) - x.count(0),
    )


def project(data, seed, arm):
    first, *_, last = data["blocks"]
    leaders = sorted(range(len(first)), key=lambda i: (-first[i], i))[: max(1, len(first) // 100)]
    return dict(
        seed=seed,
        arm=arm,
        copy=0 if arm == "zero" else 0.2,
        attention=metric(data["exposures"]),
        influence=metric(data["flips"]),
        decisive=metric(data["pivotal"]),
        blocks=list(map(metric, data["blocks"])),
        switches=sum(data["flips"]),
        author_rounds=sum(data["pivotal"]),
        retained_share=100 * sum(last[i] for i in leaders) / sum(last) if sum(last) else None,
        passed=data["passed"],
        decisions_different=data["decisions_different"],
    )


def distribution(values):
    ordered = sorted(values)

    def percentile(q):
        pos = (len(ordered) - 1) * q
        lo = floor(pos)
        return float(ordered[lo] + (pos - lo) * (ordered[ceil(pos)] - ordered[lo]))

    return dict(mean=float(mean(ordered)), p05=percentile(0.05), p95=percentile(0.95))


def reduce_history(rows):
    summaries = {}
    counts = {}
    paths = "attention.top1 influence.top1 influence.effective retained_share decisions_different author_rounds switches decisive.top1 passed"
    for arm in ("uniform", "feedback", "rotation", "weak", "zero"):
        group = [r for r in rows if r["arm"] == arm]
        stats = {}
        counts[arm] = {}
        for path in paths.split():
            values = []
            for row in group:
                value = row
                for key in path.split("."):
                    if value is not None:
                        value = value[key]
                if value is not None:
                    values.append(value)
            n = len(values)
            stats[path] = dict(distribution(values), n=n) if n else None
            counts[arm][path] = dict(
                valid=n, undefined=len(group) - n, missing=30 - len(group), failed=0
            )
        stats["trend"] = (
            None
            if arm == "zero"
            else [float(mean(r["blocks"][i]["top1"] for r in group)) for i in range(5)]
        )
        summaries[arm] = stats

    def shares(arm):
        return {r["seed"]: r["influence"]["top1"] for r in rows if r["arm"] == arm}

    a, b = shares("feedback"), shares("uniform")
    pairs = {str(i): a[i] - b[i] for i in range(100, 130)}
    summaries["paired_pp"] = dict(
        distribution(pairs.values()), positive=sum(x > 0 for x in pairs.values())
    )
    return summaries, counts, pairs
