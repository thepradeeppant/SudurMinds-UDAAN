from flask import abort, g, request

from .. import publication as pub
from ..availability import calendar
from ..db import execute
from ..marketplace import details
from ..security import private
from ..validation import fields
from . import api
from .listings import private_item, rights


@api.route("/listings/<public>/availability", methods=["GET", "PUT"])
@api.route("/listings/<public>/inventory", methods=["GET", "PUT"])
@private
def manage_availability(public):
    rec = pub.gate(public)
    offer = details(rec)
    p = pub.provider(rec)
    if request.method == "GET":
        rights(p)
        return private_item(rec)
    auth = pub.manager(p, "inventory")
    pub.check_version(rec, g.data.get("version"))
    from ..reservations import active, stock
    if request.path.endswith("/inventory"):
        if pub.number(g.data.get("quantity"))<stock(rec["id"]):
            abort(409)
    elif active(listing=rec["id"]):
        abort(409)
    if rec["state"] == "suspended":
        abort(409)
    if request.path.endswith("/inventory"):
        fields("version", "quantity")
        if offer["category"] != "product":
            abort(400)
        execute(
            "UPDATE inventory SET quantity=? WHERE listing_id=?",
            pub.number(g.data.get("quantity")),
            rec["id"],
        )
        event = "inventory.update"
    else:
        fields("version", "slots", "blackouts")
        calendar(
            rec, offer, g.data.get("slots"), g.data.get("blackouts", []), g.user["id"]
        )
        event = "availability.update"
    execute(
        "UPDATE publication_permissions SET version=version+1 WHERE id=?", rec["id"]
    )
    pub.log(rec, event, auth)
    return private_item(pub.gate(public))
