import itertools

from backend.app.db import one
from backend.app.regional_data import directory, read
from backend.app.regional_routes import road, tree
from test_earnings_demo import seed


def test_demo_images_follow_the_subject_and_preserve_actual_uploads():
    from backend.app.demo_photos import PHOTOS, SCENES, community_photo, illustration
    from backend.app.demo_stops import CRAFTS, HOSTS, MEALS

    def image(category, title):
        item = {"community": {"illustration": community_photo("Dhangadhi")},
                "category": category, "title": title}
        illustration(item)
        return item["illustration"]["key"]

    for town in HOSTS:
        assert community_photo(town)["key"] in PHOTOS.keys() | SCENES.keys()
    for meal, _, key in MEALS.values():
        assert image("meal", meal[0]) == key
    for workshop, product, _ in CRAFTS.values():
        assert image("workshop", workshop[0]) != image("product", product[0])
    assert image("meal", "Rice kheer and radish pickle") == "kheer"
    assert image("product", "Clay cup") == "cup"
    assert image("guide", "Paddy lanes walk") == "paddy"
    assert image("stay", "Dhangadhi family stay") == "room"
    uploaded = {"community": {"illustration": community_photo("Dhangadhi")}, "image": True}
    illustration(uploaded)
    assert "illustration" not in uploaded


def load_region(app):
    seed(app)
    cli = app.test_cli_runner()
    assert cli.invoke(args=["seed-region-demo"]).exit_code != 0
    app.config["APP_ENV"] = "demo"
    try:
        r = cli.invoke(args=["seed-region-demo"])
        if r.exception:
            raise r.exception
        assert cli.invoke(args=["seed-region-demo"]).exit_code != 0
    finally:
        app.config["APP_ENV"] = "testing"


def test_every_pair():
    places = read("places")
    assert len(places) == 122 and len({x["district"] for x in places}) == 9
    assert len(set(read("destinations"))) == 45
    assert all(len(x["name_ne"]) and x["offset"] <= 600 for x in places)
    for a in places:
        times, _ = tree(a["node"])
        assert all(times.get(b["node"], 0) > 0 for b in places if a != b)
    for a, b in itertools.pairwise(places):
        p = road([directory()[x["id"]] for x in (a, b)])
        assert p["geometry"][0] == a["road"] and p["geometry"][-1] == b["road"]
        assert p["meters"] > 0 and p["seconds"] > 0
    print("Connected directed pairs", len(places) * (len(places) - 1))


def test_booking_choices_follow_selected_stops_and_hard_limits(trip):
    c, payload = trip
    load_region(c.app)
    places = {p["name_en"]: p for p in c.get("discovery/places")["places"]}
    route = {
        "origin": places["Dhangadhi"]["public_id"],
        "destination": places["Ghodaghodi Lake"]["public_id"],
        "departure": payload["preferences"]["departure"][:10] + "T07:00",
        "selected": [],
        "limit": 30,
        "transport": "car",
        "scope": "trip",
    }
    matches = c.api("discovery/search", **route)["matches"]
    ids = {m["community"]["public_id"]: m["point"]["public_id"] for m in matches}
    stops = [ids[places[name]["community"]] for name in ("Chaumala", "Masuriya")]
    p = payload["preferences"] | route
    p.update(selected=stops, days=1, accommodation="none", interests=[], mode="budget")
    expenses = {"transport": 100000, "park": 0, "tax": 0}

    def generate():
        return c.api("planner/generate", preferences=p, expenses=expenses, items=[])

    complete = generate()["plans"]
    assert complete
    for plan in complete:
        assert list(dict.fromkeys(x["stop"] for x in plan["items"])) == stops
        assert sum(i["cost"] for i in plan["items"]) + 100000 == plan["summary"]["total"]
    p.update(days=2, accommodation="community")
    overnight = generate()
    route = overnight["map"]
    assert [a["stop"] for a in route["anchors"][1:-1]] == stops
    assert len(route["boundaries"]) == 4
    assert route["boundaries"][-1] == len(route["geometry"]) - 1
    assert all(set(a) <= {"name_en", "name_ne", "latitude", "longitude", "stop", "profile"}
               for a in route["anchors"])
    assert overnight["plans"] and any(
        x["category"] == "stay" for x in overnight["plans"][0]["items"]
    )
    p.update(days=1, accommodation="none")
    expenses["transport"] = None
    draft = generate()
    assert not draft["plans"] and draft["reasons"] == ["costs"]
    assert draft["partial"]["summary"]["missing"] == ["transport"]
    expenses["transport"] = 0
    p["budget_paisa"] = 10000
    limited = generate()["plans"]
    assert limited
    assert all(
        x["summary"]["total"] <= 10000 and x["summary"]["communities"] == 1
        for x in limited
    )


