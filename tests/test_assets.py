"""Regression: scene files must exist with exactly the names the code serves (no spaces!)."""
from pathlib import Path

import pytest

from engine.scenes import CHARACTERS, SCENE_FILES

SCENES = Path(__file__).resolve().parents[1] / "custom_components" / "outfit" / "scenes"


@pytest.mark.parametrize("character", CHARACTERS)
def test_every_character_has_exactly_the_served_files(character):
    names = {p.name for p in (SCENES / character).iterdir() if p.name != ".DS_Store"}
    assert names == set(SCENE_FILES.values())
