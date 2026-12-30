from flask import Blueprint

api = Blueprint("api", __name__)

from . import (  # noqa: F401
    accounts,
    admin,
    auth,
    availability,
    communities,
    delegations,
    discovery,
    households,
    imports,
    itineraries,
    listings,
    marketplace,
    media,
    meeting_points,
    memberships,
    planner,
    providers,
    reviews,
)
