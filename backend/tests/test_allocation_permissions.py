import pytest
from backend.app.db import execute, get_db, uid
from backend.app.reservations import respond
from flask import g
from test_bookings import login
from werkzeug.exceptions import Forbidden


def test_scoped_and_revoked(allocation):
    a = allocation
    a.o.c.get(a.path, 403)
    other = login(a.o.app, "coordinator-b")
    other.get(a.path, 403)
    other.api(a.base + "/approve", 403, key=uid(), **a.version)
    assert "household" not in str(a.data) and "owner_id" not in str(a.data)
    a.action("approve")
    with get_db():
        execute("UPDATE allocation_delegations SET revoked_at=unixepoch()")
    from backend.app.db import one

    g.user = one("SELECT * FROM users WHERE email='coordinator-a@example.invalid'")
    with pytest.raises(Forbidden), get_db():
        respond(a.data["held"][0]["id"], True)
    with get_db():
        execute("UPDATE memberships SET status='revoked' WHERE role='coordinator'")
    a.c.get(a.path, 403)
