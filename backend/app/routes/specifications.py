from flask import abort, g, request

from .. import publication as pub
from .. import specifications as spec
from ..allocation_validation import get
from ..permissions import community, coordinator, membership
from ..request_validation import points
from ..security import private
from ..validation import fields, text
from . import api


@api.route("/communities/<key>/specifications", methods=["GET", "POST"])
@private
def community_specs(key):
    cid = community(key)
    pub.reviewer(cid)
    if request.method == "POST":
        return spec.save(cid)
    return {
        "items": spec.specifications(cid),
        "points": points(cid),
        "listings": spec.listings(cid) if membership(cid, "coordinator") else [],
    }


@api.patch("/specifications/<key>")
@private
def edit_spec(key):
    return spec.save(get("offering_specifications", key)["community_id"], key)


@api.post("/specifications/<key>/review")
@private
def review_spec(key):
    return spec.decide(key)


@api.post("/listings/<key>/specification")
@private
def bind_spec(key):
    fields("specification", "version", "minimum", "increment", "checked")
    rec = pub.gate(key)
    coordinator(rec["community_id"])
    pub.check_version(rec, g.data.get("version"))
    if (
        g.data.get("checked") is not True
        or pub.provider(rec)["owner_user_id"] == g.user["id"]
    ):
        abort(403)
    spec.bind(
        rec, text("specification"), g.data.get("minimum", 1), g.data.get("increment", 1)
    )
    return {"linked": True}
