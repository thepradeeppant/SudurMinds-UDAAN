"""Opt-in fictional catalogue. Never create requests, decisions or reservations."""

import json
from datetime import timedelta

import click
from flask import current_app, g

from . import publication as pub
from .availability import calendar, local_now
from .db import execute, get_db, one, uid
from .demo_bookings import PRICES, enabled
from .marketplace import save, validate
from .security import now
from .specifications import bind

SUPPLY = [
    ("Artisan A", 1, 8),
    ("Artisan B", 1, 7),
    ("Artisan C", 1, 5),
    ("Kitchen A", 0, 12),
    ("Kitchen B", 0, 8),
    ("Local Guide", 2, 20),
    ("Artisan D", 1, 5),
]


def publish(rec):
    execute(
        """UPDATE publication_permissions SET state='published',authority=?,verified_at=?,expires_at=?,
                 submitted_by=editor WHERE id=?""",
        json.dumps({k: "fictional" for k in pub.scopes(rec)}),
        now(),
        now() + 90 * 86400,
        rec["id"],
    )


def seed():
    if current_app.config["APP_ENV"] != "demo":
        raise click.ClickException("Demo only")
    with get_db():
        execute("BEGIN IMMEDIATE")
        point = one(
            "SELECT * FROM meeting_points WHERE name_en IN ('Reed Valley Hall','Demo hall A') AND source_reference='fictional'"
        )
        if (
            not point
            or not enabled(point["community_id"])
            or one("SELECT 1 FROM allocation_policies")
        ):
            raise click.ClickException("Use a fresh fictional booking demo")
        cid = point["community_id"]
        m = one(
            "SELECT * FROM memberships WHERE community_id=? AND role='coordinator' AND status='active'",
            cid,
        )
        actor = m["user_id"]
        reviewer = one(
            "SELECT id FROM users WHERE is_admin=1 OR email='coordinator-b@example.invalid' ORDER BY is_admin DESC LIMIT 1"
        )["id"]
        g.user = {"id": actor}
        try:
            policy = uid()
            execute(
                """INSERT INTO allocation_policies(id,community_id,version,author,state,rules) VALUES(?,?,1,?,'approved',?)""",
                policy,
                cid,
                actor,
                json.dumps({"hold_hours": 24, "extension_hours": 24, "order": []}),
            )
            execute(
                "INSERT INTO policy_reviews(policy_id,reviewer,decision) VALUES(?,?,'approved')",
                policy,
                reviewer,
            )
            specs = []
            for name, cat, unit, _ in PRICES:
                attrs = {
                    "quality": "Demo standard",
                    "location": "Reed Valley Hall",
                    "requirements": "Fictional group example",
                }
                if cat == "product":
                    attrs.update(
                        material="Cotton",
                        size="Medium",
                        variant="Natural",
                        pickup=point["public_id"],
                    )
                if cat == "meal":
                    attrs.update(
                        menu="Lunch", diet="vegetarian", allergens="Check with kitchen"
                    )
                key = uid()
                specs.append(key)
                execute(
                    """INSERT INTO offering_specifications(id,community_id,name,category,unit,attributes,author,reviewer,state)
                    VALUES(?,?,?,?,?,?,?,?,'approved')""",
                    key,
                    cid,
                    name,
                    cat,
                    unit,
                    json.dumps(attrs),
                    actor,
                    reviewer,
                )
            for name, i, cap in SUPPLY:
                title, cat, unit, price = PRICES[i]
                pid = execute(
                    """INSERT INTO providers(public_id,community_id,display_name,participation_mode,
                    verification_status,consent_status,consent_reference)
                    VALUES(?,?,?,'assisted','verified','granted','fictional')""",
                    uid(),
                    cid,
                    name,
                ).lastrowid
                rec = pub.create("provider", cid, pid)
                execute(
                    "INSERT INTO provider_profiles VALUES(?,?,?)",
                    rec["id"],
                    pid,
                    json.dumps(
                        {
                            "title": name,
                            "language": "en",
                            "description": "Fictional collective provider.",
                        }
                    ),
                )
                publish(rec)
                data = validate(
                    {
                        "category": cat,
                        "price": price,
                        "free": False,
                        "unit": unit,
                        "capacity": cap,
                        "duration": [45, 0, 90][i],
                        "notice": 2,
                        "content": {
                            "title": title,
                            "description": "Fictional collective example.",
                            "language": "en",
                            "location": "Reed Valley Hall",
                            "allergens": "Check with kitchen",
                        },
                        "point": "Reed Valley Hall",
                        "instructions": "Collect at the desk",
                        "dietary": "vegetarian",
                    }
                )
                item = save(pub.provider(rec), data, "fictional")
                if cat == "product":
                    execute(
                        "UPDATE inventory SET quantity=? WHERE listing_id=?",
                        cap,
                        item["id"],
                    )
                first = local_now().date() + timedelta(days=1)
                calendar(
                    item,
                    data,
                    [
                        {
                            "resource": "group",
                            "first_day": str(first),
                            "last_day": str(first + timedelta(days=84)),
                            "weekday": weekday,
                            "start_min": [720, 900, 600][i],
                            "end_min": [825, 960, 720][i],
                            "capacity": cap,
                        }
                        for weekday in range(7)
                    ],
                    [],
                    actor,
                )
                publish(item)
                bind(pub.gate(item["public_id"]), specs[i], 1, 1)
                execute(
                    "INSERT INTO provider_participation(provider_id,enabled,actor) VALUES(?,1,?)",
                    pid,
                    actor,
                )
                execute(
                    """INSERT INTO allocation_delegations(public_id,community_id,provider_id,membership_id,permission,consent_reference,granted_at,expires_at,recorded_by)
                       VALUES(?,?,?,?,'allocation','fictional',?,?,?)""",
                    uid(),
                    cid,
                    pid,
                    m["id"],
                    now(),
                    now() + 90 * 86400,
                    reviewer,
                )
                if name == "Artisan D":
                    execute(
                        "INSERT INTO participation_pauses(provider_id,start_day,actor) VALUES(?,?,?)",
                        pid,
                        str(local_now().date()),
                        actor,
                    )
        finally:
            g.pop("user", None)
