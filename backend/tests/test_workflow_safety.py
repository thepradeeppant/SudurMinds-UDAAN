from backend.app.db import execute, get_db, one, rows, uid
from backend.app.security import now
from test_bookings import login
from test_workflows import administrator, group, individual


def test_duplicate_assisted_and_access(allocation):
    f = group(allocation)
    i = f.w["items"][0]
    path = "coordinator/tasks/" + i["id"] + "/assisted-response"
    data = {
        "version": f.v,
        "key": uid(),
        "accept": True,
        "channel": "phone",
        "responded": now(),
        "reference": "local-1",
    }
    f.t.api(path, 403, **data)
    login(f.t.app, "coordinator-b").api(path, 403, **data)
    f.c.api(path, 400, **(data | {"reference": ""}))
    for _ in range(2):
        f.c.api(path, **data)
    assert len(rows("SELECT * FROM provider_responses")) == 1
    assert len(rows("SELECT * FROM rotation_events")) == 1
    assert (
        one("SELECT u.email FROM provider_responses r JOIN users u ON u.id=r.actor")[
            "email"
        ]
        == "coordinator-a@example.invalid"
    )
    assert "local-1" not in str(f.t.get(f.tp))
    f.refresh()
    with get_db():
        execute("UPDATE allocation_delegations SET revoked_at=unixepoch()")
    f.c.api(
        "coordinator/tasks/" + f.w["items"][1]["id"] + "/assisted-response",
        403,
        **(data | {"version": f.v, "key": uid()}),
    )


def test_provider_decline(trip):
    f = individual(trip)
    job = f.provider.get("provider/tasks")["items"][0]
    assert all(
        k not in str(job)
        for k in [
            "phone",
            "household",
            "email",
            "owner_id",
            "traveller-a",
            "budget",
            "authority",
            "provider_id",
        ]
    )
    path = "provider/tasks/" + job["task"]["id"]
    f.t.get(path, 403)
    f.c.get(path, 403)
    f.post(f.provider, path + "/respond", accept=False, reason="unavailable")
    declined = f.provider.get(path)
    assert declined["state"] == "declined" and not declined["requirements"]
    assert f.w["state"] == "reallocate"
    assert not rows("SELECT * FROM rotation_events")


def test_stale_missing_consent(allocation):
    f = group(allocation)
    f.post(f.c, f.wp + "/verify", 409, checked=True)
    f.accept()
    f.post(f.c, f.wp + "/verify", checked=True)
    body = {"verification": f.r["verification"], "agree": True}
    f.post(f.t, f.tp + "/consent", 409, **body)
    with get_db():
        execute("UPDATE request_quotes SET total=total+100 WHERE result='accepted'")
    f.post(f.t, f.tp + "/consent", 409, **body, rules=True)
    assert not rows("SELECT * FROM booking_consents")


def test_cancel_twice(allocation):
    f = group(allocation)
    f.confirm()
    f.t.api(allocation.o.url + "/cancel", 409, key=uid(), version=4)
    payload = {"key": uid(), "version": f.v, "reason": "Change of plans"}
    for _ in range(2):
        f.t.api(f.tp + "/cancel", **payload)
    f.refresh()
    assert f.r["state"] == "cancelled"
    notices = f.c.get("notifications")["notifications"]
    assert len([n for n in notices if n["event"] in ("cancelled", "late_cancel")]) == 1
    f.post(f.t, f.tp + "/cancel", 409, reason="Again")
    assert one("SELECT count(*) n FROM reservations WHERE state='released'")["n"] == 6
    assert (
        one("SELECT count(*) n FROM workflow_events WHERE event='cancelled'")["n"] == 1
    )
    assert not rows("SELECT * FROM inventory_movements")


def test_deadline_and_timeout(allocation):
    f = group(allocation)
    f.respond(f.w["items"][0])
    with get_db():
        execute("UPDATE reservations SET expires_at=1 WHERE state='held'")
    f.refresh()
    assert f.r["state"] == "reallocate"
    with get_db():
        execute("UPDATE booking_workflows SET deadline=1")
    f.refresh()
    assert f.r["state"] == "expired"
    assert not rows("SELECT * FROM reservations WHERE state='committed'")


