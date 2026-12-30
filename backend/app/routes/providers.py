from flask import abort, current_app, g, request

from ..audit import audit
from ..db import execute, rows, uid
from ..permissions import can_manage, community, coordinator, delegated, lookup
from ..security import now, private
from ..validation import fields, text
from . import api


def enroll(cid, name, consent):
    execute(
        """INSERT INTO memberships(public_id,user_id,community_id,role,status)
       VALUES(?,?,?,'provider','pending')""",
        uid(),
        g.user["id"],
        cid,
    )
    public = uid()
    execute(
        """INSERT INTO providers(public_id,owner_user_id,community_id,display_name,participation_mode,consent_status,consent_reference)
       VALUES(?,?,?,?,'self','granted',?)""",
        public,
        g.user["id"],
        cid,
        name,
        consent,
    )
    audit("provider.apply", public, cid)
    return public


@api.post("/providers/apply")
@private
def apply():
    fields("community", "display_name", "consent")
    cid = community(text("community"))
    if g.data.get("consent") is not True:
        abort(400)
    return {"public_id": enroll(cid, text("display_name"), "self-application")}, 201


@api.post("/providers")
@private
def assisted():
    fields("community", "display_name", "consent_reference")
    cid = community(text("community"))
    coordinator(cid)
    public = uid()
    execute(
        """INSERT INTO providers(public_id,community_id,display_name,participation_mode,consent_status,consent_reference)
        VALUES(?,?,?,'assisted','granted',?)""",
        public,
        cid,
        text("display_name"),
        text("consent_reference"),
    )
    audit(
        "provider.assist",
        public,
        cid,
        provider=lookup("providers", public)["id"],
        authority=coordinator(cid)["public_id"],
    )
    return {"public_id": public}, 201


@api.get("/providers")
@private
def list_providers():
    cid = community(request.args.get("community", ""))
    if not g.user["is_admin"]:
        coordinator(cid)
    data = rows(
        """SELECT p.public_id,p.display_name,p.participation_mode,p.verification_status,
        p.owner_user_id=? AS own FROM providers p WHERE p.community_id=?""",
        g.user["id"],
        cid,
    )
    for p in data:
        provider = lookup("providers", p["public_id"])
        p["editable"] = can_manage(provider)
        p["listing_access"] = can_manage(provider, "listing")
        p["import_access"] = p["listing_access"] and current_app.config["APP_ENV"] in (
            "demo",
            "testing",
        )
        p["inventory_access"] = can_manage(provider, "inventory")
        p["allocation_access"] = bool(delegated(provider,"allocation"))
        p["household_access"] = can_manage(provider, "household")
    return {"providers": data}


@api.route("/providers/<public>", methods=["GET", "PATCH"])
@private
def profile(public):
    p = lookup("providers", public)
    if not can_manage(p):
        abort(403)
    if request.method == "PATCH":
        fields("display_name")
        execute(
            "UPDATE providers SET display_name=?,updated_at=? WHERE id=?",
            text("display_name"),
            now(),
            p["id"],
        )
        audit("provider.edit", public, p["community_id"])
        return {"ok": True}
    result = {
        key: p[key]
        for key in (
            "public_id",
            "display_name",
            "participation_mode",
            "verification_status",
        )
    }
    if can_manage(p, "household") and p["household_id"]:
        from ..db import one

        result["household"] = one(
            "SELECT public_id FROM households WHERE id=?", p["household_id"]
        )["public_id"]
    return result


@api.post("/providers/<public>/<action>")
@private
def status(public, action):
    fields()
    p = lookup("providers", public)
    cid = p["community_id"]
    if not g.user["is_admin"]:
        coordinator(cid)
    if p["owner_user_id"] == g.user["id"]:
        abort(403)
    transitions = {
        "verify": ("pending", "verified"),
        "suspend": ("verified", "suspended"),
        "restore": ("suspended", "verified"),
    }
    if action not in transitions:
        abort(404)
    before, after = transitions[action]
    if before != p["verification_status"] or p["consent_status"] != "granted":
        abort(409)
    if (
        p["owner_user_id"]
        and not execute(
            """UPDATE memberships SET status=?,approved_by=?,approved_at=? WHERE
           user_id=? AND role='provider' AND community_id=? AND status!='revoked'
           AND EXISTS(SELECT 1 FROM users WHERE id=? AND account_status='active')""",
            "active" if after == "verified" else "suspended",
            g.user["id"],
            now(),
            p["owner_user_id"],
            cid,
            p["owner_user_id"],
        ).rowcount
    ):
        abort(409)
    execute(
        "UPDATE providers SET verification_status=?,verified_by=?,verified_at=?,updated_at=? WHERE id=?",
        after,
        g.user["id"],
        now(),
        now(),
        p["id"],
    )
    if after == "suspended":
        execute(
            "UPDATE delegations SET revoked_at=? WHERE provider_id=? AND revoked_at IS NULL",
            now(),
            p["id"],
        )
    audit("provider." + action, public, cid)
    return {"ok": True}
