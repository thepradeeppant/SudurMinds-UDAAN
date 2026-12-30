"""Optional, fictional providers around public road anchors. No real partner approval."""

import json
from datetime import timedelta

import click
from flask import current_app, g

from . import publication as pub
from .availability import calendar, local_now
from .db import execute, get_db, one, uid
from .demo_allocations import publish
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


# Each entry is a suggestion for a fictional host, never a claim about a real operator.
# English and Nepali introduction, featured walk and craft to take home.
STOPS = {
    "Dhangadhi": (
        "Start with sel roti, then follow a host through the morning market.",
        "सेलरोटीको नास्तापछि स्थानीयसँग बिहानको बजार घुम्नुहोस्।",
        "Morning market",
        "बिहानी बजार",
        "woven coaster",
        "बुनिएको कपम्याट",
    ),
    "Attariya": (
        "Break the drive with a garden visit and pick up a handwoven basket.",
        "यात्रामा एकछिन रोकिएर करेसाबारी घुम्नुहोस् र हातले बुनेको टोकरी लिनुहोस्।",
        "Garden lanes",
        "बगैँचाका गल्ली",
        "bamboo basket",
        "बाँसको टोकरी",
    ),
    "Chaumala": (
        "Stop between Attariya and the lake for a bamboo workshop. Collect a small tray on your way out.",
        "अत्तरिया र तालको बीचमा बाँस बुन्न सिक्नुहोस्। फर्कँदा सानो नाङ्लो लिनुहोस्।",
        "Craft lanes",
        "शिल्प बस्ती",
        "bamboo tray",
        "बाँसको नाङ्लो",
    ),
    "Masuriya": (
        "Take a lunch break before the lake. Meet a grower and explore the vegetable beds.",
        "ताल पुग्नुअघि खाना खान रोक्नुहोस्। किसानलाई भेटेर तरकारीका क्यारी घुम्नुहोस्।",
        "Vegetable gardens",
        "तरकारी बारी",
        "woven pouch",
        "बुनिएको थैली",
    ),
    "Lamki Chuha": (
        "Share sel roti and tea before the drive to Tikapur, or join the morning market walk.",
        "टीकापुर जानुअघि सेलरोटी र चिया खानुहोस् वा बिहान बजार घुम्नुहोस्।",
        "Morning bazaar",
        "बिहानी बजार",
        "woven bag",
        "बुनिएको झोला",
    ),
    "Tikapur": (
        "Finish the drive with a weaving lesson, then collect a handmade basket at the shared desk.",
        "यात्रापछि बुनाइ सिक्नुहोस् र साझा केन्द्रबाट हातले बुनेको टोकरी लिनुहोस्।",
        "Garden paths",
        "बगैँचाका बाटा",
        "bamboo basket",
        "बाँसको टोकरी",
    ),
    "Mahendranagar": (
        "Try a weaving lesson before lunch. Ask your host about the riverside paths.",
        "खानाअघि बुनाइ सिक्नुहोस् र नदी किनारका बाटाबारे आयोजकसँग बुझ्नुहोस्।",
        "Market lanes",
        "बजारका गल्ली",
        "woven pouch",
        "बुनिएको थैली",
    ),
    "Daiji": (
        "Meet a grower, see what is in season and share a vegetarian lunch.",
        "किसानलाई भेटेर मौसमी बाली हेर्नुहोस् र शाकाहारी खाना खानुहोस्।",
        "Field edges",
        "खेतका डिल",
        "bamboo tray",
        "बाँसको नाङ्लो",
    ),
    "Amargadhi": (
        "Explore hill-town lanes and spend an hour learning a simple weave.",
        "पहाडी बजारका गल्ली घुम्नुहोस् र एक घण्टा बुनाइ सिक्नुहोस्।",
        "Old market",
        "पुरानो बजार",
        "woven bookmark",
        "बुनिएको पुस्तकचिनो",
    ),
    "Syauli": (
        "Stop for a garden tour or settle in for an evening of travel stories.",
        "करेसाबारी हेर्न रोक्नुहोस् वा साँझ यात्राका कथा सुन्नुहोस्।",
        "Hillside gardens",
        "पाखाका बारी",
        "woven bag",
        "बुनिएको झोला",
    ),
    "Dasharathchand": (
        "Take a guided market walk and collect a small handmade gift before leaving.",
        "स्थानीयसँग बजार घुम्नुहोस् र फर्कनुअघि हातले बनाएको उपहार लिनुहोस्।",
        "Bazaar steps",
        "बजारका सिँढी",
        "woven wallet",
        "बुनिएको बटुवा",
    ),
    "Patan": (
        "Walk through the valley with a host, then share dal bhat and seasonal greens.",
        "स्थानीयसँग उपत्यका घुमेर मौसमी साग र दालभात खानुहोस्।",
        "Valley paths",
        "उपत्यकाका बाटा",
        "woven placemat",
        "बुनिएको टेबलम्याट",
    ),
    "Darchula Khalanga": (
        "Hear stories of river journeys and try a pattern on a handloom.",
        "नदीका यात्राका कथा सुन्नुहोस् र तानमा बुट्टा बुन्न सिक्नुहोस्।",
        "Riverside market",
        "नदी किनारको बजार",
        "woven scarf",
        "बुनिएको गलबन्दी",
    ),
    "Gokuleshwar": (
        "Pause for a morning walk, then visit a small kitchen garden in the afternoon.",
        "बिहान एकछिन हिँड्नुहोस् र दिउँसो सानो करेसाबारी घुम्नुहोस्।",
        "Valley market",
        "उपत्यकाको बजार",
        "woven pouch",
        "बुनिएको थैली",
    ),
    "Dipayal": (
        "Join a market walk and hear a host’s stories about the Seti valley.",
        "बजार घुम्नुहोस् र स्थानीयबाट सेती उपत्यकाका कथा सुन्नुहोस्।",
        "Seti valley",
        "सेती उपत्यका",
        "bamboo basket",
        "बाँसको टोकरी",
    ),
    "Silgadhi": (
        "Spend a morning in the hill bazaar and learn how a weaving pattern takes shape.",
        "बिहान पहाडी बजार घुम्नुहोस् र बुनाइमा बुट्टा बनाउन सिक्नुहोस्।",
        "Hill bazaar",
        "पहाडी बजार",
        "woven belt",
        "बुनिएको पेटी",
    ),
    "Chainpur": (
        "Start with a guided stroll and finish the day with stories over tea.",
        "स्थानीयसँग बिहान घुम्नुहोस् र साँझ चियासँगै कथा सुन्नुहोस्।",
        "Town lanes",
        "बस्तीका गल्ली",
        "woven bag",
        "बुनिएको झोला",
    ),
    "Sunkuda": (
        "Make time for a slow lunch and a grower-led tour of the vegetable beds.",
        "फुर्सदले खाना खानुहोस् र किसानसँग तरकारीका क्यारी हेर्नुहोस्।",
        "Farm lanes",
        "खेतबारीका बाटा",
        "bamboo tray",
        "बाँसको नाङ्लो",
    ),
    "Mangalsen": (
        "Visit a weaving group and take a short walk through the hillside settlement.",
        "बुनाइ समूहलाई भेट्नुहोस् र पहाडी बस्तीमा एकछिन घुम्नुहोस्।",
        "Hillside lanes",
        "पहाडी बस्ती",
        "woven table runner",
        "बुनिएको टेबलपट्टी",
    ),
    "Sanfebagar": (
        "Follow a valley path with a guide and stop for a home-style lunch.",
        "पथप्रदर्शकसँग उपत्यकाको बाटो हिँड्नुहोस् र घरको जस्तै खाना खान रोक्नुहोस्।",
        "Valley fields",
        "उपत्यकाका खेत",
        "woven wallet",
        "बुनिएको बटुवा",
    ),
    "Martadi": (
        "Try a handloom session and hear stories of journeys through the hills.",
        "तानमा बुन्न सिक्नुहोस् र पहाडी यात्राका कथा सुन्नुहोस्।",
        "Hill-town market",
        "पहाडी बजार",
        "woven scarf",
        "बुनिएको गलबन्दी",
    ),
    "Dhulachaur": (
        "Collect a basket after a garden visit or stay to share the evening meal stories.",
        "बारी घुमेपछि टोकरी लिनुहोस् वा साँझ खानाका कथा सुन्न बस्नुहोस्।",
        "Village gardens",
        "गाउँका बारी",
        "bamboo basket",
        "बाँसको टोकरी",
    ),
}


