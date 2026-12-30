from backend.app.db import execute, get_db, one, rows, uid
from backend.app.security import now
from test_workflows import administrator, group


def test_delegation_revoked_before_consent(allocation):
    f = group(allocation)
    f.accept()
    f.post(f.c, f.wp + "/verify", checked=True)
    with get_db():
        execute("UPDATE allocation_delegations SET revoked_at=unixepoch()")
    f.post(
        f.t,
        f.tp + "/consent",
        409,
        verification=f.r["verification"],
        rules=True,
        agree=True,
    )
    assert not rows("SELECT * FROM booking_consents")


def test_traveller_revision_releases_once(allocation):
    f = group(allocation)
    f.accept()
    f.post(f.c, f.wp + "/verify", checked=True)
    old = f.r["verification"]
    f.post(f.t, f.tp + "/changes", reason="Please revise pickup time")
    assert f.w["state"] == "revised"
    assert not rows("SELECT * FROM reservations WHERE state IN ('committed','held')")
    f.post(f.t, f.tp + "/consent", 409, verification=old, agree=True, rules=True)
    assert (
        len(
            [
                n
                for n in f.c.get("notifications")["notifications"]
                if n["event"] == "requote"
            ]
        )
        == 1
    )


def test_pending_turn_survives_retention(allocation):
    f = group(allocation)
    f.confirm()
    f.post(f.t, f.tp + "/cancel", reason="Changed plans")
    f.post(
        f.c,
        "coordinator/tasks/" + f.w["items"][0]["id"] + "/turn-request",
        reason="Review rotation",
    )
    with get_db():
        execute("UPDATE booking_requests SET closed_at=?", now() - 181 * 86400)
    runner = f.c.app.test_cli_runner()
    assert runner.invoke(args=["cleanup-expired"]).exit_code == 0
    assert one("SELECT count(*) n FROM booking_requests")["n"] == 1
    admin = administrator(f.c.app)
    (item,) = admin.get("moderation/feedback")["turns"]
    admin.api(
        f"moderation/turns/{item['id']}/review",
        key=uid(),
        reason="Valid turn",
        decision="rejected",
    )
    result = runner.invoke(args=["cleanup-expired"])
    if result.exception:
        raise result.exception
    assert not rows("SELECT * FROM booking_requests")
    assert len(rows("SELECT * FROM rotation_events")) == 6


def test_pending_suspend_limit(allocation):
    f = group(allocation)
    f.accept()
    f.post(f.c, f.wp + "/suspend", reason="Check supply")
    with get_db():
        execute("UPDATE booking_workflows SET deadline=?", now() - 1)
    runner = f.c.app.test_cli_runner()
    for _ in range(2):
        assert runner.invoke(args=["process-workflows"]).exit_code == 0
    f.refresh()
    assert f.w["state"] == "expired"
    assert not rows("SELECT * FROM reservations WHERE state IN ('held','committed')")
    assert len(rows("SELECT * FROM workflow_events WHERE event='expired'")) == 1


def test_turn_correction(allocation):
    f = group(allocation)
    f.confirm()
    f.post(f.t, f.tp + "/cancel", reason="Plans changed")
    i = f.w["items"][0]
    path = "coordinator/tasks/" + i["id"] + "/turn-request"
    f.post(f.t, path, 403, reason="Conflict")
    f.post(f.c, path, reason="Incorrect assignment")
    f.post(f.c, path, 409, reason="Duplicate")
    assert len(rows("SELECT * FROM rotation_entries WHERE last_turn IS NOT NULL")) == 6
    assert "turn_requested" not in str(f.r)
    admin = administrator(f.c.app)
    (item,) = admin.get("moderation/feedback")["turns"]
    url = f"moderation/turns/{item['id']}/review"
    data = {"key": uid(), "reason": "Independently checked", "decision": "approved"}
    f.c.api(url, 403, **data)
    for _ in range(2):
        admin.api(url, **data)
    assert not admin.get("moderation/feedback")["turns"]
    assert len(rows("SELECT * FROM rotation_entries WHERE last_turn IS NOT NULL")) == 5
    assert len(rows("SELECT * FROM rotation_events")) == 6
    assert (
        one("SELECT count(*) n FROM workflow_events WHERE event='turn_corrected'")["n"]
        == 1
    )


def test_receipt_grace_and_disputed_suspension(allocation):
    f = group(allocation)
    f.confirm()
    i = next(x for x in f.w["items"] if x["category"] == "meal")
    path = "fulfilment/" + i["id"]
    with get_db():
        execute("UPDATE reservations SET start_at=? WHERE id=?", now() - 60, i["id"])
    f.post(f.c, path + "/deliver", quantity=i["quantity"] - 1, reference="Lunch")
    f.post(f.c, path + "/receive", 409, reference="Early")
    with get_db():
        execute(
            "UPDATE workflow_items SET delivered_at=? WHERE id=?",
            now() - 172800,
            i["id"],
        )
    f.post(f.c, path + "/receive", reference="Checked")
    assert f.w["state"] == "partial"
    f.post(f.c, f.wp + "/suspend", reason="Short delivery")
    case = f.post(f.t, "disputes", item=i["id"], reason="Short")
    f.c.api("disputes/" + case["id"] + "/resolve", key=uid(), reason="Reviewed")
    f.refresh()
    assert f.w["state"] == "suspended"
    f.post(f.c, f.wp + "/resume", reason="Reopened")
    assert f.w["state"] == "partial"
