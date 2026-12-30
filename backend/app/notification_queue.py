"""Local notifications. The simulated delivery sink has no network transport."""

from flask import abort, current_app, g, has_request_context, request

from .db import execute, one, rows, uid
from .notifications import recipients
from .permissions import membership
from .security import now


def enqueue(w, eid, event, item, actor):
    if not current_app.config["WORKFLOW_NOTIFICATIONS_ENABLED"] or event in (
        "turn_corrected",
        "turn_requested",
        "turn_rejected",
        "pickup_issued",
    ):
        return
    if has_request_context() and event in (
        "cancelled",
        "late_cancel",
        "requote",
        "amended",
    ):
        request.environ["sajha.workflow_notice"] = (
            w["part_id"],
            "cancelled" if event == "late_cancel" else event,
        )
    dest = {(w["owner_id"], "traveller", w["part_id"])}
    dest.update(
        (user, "coordinator", w["part_id"])
        for user in recipients(w["community_id"])
        if user != w["owner_id"]
    )
    for r in rows(
        """SELECT i.id,p.owner_user_id FROM workflow_items i JOIN providers p ON p.id=i.provider_id
        WHERE i.part_id=? AND i.cycle=? AND p.owner_user_id IS NOT NULL
          AND ((? IS NULL AND i.state NOT IN ('declined','released','expired')) OR i.id=?)""",
        w["part_id"],
        w["cycle"],
        item,
        item,
    ):
        if r["owner_user_id"] != w["owner_id"]:
            dest.add((r["owner_user_id"], "provider", r["id"]))
    for user, audience, target in dest:
        if user == actor:
            continue
        key = uid()
        execute(
            "INSERT INTO workflow_notifications VALUES(?,?,?,?,?,NULL)",
            key,
            eid,
            user,
            audience,
            target,
        )
        if simulated():
            for channel in ("sms", "email"):
                execute(
                    "INSERT INTO notification_deliveries VALUES(?,?,?,'pending',0,?,NULL)",
                    uid(),
                    key,
                    channel,
                    now(),
                )


def simulated():
    return (
        current_app.config["APP_ENV"] in ("testing", "demo")
        and current_app.config["EXTERNAL_DELIVERY_MODE"] == "simulated"
    )


QUERY = """SELECT n.id,n.audience,n.target,n.recipient,n.read_at,e.event,e.at created_at,r.reference,p.community,
 p.community_id,r.owner_id FROM workflow_notifications n JOIN workflow_events e ON e.id=n.event_id
 JOIN request_parts p ON p.id=e.part_id JOIN booking_requests r ON r.id=p.request_id """


def permitted(n):
    u = n["recipient"]
    if not one("SELECT 1 FROM users WHERE id=? AND account_status='active'", u):
        return False
    if n["audience"] == "traveller":
        return u == n["owner_id"]
    if not membership(n["community_id"], n["audience"], u):
        return False
    if n["audience"] == "provider":
        return bool(
            one(
                """SELECT 1 FROM workflow_items i JOIN providers p ON p.id=i.provider_id
          WHERE i.id=? AND p.owner_user_id=? AND p.consent_status='granted' AND p.verification_status='verified'""",
                n["target"],
                u,
            )
        )
    return n["owner_id"] != u


def inbox():
    return [
        {
            k: v
            for k, v in n.items()
            if k not in ("recipient", "community_id", "owner_id")
        }
        | {"workflow": True}
        for n in rows(QUERY + " WHERE n.recipient=? ORDER BY e.id DESC", g.user["id"])
        if permitted(n)
    ]


def process(fail=False):
    if not simulated():
        return 0
    batch = rows(
        "SELECT * FROM notification_deliveries WHERE state='pending' AND due<=? ORDER BY due,rowid LIMIT 500",
        now(),
    )
    for row in batch:
        n = one(QUERY + " WHERE n.id=?", row["notice"])
        tries = row["attempts"] + 1
        state = "sent"
        if not permitted(n):
            state = "suppressed"
        elif fail:
            state = (
                "pending"
                if tries <= current_app.config["NOTIFICATION_RETRY_LIMIT"]
                else "failed"
            )
        execute(
            """UPDATE notification_deliveries SET state=?,attempts=?,due=?,sent=? WHERE id=? AND state='pending'""",
            state,
            tries,
            now() + 60 * 2 ** min(tries - 1, 3),
            now() if state == "sent" else None,
            row["id"],
        )
    finance=rows("SELECT * FROM financial_events WHERE action='pending' AND due<=? LIMIT 500",now())
    for n in finance:
        tries=n["attempts"]+1
        state="sent"
        notice=one("""SELECT f.recipient,f.audience,i.organizer owner_id,i.community community_id FROM financial_events f
          JOIN earning_items i ON i.part=f.part WHERE f.id=?""",n["subject"])
        if not notice or not one("SELECT 1 FROM users WHERE id=? AND account_status='active'",n["recipient"]) or (notice["audience"]!="traveller" and not membership(notice["community_id"],notice["audience"],n["recipient"])):
            state="suppressed"
        elif fail:
            state="pending" if tries<=current_app.config["NOTIFICATION_RETRY_LIMIT"] else "failed"
        execute("UPDATE financial_events SET action=?,attempts=?,due=?,sent=? WHERE id=?",state,tries,now()+60*2**(tries-1),now() if state=="sent" else None,n["id"])
    return len(batch)+len(finance)


def retry(key):
    if simulated() and execute("UPDATE financial_events SET action='pending',attempts=0,due=? WHERE id=? AND action='failed'",now(),key).rowcount:
        return {"queued":True}
    if (
        not simulated()
        or not execute(
            "UPDATE notification_deliveries SET state='pending',attempts=0,due=? WHERE id=? AND state='failed'",
            now(),
            key,
        ).rowcount
    ):
        abort(409)
    return {"queued": True}
