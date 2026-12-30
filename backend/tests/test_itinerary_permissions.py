from test_accounts import Client
from test_itineraries import saved


def test_private(trip):
    c, p = trip
    path, payload = saved(c, p)
    other = Client(c.app, "other")
    other.get(path, 401)
    other.register()
    other.get(path, 404)
    other.api(path, 404, "PATCH", **payload, version=1)
    other.api(path, 404, "DELETE", version=1)
    other.api(path + "/acknowledge", 404, **payload)
    assert c.get(path)["version"] == 1
