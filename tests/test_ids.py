from engine.ids import plan_id_fixes

WANTED = {"offset": "select.outfit_offset", "feels_like": "sensor.outfit_feels_like"}


def run(current, handled=(), taken=()):
    return plan_id_fixes(WANTED, current, set(handled), lambda e: e in set(taken))


def test_renames_translated_select_id():
    renames, done = run({"offset": "select.outfit_prognoz_na", "feels_like": "sensor.outfit_feels_like"})
    assert renames == [("select.outfit_prognoz_na", "select.outfit_offset")]
    assert done == {"offset", "feels_like"}


def test_already_correct_is_marked_handled_without_rename():
    renames, done = run({"offset": "select.outfit_offset", "feels_like": "sensor.outfit_feels_like"})
    assert renames == [] and done == {"offset", "feels_like"}


def test_handled_keys_are_never_touched_again():       # a manual rename after the first fix is kept
    renames, done = run({"offset": "select.my_own_name", "feels_like": "sensor.outfit_feels_like"},
                        handled={"offset", "feels_like"})
    assert renames == [] and done == set()


def test_new_key_is_fixed_even_if_others_were_handled_earlier():
    renames, done = run({"offset": "select.outfit_x", "feels_like": "sensor.custom"}, handled={"feels_like"})
    assert renames == [("select.outfit_x", "select.outfit_offset")] and done == {"offset"}


def test_not_registered_yet_or_target_taken_retries_next_start():
    assert run({"offset": None, "feels_like": None}) == ([], set())
    renames, done = run({"offset": "select.outfit_x"}, taken={"select.outfit_offset"})
    assert renames == [] and "offset" not in done
