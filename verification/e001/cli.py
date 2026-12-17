"""Staged, write-once scientific evaluation. Run via scripts/dev.py."""

import argparse
import hashlib
import json
import platform
import subprocess
import sys
import time
import uuid
from datetime import UTC, datetime
from importlib.metadata import version
from pathlib import Path

from onenation_research.e001 import projection

from .evidence import HERE, ROOT, SPEC, git, original, read, replay, require, sha, write

STAGES = ("reference", "audit", "run", "analyze", "verify")
BASE = ROOT / ".local/e001"


def tree(path):
    return {f.relative_to(path).as_posix(): sha(f) for f in sorted(path.rglob("*")) if f.is_file()}


def identity():
    files = [
        HERE / "README.md",
        *HERE.glob("*.json"),
        *HERE.glob("*.py"),
        HERE / "reference/uv.lock",
        HERE / "reference/pyproject.toml",
        ROOT / "scripts/dev.py",
        ROOT / "verification/coverage_gate.py",
        ROOT / "uv.lock",
        ROOT / "pyproject.toml",
    ]
    for folder in ("simulation", "research"):
        files.extend((ROOT / folder / "src").rglob("*.py"))
        files.append(ROOT / folder / "pyproject.toml")
        files.extend((ROOT / folder / "tests").glob("test_e001*.py"))
    files.extend((ROOT / "verification/tests").glob("*.py"))
    sources = {p.relative_to(ROOT).as_posix(): sha(p) for p in files}
    workspace = dict(python=platform.python_version(), numpy=version("numpy"))
    require(workspace == SPEC["workspace"], f"workspace version drift {workspace}")
    return dict(
        revision=git("rev-parse", "HEAD"),
        original=original(),
        workspace=workspace,
        sources=sources,
        candidate_sha256=hashlib.sha256(json.dumps(sources, sort_keys=True).encode()).hexdigest(),
    )


def prerequisite(root, name, inputs):
    stage = root / name
    receipt = read(root / f"{name}.json")
    require(
        receipt["inputs"] == inputs and receipt["outputs"] == tree(stage) and receipt["outputs"],
        f"stale or corrupted stage {name}",
    )
    return stage


def execute(command, out):
    start = time.perf_counter()
    p = subprocess.run(command, cwd=ROOT, capture_output=True)
    write(out / "stdout.txt", p.stdout)
    write(out / "stderr.txt", p.stderr)
    write(out / "exit.json", dict(code=p.returncode, seconds=time.perf_counter() - start))
    if p.returncode:
        print((p.stdout + p.stderr).decode(errors="replace")[-2000:], file=sys.stderr)
        p.check_returncode()


def candidate(out, shuffled=False):
    execute([sys.executable, "-m", "verification.e001.worker", str(out), str(int(shuffled))], out)


def analyze(run, env):
    files = sorted((run / "raw").glob("*.json"))
    require(len(files) == 150, "incomplete batch")
    return projection((read(p) for p in files), **env)


def verify(root, out, inputs):
    from .checks import scientific

    ref, audit, run, analysis = [prerequisite(root, s, inputs) for s in STAGES[:-1]]
    data = read(analysis / "projection.json")
    require(data == analyze(run, inputs["workspace"]), "projection drift")
    result = scientific(data, read(ref / "1/results.json"), read(run / "checks.json"))
    result["inventory"] = dict(
        expected=150, successful=len(data["runs"]), missing=0, failed=0, excluded=0, duplicates=0
    )
    result["small_runs"] = len(read(audit / "audit.json"))
    result["archive_verified"] = read(ref / "provenance.json")["archive_verified"]
    result["review"] = {"reviewer": None, "status": "pending independent human review"}
    result["runs"] = len(data["runs"])
    result["rounds"] = len(data["runs"]) * data["rounds"]
    result["exposures"] = result["rounds"] * data["size"]
    result["replays"] = {}
    for name in ("repeat", "shuffled"):
        dest = out / name
        candidate(dest, name == "shuffled")
        a, b = tree(run / "raw"), tree(dest / "raw")
        result["replays"][name] = [k for k in sorted(a.keys() | b.keys()) if a.get(k) != b.get(k)]
        if sha(run / "checks.json") != sha(dest / "checks.json"):
            result["replays"][name].append("checks.json")
    result["maximum"] = max(
        (v["maximum"] for v in result["reports"].values()), key=lambda x: x["absolute"]
    )
    write(root / "comparison.json", result)
    require(not any(result["replays"].values()), "determinism mismatch")
    require(not any(r["discrepancies"] for r in result["reports"].values()), "scientific mismatch")
    execute(
        [
            sys.executable,
            "-m",
            "pytest",
            "-q",
            "simulation/tests/test_e001_sim.py",
            "research/tests/test_e001_research.py",
            "verification/tests",
        ],
        out / "tests",
    )
    guide = (HERE / "README.md").read_text(encoding="utf8")
    lines = [
        guide,
        "## Computational evidence",
        f"Candidate SHA-256 `{inputs['candidate_sha256']}`",
        "150 complete runs, 15,000 rounds, 15,000,000 exposures. No exclusions, missing runs or failures.",
        "Two historical processes, three candidate processes including shuffled order, 30 independent scalar comparisons.",
        f"Local archive verified = {result['archive_verified']}. Human reviewer unassigned, review pending.",
        f"Maximum discrepancy {result['maximum']}. No differences outside tolerance.",
        "",
        "Arm | Mean switch share (%) | Switches | Undefined pivotal shares",
        "---|---:|---:|---:",
    ]
    lines.extend(
        f"{k} | {v[0] if v[0] is not None else 'undefined'} | {v[1]} | {v[2]}"
        for k, v in result["arms"].items()
    )
    lines.extend(
        [
            "",
            f"Paired differences (pp) {result['paired_pp']}",
            "",
            "Seed | Feedback minus uniform (pp)",
            "---|---:",
        ]
    )
    lines.extend(f"{k} | {v}" for k, v in result["pairs"].items())
    lines.extend(
        [
            "",
            "See comparison.json for per-field counts, empty first windows, runtime versions and all discrepancy lists.",
        ]
    )
    write(root / "report.md", "\n".join(lines).encode())
    write(
        root / "compact.json",
        dict(
            model=SPEC["model"],
            runs=150,
            small_runs=30,
            candidate=inputs["candidate_sha256"],
            maximum=result["maximum"],
            paired_pp=result["paired_pp"],
            raw_sha256=hashlib.sha256(
                json.dumps(tree(run / "raw"), sort_keys=True).encode()
            ).hexdigest(),
            projection_sha256=sha(analysis / "projection.json"),
            comparison_sha256=sha(root / "comparison.json"),
            review=result["review"],
            workspace=inputs["workspace"],
            reference=SPEC["historical"],
        ),
    )


