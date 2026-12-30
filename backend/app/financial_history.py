from flask import current_app, g

from .audit import audit
from .db import execute, rows, uid
from .notifications import recipients
from .security import now


def record(items, action, subject):
    x = items[0]
    actor = g.user["id"]
    audit("finance." + action, subject, x["community"])
    execute(
        "INSERT INTO financial_events(id,part,actor,action,at,subject) VALUES(?,?,?,?,?,?)",
        uid(),
        x["part"],
        actor,
        action,
        now(),
        subject,
    )
    if not current_app.config["WORKFLOW_NOTIFICATIONS_ENABLED"]:
        return
    targets = {u: "coordinator" for u in recipients(x["community"])}
    targets.update(
        {i["owner_user_id"]: "provider" for i in items if i["owner_user_id"]}
    )
    targets[x["organizer"]] = "traveller"
    for user, role in targets.items():
        if user != actor:
            key = uid()
            execute(
                "INSERT INTO financial_events VALUES(?,?,?,?,?,?,?,NULL,?,0,NULL,NULL)",
                key,
                x["part"],
                actor,
                "finance",
                now(),
                user,
                role,
                subject,
            )
            from .notification_queue import simulated

            if simulated():
                for channel in ("sms", "email"):
                    execute(
                        "INSERT INTO financial_events VALUES(?,?,?,?,?,?,?,NULL,?,0,?,NULL)",
                        uid(),
                        x["part"],
                        actor,
                        "pending",
                        now(),
                        user,
                        channel,
                        key,
                        now(),
                    )


def notices():
    from .financial_permissions import financial_access, local
    from .reconciliation import items

    result = []
    for n in rows(
        "SELECT * FROM financial_events WHERE recipient=? AND action='finance'",
        g.user["id"],
    ):
        shares = items("i.part=?", n["part"])
        if not shares:
            continue
        x = shares[0]
        if n["audience"] == "coordinator" and not local(x):
            continue
        if n["audience"] == "provider" and not any(
            financial_access(i) == "owner" for i in shares
        ):
            continue
        result.append(
            {
                "id": n["id"],
                "event": "finance",
                "audience": n["audience"],
                "target": n["part"],
                "reference": x["reference"],
                "community": "",
                "created_at": n["at"],
                "read_at": n["read_at"],
            }
        )
    return result
