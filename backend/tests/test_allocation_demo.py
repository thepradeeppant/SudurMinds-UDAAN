from backend.app.db import rows
from test_allocation import catalogue


def test_opt_in(order):
    runner = order.app.test_cli_runner()
    assert runner.invoke(args=["seed-allocation-demo"]).exit_code != 0
    catalogue(order.app)
    assert len(rows("SELECT * FROM provider_participation")) == 7
    assert not rows("SELECT * FROM allocations")
    order.app.config["APP_ENV"] = "demo"
    assert runner.invoke(args=["seed-allocation-demo"]).exit_code != 0
