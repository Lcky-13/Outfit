from datetime import datetime, timedelta, timezone

import pytest
from engine.weather import (
    WeatherUnits, parse_time, point_from_forecast_item, point_from_state,
    select_nearest, to_celsius, to_ms,
)

UTC = timezone.utc
NOW = datetime(2026, 12, 11, 12, 0, tzinfo=UTC)


def test_wind_units():
    assert to_ms(36, "km/h") == pytest.approx(10)
    assert to_ms(10, "m/s") == 10
    assert to_ms(10, "mph") == pytest.approx(4.4704)
    assert to_ms(10, "furlongs") is None
    assert to_ms("x", "km/h") is None


def test_temperature_units():
    assert to_celsius(50, "°F") == pytest.approx(10)
    assert to_celsius(None, "°C") is None
    assert to_celsius(True, "°C") is None


def test_state_point():
    p = point_from_state("cloudy", {"temperature": 5, "humidity": 80, "wind_speed": 18,
                                    "wind_speed_unit": "km/h", "temperature_unit": "°C"}, NOW)
    assert p.wind_ms == pytest.approx(5) and p.condition == "cloudy" and p.apparent_c is None


def test_unavailable_state_has_no_condition():
    assert point_from_state("unavailable", {}, NOW).condition is None


def test_parse_time_variants():
    assert parse_time("2026-12-11T14:00:00Z") == datetime(2026, 12, 11, 14, tzinfo=UTC)
    assert parse_time("2026-12-11T14:00:00").tzinfo is not None
    assert parse_time("garbage") is None


def _pts(offsets):
    u = WeatherUnits("°C", "km/h")
    return [point_from_forecast_item({"datetime": (NOW + timedelta(minutes=m)).isoformat(), "temperature": m}, u)
            for m in offsets]


def test_nearest_by_time_not_index():
    pts = _pts([-60, 0, 60, 120, 180])        # unsorted position must not matter
    assert select_nearest(list(reversed(pts)), NOW + timedelta(hours=2)).temperature_c == 120


def test_nearest_three_hour_steps():
    pts = _pts([0, 180, 360])
    assert select_nearest(pts, NOW + timedelta(hours=2)).temperature_c == 180
    assert select_nearest(pts, NOW + timedelta(hours=4)).temperature_c == 180


def test_too_far_returns_none():
    assert select_nearest(_pts([0, 600]), NOW + timedelta(hours=4)) is None
    assert select_nearest([], NOW) is None
