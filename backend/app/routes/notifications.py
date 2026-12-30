from ..notifications import inbox, mark
from ..security import private
from ..validation import fields
from . import api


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
