"""Opt into a fictional collective price list without creating an order."""

from datetime import timedelta

import click
from flask import current_app

from .availability import local_now
from .db import execute, get_db, one

PRICES = [
    ("Lunch", "meal", "meal", 35000),
    ("Handmade bag", "product", "piece", 50000),
    ("Guide", "guide", "group", 200000),
]


def seed():
    if current_app.config["APP_ENV"] != "demo":
        raise click.ClickException("Demo only")
    with get_db():
        execute("BEGIN IMMEDIATE")
        # Tag the original demo basket as the marker. No price or stock changes.
        marker = one("""SELECT d.listing_id FROM listing_planning_details d JOIN listings l ON l.id=d.listing_id
           JOIN publication_permissions x ON x.id=l.id JOIN meeting_points m ON m.community_id=x.community_id
           WHERE d.fixture IS NULL AND m.source_reference='fictional' AND m.name_en IN ('Reed Valley Hall','Demo hall A')
           AND json_extract(l.content,'$.title')='Bamboo basket'
           AND EXISTS(SELECT 1 FROM listing_planning_details WHERE fixture='wildlife')""")
        if not marker or one(
            "SELECT 1 FROM listing_planning_details WHERE fixture='group-demo'"
        ):
            raise click.ClickException("Requires a fresh itinerary demo")
        execute(
            "UPDATE listing_planning_details SET fixture='group-demo' WHERE listing_id=?",
            marker["listing_id"],
        )


def enabled(cid):
    return current_app.config["APP_ENV"] in ("testing", "demo") and bool(
        one(
            """SELECT 1 FROM listing_planning_details d
        JOIN publication_permissions x ON x.id=d.listing_id WHERE fixture='group-demo' AND x.community_id=?""",
            cid,
        )
    )


def sample(community, point):
    return {
        "kind": "group",
        "community": community,
        "group_name": "Valley visit",
        "group_type": "education",
        "date": (local_now().date() + timedelta(days=3)).isoformat(),
        "start": 600,
        "end": 960,
        "guests": 20,
        "budget": 2000000,
        "basis": "group",
        "pickup": point,
        "pickup_start": 900,
        "pickup_end": 960,
        "items": [
            {
                "title": name,
                "category": category,
                "unit": unit,
                "quantity": 1 if unit == "group" else 20,
            }
            for name, category, unit, _ in PRICES
        ],
    }
