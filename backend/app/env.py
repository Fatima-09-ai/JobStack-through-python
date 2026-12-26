"""Load a local .env file for development (the host's own environment variables always win)."""
from __future__ import annotations

from pathlib import Path

from dotenv import load_dotenv

# <repo root>/.env  (backend/app/env.py -> parents[2])
ENV_FILE = Path(__file__).resolve().parents[2] / ".env"


def load_local_env(path: Path | str = ENV_FILE) -> bool:
    """Read KEY=value lines from `path` into os.environ if the file exists.

    Variables that are already set (for example in the Render dashboard) are NOT overwritten, so the
    deployed server keeps using its own settings. A missing file is fine and returns False.
    """
    return bool(load_dotenv(path, override=False))
