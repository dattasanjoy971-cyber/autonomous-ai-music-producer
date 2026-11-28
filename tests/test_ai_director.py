from aamp.ai_director import _validate_plan


def test_ai_plan_requires_one_entry_per_bar():
    plan = {
        "bar_plan": [
            {"chord_root": 6, "chord_quality": "minor", "energy": 0.4, "section": "verse"},
            {"chord_root": 11, "chord_quality": "major", "energy": 0.8, "section": "chorus"},
        ],
        "instrument_roles": {"piano": "arp"},
    }
    checked = _validate_plan(plan, 2, ["piano", "bass"])
    assert checked["instrument_roles"] == {"piano": "arp", "bass": "support"}


def test_ai_plan_rejects_wrong_bar_count():
    plan = {"bar_plan": [], "instrument_roles": {}}
    try:
        _validate_plan(plan, 4, ["piano"])
    except ValueError as exc:
        assert "exactly 4 bar plans" in str(exc)
    else:
        raise AssertionError("Expected invalid bar count to be rejected.")
