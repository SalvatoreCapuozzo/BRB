import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


@pytest.fixture(autouse=True)
def own_folder(tmp_path, monkeypatch):
    """Every test has data, models and settings of its own."""
    for name in ("BRB_SERVICE", "BRB_TOGETHER"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setenv("BRB_DATA", str(tmp_path / "brb_data"))
    monkeypatch.setenv("BRB_MODELS", str(tmp_path / "models"))
    monkeypatch.setenv("BRB_CONFIG", str(tmp_path / "none.json"))
