"""Exercise fail-closed production initialization in fresh Django processes."""

import os
import subprocess
import sys
from pathlib import Path
from secrets import token_urlsafe

import pytest

BACKEND = Path(__file__).resolve().parents[1]


@pytest.fixture
def production_env():
    return {
        **os.environ,
        "DJANGO_SETTINGS_MODULE": "config.settings.production",
        "APP_ENV": "production",
        "DJANGO_DEBUG": "False",
        "DJANGO_SECRET_KEY": token_urlsafe(64),
        "DJANGO_ALLOWED_HOSTS": "example.invalid",
        "POSTGRES_DB": "synthetic",
        "POSTGRES_USER": "synthetic",
        "POSTGRES_PASSWORD": token_urlsafe(48),
        "POSTGRES_HOST": "db.invalid",
        "REDIS_URL": "rediss://cache.invalid/0",
        "CELERY_BROKER_URL": "rediss://cache.invalid/1",
        "CELERY_RESULT_BACKEND": "rediss://cache.invalid/2",
        "CORS_ALLOWED_ORIGINS": "https://example.invalid",
        "CSRF_TRUSTED_ORIGINS": "https://example.invalid",
    }


def check_deployment(env):
    return subprocess.run(
        [sys.executable, "manage.py", "check", "--deploy", "--fail-level", "WARNING"],
        cwd=BACKEND,
        env=env,
        capture_output=True,
        text=True,
        timeout=60,
    )


def test_production_security_checks(production_env):
    result = check_deployment(production_env)
    assert result.returncode == 0, result.stderr


def test_missing_secret_does_not_fall_back_to_local_dotenv(production_env):
    del production_env["DJANGO_SECRET_KEY"]
    result = check_deployment(production_env)
    assert result.returncode != 0
    assert "Missing production setting DJANGO_SECRET_KEY" in result.stderr
