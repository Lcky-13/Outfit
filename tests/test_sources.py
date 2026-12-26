import os
from datetime import datetime, timedelta, timezone

from engine.providers import WeatherCandidate as C, choose_source
from engine.scenes import resolve_scene_url
from engine.weather import WeatherPoint, apply_feels_source, fill_current

NOW = datetime(2026, 12, 26, 12, 0, tzinfo=timezone.utc)


def point(hours, humidity=None, apparent=None):
    return WeatherPoint(NOW + timedelta(hours=hours), 5.0, humidity, 2.0, "cloudy", apparent)


def test_current_takes_missing_humidity_from_forecast():
    assert fill_current(point(0), [point(1, humidity=80)], NOW).humidity == 80


def test_feels_comes_from_the_chosen_source():
    feels = [point(1, apparent=1.5), point(2, apparent=-3)]
    current, forecast = apply_feels_source(point(0), [point(2)], point(0), feels, NOW)
    assert current.apparent_c == 1.5 and forecast[0].apparent_c == -3


def test_source_without_feels_leaves_steadman():
    current, forecast = apply_feels_source(point(0, apparent=9), [point(2, apparent=9)], point(0), [point(2)], NOW)
    assert current.apparent_c is None and forecast[0].apparent_c is None


def test_auto_detection_prefers_met():
    found = [C("weather.a", platform="openweathermap"), C("weather.b", platform="open_meteo"), C("weather.z")]
    assert choose_source(found) == "weather.z"
    assert choose_source(found[:2]) == "weather.b"


def test_custom_scene_wins_per_file(tmp_path):
    std, own = tmp_path / "std", tmp_path / "own"
    (std / "female").mkdir(parents=True)
    own.mkdir()
    (std / "female" / "a.png").write_bytes(b"x")
    assert resolve_scene_url("a.png", "female", std, own).startswith("/outfit/scenes/female/a.png?v=")
    (own / "a.png").write_bytes(b"y")
    os.utime(own / "a.png", (100, 100))
    assert resolve_scene_url("a.png", "female", std, own) == "/outfit/custom/a.png?v=100"
