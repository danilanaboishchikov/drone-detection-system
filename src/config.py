import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[1]


def load_env_file(path):
    if not path.exists():
        return

    for raw_line in path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue

        name, value = line.split("=", 1)
        name = name.strip()
        value = value.strip().strip('"').strip("'")
        os.environ.setdefault(name, value)


load_env_file(BASE_DIR / ".env")

DEMO_MODE = os.getenv("DEMO_MODE", "0") == "1"
ROBOFLOW_API_KEY = os.getenv("ROBOFLOW_API_KEY", "")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN") or "0:DEMO_TOKEN_REPLACE_ME"
