"""Fresh interpreter for each execution order."""

import sys
from pathlib import Path

from .checks import batch

if __name__ == "__main__":
    batch(Path(sys.argv[1]), bool(int(sys.argv[2])))
