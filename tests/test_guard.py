import pytest

from caller.guard import DialNotAllowed, assert_dialable


@pytest.mark.parametrize("n", ["+18054398008", "+1 (805) 439-8008", "+1-805-439-8008"])
def test_allowed(n):
    assert assert_dialable(n) == "+18054398008"


@pytest.mark.parametrize("n", ["+18054398009", "8054398008", "+911", "", "911", "+18054398008x"])
def test_blocked(n):
    with pytest.raises(DialNotAllowed):
        assert_dialable(n)
