from datetime import timedelta

from flask import current_app, g, request

from .. import publication as pub
from ..availability import local_now
from ..db import one, rows
from ..demo_itineraries import SAMPLE
from ..itineraries import revision
from ..planner import ACCESS, TAGS, Planner, items
from ..ranking import WEIGHTS
from ..validation import fields
from . import api


@api.get("/planner/options")
def planner_options():
    sample = None
    if current_app.config["APP_ENV"] in ("demo", "testing"):
        available = {
            r["fixture"]: r
            for r in rows("""SELECT p.*,d.fixture FROM publication_permissions p
          JOIN listing_planning_details d ON p.id=d.listing_id WHERE d.fixture IS NOT NULL""")
            if pub.visible(r)
        }
        point = one(
            "SELECT public_id FROM meeting_points WHERE name_en IN ('Reed Valley Hall','Demo hall A') AND source_reference='fictional' AND verification_status='verified' AND expires_at>unixepoch()"
        )
        if point and all(x[0] in available for x in SAMPLE):
            first = one(
                "SELECT weekday FROM availability_rules WHERE listing_id=?",
                (available["wildlife"]["id"]),
            )
            if first and first["weekday"] is not None:
                day = local_now().date() + timedelta(days=1)
                day += timedelta(days=(first["weekday"] - day.weekday()) % 7)
                sample = {
                    "stop": point["public_id"],
                    "departure": day.isoformat() + "T07:00",
                    "items": [
                        {
                            "id": available[x[0]]["public_id"],
                            "day": x[6] + 1,
                            "start": x[7],
                            "quantity": 1,
                            "locked": False,
                        }
                        for x in SAMPLE
                    ],
                }
    return {
        "sample": sample,
        "interests": TAGS,
        "access": ACCESS,
        "modes": WEIGHTS,
        "max_days": 3,
        "max_travellers": 50,
    }


@api.post("/planner/generate")
@api.post("/planner/recalculate")
@api.post("/planner/regenerate")
@api.post("/planner/alternatives")
def plan():
    fields("preferences", "expenses", "items")
    planner = Planner(g.data.get("preferences"), g.data.get("expenses", {}))
    entries = items(g.data.get("items", []), planner.p["days"])
    action = request.path.rsplit("/", 1)[1]
    response = planner.response()
    if action in ("generate", "regenerate"):
        response.update(planner.generate([i for i in entries if i["locked"]]))
    else:
        response["plan"] = planner.evaluate(entries)
        if action == "alternatives":
            response["alternatives"] = [
                c
                for c in planner.candidates()
                if not planner.evaluate(entries + [c])["issues"]
            ]
    for result in [
        *response.get("plans", []),
        response.get("partial"),
        response.get("plan"),
    ]:
        if result:
            result["estimate"] = revision(result)
    return response
