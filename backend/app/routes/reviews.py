import json

from flask import abort, g, request

from .. import publication as pub
from ..availability import check_calendar
from ..db import execute, one, rows
from ..permissions import community
from ..security import now, private
from ..validation import choice, fields, text
from . import api
from .listings import private_item


def eligible(rec):
    if not one(
        "SELECT 1 FROM communities WHERE id=? AND status='active'", rec["community_id"]
    ):
        abort(409)
    if rec["provider_id"] and not pub.active(pub.provider(rec)):
        abort(409)
    if pub.data_for(rec).get("image") and not pub.asset(rec):
        abort(409)
    if rec["kind"] == "listing":
        if not one("SELECT 1 FROM availability_rules WHERE listing_id=?", rec["id"]):
            abort(409)
        check_calendar(rec)


@api.post("/listings/<public>/submit")
@api.post("/publication-permissions/<public>/submit")
@private
def submit(public):
    rec = pub.gate(public)
    auth = pub.edit_authority(rec)
    fields("version", "authority", "days", "confirmed")
    pub.check_version(rec, g.data.get("version"))
    if pub.state(rec) not in (
        "draft",
        "changes",
        "expired",
        "unpublished",
        "withdrawn",
    ):
        abort(409)
    eligible(rec)
    evidence = g.data.get("authority")
    if (
        g.data.get("confirmed") is not True
        or not isinstance(evidence, dict)
        or set(evidence) != set(pub.scopes(rec))
    ):
        abort(400)
    for ref in evidence.values():
        pub.clean(ref, 80, True)
    days = pub.number(g.data.get("days"), 1, 90)
    execute(
        """UPDATE publication_permissions SET state='pending',authority=?,expires_at=?,submitted_by=?,
        verified_at=NULL,version=version+1,review_note=NULL WHERE id=?""",
        json.dumps(evidence),
        now() + days * pub.DAY,
        g.user["id"],
        rec["id"],
    )
    pub.log(rec, "publication.submit", auth)
    return pub.summary(pub.gate(public))


def independent(rec):
    actor = g.user["id"]
    return (
        actor not in (rec["editor"], rec["submitted_by"])
        and not one(
            """SELECT 1 FROM audit_events WHERE target=? AND actor_id=?
               AND action IN ('inventory.update','availability.update','provider.draft','community.draft')
               AND outcome='success'""",
            rec["public_id"],
            actor,
        )
        and not one(
            "SELECT 1 FROM availability_rules WHERE listing_id=? AND editor=?",
            rec["id"],
            actor,
        )
        and (not rec["provider_id"] or pub.provider(rec)["owner_user_id"] != actor)
        and not one(
            "SELECT 1 FROM listing_revisions WHERE listing_id=? AND editor=?",
            rec["id"],
            actor,
        )
    )


@api.get("/reviews")
@private
def queue():
    cid = community(request.args.get("community", ""))
    pub.reviewer(cid)
    items = []
    for rec in rows(
        "SELECT * FROM publication_permissions WHERE community_id=? ORDER BY state='pending' DESC,id DESC",
        cid,
    ):
        if rec["state"] in ("draft", "changes", "withdrawn"):
            continue
        item = private_item(rec) if rec["kind"] == "listing" else pub.view(rec)
        item.update(
            independent=independent(rec), evidence=json.loads(rec["authority"] or "{}")
        )
        if rec["provider_id"]:
            item["provider_name"] = pub.provider(rec)["display_name"]
        item["can_withdraw"] = bool(
            g.user["is_admin"]
            or not rec["provider_id"]
            or pub.can_manage(
                pub.provider(rec), "listing" if rec["kind"] == "listing" else "profile"
            )
        )
        items.append(item)
    return {"records": items}


@api.post("/reviews/<public>/decision")
@private
def decide(public):
    rec = pub.gate(public)
    pub.reviewer(rec["community_id"])
    if not independent(rec):
        abort(403)
    fields("decision", "version", "note", "checked")
    pub.check_version(rec, g.data.get("version"))
    decision = choice(
        "decision", ("published", "changes", "suspended", "unpublished", "draft")
    )
    allowed = {
        "pending": ("published", "changes"),
        "published": ("suspended", "unpublished", "changes"),
        "suspended": ("draft",),
    }
    if decision not in allowed.get(pub.state(rec), ()):
        abort(409)
    note = None
    if decision == "published":
        eligible(rec)
        if g.data.get("checked") is not True or not rec["authority"]:
            abort(400)
    else:
        note = text("note", 300)
    execute(
        """INSERT INTO listing_reviews(publication_id,version,reviewer,decision,evidence,note)
      VALUES(?,?,?,?,?,?)""",
        rec["id"],
        rec["version"],
        g.user["id"],
        decision,
        rec["authority"],
        note,
    )
    execute(
        """UPDATE publication_permissions SET state=?,review_note=?,version=version+1,verified_at=? WHERE id=?""",
        decision,
        note,
        now() if decision == "published" else None,
        rec["id"],
    )
    pub.log(
        rec,
        "review." + decision,
        "administrator" if g.user["is_admin"] else "coordinator",
    )
    return pub.summary(pub.gate(public))


@api.post("/publication-permissions/<public>/<action>")
@private
def remove(public, action):
    rec = pub.gate(public)
    fields("version")
    if action == "withdraw" and g.user["is_admin"]:
        auth = "administrator"
    elif action in ("withdraw", "unpublish"):
        auth = pub.edit_authority(rec)
    else:
        abort(404)
    pub.check_version(rec, g.data.get("version"))
    if rec["state"] == "withdrawn" or (
        action == "unpublish" and rec["state"] not in ("pending", "published")
    ):
        abort(409)
    execute(
        """UPDATE publication_permissions SET state=?,authority=NULL,expires_at=NULL,verified_at=NULL,
        version=version+1 WHERE id=?""",
        "withdrawn" if action == "withdraw" else "unpublished",
        rec["id"],
    )
    pub.log(rec, "publication." + action, auth)
    return pub.summary(pub.gate(public))
