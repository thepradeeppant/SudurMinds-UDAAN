"""Optional, fictional providers around public road anchors. No real partner approval."""

import json
from datetime import timedelta

import click
from flask import current_app, g

from . import publication as pub
from .availability import calendar, local_now
from .db import execute, get_db, one, uid
from .demo_allocations import publish
from .demo_stops import HOSTS, MEALS, desk, local_offer, names
from .marketplace import save, validate
from .regional_data import read
from .security import now
from .specifications import bind

# One pair of services per provider. Prices are teaching examples in NPR.
CATALOGUE = [
    (
        "Kitchen",
        "भान्सा",
        [
            ("meal", "Sel roti and tea", "सेलरोटी र चिया", "person", 200, 480, 35),
            (
                "meal",
                "Dal bhat and seasonal greens",
                "दालभात र मौसमी साग",
                "person",
                350,
                750,
                45,
            ),
        ],
    ),
    (
        "Craft circle",
        "हस्तकला समूह",
        [
            ("workshop", "Weaving session", "बुनाइ कक्षा", "person", 400, 630, 60),
            ("product", "Handmade bag", "हस्तनिर्मित झोला", "piece", 500, 540, 0),
        ],
    ),
    (
        "Hosts",
        "आतिथ्य समूह",
        [
            ("farm", "Kitchen garden visit", "करेसाबारी भ्रमण", "person", 250, 900, 45),
            (
                "stay",
                "Community homestay",
                "सामुदायिक होमस्टे",
                "room_night",
                1200,
                1110,
                720,
            ),
        ],
    ),
    (
        "Walks",
        "भ्रमण समूह",
        [
            ("guide", "Town walk", "बस्ती भ्रमण", "group", 800, 555, 60),
            (
                "culture",
                "Evening storytelling",
                "साँझको कथावाचन",
                "group",
                450,
                1020,
                45,
            ),
        ],
    ),
]


def offer_text(category, name, ne, start, place, place_ne):
    host = HOSTS[place]
    if category == "meal":
        copy = MEALS[host.meals[0 if start < 720 else 1]][1]
    else:
        copy = {
            "guide": (
                "One guide for your group of up to eight. Ask about steps and walking distance.",
                "आठ जनासम्मको समूहका लागि एक पथप्रदर्शक। सिँढी र दूरीबारे बुझ्नुहोस्।",
            ),
            "farm": (
                "Walk the growing plots with a host and ask about the seasonal harvest.",
                "स्थानीयसँग बारी घुमेर मौसमी बालीबारे बुझ्नुहोस्।",
            ),
            "product": (
                "Collect each piece at the shared desk between 09:00 and 18:00.",
                "बिहान ९ देखि साँझ ६ बजेसम्म साझा केन्द्रबाट सामान लिनुहोस्।",
            ),
            "workshop": (
                "Try the process with a host. Materials are included.",
                "स्थानीयसँग काम गरेर सिक्नुहोस्। सामग्री शुल्कमै समावेश छ।",
            ),
            "stay": (
                "One room for up to two guests. Meals are booked separately.",
                "दुई जनासम्मका लागि एक कोठा। खाना छुट्टै बुक गर्नुपर्छ।",
            ),
            "culture": (
                "Listen to a host’s stories about daily life. Ask before taking photos or recording.",
                "स्थानीयका दैनिक जीवनका कथा सुन्नुहोस्। तस्बिर वा रेकर्डका लागि पहिले अनुमति लिनुहोस्।",
            ),
        }[category]
    return content(name, ne) | {
        "description": place + " · " + copy[0],
        "alt_description": place_ne + " · " + copy[1],
    }


def content(name, ne):
    return {
        "title": name,
        "alt_title": ne,
        "language": "en",
        "languages": "English, नेपाली",
        "description": "Fictional community example. Check access and times with the host.",
        "alt_description": "काल्पनिक नमुना। पहुँच र समयबारे आयोजकसँग बुझ्नुहोस्।",
    }


def offer(p, point, place, row, reviewer, stop):
    category, name, ne, unit, price, start, duration = row
    data = {
        "category": category,
        "price": price * 100,
        "unit": unit,
        "duration": duration,
        "free": False,
        "capacity": 8,
        "notice": 1,
        "content": offer_text(
            category, name, ne, start, stop["name_en"], stop["name_ne"]
        ),
    }
    attrs = {"quality": "Fictional example", "location": place}
    if category == "meal":
        attrs.update(menu=name, diet="vegetarian", allergens="Check with host")
        data.update(dietary="vegetarian")
        data["content"]["allergens"] = "Check with host"
    if category == "stay":
        data.update(rooms=4, beds=8, occupancy=2)
    if category == "product":
        attrs.update(pickup=point)
        data.update(point=place, instructions="Collect at the community hall")
    data = validate(data)
    rec = save(p, data, "fictional")
    if category == "product":
        execute("UPDATE inventory SET quantity=24 WHERE listing_id=?", rec["id"])
    first = local_now().date() + timedelta(days=1)
    calendar(
        rec,
        data,
        [
            {
                "first_day": str(first),
                "last_day": str(first + timedelta(days=83)),
                "resource": name,
                "weekday": day,
                "start_min": start,
                "end_min": start + (duration or 540),
                "capacity": 8,
            }
            for day in range(7)
        ],
        [],
        g.user["id"],
    )
    publish(rec)
    spec = uid()
    execute(
        """INSERT INTO offering_specifications(id,community_id,name,category,unit,attributes,author,reviewer,state)
        VALUES(?,?,?,?,?,?,?,?,'approved')""",
        spec,
        p["community_id"],
        name,
        category,
        unit,
        json.dumps(attrs),
        g.user["id"],
        reviewer,
    )
    bind(pub.gate(rec["public_id"]), spec, 1, 1)


