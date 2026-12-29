"""Parse a bounded UTF-8 CSV. Preview never persists rows or the original file."""

import csv
import io
import re
from decimal import Decimal

from flask import abort
from werkzeug.exceptions import BadRequest

from .availability import day, local_now
from .db import one
from .marketplace import validate
from .publication import clean

COLUMNS = [
    "external_id",
    "title",
    "description",
    "language",
    "category",
    "unit",
    "npr",
    "free",
    "capacity",
    "minimum",
    "duration",
    "notice",
    "preparation",
    "rooms",
    "beds",
    "point",
    "instructions",
    "verified_on",
    "consent",
]


def parse(row):
    if None in row or None in row.values():
        raise ValueError("columns")
    if not re.fullmatch(r"[0-9]{1,9}(?:\.[0-9]{1,2})?", row["npr"]):
        raise ValueError("npr")
    if row["free"] not in ("yes", "no"):
        raise ValueError("free")
    if row["consent"] not in ("granted", "pending"):
        raise ValueError("consent")
    if day(row["verified_on"]) > local_now().date():
        raise ValueError("verified_on")
    data = {
        "content": {k: row[k] for k in ("title", "description", "language")},
        "category": row["category"],
        "price": int(Decimal(row["npr"]) * 100),
        "free": row["free"] == "yes",
        "unit": row["unit"],
        "point": row["point"],
        "instructions": row["instructions"],
    }
    for k in (
        "capacity",
        "minimum",
        "duration",
        "notice",
        "preparation",
        "rooms",
        "beds",
    ):
        if row[k]:
            if not re.fullmatch(r"[0-9]{1,8}", row[k]):
                raise ValueError(k)
            data[k] = int(row[k])
    return validate(data)


def preview(raw, pid, source):
    if (
        not isinstance(raw, str)
        or len(raw.encode("utf8", errors="replace")) > 120000
        or "\ufffd" in raw
    ):
        abort(400)
    reader = csv.DictReader(io.StringIO(raw.lstrip("\ufeff"), newline=""), strict=True)
    result = []
    seen = set()
    try:
        if sorted(reader.fieldnames or []) != sorted(COLUMNS):
            abort(400)
        for i, row in enumerate(reader, 2):
            if i > 101:
                abort(413)
            item = {"row": i}
            try:
                key = clean(row["external_id"], 80, True).casefold()
                offer = parse(row)
                if key in seen or one(
                    "SELECT 1 FROM import_records WHERE provider_id=? AND source=? AND external_id=?",
                    pid,
                    source,
                    key,
                ):
                    raise ValueError("duplicate")
                seen.add(key)
                item.update(
                    external_id=key,
                    offer=offer,
                    verified_on=row["verified_on"],
                    consent=row["consent"],
                )
            except BadRequest:
                item["error"] = "fields"
            except ValueError as exc:
                item["error"] = str(exc)
            result.append(item)
    except csv.Error:
        abort(400)
    if not result:
        abort(400)
    return result
