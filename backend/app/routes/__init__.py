from flask import Blueprint

api = Blueprint("api", __name__)

from . import (  # noqa: F401
    accounts,
    admin,
    auth,
    availability,
    bookings,
    communities,
    coordinator_requests,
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
    notifications,
    planner,
    providers,
    quotations,
    reviews,
)
