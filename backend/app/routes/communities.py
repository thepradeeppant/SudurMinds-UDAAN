import json

from flask import abort, g, request

from .. import publication as pub
from ..audit import audit
from ..db import execute, uid
from ..permissions import community, coordinator, lookup
from ..security import admin, private
from ..validation import fields, text
from . import api


@api.post("/admin/communities")
@private
def new_community():
    admin()
    fields("name_en", "name_ne", "district")
    public = uid()
    cid = execute(
        "INSERT INTO communities(public_id,name_en,name_ne,district) VALUES(?,?,?,?)",
        public,
        text("name_en"),
        text("name_ne"),
        text("district"),
    ).lastrowid
    audit("community.create", public, cid)
    return {"public_id": public}, 201


@api.route("/communities/<public>/profile", methods=["GET", "PUT"])
@api.route("/providers/<public>/public-profile", methods=["GET", "PUT"])
@private
def manage_profile(public):
    if request.path.endswith("/public-profile"):
        p = lookup("providers", public)
        kind, key, cid = "provider", p["id"], p["community_id"]
        authority = pub.manager(p, "profile")
    else:
        cid = community(public)
        kind, key = "community", cid
        authority = coordinator(cid)["public_id"]
    rec = pub.profile(kind, key)
    if request.method == "GET":
        return pub.view(rec) if rec else {"version": 0}
    fields("version", "content")
    data = pub.content(g.data.get("content"))
    if rec:
        rec = pub.revise(rec, g.data.get("version"))
        execute(
            f"UPDATE {kind}_profiles SET content=? WHERE id=?",
            json.dumps(data),
            rec["id"],
        )
    else:
        if g.data.get("version") != 0:
            abort(409)
        rec = pub.create(kind, cid, key if kind == "provider" else None)
        execute(
            f"INSERT INTO {kind}_profiles(id,{kind}_id,content) VALUES(?,?,?)",
            rec["id"],
            key,
            json.dumps(data),
        )
    pub.log(rec, kind + ".draft", authority)
    return pub.view(rec)
