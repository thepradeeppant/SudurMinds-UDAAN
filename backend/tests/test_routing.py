import pytest
from backend.app import routing


@pytest.mark.parametrize("issue", ["timeout", "quota", "outage", "unreachable"])
def test_outage(corridor, monkeypatch, issue):
    c, p, _ = corridor

    def offline(_):
        raise routing.RouteError(issue)

    monkeypatch.setattr(routing, "road", offline)
    assert c.api("discovery/search", **p) == {"mode": "browse", "reason": issue}


def test_transport(app):
    points = [{"latitude": 1, "longitude": 2}, {"latitude": 3, "longitude": 4}]
    with app.app_context():

        def transport(**kw):
            assert kw["coordinates"] == [[2, 1], [4, 3]]
            return 200, {
                "features": [
                    {
                        "geometry": {"coordinates": kw["coordinates"]},
                        "properties": {"segments": [{"duration": 105.5}]},
                    }
                ]
            }

        result = routing.hosted(points, transport)
        assert result["geometry"] == [[1, 2], [3, 4]]
        for status, reason in [
            (429, "quota"),
            (404, "unreachable"),
            (500, "outage"),
            (200, "outage"),
        ]:
            with pytest.raises(routing.RouteError, match=reason):
                routing.hosted(points, lambda code=status, **kwargs: (code, {}))

        def slow(**kwargs):
            raise TimeoutError

        with pytest.raises(routing.RouteError, match="timeout"):
            routing.hosted(points, slow)


def test_no_demo_in_production(app):
    with app.app_context():
        for env in ("development", "staging", "production"):
            app.config.update(APP_ENV=env, ROUTING_MODE="demo")
            assert routing.mode() == "browse"
            with pytest.raises(routing.RouteError):
                routing.road([])
