from .financial_permissions import collector, financial_access
from .financial_validation import version
from .payment_simulation import enabled
from .provenance import origin
from .reconciliation import items


def view(shares, role):
    result = []
    versions = {}
    collectors = {}
    for x in shares:
        if x["part"] not in versions:
            part = items("i.part=?", x["part"])
            versions[x["part"]] = version(part)
            if role == "coordinator":
                collectors[x["part"]] = collector(part)
        row = {
            k: x[k]
            for k in [
                "id",
                "reference",
                "part",
                "category",
                "title",
                "unit",
                "quantity",
                "quoted",
                "confirmed",
                "completed",
                "at",
                "net",
                "outstanding",
                "gross",
                "refunded",
                "reversed",
                "pending",
                "short",
                "blocked",
                "kind",
            ]
        }
        row["version"] = versions[x["part"]]
        if role == "coordinator":
            row["collect"] = collectors[x["part"]]
        row["events"] = []
        if role != "traveller":
            row.update(
                {
                    k: x[k]
                    for k in ("received", "unsettled", "held", "name", "provider_key")
                }
            )
            row["assist"] = bool(financial_access(x))
            row["direct"] = bool(x["owner_user_id"])
        for e in x["events"]:
            if role == "traveller" and "settlement" in (e["kind"], e["original"]):
                continue
            row["events"].append(
                {
                    k: e[k]
                    for k in (
                        "id",
                        "share",
                        "at",
                        "verified",
                        "kind",
                        "approved",
                        "method",
                        "original",
                    )
                }
            )
        result.append(row)
    if role == "traveller":
        # Group receipts describe the customer's order, never an individual split.
        from collections import defaultdict

        groups = defaultdict(list)
        for row in result:
            groups[(row["part"], row["category"], row["title"], row["unit"])].append(
                row
            )
        result = []
        for group in groups.values():
            first = group[0]
            line = {**first}
            for k in (
                "quantity",
                "quoted",
                "confirmed",
                "completed",
                "net",
                "outstanding",
                "gross",
                "refunded",
                "reversed",
                "pending",
            ):
                line[k] = sum(r[k] for r in group)
            line["blocked"] = any(r["blocked"] for r in group)
            by_entry = {}
            for row in group:
                for event in row["events"]:
                    by_entry.setdefault(event["id"], {**event, "share": 0})[
                        "share"
                    ] += event["share"]
            line["events"] = list(by_entry.values())
            result.append(line)
    return {"origin": origin(), "simulation": enabled(), "items": result}
