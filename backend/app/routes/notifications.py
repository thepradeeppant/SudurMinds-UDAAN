from ..notifications import inbox, mark
from ..security import private
from ..validation import fields
from . import api


@api.get("/notifications/deliveries")
@private
def deliveries():
    from ..db import rows
    from ..security import admin

    admin()
    return {
        "items": rows(
            """SELECT id,channel,state,attempts,due,sent FROM notification_deliveries UNION ALL
            SELECT id,audience,action,attempts,due,sent FROM financial_events
            WHERE audience IN ('sms','email') ORDER BY due DESC LIMIT 500"""
        )
    }


@api.post("/notifications/deliveries/<key>/retry")
@private
def retry_notice(key):
    from ..audit import audit
    from ..notification_queue import retry
    from ..security import admin
    from ..validation import fields

    admin()
    fields()
    audit("delivery.retry", key)
    return retry(key)


@api.get("/notifications")
@private
def notifications():
    notices = inbox()
    return {"notifications": notices, "unread": sum(not n["read_at"] for n in notices)}


@api.post("/notifications/<key>/read")
@api.post("/notifications/read-all")
@private
def read_notification(key=None):
    fields()
    return mark(key)
