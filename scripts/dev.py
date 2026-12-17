"""Cross-platform development entry point. Run from any directory."""

from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TOOLS = ROOT / ".tools" / "bin"
os.environ["PATH"] = str(TOOLS) + os.pathsep + os.environ["PATH"]


def run(*command: str, **env: str) -> None:
    executable = shutil.which(command[0])
    if not executable:
        raise SystemExit(f"Install {command[0]} and add it to PATH first.")
    subprocess.run([executable, *command[1:]], cwd=ROOT, env={**os.environ, **env}, check=True)


def local_stack() -> None:
    """Run the application on the host with only PostgreSQL and Redis in Docker."""
    python = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    vite = ROOT / "frontend/node_modules/vite/bin/vite.js"
    node = shutil.which("node")
    if not python.is_file() or not vite.is_file() or not node:
        raise SystemExit("Install Node.js and run python scripts/dev.py setup first.")
    run("docker", "compose", "up", "-d", "--wait", "postgres", "redis")
    run(str(python), "backend/manage.py", "migrate", "--noinput")
    state = ROOT / ".local"
    state.mkdir(exist_ok=True)
    celery = [str(python), "-m", "celery", "-A", "config"]
    worker = [*celery, "worker", "-P", "solo", "-c", "1", "-l", "INFO"]
    commands = [
        ("backend", [str(python), "manage.py", "runserver", "127.0.0.1:8000", "--noreload"]),
        ("backend", [*worker, "-Q", "default,research", "-n", "default@%h"]),
        ("backend", [*worker, "-Q", "simulation", "-n", "simulation@%h"]),
        ("backend", [*celery, "beat", "-l", "INFO", "-s", str(state / "schedule")]),
        ("frontend", [node, str(vite), "--host", "127.0.0.1"]),
    ]
    children: list[subprocess.Popen[bytes]] = []
    try:
        for folder, command in commands:
            env = dict(os.environ)
            if folder == "backend":
                env["DJANGO_SETTINGS_MODULE"] = "config.settings.development"
            children.append(subprocess.Popen(command, cwd=ROOT / folder, env=env))
        while all(child.poll() is None for child in children):
            time.sleep(1)
        raise SystemExit("A development process exited. Check the logs above.")
    except KeyboardInterrupt:
        print("Stopping host processes. Database volumes are preserved.")
    finally:
        for child in children:
            if child.poll() is None:
                child.terminate()
        for child in children:
            try:
                child.wait(timeout=10)
            except subprocess.TimeoutExpired:
                child.kill()
                child.wait()


def main(task: str, run_dir: str | None = None) -> None:
    uv = ("uv", "run", "--locked", "--all-packages")
    django = (*uv, "python", "backend/manage.py")
    web = ("pnpm", "--dir", "frontend")
    compose = ("docker", "compose")
    if task in ("setup", "up", "build", "restart", "local"):
        run(sys.executable, "scripts/init_env.py")
    if task.startswith("e001-"):
        stage = task.removeprefix("e001-")
        if stage in ("reference", "reproduce"):
            run("uv", "sync", "--locked", "--project", "verification/e001/reference")
        python = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        run(str(python), "-m", "verification.e001.cli", stage, *([run_dir] if run_dir else []))
    elif task == "setup":
        run("uv", "sync", "--locked", "--all-packages")
        run(*web, "install", "--frozen-lockfile")
    elif task == "local":
        local_stack()
    elif task in ("up", "restart"):
        if task == "restart":
            run(*compose, "restart")
        else:
            run(*compose, "up", "--build", "-d", "--wait")
    elif task in ("down", "build", "logs"):
        run(*compose, task, *(["-f"] if task == "logs" else []))
    elif task in ("migrate", "makemigrations", "superuser", "shell", "smoke", "backend"):
        run(*django, {"superuser": "createsuperuser", "backend": "runserver"}.get(task, task))
    elif task == "frontend":
        run(*web, "dev")
    elif task == "test":
        run(*uv, "pytest", "-m", "not infrastructure", "--cov", "--cov-report=term-missing")
        run(*web, "test")
    elif task in ("test-backend", "test-simulation", "test-research"):
        run(*uv, "pytest", task.removeprefix("test-") + "/tests", "-m", "not infrastructure")
    elif task == "test-infra":
        run(
            *uv,
            "pytest",
            "backend/tests",
            "-m",
            "infrastructure",
            RUN_INFRA_TESTS="True",
            TEST_POSTGRES="True",
        )
    elif task == "test-frontend":
        run(*web, "test")
    elif task == "e2e":
        run(*web, "e2e")
    elif task in ("lint", "format"):
        fix = task == "format"
        run(*uv, "ruff", "check", *(["--fix"] if fix else []), ".")
        run(*uv, "ruff", "format", *([] if fix else ["--check"]), ".")
        run(*web, task)
    elif task == "typecheck":
        run(*uv, "mypy")
        run(*web, "typecheck")
    else:
        raise SystemExit(f"Unknown task: {task}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("task")
    parser.add_argument("--run-dir")
    try:
        args = parser.parse_args()
        main(args.task, args.run_dir)
    except subprocess.CalledProcessError as error:
        raise SystemExit(error.returncode) from None
