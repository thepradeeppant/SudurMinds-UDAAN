from flask import abort, request

from ..audit import audit
from ..db import execute, one, rows, uid
from ..permissions import can_manage, lookup
from ..security import now, private
from ..validation import fields, text
from . import api


@api.get("/providers/<public>/household")
@private
def provider_household(public):
    provider = lookup("providers", public)
    if not can_manage(provider, "household"):
        abort(403)
    record = one(
        "SELECT public_id FROM households WHERE id=?", provider["household_id"]
    )
    if record:
        return household(record["public_id"])
    return {"public_id": None}


@api.post("/households/<key>/links")
@private
def link_household(key):
    from ..household_links import link
    return link(key)


@api.post("/households")
@private
def create_household():
    fields("provider", "reference_label", "consent_reference")
    p = lookup("providers", text("provider"))
    if not can_manage(p, "household"):
        abort(403)
    if p["household_id"]:
        abort(409)
    public = uid()
    result = execute(
        """INSERT INTO households(public_id,community_id,reference_label,consent_reference)
        VALUES(?,?,?,?)""",
        public,
        p["community_id"],
        text("reference_label"),
        text("consent_reference"),
    )
    execute(
        "UPDATE providers SET household_id=?,updated_at=? WHERE id=?",
        result.lastrowid,
        now(),
        p["id"],
    )
    audit("household.create", public, p["community_id"])
    return {"public_id": public}, 201


@api.route("/households/<public>", methods=["GET", "PATCH"])
@private
def household(public):
    h = lookup("households", public)
    linked = rows("SELECT * FROM providers WHERE household_id=?", h["id"])
    if h["status"] != "active" or not any(can_manage(p, "household") for p in linked):
        abort(403)
    if request.method == "PATCH":
        fields("reference_label")
        execute(
            "UPDATE households SET reference_label=?,updated_at=? WHERE id=?",
            text("reference_label"),
            now(),
            h["id"],
        )
        audit("household.update", public, h["community_id"])
        return {"ok": True}
    audit("household.read", public, h["community_id"])
    return {"public_id": public, "reference_label": h["reference_label"]}
