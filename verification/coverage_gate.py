"""Check lines per package independently of branch coverage."""

import json
import sys
from pathlib import Path

report = json.loads(Path(sys.argv[1]).read_bytes())
for name in ("onenation_sim", "onenation_research"):
    entries = [
        f["summary"]
        for p, f in report["files"].items()
        if f"{name}/e001/" in p.replace(chr(92), "/")
    ]
    lines = sum(f["num_statements"] for f in entries)
    hit = sum(f["covered_lines"] for f in entries)
    branches = sum(f["num_branches"] for f in entries)
    taken = sum(f["covered_branches"] for f in entries)
    print(f"{name} lines {hit}/{lines}, branches {taken}/{branches}")
    if not branches or not lines or 10 * hit < 9 * lines:
        raise SystemExit(f"Insufficient E001 line or branch evidence for {name}")
