from flask import abort, current_app, g, request

from ..db import rows
from ..earnings import view
from ..impact_reporting import open_estimates, report
from ..permissions import community, coordinator
from ..publication import gate, visible
from ..reconciliation import items
from ..report_privacy import public, publish
from ..security import private
from . import api


def scope():
    cid = community(request.args.get("community", ""))
    coordinator(cid)
    return cid, items("i.community=?", cid)


@api.get("/coordinator/impact")
@api.get("/coordinator/earnings")
@api.get("/coordinator/reconciliation")
@private
def financial_dashboard():
    cid, data = scope()
    return (
        report(data)
        | view(data, "coordinator")
        | {
            "estimates": open_estimates(cid),
            "publication": current_app.config["IMPACT_PUBLICATION_ENABLED"],
            "publications": rows(
                "SELECT id,state,period FROM impact_publications WHERE community=?", cid
            ),
        }
    )


@api.post("/coordinator/impact/publication")
@private
def share_report():
    return publish(community(g.data.get("community", "")))


@api.get("/public/communities/<key>/impact")
def impact_summary(key):
    rec = gate(key)
    if rec["kind"] != "community" or not visible(rec):
        abort(404)
    return public(rec["community_id"])
