"""Shared visibility and authorization for community, provider and listing records."""

import json

from flask import abort, current_app, g

from .audit import audit
from .db import execute, one, uid
from .permissions import can_manage, delegated, lookup, membership, owner
from .security import now

DAY = 86400
BASE = {
    "title",
    "language",
    "description",
    "alt_title",
    "alt_description",
    "image",
    "image_alt",
    "rules",
    "location",
    "story",
    "step_free",
    "wheelchair",
    "toilets",
    "seating",
    "terrain",
    "distance",
    "languages",
}
ACCESS = ("step_free", "wheelchair", "toilets", "seating", "children", "photography")


def clean(value, limit=120, required=False):
    if (
        not isinstance(value, str)
        or len(value) > limit
        or (required and not value.strip())
        or any(ord(c) < 32 for c in value)
    ):
        abort(400)
    return value.strip()


def number(value, low=0, high=10**10):
    if type(value) != int or not low <= value <= high:
        abort(400)
    return value


def content(data, extra=()):
    allowed = BASE | set(extra)
    if not isinstance(data, dict) or data.keys() - allowed:
        abort(400)
    result = {
        key: clean(
            v,
            1000
            if key in ("description", "alt_description", "rules", "story")
            else 160,
        )
        for key, v in data.items()
    }
    if (
        not result.get("title")
        or not result.get("description")
        or result.get("language") not in ("en", "ne")
    ):
        abort(400)
    if bool(result.get("alt_title")) != bool(result.get("alt_description")) or bool(
        result.get("image")
    ) != bool(result.get("image_alt")):
        abort(400)
    for k in ACCESS:
        if k in result and result[k] not in ("yes", "no", "unknown"):
            abort(400)
    return result


def gate(public):
    return lookup("publication_permissions", public)


def provider(record):
    return one("SELECT * FROM providers WHERE id=?", record["provider_id"])


def active(p):
    return (
        p
        and p["verification_status"] == "verified"
        and p["consent_status"] == "granted"
        and (
            not p["owner_user_id"]
            or membership(p["community_id"], "provider", p["owner_user_id"])
        )
    )


def manager(p, scope="listing"):
    if not can_manage(p, scope):
        abort(403)
    return "owner" if owner(p) else delegated(p, scope)["public_id"]


def edit_authority(rec):
    if rec["kind"] == "community":
        m = membership(rec["community_id"], "coordinator")
        if not m:
            abort(403)
        return m["public_id"]
    return manager(provider(rec), "profile" if rec["kind"] == "provider" else "listing")


def reviewer(cid):
    if not g.user["is_admin"] and not membership(cid, "coordinator"):
        abort(403)


def log(rec, event, authority):
    audit(
        event,
        rec["public_id"],
        rec["community_id"],
        provider=rec["provider_id"],
        authority=authority,
    )


def create(kind, cid, pid=None):
    public = uid()
    execute(
        "INSERT INTO publication_permissions(public_id,kind,community_id,provider_id,editor) VALUES(?,?,?,?,?)",
        public,
        kind,
        cid,
        pid,
        g.user["id"],
    )
    return gate(public)


def check_version(rec, version):
    if number(version, 1) != rec["version"]:
        abort(409)


def revise(rec, version):
    check_version(rec, version)
    if state(rec) in ("pending", "suspended"):
        abort(409)
    execute(
        """UPDATE publication_permissions SET state='draft',version=version+1,editor=?,submitted_by=NULL,
        verified_at=NULL,expires_at=NULL,authority=NULL,review_note=NULL WHERE id=?""",
        g.user["id"],
        rec["id"],
    )
    return gate(rec["public_id"])


def state(rec):
    if rec["state"] in ("published", "pending") and (
        not rec["expires_at"]
        or rec["expires_at"] <= now()
        or (rec["state"] == "published" and rec["verified_at"] + 90 * DAY <= now())
    ):
        return "expired"
    return rec["state"]


def summary(rec):
    return {
        "public_id": rec["public_id"],
        "kind": rec["kind"],
        "version": rec["version"],
        "state": state(rec),
        "note": rec["review_note"],
        "expires_at": rec["expires_at"],
    }


def profile(kind, key):
    return one(
        f"""SELECT x.*,p.content FROM {kind}_profiles p JOIN publication_permissions x ON p.id=x.id
        WHERE p.{kind}_id=?""",
        key,
    )


def data_for(rec):
    table = "listings" if rec["kind"] == "listing" else rec["kind"] + "_profiles"
    return json.loads(
        one(f"SELECT content FROM {table} WHERE id=?", rec["id"])["content"]
    )


def scopes(rec):
    data = data_for(rec)
    keys = ["community"] if rec["kind"] == "community" else ["provider"]
    if data.get("location"):
        keys.extend(["community", "provider"] if rec["provider_id"] else ["community"])
    if (
        data.get("story")
        or data.get("etiquette")
        or data.get("clothing")
        or one("SELECT 1 FROM listings WHERE id=? AND category='culture'", rec["id"])
    ):
        keys.append("culture")
    if data.get("image"):
        keys.extend(["rights", "participants"])
    if one("SELECT 1 FROM pickup_points WHERE listing_id=?", rec["id"]):
        keys.append("pickup")
    return sorted(set(keys))


def view(rec):
    return dict(**summary(rec), content=data_for(rec), required=scopes(rec))


def asset(rec):
    image = data_for(rec).get("image")
    if image:
        return one(
            """SELECT * FROM media_assets WHERE community_id=? AND public_id=?
            AND revoked_at IS NULL AND expires_at>? AND length(trim(rights_reference))>0""",
            rec["community_id"],
            image,
            now(),
        )


def visible(rec):
    if not rec or state(rec) != "published" or not rec["authority"]:
        return False
    if not one(
        "SELECT 1 FROM communities WHERE id=? AND status='active'", rec["community_id"]
    ):
        return False
    if rec["kind"] == "community":
        return True
    if not active(provider(rec)) or not visible(
        profile("community", rec["community_id"])
    ):
        return False
    return rec["kind"] == "provider" or visible(profile("provider", rec["provider_id"]))


def public_fields(rec):
    from .marketplace import INFO

    allowed = BASE - {"image"}
    if rec["kind"] == "listing":
        allowed = allowed | INFO | {"rooms", "beds"}
    data = {key: value for key, value in data_for(rec).items() if key in allowed}
    if asset(rec):
        data["image"] = rec["public_id"]
    else:
        data.pop("image_alt", None)
        if (rec["kind"] == "community" and current_app.config["APP_ENV"] in ("demo", "testing")
                and "fictional" in (rec["authority"] or "")):
            from .demo_photos import community_photo

            photo = community_photo(data["title"])
            if photo:
                data["illustration"] = photo
    return dict(public_id=rec["public_id"], **data)