def test_queue_failure(allocation):
    app = allocation.o.app
    app.config["EXTERNAL_DELIVERY_MODE"] = "simulated"
    f = group(allocation)
    cli = app.test_cli_runner()
    admin = administrator(app)
    url = "notifications/deliveries"
    f.t.get(url, 403)
    assert len(admin.get(url)["items"]) == 2
    for _ in range(4):
        with get_db():
            execute("UPDATE notification_deliveries SET due=1")
        assert (
            cli.invoke(args=["process-notifications", "--simulate-failure"]).exit_code
            == 0
        )
    for r in admin.get(url)["items"]:
        assert r["state"] == "failed" and r["attempts"] == 4
        admin.api(url + "/" + r["id"] + "/retry")
    for _ in range(2):
        assert cli.invoke(args=["process-notifications"]).exit_code == 0
    assert len(rows("SELECT * FROM notification_deliveries WHERE state='sent'")) == 2
    assert len(rows("SELECT * FROM workflow_notifications")) == 1
    f.t.api("notifications/read-all")
    assert f.t.get("notifications")["unread"] == 0


def test_no_show_and_reminder(allocation):
    f = group(allocation)
    f.confirm()
    f.post(f.c, f.wp + "/no-show", 409, reason="Early")
    with get_db():
        execute(
            "UPDATE booking_workflows SET starts=?,confirmed_at=? ",
            now() + 1000,
            now() - 86400,
        )
    f.refresh()
    assert f.r["state"] == "reconfirm"
    f.post(f.t, f.tp + "/reconfirm")
    with get_db():
        execute("UPDATE booking_workflows SET starts=?", now() - 1800)
    f.post(f.c, f.wp + "/no-show", reason="Checked absence")
    assert f.r["state"] == "no_show"


def test_dispute_and_suspend(allocation):
    f = group(allocation)
    f.confirm()
    f.post(f.c, f.wp + "/suspend", reason="Road closed")
    assert f.w["state"] == "suspended"
    f.post(f.c, f.wp + "/resume", reason="Reopened")
    case = f.post(
        f.t, "disputes", item=f.r["items"][0]["id"], reason="Incorrect quantity"
    )
    assert f.w["state"] == "disputed"
    path = "disputes/" + case["id"] + "/resolve"
    f.t.api(path, 403, reason="Self", key=uid())
    f.c.api(path, reason="Conflict", key=uid(), escalate=True)
    admin = administrator(f.c.app)
    admin.api(path, reason="Checked", key=uid())
    f.refresh()
    assert f.r["state"] == "confirmed"


def test_collection_replay(allocation):
    f = group(allocation)
    f.confirm()
    products = [i for i in f.w["items"] if i["category"] == "product"]
    for i in products:
        f.post(
            f.c,
            "fulfilment/" + i["id"] + "/deliver",
            quantity=i["quantity"],
            reference="packed",
        )
    path = "pickup/" + f.part
    f.post(f.t, path + "/issue", 409)
    with get_db():
        execute(
            "UPDATE reservations SET start_at=?,end_at=? WHERE id IN (SELECT id FROM workflow_items WHERE category='product')",
            now() - 10,
            now() + 600,
        )
    key = uid()
    token = f.post(f.t, path + "/issue", key=key)
    assert f.post(f.t, path + "/issue", key=key) == token
    body = {"version": f.v, "lines": {i["id"]: i["quantity"] for i in products}}
    assert f.c.api(
        path + "/verify",
        key=uid(),
        code="00000001" if token["code"] != "00000001" else "00000002",
        **body,
    )["invalid"]
    key = uid()
    for _ in range(2):
        f.c.api(path + "/verify", key=key, code=token["code"], **body)
    f.refresh()
    f.post(f.c, path + "/verify", 409, lines=body["lines"], code=token["code"])
    assert one("SELECT sum(quantity) n FROM inventory_movements")["n"] == 20
    assert one("SELECT count(*) n FROM pickup_lines")["n"] == 3
    assert token["code"] not in str(rows("SELECT * FROM request_operations"))
