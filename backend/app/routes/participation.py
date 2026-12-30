from flask import g, request

from .. import participation
from ..permissions import lookup
from ..security import private
from . import api
from .delegations import permissions, withdraw


@api.route("/providers/<public>/participation", methods=["GET", "PATCH"])
@api.post("/providers/<public>/participation/pause")
@api.post("/providers/<public>/participation/resume")
@private
def participation_settings(public):
    provider = lookup("providers", public)
    if request.method in ("GET", "HEAD"):
        return participation.read(provider)
    return participation.change(provider, request.path.rsplit("/", 1)[1])


@api.post("/providers/<public>/allocation-delegations")
@private
def allocation_grant(public):
    g.data["permission"] = "allocation"
    return permissions(public)


@api.post("/allocation-delegations/<public>/revoke")
@private
def allocation_revoke(public):
    lookup("allocation_delegations", public)
    return withdraw(public)
