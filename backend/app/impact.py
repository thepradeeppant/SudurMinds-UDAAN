from .pricing import budget


def summary(p, items, expenses):
    providers = set()
    communities = set()
    totals = {"local": 0, "external": 0, "unknown": 0}
    unassigned = 0
    for item in items:
        totals[item["beneficiary"]] += item["cost"]
        communities.add(item["stop"])
        provider = item.pop("_provider")
        if item["beneficiary"] == "local" and provider:
            providers.add(provider)
        elif item["beneficiary"] != "external":
            unassigned += 1
    for key, value in expenses.items():
        totals["external" if key in ("park", "tax") else "unknown"] += value or 0
    total = sum(totals.values())
    return dict(
        **totals,
        total=total,
        budget=budget(p),
        remaining=budget(p) - total,
        providers=len(providers),
        unassigned=unassigned,
        communities=len(communities),
        local_percent=round(100 * totals["local"] / total, 2) if total else None,
        estimates=[k for k, v in expenses.items() if v],
        missing=[k for k, v in expenses.items() if v is None],
    )
