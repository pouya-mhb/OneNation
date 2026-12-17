"""The single Compose backend owns development migrations before binding its port."""

import os
import subprocess
import sys

subprocess.run([sys.executable, "manage.py", "migrate", "--noinput"], check=True)
os.execv(sys.executable, [sys.executable, "manage.py", "runserver", "0.0.0.0:8000"])
