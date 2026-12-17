import json
from typing import Any

from django.core.management.base import BaseCommand

from apps.simulations.services import smoke_result


class Command(BaseCommand):
    help = "Run a bounded synthetic simulation through the simulation queue and summarize it."

    def handle(self, *args: Any, **options: Any) -> str:
        return json.dumps(smoke_result(), sort_keys=True, allow_nan=False)
