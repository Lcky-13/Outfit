import pytest
from engine.apparent_temperature import FeelsMethod, resolve_apparent, steadman, vapour_pressure


def test_vapour_pressure_matches_yaml_formula():
    e = (60 / 100) * 6.105 * (2.718281828 ** (17.27 * 20 / (237.7 + 20)))
    assert vapour_pressure(20, 60) == pytest.approx(e, rel=1e-6)


def test_steadman_reference_value():
    # T=20, RH=60, V=2 m/s (reference computed with the YAML formula)
    e = (60 / 100) * 6.105 * (2.718281828 ** (17.27 * 20 / (237.7 + 20)))
    assert steadman(20, 60, 2) == pytest.approx(20 + 0.33 * e - 0.70 * 2 - 4, abs=1e-6)


def test_provided_wins():
    r = resolve_apparent(3.2, 10, 50, 3)
    assert (r.value, r.method) == (3.2, FeelsMethod.PROVIDED)


def test_calculated_when_no_provided():
    r = resolve_apparent(None, 10, 50, 3)
    assert r.method is FeelsMethod.CALCULATED and r.value is not None


@pytest.mark.parametrize("args", [(None, None, 50, 3), (None, 10, None, 3), (None, 10, 50, None), (None, 10, 140, 3)])
def test_unavailable_never_fabricates(args):
    r = resolve_apparent(*args)
    assert r.value is None and r.method is FeelsMethod.UNAVAILABLE
