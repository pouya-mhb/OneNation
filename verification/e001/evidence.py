"""File integrity, strict transport and isolated reference replay."""

import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SCRIPT = ROOT / "Experiments/001/power.py"
ARCHIVE = SCRIPT.with_name("results.json")
PYTHON = "Scripts/python.exe" if os.name == "nt" else "bin/python"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(path, data):
    if path.exists():
        raise FileExistsError(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + ".tmp")
    with tmp.open("xb") as f:
        f.write(
            data
            if isinstance(data, bytes)
            else json.dumps(data, sort_keys=True, allow_nan=False, indent=2).encode()
        )
    tmp.replace(path)


def read(path):
    def unique(items):
        if len(dict(items)) != len(items):
            raise ValueError(f"duplicate JSON key in {path}")
        return dict(items)

    obj = json.loads(path.read_bytes(), object_pairs_hook=unique)
    json.dumps(obj, allow_nan=False)
    return obj


SPEC = read(HERE / "acceptance.json")


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT).decode().strip()


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def original():
    name = SCRIPT.relative_to(ROOT).as_posix()
    require(
        git("rev-parse", "HEAD:" + name) == git("hash-object", name) == SPEC["blob"], "source blob"
    )
    require(not git("status", "--porcelain", "--", name), "source dirty")
    return {
        "blob": SPEC["blob"],
        "sha256": sha(SCRIPT),
        "archive": sha(ARCHIVE) if ARCHIVE.exists() else None,
    }


def replay(out):
    initial = original()
    python = HERE / "reference" / ".venv" / PYTHON
    for i in (1, 2):
        run = out / str(i)
        with tempfile.TemporaryDirectory() as d:
            copy = Path(d) / SCRIPT.name
            shutil.copyfile(SCRIPT, copy)
            require(sha(copy) == initial["sha256"], "copy")
            start = time.perf_counter()
            p = subprocess.run([python, "-I", copy], cwd=d, capture_output=True)
            write(run / "stdout.txt", p.stdout)
            write(run / "stderr.txt", p.stderr)
            write(
                run / "process.json",
                {"exit": p.returncode, "seconds": time.perf_counter() - start, "source": initial},
            )
            p.check_returncode()
            write(run / "results.json", (Path(d) / "results.json").read_bytes())
            require(sha(copy) == initial["sha256"] and original() == initial, "reference integrity")
    a, b = [read(out / str(i) / "results.json") for i in (1, 2)]
    for key, v in SPEC["historical"].items():
        require(a[key] == v, key)
    require(
        sha(out / "1/results.json") == sha(out / "2/results.json") and a == b, "replay mismatch"
    )
    if initial["archive"]:
        require(initial["archive"] == SPEC["archive"], "unknown local archive, preserved")
        require(
            json.dumps(a, sort_keys=True) == json.dumps(read(ARCHIVE), sort_keys=True),
            "parsed historical archive mismatch",
        )
    write(
        out / "provenance.json",
        {**initial, "replays": 2, "archive_verified": True if initial["archive"] else None},
    )
