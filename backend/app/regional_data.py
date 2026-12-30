"""Only licensed public reference data lives in this directory."""

import json
from functools import lru_cache

from .config import BACKEND

ROOT = BACKEND.parent / "data" / "processed" / "sudurpashchim"


@lru_cache(maxsize=5)
def read(name):
    if name not in ("routes", "places", "attribution", "destinations", "districts"):
        raise ValueError("Unknown regional resource")
    with (ROOT / (name + ".json")).open(encoding="utf8") as f:
        return json.load(f)


@lru_cache(maxsize=1)
def directory():
    featured = set(read("destinations"))
    return {
        p["id"]: {
            "public_id": p["id"],
            "district": p["district"],
            "municipality": p["district"],
            "name_en": p["name_en"],
            "name_ne": p["name_ne"],
            "aliases": p["aliases"],
            "latitude": p["road"][0],
            "longitude": p["road"][1],
            "source_ref": p["source"],
            "offset": p["offset"],
            "featured": p["id"] in featured,
            "kind": p["kind"],
        }
        for p in read("places")
    }


def visible_places():
    from . import publication
    from .db import rows

    result = []
    for row in rows("""SELECT p.public_id,d.community_id FROM regional_destinations d JOIN places p ON p.id=d.place_id
        WHERE p.status='active' AND p.verification_status='demo' ORDER BY p.id"""):
        if row["public_id"] not in directory():
            continue
        p = directory()[row["public_id"]].copy()
        if row["community_id"]:
            rec = publication.profile("community", row["community_id"])
            if publication.visible(rec):
                p["community"] = rec["public_id"]
                info = publication.data_for(rec)
                p["community_en"] = info.get("title", "")
                p["community_ne"] = info.get("alt_title", "")
        result.append(p)
    return result
