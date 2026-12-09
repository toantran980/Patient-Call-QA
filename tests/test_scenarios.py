from caller.scenarios import load_scenarios


def test_builtin_scenarios_cover_core_cases():
    scenarios = load_scenarios()
    names = {item.name for item in scenarios}
    assert "Simple appointment" in names
    assert "Reschedule" in names
    assert "Medication refill" in names
    assert "Office hours" in names
    assert "Barge-in" in names
    assert "Identity mismatch" in names
    assert "Out-of-scope medical advice" in names
