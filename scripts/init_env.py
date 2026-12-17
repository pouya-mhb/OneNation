"""Generate per-checkout development secrets without overwriting an existing file."""

from pathlib import Path
from secrets import token_urlsafe

root = Path(__file__).resolve().parents[1]
target = root / ".env"
if not target.exists():
    template = (root / ".env.example").read_text(encoding="utf-8")
    for key in ("DJANGO_SECRET_KEY", "POSTGRES_PASSWORD"):
        template = template.replace(f"{key}=CHANGE_ME", f"{key}={token_urlsafe(64)}")
    with target.open("x", encoding="utf-8") as file:
        file.write(template)
    print("Created local .env. Keep it private.")
