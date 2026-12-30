"""Only reviewed public arrivals may leave the management boundary."""

import math

from flask import abort, g

from .db import rows
from .publication import number
from .security import now
from .validation import choice, text

KINDS = ("reception", "entrance", "parking", "collection", "hall", "visitor")
FLAGS = ("car_access", "taxi_access", "is_primary")
FIELDS = (
    "name_en",
    "name_ne",
    "latitude",
    "longitude",
    "accuracy_metres",
    "point_type",
    "access_notes",
    *FLAGS,
    "source_reference",
    "consent_reference",
    "days",
)


def coordinate(k, limit):
    value = g.data.get(k)
    if (
        type(value) not in (int, float)
        or not -limit <= value <= limit
        or not math.isfinite(value)
        or round(value, 5) != value
    ):
        abort(400)
    return value


def values():
    if any(type(g.data.get(k)) is not bool for k in FLAGS):
        abort(400)
    return (
        text("name_en"),
        text("name_ne"),
        coordinate("latitude", 90),
        coordinate("longitude", 180),
        number(g.data.get("accuracy_metres"), 1, 100000),
        choice("point_type", KINDS),
        text("access_notes", 250),
        *(g.data[k] for k in FLAGS),
        text("source_reference"),
        text("consent_reference"),
        now() + number(g.data.get("days"), 1, 90) * 86400,
    )


def arrivals(cid, mode):
    return rows(
        f"""SELECT public_id,name_en,name_ne,latitude,longitude,accuracy_metres,point_type,access_notes
       FROM meeting_points WHERE community_id=? AND verification_status='verified'
       AND verified_at>? AND verified_at<=? AND withdrawn_at IS NULL AND expires_at>? AND {mode}_access=1
       ORDER BY is_primary DESC,id""",
        cid,
        now() - 90 * 86400,
        now(),
        now(),
    )
