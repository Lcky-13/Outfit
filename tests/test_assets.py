"""Regression: scene files must exist with exactly the names the code serves (no spaces!)."""
from pathlib import Path

from engine.scenes import SCENE_FILES

SCENES = Path(__file__).resolve().parents[1] / "custom_components" / "outfit" / "scenes"


def test_every_scene_file_exists():
    missing = [f for f in SCENE_FILES.values() if not (SCENES / f).is_file()]
    assert not missing, f"missing scene files: {missing}"


def test_no_stray_or_badly_named_files():
    names = {p.name for p in SCENES.glob("*.svg")}
    assert names == set(SCENE_FILES.values())
    assert all(" " not in n and n == n.lower() for n in names)
