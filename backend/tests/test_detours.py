import pytest
from backend.app.routing import RouteError, extra, within


def test_exact_seconds():
    assert within(20, [], extra(5400, 6600), "trip")
    assert not within(20, [], extra(5400, 6601), "trip")
    assert not within(19, [1200], 100, "stop")
    assert within(0, [0], 0, "trip")
    with pytest.raises(RouteError):
        extra(6000, 5900)
