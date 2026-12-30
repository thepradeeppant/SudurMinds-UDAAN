from backend.app.db import one, uid
from test_earnings_demo import draft, setup


def test_simulated_and_isolation(trip):
    c = setup(trip)
    c.app.config.update(
        PAYMENT_SIMULATION_ENABLED=True, EXTERNAL_DELIVERY_MODE="simulated"
    )
    data = draft(c) | {"channel": "simulated"}
    key = c.provider.api("payments", **data)["id"]
    c.t.api("payments/" + key + "/verify", key=uid(), approve=True, evidence="demo")
    assert c.get(c.url)["metrics"]["net"] == 2125000
    assert c.app.test_cli_runner().invoke(args=["process-notifications"]).exit_code == 0
    assert one("SELECT count(*) n FROM financial_events WHERE action='sent'")["n"] > 0
    assert "reference" not in str(c.reviewer.get("notifications/deliveries"))
    c.app.config["APP_ENV"] = "staging"
    assert not c.t.get("payments")["items"]
    c.app.config["APP_ENV"] = "testing"
