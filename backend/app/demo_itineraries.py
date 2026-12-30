"""Fictional, opt-in additions. Standard catalogue seed stays unchanged."""

import json
from datetime import timedelta

import click
from flask import current_app, g

from . import publication as pub
from .availability import calendar, local_now
from .db import execute, get_db, one
from .marketplace import save, validate
from .security import now

# key, English, Nepali, category, unit, NPR, day offset, opening minute, duration
SAMPLE = [
    (
        "wildlife",
        "Wildlife · outside operator",
        "वन्यजन्तु भ्रमण · बाह्य",
        "guide",
        "group",
        1000,
        0,
        510,
        105,
    ),
    ("lunch", "Local lunch", "स्थानीय खाना", "meal", "person", 350, 0, 675, 45),
    (
        "craft",
        "Artisan workshop",
        "हस्तकला कार्यशाला",
        "workshop",
        "person",
        400,
        0,
        780,
        60,
    ),
    (
        "dance",
        "Cultural activity",
        "सांस्कृतिक कार्यक्रम",
        "culture",
        "group",
        300,
        0,
        900,
        60,
    ),
    ("dinner", "Local dinner", "बेलुकाको खाना", "meal", "meal", 500, 0, 1005, 45),
    (
        "night",
        "Community homestay",
        "सामुदायिक होमस्टे",
        "stay",
        "room_night",
        1200,
        0,
        1110,
        750,
    ),
    ("breakfast", "Local breakfast", "स्थानीय नास्ता", "meal", "person", 200, 1, 510, 30),
    (
        "souvenir",
        "Handmade souvenir",
        "हस्तनिर्मित उपहार",
        "product",
        "piece",
        300,
        1,
        570,
        0,
    ),
]
MORE = [
    ("picnic", "Picnic lunch", "पिकनिक खाना", "meal", "person", 220, 0, 675, 45),
    (
        "walk",
        "Community nature walk",
        "स्थानीय प्रकृति भ्रमण",
        "guide",
        "group",
        600,
        0,
        510,
        105,
    ),
    (
        "studio",
        "Traditional art studio",
        "स्थानीय कला कक्षा",
        "workshop",
        "person",
        550,
        0,
        780,
        60,
    ),
]


def seed():
    if current_app.config["APP_ENV"] != "demo":
        raise click.ClickException("Demo only")
    with get_db():
        execute("BEGIN IMMEDIATE")
        p = one("""SELECT p.* FROM providers p JOIN meeting_points m ON m.community_id=p.community_id
               WHERE m.source_reference='fictional' AND m.name_en IN ('Reed Valley Hall','Demo hall A') AND p.participation_mode='self'""")
        if (
            not p
            or not one("SELECT 1 FROM places WHERE verification_status='demo'")
            or one("SELECT 1 FROM listing_planning_details WHERE fixture IS NOT NULL")
        ):
            raise click.ClickException(
                "Requires seed-demo and no existing itinerary fixtures"
            )
        artisan = one(
            "SELECT * FROM providers WHERE community_id=? AND participation_mode='assisted' AND consent_reference='demo'",
            p["community_id"],
        )
        coordinator = one(
            "SELECT user_id id FROM memberships WHERE community_id=? AND role='coordinator' AND status='active'",
            p["community_id"],
        )
        if not artisan or not coordinator or pub.profile("provider", artisan["id"]):
            raise click.ClickException("Requires a fresh fictional assisted provider")
        g.user = coordinator
        try:
            profile = pub.create("provider", p["community_id"], artisan["id"])
            execute(
                "INSERT INTO provider_profiles VALUES(?,?,?)",
                profile["id"],
                artisan["id"],
                json.dumps(
                    {
                        "title": "Reed Valley crafts",
                        "language": "en",
                        "description": "Fictional community artisans.",
                        "alt_title": "नर्कट हस्तकला",
                        "alt_description": "काल्पनिक स्थानीय हस्तकला समूह।",
                    }
                ),
            )
            execute(
                """UPDATE publication_permissions SET state='published',authority=?,verified_at=?,expires_at=?,
                    submitted_by=editor WHERE id=?""",
                json.dumps({"provider": "fictional"}),
                now(),
                now() + 90 * pub.DAY,
                profile["id"],
            )
            for key, en, ne, cat, unit, price, offset, start, duration in SAMPLE + MORE:
                assisted = key in ("souvenir", "craft", "studio")
                g.user = coordinator if assisted else {"id": p["owner_user_id"]}
                offer = {
                    "category": cat,
                    "duration": duration,
                    "unit": unit,
                    "price": price * 100,
                    "free": False,
                    "capacity": 8,
                    "notice": 2,
                    "content": {
                        "title": en,
                        "alt_title": ne,
                        "language": "en",
                        "description": "Fictional itinerary example.",
                        "alt_description": "काल्पनिक यात्रा नमुना।",
                        "step_free": "yes",
                    },
                    "beneficiary": "external"
                    if key in ("wildlife", "picnic")
                    else "local",
                }
                if cat == "product":
                    offer.update(
                        point="Reed Valley Hall", instructions="Collect at the desk"
                    )
                if cat == "meal":
                    offer.update(dietary="vegetarian")
                if cat == "stay":
                    offer.update(rooms=4, beds=8, occupancy=2)
                if key == "studio":
                    offer.update(interest="craft")
                data = validate(offer)
                r = save(artisan if assisted else p, data, "demo")
                execute(
                    "UPDATE listing_planning_details SET fixture=? WHERE listing_id=?",
                    key,
                    r["id"],
                )
                if cat == "product":
                    execute(
                        "UPDATE inventory SET quantity=30 WHERE listing_id=?", r["id"]
                    )
                day = local_now().date() + timedelta(days=1 + offset)
                calendar(
                    r,
                    data,
                    [
                        {
                            "first_day": day.isoformat(),
                            "last_day": (day + timedelta(days=84)).isoformat(),
                            "weekday": day.weekday(),
                            "resource": key,
                            "start_min": start,
                            "end_min": start + max(duration, 60),
                            "capacity": 8,
                        }
                    ],
                    [],
                    g.user["id"],
                )
                proofs = json.dumps({k: "fictional demo" for k in pub.scopes(r)})
                execute(
                    """UPDATE publication_permissions SET state='published',authority=?,verified_at=?,expires_at=?,
                    submitted_by=editor WHERE id=?""",
                    proofs,
                    now(),
                    now() + 90 * pub.DAY,
                    r["id"],
                )
                pub.log(r, "demo.example", "fictional")
        finally:
            g.pop("user", None)
