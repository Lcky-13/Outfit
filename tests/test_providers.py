from engine.providers import WeatherCandidate as C, choose_source


def test_picks_enabled_main_entity_first():
    cands = [C("weather.forecast_home_hourly", "home-hourly"), C("weather.forecast_home", "home"),
             C("weather.forecast_office", "office", enabled=False)]
    assert choose_source(cands) == "weather.forecast_home"


def test_deterministic_alphabetical():
    assert choose_source([C("weather.b"), C("weather.a")]) == "weather.a"


def test_only_hourly_variant_is_still_used():
    assert choose_source([C("weather.forecast_home_hourly", "home-hourly")]) == "weather.forecast_home_hourly"


def test_disabled_ignored_and_legacy_fallback():
    assert choose_source([C("weather.x", enabled=False)]) is None
    assert choose_source([C("weather.x", enabled=False)], legacy="weather.old") == "weather.old"
    assert choose_source([], None) is None


def test_found_entity_beats_legacy():
    assert choose_source([C("weather.met")], legacy="weather.old") == "weather.met"