def test_region(trip):
    c, p = trip
    load_region(c.app)
    hosts = [
        item
        for item in c.get("public/communities")["communities"]
        if item.get("specialties")
    ]
    assert len(hosts) == 40
    for category, limits in {"meal": (80, 200), "product": (100, 400), "stay": (850, 850)}.items():
        amounts = one(
            "SELECT MIN(price) low, MAX(price) high FROM listings "
            "JOIN publication_permissions USING(id) JOIN regional_destinations USING(community_id) "
            "WHERE category=?",
            category,
        )
        assert (amounts["low"], amounts["high"]) == tuple(x * 100 for x in limits)
    assert len({item["location"] for item in hosts}) == 9
    assert len({item["title"] for item in hosts}) == 40
    assert all(
        "Demo" not in item["title"] and "नमुना" not in item["alt_title"]
        for item in hosts
    )
    for item in hosts:
        record = c.get("public/communities/" + item["public_id"])
        assert len(record["guide"]) == 2
        assert all(
            note["url"].startswith("https://") and note["en"] and note["ne"]
            for note in record["guide"]
        )
    assert c.get("public/listings?q=dhikri")["total"] > 0
    assert c.get("public/listings?q=अल्लो")["total"] > 0
    assert (
        one(
            "SELECT COUNT(*) n FROM regional_destinations WHERE community_id IS NOT NULL"
        )["n"]
        == 40
    )
    assert (
        one(
            "SELECT COUNT(*) n FROM providers WHERE community_id IN (SELECT community_id FROM regional_destinations)"
        )["n"]
        == 160
    )
    assert (
        one(
            "SELECT COUNT(*) n FROM publication_permissions WHERE kind='listing' AND community_id IN (SELECT community_id FROM regional_destinations)"
        )["n"]
        == 320
    )
    places = {
        x["name_en"]: x
        for x in c.get("discovery/places")["places"]
        if x.get("source_ref")
    }
    assert places["Mahendranagar"] in c.get("discovery/places?q=bhimdatta")["places"]
    assert places["Dhangadhi"] in c.get("discovery/places?q=धनगढी")["places"]
    params = {k: p["preferences"][k] for k in ["departure", "transport", "scope"]}
    params.update(
        origin=places["Dhangadhi"]["public_id"],
        destination=places["Darchula Khalanga"]["public_id"],
        limit=180,
        selected=[],
        include_unavailable=True,
    )
    a = c.api("discovery/search", **params)
    print(
        "Model, km and minutes", a["meters"] / 1000, a["total"] / 60, len(a["matches"])
    )
    assert a["meters"] > 100000 and a["source"] == "osm-local"
    assert len(a["matches"]) >= 3
    from backend.app.demo_photos import PHOTOS, SCENES

    for match in a["matches"]:
        photo = match["community"]["illustration"]
        assert (
            photo["en"]
            and photo["ne"]
            and (photo["key"] in SCENES or photo["source"].startswith("https://commons.wikimedia.org/"))
        )
        assert all(o["unit"] and o["price"] > 0 for o in match["offers"])

    client = c.app.test_client()
    for key in (PHOTOS.keys() | SCENES.keys()) - {"ghodaghodi", "dodhara"}:
        with client.get("/api/demo/photos/" + key) as response:
            assert response.status_code == 200 and response.mimetype == "image/jpeg"
            assert response.data.startswith(b"\xff\xd8")
    assert client.get("/api/demo/photos/unknown").status_code == 404
    keys = [x["point"]["public_id"] for x in a["matches"][:2]]
    b = c.api("discovery/suggest-order", **(params | {"selected": keys}))
    assert len(b["selected"]) == 2 and b["total"] >= a["total"]
    assert not b["removed"]
    mixed = c.api(
        "discovery/search",
        **(params | {"destination": p["preferences"]["destination"]}),
    )
    assert mixed["mode"] == "browse"
    region = [x for x in read("places") if x["featured"]]
    for n in range(0, len(region), 5):
        start, end = region[n : n + 2]
        args = params | {"origin": start["id"], "destination": end["id"]}
        journey = c.api("discovery/search", **args)
        stop = next(
            m
            for m in journey["matches"]
            if m["community"]["public_id"] == places[start["name_en"]]["community"]
        )
        pref = p["preferences"] | {
            k: v for k, v in args.items() if k != "include_unavailable"
        }
        pref.update(
            days=1,
            accommodation="none",
            selected=[stop["point"]["public_id"]],
            interests=["food", "workshop", "nature"],
        )
        options = c.api(
            "planner/generate",
            preferences=pref,
            expenses={"transport": 100000, "park": 0, "tax": 0},
            items=[],
        )
        assert options["plans"], (start["district"], options.get("reasons"))
        assert all(not x["issues"] for x in options["plans"])
    assert (
        c.api(
            "discovery/search",
            **{k: v for k, v in p["preferences"].items() if k in params},
        )["source"]
        == "controlled"
    )
    for mode in ("production", "staging"):
        c.app.config["APP_ENV"] = mode
        assert client.get("/api/demo/photos/basket").status_code == 404
        assert client.get("/api/demo/photos/garden").status_code == 404
        assert not c.get("discovery/places")["places"]
        assert c.api("discovery/search", **params)["mode"] == "browse"
    c.app.config["APP_ENV"] = "testing"
