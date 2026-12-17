"""Compare scientific fields before rounding. Projection lists are keyed by identity."""

import math
from typing import Any


def compare(expected: Any, actual: Any, *, tolerance: float = 1e-10) -> dict[str, Any]:
    errors = []
    worst: dict[str, Any] = {"absolute": 0.0, "path": None}

    def error(path: str, a: Any, b: Any, delta: float | None = None) -> None:
        errors.append(dict(path=path, expected=a, actual=b, absolute=delta))

    def keyed(rows: list[Any], path: str) -> dict[str, Any]:
        index = {}
        for i, row in enumerate(rows):
            key = f"{row['arm']}:{row['seed']}"
            if key in index:
                error(f"{path}[{i}]", "unique arm:seed", key)
            index[key] = row
        return index

    def visit(a: Any, b: Any, path: str) -> None:
        if type(a) is not type(b):
            error(path, a, b)
        elif isinstance(a, dict):
            for k in sorted(a.keys() | b.keys()):
                if k not in a or k not in b:
                    error(f"{path}.{k}", a.get(k, "<missing>"), b.get(k, "<missing>"))
                else:
                    visit(a[k], b[k], f"{path}.{k}")
        elif isinstance(a, list):
            if len(a) != len(b):
                error(path + ".length", len(a), len(b))
            if path.endswith(".runs"):
                visit(keyed(a, path), keyed(b, path), path)
            else:
                for i, (x, y) in enumerate(zip(a, b, strict=False)):
                    visit(x, y, f"{path}[{i}]")
        elif type(a) in (float, int):
            if not math.isfinite(a) or not math.isfinite(b):
                raise ValueError(f"non-finite at {path}")
            delta = abs(a - b)
            if worst["path"] is None or delta > worst["absolute"]:
                worst.update(absolute=delta, path=path)
            if delta > (tolerance if type(a) is float else 0):
                error(path, a, b, delta)
        elif a != b:
            error(path, a, b)

    visit(expected, actual, "$")
    return dict(maximum=worst, discrepancies=errors)
