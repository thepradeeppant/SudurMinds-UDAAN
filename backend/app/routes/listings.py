from flask import abort, g, request

from .. import marketplace as market
from .. import publication as pub
from ..availability import schedule
from ..db import rows
from ..permissions import can_manage, lookup
from ..security import private
from ..validation import fields
from . import api


def private_item(rec):
    return {**pub.view(rec), **market.details(rec), **schedule(rec)}


def rights(p):
    flags = {k: can_manage(p, k) for k in ("listing", "inventory")}
    if not any(flags.values()):
        abort(403)
    return flags


@api.route("/providers/<public>/listings", methods=["GET", "POST"])
@private
def provider_listings(public):
    p = lookup("providers", public)
    if request.method == "GET":
        flags = rights(p)
        return {
            "rights": flags,
            "listings": [
                private_item(x)
                for x in rows(
                    "SELECT * FROM publication_permissions WHERE provider_id=? AND kind='listing' ORDER BY id DESC",
                    p["id"],
                )
            ],
        }
    authority = pub.manager(p)
    rec = market.save(p, market.validate(g.data), authority)
    return private_item(rec), 201


@api.route("/listings/<public>", methods=["GET", "PATCH"])
@private
def listing(public):
    rec = pub.gate(public)
    if rec["kind"] != "listing":
        abort(404)
    p = pub.provider(rec)
    if request.method == "GET":
        rights(p)
        return private_item(rec)
    authority = pub.manager(p)
    fields("version", "offer")
    return private_item(
        market.save(
            p,
            market.validate(g.data.get("offer")),
            authority,
            rec,
            g.data.get("version"),
        )
    )
