from backend.app.ranking import compare, identity


def test_modes(trip):
    c, p = trip
    # With no required categories a shorter, cheaper schedule is a viable alternative.
    p["preferences"].update(interests=[])
    data = c.api("planner/generate", **p)
    again = c.api("planner/generate", **p)
    assert data["plans"] == again["plans"]
    assert {m for x in data["plans"] for m in x["modes"]} == {
        "best_experience",
        "budget",
        "impact",
    }
    assert len({identity(x) for x in data["plans"]}) >= 2
    for x in data["plans"]:
        assert not x["issues"] and x["summary"]["total"] <= 500000
    invalid = data["plans"][0] | {"issues": ["closed"]}
    assert compare([invalid], "budget") == []


def test_three_way_tradeoff():
    from backend.app.ranking import score

    p = {"scope": "trip", "limit": 30, "interests": ["food", "nature", "shopping"]}

    def candidate(cost, local, providers, interests):
        items = [
            {
                "interest": k,
                "category": k,
                "id": k,
                "day": 1,
                "start": i * 100,
                "quantity": 1,
                "preferences": [],
            }
            for i, k in enumerate(interests)
        ]
        plan = {
            "items": items,
            "issues": [],
            "extra": 600,
            "drive": 5400,
            "summary": {
                "budget": 500000,
                "remaining": 500000 - cost,
                "total": cost,
                "local": local,
                "providers": providers,
            },
        }
        score(plan, p, 3, 3)
        return plan

    cheap = candidate(50000, 20000, 1, ["food"])
    variety = candidate(450000, 200000, 2, p["interests"])
    local = candidate(400000, 400000, 3, ["food", "shopping"])
    winners = compare([local, cheap, variety], "budget")
    assert {m: x["summary"]["total"] for x in winners for m in x["modes"]} == {
        "budget": 50000,
        "best_experience": 450000,
        "impact": 400000,
    }
