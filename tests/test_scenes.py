import re
from datetime import datetime, timedelta, timezone

from engine.clothing import SCENE_ACCESSORIES, Category
from engine.scenes import SCENE_FILES, SunInfo, classify_sky, is_daytime, select_scene

UTC = timezone.utc
NOW = datetime(2026, 12, 11, 12, 0, tzinfo=UTC)


def test_twenty_files_sequential_lowercase_no_spaces():
    files = list(SCENE_FILES.values())
    assert len(files) == 20
    assert [int(re.match(r"scene_(\d\d)_", f).group(1)) for f in files] == list(range(1, 21))
    assert all(f == f.lower() and " " not in f and f.endswith(".svg") for f in files)


def test_file_order_follows_categories():
    order = ["hot", "warm", "cool", "cold", "very_cold", "frost"]
    cats = [next(c for c in sorted(order, key=len, reverse=True) if k.startswith(c + "_")) for k in SCENE_FILES]
    assert [order.index(c) for c in cats] == sorted(order.index(c) for c in cats)


def test_availability_matrix_matches_spec():
    expected_missing = {"hot_snow", "warm_snow", "cool_snow", "frost_rain"}
    for cat in Category:
        for sky in ("sun", "cloudy", "rain", "snow"):
            choice = select_scene(str(cat), sky)
            assert choice.fallback_used == (f"{cat}_{sky}" in expected_missing)
            assert choice.file in SCENE_FILES.values()


def test_every_scene_has_accessories():
    assert set(SCENE_ACCESSORIES) == set(SCENE_FILES)


def test_sky_classification():
    assert classify_sky("snowy-rainy", True) == "snow"
    assert classify_sky("lightning-rainy", False) == "rain"
    assert classify_sky("partlycloudy", True) == "sun"
    assert classify_sky("sunny", False) == "cloudy"      # clear sky at night -> cloudy scene (YAML behaviour)
    assert classify_sky(None, True) == "cloudy"


def test_daytime_uses_nearest_sunrise_sunset():
    up = SunInfo(True, NOW + timedelta(hours=14), NOW + timedelta(hours=3))
    assert is_daytime(NOW + timedelta(hours=2), NOW, up)
    assert not is_daytime(NOW + timedelta(hours=4), NOW, up)
    down = SunInfo(False, NOW + timedelta(hours=5), NOW + timedelta(hours=15))
    assert not is_daytime(NOW + timedelta(hours=4), NOW, down)
    assert is_daytime(NOW + timedelta(hours=6), NOW, down)
    assert not is_daytime(NOW, NOW, down)