def provider_copy(stop, title, translation, menu):
    offers = [local_offer(row, stop) for row in menu]
    return content(
        stop["name_en"] + " · " + title, stop["name_ne"] + " · " + translation
    ) | {
        "description": " and ".join(row[1] for row in offers) + ".",
        "alt_description": " र ".join(row[2] for row in offers) + "।",
    }


def community(stop, actor, reviewer):
    name = stop["name_en"]
    cid = execute(
        "INSERT INTO communities(public_id,name_en,name_ne,district) VALUES(?,?,?,?)",
        uid(),
        *names(stop),
        stop["district"],
    ).lastrowid
    m = execute(
        """INSERT INTO memberships(public_id,user_id,community_id,role,status)
        VALUES(?,?,?,'coordinator','active')""",
        uid(),
        actor,
        cid,
    ).lastrowid
    rec = pub.create("community", cid)
    intro, intro_ne = HOSTS[name].intro
    profile_copy = content(*names(stop)) | {
        "description": intro,
        "alt_description": intro_ne,
        "location": stop["district"],
    }
    execute(
        "INSERT INTO community_profiles VALUES(?,?,?)",
        rec["id"],
        cid,
        json.dumps(profile_copy),
    )
    publish(rec)
    point = uid()
    expiry = now() + 90 * 86400
    place, place_ne = desk(stop)
    execute(
        """INSERT INTO meeting_points(public_id,community_id,name_en,name_ne,latitude,longitude,accuracy_metres,
        point_type,access_notes,car_access,taxi_access,is_primary,source_reference,consent_reference,verification_status,
        created_by,editor,verified_by,verified_at,expires_at) VALUES(?,?,?,?,?,?,600,'collection','Fictional',1,1,1,
        'regional-demo','fictional','verified',?,?,?,?,?)""",
        point,
        cid,
        place,
        place_ne,
        *stop["road"],
        actor,
        actor,
        reviewer,
        now(),
        expiry,
    )
    policy = uid()
    execute(
        """INSERT INTO allocation_policies(id,community_id,version,author,state,rules)
        VALUES(?,?,1,?,'approved',?)""",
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
    for title, translation, menu in CATALOGUE:
        en = name + " · " + title
        pid = execute(
            """INSERT INTO providers(public_id,community_id,display_name,participation_mode,verification_status,
         consent_status,consent_reference) VALUES(?,?,?,'assisted','verified','granted','fictional')""",
            uid(),
            cid,
            en,
        ).lastrowid
        profile = pub.create("provider", cid, pid)
        execute(
            "INSERT INTO provider_profiles VALUES(?,?,?)",
            profile["id"],
            pid,
            json.dumps(provider_copy(stop, title, translation, menu)),
        )
        publish(profile)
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
            m,
            now(),
            expiry,
            reviewer,
        )
        execute(
            "INSERT INTO financial_delegations VALUES(?,?,?,?,?,?,NULL)",
            uid(),
            pid,
            m,
            reviewer,
            "fictional",
            expiry,
        )
        for row in menu:
            offer(
                pub.provider(profile),
                point,
                place,
                local_offer(row, stop),
                reviewer,
                stop,
            )
    return cid


def seed():
    if current_app.config["APP_ENV"] != "demo":
        raise click.ClickException("Demo only")
    with get_db():
        execute("BEGIN IMMEDIATE")
        actor = one("SELECT id FROM users WHERE email='coordinator-a@example.invalid'")
        reviewer = one("SELECT id FROM users WHERE is_admin=1 ORDER BY id LIMIT 1")
        if (
            not actor
            or not reviewer
            or not one("SELECT 1 FROM earning_items WHERE part='DEMO-20'")
            or one("SELECT 1 FROM regional_destinations")
        ):
            raise click.ClickException("Requires a fresh earnings demo")
        g.user = actor
        try:
            for p in read("places"):
                cid = community(p, actor["id"], reviewer["id"]) if p["host"] else None
                key = execute(
                    """INSERT INTO places(public_id,name_en,name_ne,district,municipality,latitude,longitude,precision,source,verification_status)
                  VALUES(?,?,?,?,?,?,?,5,?,'demo')""",
                    p["id"],
                    p["name_en"],
                    p["name_ne"],
                    p["district"],
                    p["district"],
                    *p["road"],
                    "OSM " + p["source"],
                ).lastrowid
                execute(
                    "INSERT INTO regional_destinations VALUES(?,?,?,?,?)",
                    key,
                    p["source"],
                    p["node"],
                    p["offset"],
                    cid,
                )
                for alias in p["aliases"]:
                    execute("INSERT INTO place_aliases VALUES(?,?)", key, alias)
        finally:
            g.pop("user", None)
