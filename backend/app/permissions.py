from flask import abort, g

from .db import one
from .security import now


def lookup(table, public_id):
    # Table names are fixed by each endpoint.
    record = one(f"SELECT * FROM {table} WHERE public_id=?", public_id)
    if not record:
        abort(404)
    return record


def community(public_id):
    record = lookup("communities", public_id)
    if record["status"] != "active":
        abort(403)
    return record["id"]


def membership(cid, role, user_id=None):
    return one(
        """SELECT m.* FROM memberships m JOIN communities c ON c.id=m.community_id
      JOIN users u ON u.id=m.user_id
      WHERE m.user_id=? AND m.community_id=? AND m.status='active'
      AND c.status='active' AND u.account_status='active' AND m.role=?""",
        user_id or g.user["id"],
        cid,
        role,
    )


def coordinator(cid):
    member = membership(cid, "coordinator")
    if not member:
        abort(403)
    return member


def owner(provider):
    return provider["owner_user_id"] == g.user["id"] and membership(
        provider["community_id"], "provider"
    )


def delegated(provider, permission):
    member = membership(provider["community_id"], "coordinator")
    table = (
        "allocation_delegations" if permission=="allocation" else
        "marketplace_delegations"
        if permission in ("listing", "inventory")
        else "delegations"
    )
    return member and one(
        f"""SELECT id,public_id FROM {table} WHERE provider_id=? AND membership_id=?
      AND permission=? AND revoked_at IS NULL AND expires_at>?""",
        provider["id"],
        member["id"],
        permission,
        now(),
    )


def can_manage(provider, permission="profile"):
    if (
        provider["verification_status"] != "verified"
        or provider["consent_status"] != "granted"
        or (
            provider["owner_user_id"]
            and not membership(
                provider["community_id"], "provider", provider["owner_user_id"]
            )
        )
    ):
        return False
    return bool(owner(provider) or delegated(provider, permission))
