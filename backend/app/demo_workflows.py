"""Enable the fictional itinerary offers for independent and assisted work."""

import json

import click
from flask import current_app, g

from . import publication as pub
from .db import execute, get_db, one, rows, uid
from .security import now
from .specifications import bind


def seed():
    if current_app.config["APP_ENV"] != "demo":
        raise click.ClickException("Demo only")
    with get_db():
        execute("BEGIN IMMEDIATE")
        policy = one(
            "SELECT p.*,r.reviewer FROM allocation_policies p JOIN policy_reviews r ON p.id=r.policy_id WHERE p.state='approved'"
        )
        if not policy or one(
            "SELECT 1 FROM offering_specifications WHERE name LIKE 'Trip · %'"
        ):
            raise click.ClickException("Requires a fresh allocation demo")
        cid = policy["community_id"]
        m = one(
            "SELECT * FROM memberships WHERE user_id=? AND role='coordinator' AND community_id=?",
            policy["author"],
            cid,
        )
        point = one(
            "SELECT public_id FROM meeting_points WHERE community_id=? AND name_en IN ('Reed Valley Hall','Demo hall A') AND source_reference='fictional'",
            cid,
        )
        if not point or not m:
            raise click.ClickException("Missing demo records")
        offers = rows(
            """SELECT l.*,p.id pid,p.owner_user_id,x.public_id FROM listings l JOIN publication_permissions x ON x.id=l.id
        JOIN providers p ON p.id=x.provider_id JOIN listing_planning_details d ON d.listing_id=l.id
        WHERE x.community_id=? AND d.fixture IS NOT NULL AND d.fixture<>'group-demo' AND d.beneficiary='local'""",
            cid,
        )
        if not offers:
            raise click.ClickException("Missing demo offers")
        g.user = {"id": m["user_id"]}
        try:
            for x in offers:
                pid = x["pid"]
                key = uid()
                data = json.loads(x["content"])
                attrs = {"location": "Reed Valley Hall", "quality": "Fictional sample"}
                if x["category"] == "product":
                    attrs["pickup"] = point["public_id"]
                if x["category"] == "meal":
                    attrs.update(
                        menu=data["title"], diet="vegetarian", allergens="Ask host"
                    )
                execute(
                    """INSERT INTO offering_specifications(id,community_id,name,category,unit,attributes,author,reviewer,state)
                 VALUES(?,?,?,?,?,?,?,?,'approved')""",
                    key,
                    cid,
                    "Trip · " + data["title"],
                    x["category"],
                    x["unit"],
                    json.dumps(attrs),
                    policy["author"],
                    policy["reviewer"],
                )
                bind(pub.gate(x["public_id"]), key, 1, 1)
                if (
                    execute(
                        "INSERT OR IGNORE INTO provider_participation(provider_id,enabled,actor) VALUES(?,1,?)",
                        pid,
                        m["user_id"],
                    ).rowcount
                    and not x["owner_user_id"]
                ):
                    execute(
                        """INSERT INTO allocation_delegations(public_id,community_id,provider_id,membership_id,permission,consent_reference,granted_at,expires_at,recorded_by)
                    VALUES(?,?,?,?,'allocation','fictional',?,?,?)""",
                        uid(),
                        cid,
                        pid,
                        m["id"],
                        now(),
                        now() + 90 * 86400,
                        policy["reviewer"],
                    )
        finally:
            g.pop("user", None)
