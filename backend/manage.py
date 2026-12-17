"""OneNation management entry point."""

import os
import sys
from pathlib import Path

import environ
from django.core.management import execute_from_command_line

if __name__ == "__main__":
    if os.environ.get("DJANGO_SETTINGS_MODULE") != "config.settings.production":
        environ.Env.read_env(Path(__file__).resolve().parents[1] / ".env")
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
    execute_from_command_line(sys.argv)
