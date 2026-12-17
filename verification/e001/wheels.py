"""Cross the package boundary exclusively via JSON in a clean temporary directory."""

import os
import subprocess
import sys
import tempfile
from pathlib import Path

from .evidence import PYTHON, ROOT, read, require, sha, write

GENERATE = """
import importlib.util,json,numpy
from onenation_sim.e001 import Config, simulate
for module in ('onenation_research','django','celery','redis','verification'):
    assert importlib.util.find_spec(module) is None, module
print(json.dumps(dict(numpy=numpy.__version__,runs=[simulate(Config(s,a)) for s in range(100,130)
    for a in ('uniform','feedback','rotation','weak','zero')]),allow_nan=False))
"""
ANALYZE = """
import importlib.util, json,sys,platform
from onenation_research.e001 import projection
for module in ('onenation_sim','django','numpy','pandas','jupyterlab','verification'):
    assert importlib.util.find_spec(module) is None, module
raw=json.load(sys.stdin)
print(json.dumps(projection(raw["runs"],python=platform.python_version(),numpy=raw["numpy"]),allow_nan=False))
"""


def test_wheels(out):
    env = {
        k: v
        for k, v in os.environ.items()
        if k not in ("PYTHONPATH", "VIRTUAL_ENV", "UV_PROJECT_ENVIRONMENT", "PYTHONOPTIMIZE")
    }

    def run(*cmd, cwd=ROOT, data=None):
        return subprocess.run(
            cmd, check=True, cwd=cwd, env=env, input=data, stdout=subprocess.PIPE
        ).stdout

    with tempfile.TemporaryDirectory() as temp:
        base = Path(temp).resolve()
        require(not base.is_relative_to(ROOT), "choose TEMP outside the checkout")
        py = {}
        evidence = {}
        for package in ("onenation-sim", "onenation-research"):
            venv = base / package
            py[package] = venv / PYTHON
            run("uv", "lock", "--check")
            run("uv", "build", "--package", package, "--wheel", "--out-dir", base)
            (wheel,) = base.glob(package.replace("-", "_") + "-*.whl")
            run("uv", "venv", "--python", sys.executable, venv, cwd=base)
            deps = run(
                "uv",
                "export",
                "--locked",
                "--package",
                package,
                "--no-dev",
                "--no-emit-workspace",
                "--no-header",
            )
            req = base / (package + ".txt")
            req.write_bytes(deps)
            pip = ["uv", "pip", "install", "--python", py[package]]
            if package == "onenation-sim":
                run(*pip, "--require-hashes", "-r", req, cwd=base)
            run(*pip, "--no-deps", wheel, cwd=base)
            run("uv", "pip", "check", "--python", py[package], cwd=base)
            evidence[package] = dict(
                file=wheel.name,
                sha256=sha(wheel),
                dependencies=sha(req),
                installed=run("uv", "pip", "freeze", "--python", py[package], cwd=base)
                .decode()
                .splitlines(),
            )
            write(out / wheel.name, wheel.read_bytes())
        raw = run(py["onenation-sim"], "-I", "-c", GENERATE, cwd=base)
        write(out / "raw.json", raw)
        for i in range(2):
            data = run(py["onenation-research"], "-I", "-c", ANALYZE, cwd=base, data=raw)
            write(out / f"analysis{i}.json", data)
        require(
            sha(out / "analysis0.json") == sha(out / "analysis1.json"), "isolated analysis drift"
        )
        require(len(read(out / "analysis0.json")["runs"]) == 150, "wheel run count")
        write(
            out / "isolation.json",
            dict(wheels=evidence, runs=150, analyses=2, forbidden_imports_absent=True),
        )