def local_offer(row, stop):
    category, name, ne, *rest = row
    _, _, walk, walk_ne, product, product_ne = STOPS[stop["name_en"]]
    if category == "guide":
        name, ne = walk + " walk", walk_ne + " भ्रमण"
    if category == "product":
        name, ne = product.capitalize(), product_ne
    if category == "workshop" and product.startswith("bamboo"):
        name, ne = "Bamboo weaving class", "बाँस बुन्ने कक्षा"
    return category, name, ne, *rest


def offer_text(category, name, ne, start, place, place_ne):
    if category == "meal":
        copy = (
            ("Sel roti and tea for one.", "एक जनाका लागि सेलरोटी र चिया।")
            if start < 720
            else (
                "Dal bhat with seasonal vegetables for one.",
                "एक जनाका लागि दालभात र मौसमी तरकारी।",
            )
        )
    else:
        copy = {
            "guide": (
                "One guide for your group of up to eight. Ask about steps and walking distance.",
                "आठ जनासम्मको समूहका लागि एक पथप्रदर्शक। सिँढी र दूरीबारे बुझ्नुहोस्।",
            ),
            "farm": (
                "Visit a kitchen garden and see how the seasonal vegetables are grown.",
                "करेसाबारीमा मौसमी तरकारी कसरी फलाइन्छ हेर्नुहोस्।",
            ),
            "product": (
                "Collect each piece at the shared desk between 09:00 and 18:00.",
                "बिहान ९ देखि साँझ ६ बजेसम्म साझा केन्द्रबाट सामान लिनुहोस्।",
            ),
            "workshop": (
                "Practise a simple pattern with a maker. Materials are included.",
                "कारीगरसँग सामान्य बुट्टा बुन्न सिक्नुहोस्। सामग्री शुल्कमै समावेश छ।",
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
        data.update(point=place, instructions="Collect at the demo desk")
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


def community(stop, actor, reviewer):
    name = stop["name_en"]
    ne = stop["name_ne"]
    cid = execute(
        "INSERT INTO communities(public_id,name_en,name_ne,district) VALUES(?,?,?,?)",
        uid(),
        name + " · Demo",
        ne + " · नमुना",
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
    intro, intro_ne, *_ = STOPS[name]
    profile_copy = content(name + " · Demo", ne + " · नमुना") | {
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
    place = name + " · demo desk"
    execute(
        """INSERT INTO meeting_points(public_id,community_id,name_en,name_ne,latitude,longitude,accuracy_metres,
        point_type,access_notes,car_access,taxi_access,is_primary,source_reference,consent_reference,verification_status,
        created_by,editor,verified_by,verified_at,expires_at) VALUES(?,?,?,?,?,?,600,'collection','Fictional',1,1,1,
        'regional-demo','fictional','verified',?,?,?,?,?)""",
        point,
        cid,
        place,
        ne + " · नमुना केन्द्र",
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
            json.dumps(content(en, ne + " · " + translation)),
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
