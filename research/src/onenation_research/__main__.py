"""Analyze a simulation JSON object piped into standard input."""

import json
import sys
from dataclasses import asdict

from .analysis import analyze

print(json.dumps(asdict(analyze(json.load(sys.stdin))), allow_nan=False, sort_keys=True))
