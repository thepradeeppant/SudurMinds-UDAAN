"""Isolated schematic nodes and controlled durations. No surveyed coordinates or road times."""

from itertools import pairwise

from flask import current_app

from .db import execute, one, uid
from .security import now

VILLAGES = {
    "A": ("Reed Valley", "नर्कट उपत्यका"),
    "B": ("Orchard Hill", "फलबारी डाँडा"),
    "C": ("Clay Bend", "माटो गाउँ"),
}
NODES = {
    "O": (28.70, 80.60),
    "A": (28.79, 80.52),
    "B": (28.75, 80.39),
    "C": (28.90, 80.33),
    "D": (28.87, 80.18),
}
MINUTES = {
    "OD": 90,
    "OA": 25,
    "OB": 55,
    "OC": 85,
    "AD": 85,
    "BD": 60,
    "CD": 40,
    "AB": 30,
    "BC": 35,
    "AC": 60,
}
ENDPOINTS = [
    ("O", "Dhangadhi", "धनगढी", "Kailali"),
    ("D", "Shuklaphanta National Park", "शुक्लाफाँटा राष्ट्रिय निकुञ्ज", "Kanchanpur"),
]


def seed_points(cid, letter):
    if current_app.config["APP_ENV"] not in ("demo", "testing"):
        raise ValueError("Demo only")
    if letter == "A":
        for code, name, ne, district in ENDPOINTS:
            execute(
                """INSERT INTO places(public_id,name_en,name_ne,district,municipality,latitude,longitude,precision,source,verification_status)
              VALUES(?,?,?,?,?,?,?,2,'fictional','demo')""",
                uid(),
                name,
                ne,
                district,
                "Demo",
                *NODES[code],
            )
    creator = one(
        "SELECT user_id id FROM memberships WHERE community_id=? AND role='coordinator'",
        cid,
    )["id"]
    reviewer = one(
        "SELECT owner_user_id id FROM providers WHERE community_id=? AND owner_user_id IS NOT NULL",
        cid,
    )["id"]
    for code, accessible, expires in [(letter, 1, 90)] + (
        [("Closed", 0, 90), ("Expired", 1, -1)] if letter == "A" else []
    ):
        execute(
            """INSERT INTO meeting_points(public_id,community_id,name_en,name_ne,latitude,longitude,accuracy_metres,
        point_type,access_notes,car_access,taxi_access,is_primary,source_reference,consent_reference,verification_status,
        created_by,editor,verified_by,verified_at,expires_at) VALUES(?,?,?,?,?,?,1000,'hall','Fictional',?,?,?,
        'fictional','fictional','verified',?,?,?,?,?)""",
            uid(),
            cid,
            VILLAGES[code][0] + " Hall" if code in VILLAGES else "Demo hall " + code,
            VILLAGES[code][1] + " भवन" if code in VILLAGES else "नमुना भवन " + code,
            *NODES.get(code, (28.81, 80.46)),
            accessible,
            accessible,
            code == letter,
            creator,
            creator,
            reviewer,
            now() + (expires - 90) * 86400,
            now() + expires * 86400,
        )


def route(points):
    from .routing import RouteError

    if current_app.config["APP_ENV"] not in ("demo", "testing"):
        raise RouteError("disabled")
    codes = {xy: key for key, xy in NODES.items()}
    try:
        ids = [codes[(p["latitude"], p["longitude"])] for p in points]
        legs = [
            MINUTES["".join(sorted((a, b), key="OABCD".index))] * 60
            for a, b in pairwise(ids)
        ]
    except KeyError as exc:
        raise RouteError("unreachable") from exc
    return {
        "seconds": sum(legs),
        "legs": legs,
        "geometry": [list(NODES[k]) for k in ids],
    }
