from test_bookings import demo


def test_booking_isolation(trip):
    c, _ = trip
    c.register()
    assert not c.get("requests/options")["sample"]
    demo(c.app)
    assert c.get("requests/options")["sample"]
    c.app.config["APP_ENV"] = "production"
    assert not c.get("requests/options")["sample"]
    assert c.app.test_cli_runner().invoke(args=["seed-booking-demo"]).exit_code != 0
