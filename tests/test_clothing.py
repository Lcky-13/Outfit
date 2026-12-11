import pytest
from engine.clothing import (
    Category, Thresholds, body_layer, build_advice, build_day_advice, classify, round_half_up, shoes,
)

D = Thresholds()


@pytest.mark.parametrize("feels,cat", [
    (30, "hot"), (25, "hot"), (24, "warm"), (18, "warm"), (17, "cool"), (10, "cool"),
    (9, "cold"), (0, "cold"), (-1, "very_cold"), (-5, "very_cold"), (-6, "frost"), (-20, "frost"),
])
def test_default_categories(feels, cat):
    assert classify(feels, D) == cat


def test_every_category_reachable():
    assert {classify(f, D) for f in range(-30, 40)} == set(Category)


def test_round_half_up():
    assert [round_half_up(x) for x in (24.49, 24.5, -0.5, -0.51, -5.5, 17.99)] == [24, 25, 0, -1, -5, 18]


def test_rounded_value_decides_category():
    # 24.6 displays as 25 and must be HOT (the old YAML classified the unrounded value)
    assert classify(round_half_up(24.6), D) is Category.HOT


def test_custom_thresholds():
    t = Thresholds(hot_min=28, warm_min=20, cool_min=12, cold_min=3, frost_max=-10)
    assert classify(27, t) is Category.WARM and classify(11, t) is Category.COLD
    assert classify(3, t) is Category.COLD and classify(2, t) is Category.VERY_COLD
    assert classify(-10, t) is Category.FROST and classify(-9, t) is Category.VERY_COLD


def test_threshold_validation():
    assert D.is_valid()
    assert not Thresholds(hot_min=18, warm_min=18).is_valid()       # overlap
    assert not Thresholds(cold_min=0, frost_max=-1).is_valid()      # no very_cold range
    assert Thresholds(cold_min=0, frost_max=-2).is_valid()


def test_body_and_shoes_yaml_rules():
    assert body_layer(15, Category.COOL, "rain") == "raincoat"
    assert body_layer(3, Category.COLD, "rain") == "jacket"
    assert shoes(-3, "sun") == "winterboots" and shoes(1, "snow") == "winterboots"
    assert shoes(15, "rain") == "rainboots" and shoes(26, "sun") == "sandals"
    assert shoes(12, "cloudy") == "sneakers" and shoes(5, "cloudy") == "boots"


def test_advice_texts():
    s = build_advice(3, "rain", "strong", ("umbrella",), True, "ru")
    assert s.startswith("Ощущается как 3°. Дождь. Сильный ветер.") and "зонт" in s and "наледь" in s
    assert build_day_advice(False, False, False, False, "ru") == ""
    assert "дождь" in build_day_advice(True, False, False, False, "ru")
