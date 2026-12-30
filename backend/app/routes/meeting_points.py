from flask import abort, g, request

from ..audit import audit
from ..db import execute, rows, uid
from ..meeting_points import FIELDS, values
from ..permissions import community, coordinator, lookup, membership
from ..publication import check_version, reviewer
from ..security import now, private
from ..validation import choice, fields, text
from . import api

COLUMNS = (*FIELDS[:-1], "expires_at")


@api.route("/communities/<public>/meeting-points", methods=["GET", "POST"])
@private
def manage_points(public):
    cid = community(public)
    if request.method == "GET":
        reviewer(cid)
        items = rows(
            """SELECT p.public_id,name_en,name_ne,latitude,longitude,accuracy_metres,point_type,access_notes,
         car_access,taxi_access,is_primary,source_reference,consent_reference,expires_at,verification_status,version,
         (? NOT IN (created_by,editor)) independent, (?=editor) can_submit,
         (SELECT note FROM meeting_point_reviews WHERE point_id=p.id ORDER BY id DESC LIMIT 1) note
         FROM meeting_points p WHERE community_id=? ORDER BY p.id DESC""",
            g.user["id"],
            g.user["id"],
            cid,
        )
        return {"points": items, "edit": bool(membership(cid, "coordinator"))}
    coordinator(cid)
    fields(*FIELDS)
    key = uid()
    execute(
        f"INSERT INTO meeting_points(public_id,community_id,created_by,editor,{','.join(COLUMNS)}) VALUES(?,?,?,?,{','.join('?' for _ in COLUMNS)})",
        key,
        cid,
        g.user["id"],
        g.user["id"],
        *values(),
    )
    audit("point.create", key, cid)
    return {"public_id": key}, 201


@api.patch("/meeting-points/<public>")
@api.post("/meeting-points/<public>/<action>")
@private
def change_point(public, action="edit"):
    p = lookup("meeting_points", public)
    cid = p["community_id"]
    actor = g.user["id"]
    reviewer(cid)
    if action in ("submit", "edit"):
        coordinator(cid)
    check_version(p, g.data.get("version"))
    status = p["verification_status"]
    note = ""
    if action == "edit" and request.method == "PATCH":
        fields(*FIELDS, "version")
        if status == "pending":
            abort(409)
        execute(
            "UPDATE meeting_points SET "
            + ",".join(k + "=?" for k in COLUMNS)
            + """,editor=?,verification_status='draft',
          verified_at=NULL,verified_by=NULL,withdrawn_at=NULL,version=version+1 WHERE id=?""",
            *values(),
            actor,
            p["id"],
        )
    else:
        if action == "submit":
            fields("version")
            if status != "draft" or p["expires_at"] <= now():
                abort(409)
            if p["editor"] != actor:
                abort(403)
            status = "pending"
        elif action == "review":
            fields("version", "decision", "note", "checked")
            if actor in (p["created_by"], p["editor"]):
                abort(403)
            if status != "pending":
                abort(409)
            status = choice("decision", ("verified", "changes"))
            if status == "verified":
                if g.data.get("checked") is not True or p["expires_at"] <= now():
                    abort(400)
                if p["is_primary"]:
                    execute(
                        """UPDATE meeting_points SET is_primary=0,version=version+1
                         WHERE community_id=? AND is_primary=1 AND verification_status='verified' AND expires_at<=?""",
                        cid,
                        now(),
                    )
            else:
                note = text("note", 300)
        elif action == "withdraw":
            fields("version", "note")
            if status == "withdrawn":
                abort(409)
            status = "withdrawn"
            note = text("note", 300)
        else:
            abort(404)
        if status != "pending":
            execute(
                "INSERT INTO meeting_point_reviews(point_id,reviewer,version,decision,note) VALUES(?,?,?,?,?)",
                p["id"],
                actor,
                p["version"],
                status,
                note,
            )
        execute(
            """UPDATE meeting_points SET verification_status=?,verified_by=?,verified_at=?,withdrawn_at=?,
            version=version+1 WHERE id=?""",
            status,
            actor if status == "verified" else None,
            now() if status == "verified" else None,
            now() if status == "withdrawn" else None,
            p["id"],
        )
    audit("point." + action, public, cid)
    return {"ok": True}
