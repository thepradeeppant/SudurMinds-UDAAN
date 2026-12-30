"""Shared access checks for a local request, assignment or receipt."""

from flask import abort, g

from . import bookings
from .db import one, rows
from .permissions import coordinator, delegated, membership, owner
from .publication import active
from .validation import fields

CLOSED = ("completed", "cancelled", "no_show", "expired", "revised")
LIVE = ("confirmed", "reconfirm", "progress", "partial")
WAIT = ("responses", "shortage", "reallocate", "verification", "consent")
ENDED = ("declined", "released", "expired", "cancelled", "no_show")
WORK = """SELECT w.*,p.community_id,p.community,p.request_id,p.status,r.reference,r.owner_id,r.kind
FROM booking_workflows w JOIN request_parts p ON p.id=w.part_id JOIN booking_requests r ON r.id=p.request_id """
ITEM = """SELECT i.*,r.state reservation,r.start_at,r.end_at,r.expires_at,r.cutoff,r.listing_id,r.assignment_id,r.created_at,
 y.display_name name,y.owner_user_id,y.participation_mode,y.public_id provider
 FROM workflow_items i JOIN reservations r ON r.id=i.id JOIN providers y ON y.id=i.provider_id """


def find(part):
    return one(WORK + " WHERE w.part_id=?", part)


def get(part, role):
    bookings.part(part, role)
    w = find(part)
    if not w:
        abort(404)
    return w


def items(w):
    return rows(
        ITEM + " WHERE i.part_id=? AND i.cycle=? ORDER BY i.position,i.rowid",
        w["part_id"],
        w["cycle"],
    )


def current(w):
    return [i for i in items(w) if i["state"] not in ENDED]


def assignment(key):
    i = one(ITEM + " WHERE i.id=?", key)
    if not i:
        abort(404)
    w = find(i["part_id"])
    if i["cycle"] != w["cycle"]:
        abort(409)
    return i, w


def authorize(i, w, role):
    if role == "traveller":
        if w["owner_id"] != g.user["id"]:
            abort(403)
        return "traveller"
    if w["owner_id"] == g.user["id"]:
        abort(403)
    if role == "coordinator":
        return coordinator(w["community_id"])["public_id"]
    p = one("SELECT * FROM providers WHERE id=?", i["provider_id"])
    if not active(p):
        abort(403)
    if role == "provider" and owner(p):
        return "owner"
    if role == "assisted" and not owner(p):
        grant = delegated(p, "allocation")
        if grant:
            return grant["public_id"]
    abort(403)


def allowed_work(w):
    return w["owner_id"] != g.user["id"] and membership(
        w["community_id"], "coordinator"
    )


def version(w, *keys):
    fields("version", *keys)
    if type(g.data.get("version")) is not int or g.data["version"] != w["version"]:
        abort(409)


def receipt(w):
    return {"_parent": w["request_id"], "ok": True}


def check_edit(part, action):
    w = find(part)
    if not w:
        return
    if w["state"] in ("disputed", "suspended", "completed", "no_show"):
        abort(409)
    if w["confirmed_at"] and action != "workflow":
        abort(409)
    if action == "amend" and w["state"] == "cancelled":
        abort(409)
