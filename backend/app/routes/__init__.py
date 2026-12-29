from flask import Blueprint

api = Blueprint("api", __name__)

from . import accounts, admin, auth, delegations, households, memberships, providers  # noqa: F401
