"""Synthetic E001 model. No application services or analysis dependencies."""

import hashlib
import json
from dataclasses import asdict, dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray

ARMS = ("uniform", "feedback", "rotation", "weak", "zero")
RNG = "PCG64/float64:p,preference,participation,copy,source"
type Counts = NDArray[np.int64]
type Draws = NDArray[np.float64]
type Positions = NDArray[np.bool_]
type Record = dict[str, Any]


def digest(value: Record) -> str:
    return hashlib.sha256(
        json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()
    ).hexdigest()


@dataclass(frozen=True)
class Config:
    seed: int
    arm: str
    size: int = 1000
    rounds: int = 100
    profile: str = "canonical"

    def __post_init__(self) -> None:
        if type(self.arm) is not str or self.arm not in ARMS:
            raise ValueError("unknown arm")
        if any(type(x) is not int for x in (self.seed, self.size, self.rounds)):
            raise ValueError("integer inputs required")
        if self.profile == "canonical":
            if self.size != 1000 or self.rounds != 100 or not 100 <= self.seed <= 129:
                raise ValueError("altered e001-v1 design")
        elif (
            self.profile != "fixture"
            or not 2 <= self.size < 1000
            or not 0 <= self.seed < 2**63
            or not 20 <= self.rounds <= 100
            or self.rounds % 20
        ):
            raise ValueError("invalid fixture")

    def inputs(self) -> Record:
        return dict(
            asdict(self),
            schema_version=1,
            model_version="e001-v1",
            window=20,
            copy=0 if self.arm == "zero" else 0.2,
            rng=RNG,
        )


def sources(history: Counts, u: Draws, arm: str) -> Counts:
    if arm == "rotation":
        cycle = u.argsort()
        result = np.empty_like(history)
        result[cycle] = cycle[np.arange(len(cycle)) - 1]
        return result
    if arm not in ARMS:
        raise ValueError(arm)
    mass = np.ones_like(history) if arm == "uniform" else history + (10 if arm == "weak" else 1)
    # Map each conditional draw back across the missing interval of its own ID.
    edges = np.cumsum(mass, dtype=np.float64)
    point = (edges[-1] - mass) * u
    shifted = np.where(point < edges - mass, point, point + mass)
    return edges.searchsorted(shifted, side="right").astype(np.int64)


def passes(yes: int | Counts, no: int | Counts, abstain: int, size: int) -> bool | Positions:
    return (2 * (yes + no + abstain) >= size) & (3 * yes >= size) & (yes > no)


def categories(draw: Draws) -> Counts:
    return np.searchsorted([0.72, 0.80], draw, side="right").astype(np.int64)


def resolve(initial: Positions, category: Counts, follow: Positions, src: Counts) -> Record:
    """Resolve all messages before counting a single ballot."""
    n = len(initial)
    if src.shape != (n,) or np.any((src < 0) | (src >= n) | (src == np.arange(n))):
        raise ValueError("invalid assignment")
    active = category == 0
    abstain = int(np.count_nonzero(category == 1))
    voters = int(active.sum())
    if voters + abstain + np.count_nonzero(category == 2) != n:
        raise ValueError("invalid participation")
    final = initial.copy()
    final[follow] = initial[src[follow]]
    impact = np.bincount(src[active & (initial != final)], minlength=n).astype(np.int64)
    yes = int(np.count_nonzero(final & active))
    start = int(np.count_nonzero(initial & active))
    # A muted yes source removes its gains. A no source restores lost yes votes.
    restored = yes + np.where(initial, -impact, impact)
    return dict(
        final=final,
        impact=impact,
        passed=passes(yes, voters - yes, abstain, n),
        base=passes(start, voters - start, abstain, n),
        muted=passes(restored, voters - restored, abstain, n),
    )


def simulate(
    config: Config, *, trace: list[Record] | None = None, checks: Record | None = None
) -> Record:
    inputs = config.inputs()
    rng = np.random.Generator(np.random.PCG64(config.seed))
    n = config.size
    history = np.zeros(n, dtype=np.int64)
    pivotal = np.zeros_like(history)
    windows = np.zeros((config.rounds // 20, n), dtype=np.int64)
    passed = changed = baseline = 0
    tape = hashlib.sha256()
    assignments = hashlib.sha256()
    for t in range(config.rounds):
        p = rng.uniform(0.4, 0.6)
        pref, participate, copy, u = rng.random((4, n))
        if checks is not None:
            for values in (p, pref, participate, copy, u):
                tape.update(np.asarray(values, dtype="<f8").tobytes())
        initial = pref < p
        category = categories(participate)
        src = sources(history, u, config.arm)
        result = resolve(initial, category, copy < inputs["copy"], src)
        history += np.bincount(src, minlength=n)
        if checks is not None:
            assignments.update(src.astype("<i8", copy=False).tobytes())
            assignments.update(history.astype("<i8", copy=False).tobytes())
        windows[t // 20] += result["impact"]
        pivotal += result["muted"] != result["passed"]
        passed += result["passed"]
        baseline += result["base"]
        changed += result["passed"] != result["base"]
        if trace is not None:
            state = dict(
                result,
                initial=initial,
                category=category,
                sources=src,
                history=history,
                window=windows[t // 20],
            )
            trace.append(
                {k: v.tolist() if isinstance(v, np.ndarray) else v for k, v in state.items()}
            )
    if checks is not None:
        checks.update(
            tape=tape.hexdigest(), assignments=assignments.hexdigest(), initial_passed=baseline
        )
    raw = dict(
        inputs,
        status="completed",
        run_id=digest(inputs),
        exposures=history.tolist(),
        flips=windows.sum(axis=0).tolist(),
        blocks=windows.tolist(),
        pivotal=pivotal.tolist(),
        passed=passed,
        decisions_different=changed,
    )
    return dict(raw, digest=digest(raw))
