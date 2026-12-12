from datetime import datetime, timedelta, timezone

import pytest
from engine import FeelsMethod, SunInfo, Thresholds, WeatherPoint, build_report

UTC = timezone.utc
NOW = datetime(2026, 12, 11, 12, 0, tzinfo=UTC)
SUN = SunInfo(True, NOW + timedelta(hours=20), NOW + timedelta(hours=5))


def pt(hours, **kw):
    base = dict(time=NOW + timedelta(hours=hours), temperature_c=5, humidity=70, wind_ms=2,
                condition="cloudy", apparent_c=None)
    base.update(kw)
    return WeatherPoint(**base)


def run(current, forecast=(), feels=None, **kw):
    return build_report(now=NOW, current=current, current_feels_provided=feels,
                        forecast=list(forecast), sun=SUN, thresholds=Thresholds(), **kw)


def test_provided_feels_used_and_rounded_once():
    r = run(pt(0), feels=24.6)
    s = r.slots["now"]
    assert (s.feels, str(s.category), s.feels_method) == (25, "hot", FeelsMethod.PROVIDED)


def test_steadman_fallback():
    s = run(pt(0, temperature_c=10, humidity=50, wind_ms=3)).slots["now"]
    assert s.feels_method is FeelsMethod.CALCULATED and s.available


def test_missing_data_is_unavailable_not_faked():
    s = run(pt(0, humidity=None)).slots["now"]
    assert not s.available and s.feels is None and s.category is None and s.scene_id is None


def test_forecast_slots_use_timestamps():
    fc = [pt(h, apparent_c=20 - 4 * h, condition="rainy") for h in (6, 0, 4, 2, 1, 3, 5)]  # shuffled
    r = run(pt(0), fc, feels=20)
    assert [r.slots[k].feels for k in ("now", "2h", "4h", "6h")] == [20, 12, 4, -4]
    assert "8h" in r.slots and not r.slots["8h"].available   # no +8h step in this forecast
    assert str(r.slots["2h"].category) == "cool" and r.slots["2h"].scene_id == "cool_rain"
    assert "umbrella" in r.slots["2h"].accessories


def test_missing_forecast_step_is_unavailable():
    r = run(pt(0), [pt(0)], feels=10)
    assert r.slots["now"].available and not r.slots["4h"].available


def test_frost_and_very_cold():
    fc = [pt(2, apparent_c=-3, condition="snowy"), pt(4, apparent_c=-8, condition="cloudy")]
    r = run(pt(0), fc, feels=2)
    assert str(r.slots["2h"].category) == "very_cold" and r.slots["2h"].scene_id == "very_cold_snow"
    assert str(r.slots["4h"].category) == "frost" and r.slots["4h"].accessories == ("hat", "scarf", "gloves")


def test_frost_rain_falls_back_to_frost_snow():
    s = run(pt(0, condition="rainy"), feels=-9).slots["now"]
    assert s.scene_id == "frost_snow" and s.scene_fallback


def test_night_clear_sky_is_not_sun():
    night = SunInfo(False, NOW + timedelta(hours=1), NOW + timedelta(hours=9))
    r = build_report(now=NOW, current=pt(0, condition="sunny"), current_feels_provided=15,
                     forecast=[], sun=night, thresholds=Thresholds())
    assert r.slots["now"].sky == "cloudy"


def test_day_advice_window():
    fc = [pt(1, condition="rainy"), pt(3, wind_ms=10), pt(20, condition="snowy")]
    adv = run(pt(0), fc, feels=5).day_advice
    assert "дождь" in adv and "ветер" in adv and "снег" not in adv   # +20h is outside the 12h window


def test_ice_warning_and_flags():
    s = run(pt(0, condition="snowy", wind_ms=9), feels=0).slots["now"]
    assert s.ice and s.windy
    assert "наледь" in s.advice


def test_eight_hour_slot():
    fc = [pt(8, apparent_c=-8, condition="snowy")]
    s = run(pt(0), fc, feels=5).slots["8h"]
    assert s.available and str(s.category) == "frost" and s.scene_id == "frost_snow"


def test_steadman_forced_ignores_provided_values():
    cur = pt(0, temperature_c=10, humidity=50, wind_ms=3, apparent_c=-30)
    r = build_report(now=NOW, current=cur, current_feels_provided=-30, forecast=[], sun=SUN,
                     thresholds=Thresholds(), use_provided=False)
    assert r.slots["now"].feels_method is FeelsMethod.CALCULATED and r.slots["now"].feels > 0


def test_fahrenheit_display_and_classification():
    from engine import default_thresholds
    # 25.0 °C provided -> 77 °F: shown as 77, classified HOT against 77 °F thresholds
    r = build_report(now=NOW, current=pt(0), current_feels_provided=25.0, forecast=[], sun=SUN,
                     thresholds=default_thresholds("°F"), unit="°F")
    s = r.slots["now"]
    assert (s.feels, s.unit, str(s.category)) == (77, "°F", "hot")
    assert "77°F" in s.advice
    # 24.4 °C = 75.9 °F -> 76 -> warm (limit 77)
    s2 = build_report(now=NOW, current=pt(0), current_feels_provided=24.4, forecast=[], sun=SUN,
                      thresholds=default_thresholds("°F"), unit="°F").slots["now"]
    assert (s2.feels, str(s2.category)) == (76, "warm")


def test_imperial_inputs_give_same_result_as_metric():
    from engine import WeatherUnits, point_from_forecast_item
    metric = point_from_forecast_item({"datetime": NOW.isoformat(), "temperature": 10, "humidity": 50, "wind_speed": 18},
                                      WeatherUnits("°C", "km/h"))
    imperial = point_from_forecast_item({"datetime": NOW.isoformat(), "temperature": 50, "humidity": 50, "wind_speed": 11.1847},
                                        WeatherUnits("°F", "mph"))
    assert metric.temperature_c == pytest.approx(imperial.temperature_c, abs=1e-6)
    assert metric.wind_ms == pytest.approx(imperial.wind_ms, abs=1e-3)
    a = build_report(now=NOW, current=metric, current_feels_provided=None, forecast=[], sun=SUN, thresholds=Thresholds())
    b = build_report(now=NOW, current=imperial, current_feels_provided=None, forecast=[], sun=SUN, thresholds=Thresholds())
    assert a.slots["now"].feels == b.slots["now"].feels


def test_english_texts():
    s = run(pt(0, condition="rainy"), feels=9, language="en").slots["now"]
    assert s.advice.startswith("Feels like 9°C. Rain.") and "umbrella" in s.advice
