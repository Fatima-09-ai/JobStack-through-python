"""The backend loads a local .env without overriding real environment variables."""
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app.env import ENV_FILE, load_local_env  # noqa: E402


def test_env_file_points_to_the_repository_root():
    assert ENV_FILE == ROOT / ".env"


def test_values_from_the_file_are_loaded(tmp_path, monkeypatch):
    monkeypatch.delenv("JOBSTACK_TEST_VALUE", raising=False)
    env = tmp_path / ".env"
    env.write_text("JOBSTACK_TEST_VALUE=from-file\n", encoding="utf-8")
    try:
        assert load_local_env(env) is True
        assert os.environ["JOBSTACK_TEST_VALUE"] == "from-file"
    finally:
        os.environ.pop("JOBSTACK_TEST_VALUE", None)


def test_real_environment_variables_win(tmp_path, monkeypatch):
    monkeypatch.setenv("JOBSTACK_TEST_VALUE", "from-host")
    env = tmp_path / ".env"
    env.write_text("JOBSTACK_TEST_VALUE=from-file\n", encoding="utf-8")
    load_local_env(env)
    assert os.environ["JOBSTACK_TEST_VALUE"] == "from-host"


def test_missing_file_is_fine(tmp_path):
    assert load_local_env(tmp_path / "nope.env") is False
