"""Scores are compared only between complete, feasible alternatives."""

WEIGHTS = {
    "budget": (45, 20, 10, 15, 5, 5),
    "best_experience": (15, 35, 20, 20, 5, 5),
    "impact": (10, 15, 10, 10, 35, 20),
}


def identity(plan):
    return tuple((x["id"], x["day"], x["start"], x["quantity"]) for x in plan["items"])


def score(plan, p, categories, providers):
    s = plan["summary"]
    interests = set(p["interests"])
    hits = {x["interest"] for x in plan["items"]} & interests
    plan["matches"] = len(hits)
    preferences = [v for x in plan["items"] for v in x["preferences"]]
    match = len(hits) / len(interests) if interests else 1
    if preferences:
        match = (match + sum(preferences) / len(preferences)) / 2
    detour = plan["extra"] if p["scope"] == "trip" else plan["largest"]
    plan["factors"] = [
        max(0, s["remaining"]) / s["budget"] if s["budget"] else 1,
        match,
        len({x["category"] for x in plan["items"]}) / max(1, categories),
        max(0, 1 - detour / max(1, p["limit"] * 60)) if detour is not None else 0,
        s["local"] / s["total"] if s["total"] else 0,
        s["providers"] / max(1, providers),
    ]
    plan["scores"] = {
        k: round(sum(a * b for a, b in zip(weights, plan["factors"], strict=True)), 6)
        for k, weights in WEIGHTS.items()
    }


def compare(plans, preferred):
    valid = [x for x in plans if not x["issues"]]
    if not valid:
        return []
    chosen = {}
    for mode in dict.fromkeys([preferred, *WEIGHTS]):
        winner = min(
            valid,
            key=lambda x: (
                -x["scores"][mode],
                -x["matches"],
                x["summary"]["total"],
                x["drive"],
                identity(x),
            ),
        )
        chosen.setdefault(identity(winner), winner | {"modes": []})["modes"].append(
            mode
        )
    return list(chosen.values())
