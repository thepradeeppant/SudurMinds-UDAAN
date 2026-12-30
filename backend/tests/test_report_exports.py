from test_earnings_demo import login, setup


def test_export(trip):
    c = setup(trip)
    path = "reports/export?community=" + c.community
    login(c.app, "coordinator-b").api(path, 403, format="csv")
    r = c.api(path, format="csv")
    assert "fictional" in r["csv"] and "Artisan" not in r["csv"]
    assert c.api(path + "&category=guide", format="print")["suppressed"]
