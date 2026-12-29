from flask import Blueprint

api = Blueprint("api", __name__)

from . import (  # noqa: F401
    accounts,
    admin,
    auth,
    availability,
    communities,
    delegations,
    households,
    imports,
    listings,
    marketplace,
    media,
    memberships,
    providers,
    reviews,
)