def memory():
    if sys.platform == "win32":
        import ctypes

        # PROCESS_MEMORY_COUNTERS starts with two DWORDs and eight SIZE_T values.
        class Counters(ctypes.Structure):
            _fields_ = [
                ("cb", ctypes.c_uint32),
                ("faults", ctypes.c_uint32),
                ("peak", ctypes.c_size_t),
                ("rest", ctypes.c_size_t * 7),
            ]

        counters = Counters()
        handle = ctypes.c_void_p(-1)
        if ctypes.windll.psapi.GetProcessMemoryInfo(
            handle, ctypes.byref(counters), ctypes.sizeof(counters)
        ):
            return dict(self_kib=counters.peak // 1024)
    if sys.platform == "linux":
        import resource

        return dict(
            self_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            child_max_kib=resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
        )
    return None


def perform(root, task):
    require(
        root.resolve().is_relative_to(BASE.resolve()) and root.resolve() != BASE.resolve(),
        "use .local/e001/<name>",
    )
    require(
        git("check-ignore", root.relative_to(ROOT).as_posix() + "/manifest.json"),
        "output must be ignored",
    )
    root.mkdir(parents=True, exist_ok=task != "reproduce")
    require(not (root / "manifest.json").exists(), "attempt already verified")
    start = time.perf_counter()
    inputs = identity()
    for name in STAGES if task == "reproduce" else (task,):
        out = root / name
        out.mkdir()
        record = dict(
            attempt=str(uuid.uuid4()),
            stage=name,
            started=datetime.now(UTC).isoformat(),
            host=platform.node(),
            os=platform.platform(),
            architecture=platform.machine(),
            command=sys.argv[1:],
            dirty=bool(git("status", "--porcelain")),
            inputs=inputs,
        )
        write(out / "started.json", dict(record, status="incomplete"))
        since = time.perf_counter()
        try:
            if name == "reference":
                replay(out)
            elif name == "audit":
                from .checks import audit

                audit(out)
            elif name == "run":
                candidate(out)
            elif name == "analyze":
                run = prerequisite(root, "run", inputs)
                write(out / "projection.json", analyze(run, inputs["workspace"]))
            elif name == "wheels":
                from .wheels import test_wheels

                test_wheels(out)
            else:
                verify(root, out, inputs)
            require(identity() == inputs, "inputs changed while executing")
            write(
                root / f"{name}.json",
                dict(record, seconds=time.perf_counter() - since, outputs=tree(out)),
            )
        except BaseException as e:
            write(
                out / "failure.json",
                dict(error=str(e), status="incomplete", seconds=time.perf_counter() - since),
            )
            raise
        if name == "verify":
            for step in STAGES:
                prerequisite(root, step, inputs)
            write(
                root / "manifest.json",
                dict(
                    record,
                    status="computational agreement",
                    outputs=tree(root),
                    seconds=time.perf_counter() - start,
                    peak=memory(),
                    reviewer=None,
                    review="pending",
                ),
            )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("task", choices=[*STAGES, "reproduce", "wheels"])
    parser.add_argument("directory", nargs="?")
    args = parser.parse_args()
    default = uuid.uuid4().hex if args.task in ("reproduce", "wheels") else "manual"
    root = Path(args.directory).resolve() if args.directory else BASE / default
    print(f"Evidence directory: {root}", flush=True)
    perform(root, args.task)
    print(f"{args.task} complete: {root}")


if __name__ == "__main__":
    main()
