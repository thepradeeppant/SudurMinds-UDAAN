from .db import rows
from .provenance import origin


def entries(key):
    return rows(
        """SELECT f.*,a.amount share,v.approved,v.at verified,v.actor reviewer,
      p.kind original FROM financial_allocations a JOIN financial_entries f ON f.id=a.entry
      LEFT JOIN financial_verifications v ON v.entry=f.id LEFT JOIN financial_entries p ON p.id=f.parent
      WHERE a.earning=? ORDER BY f.rowid""",
        key,
    )


def totals(x, events):
    gross = refunds = reversed_amount = settled = pending = held = 0
    for e in events:
        kind = e["kind"]
        amount = e["share"]
        if e["approved"] is None:
            if kind == "payment":
                pending += amount
            if kind == "settlement":
                held += amount
        elif e["approved"]:
            if kind == "payment":
                gross += amount
            elif kind == "refund":
                refunds += amount
            elif kind == "settlement":
                settled += amount
            elif e["original"] == "payment":
                reversed_amount += amount
            elif e["original"] == "settlement":
                settled -= amount
            elif e["original"] == "refund":
                refunds -= amount
    net = gross - refunds - reversed_amount
    received = settled if x["kind"] == "group" else net
    return {
        "gross": gross,
        "refunded": refunds,
        "reversed": reversed_amount,
        "net": net,
        "received": received,
        "outstanding": x["completed"] - gross + reversed_amount,
        "unsettled": net - received,
        "pending": pending,
        "held": held,
    }


def items(where="1", *params):
    data = rows(
        """SELECT i.*,p.owner_user_id,p.public_id provider_key,p.display_name name,c.public_id community_key,
      h.status household_status,w.state workflow FROM earning_items i JOIN data_provenance d ON d.id=i.provenance
      JOIN communities c ON c.id=i.community JOIN providers p ON p.id=i.provider
      LEFT JOIN households h ON h.id=i.household LEFT JOIN booking_workflows w ON w.part_id=i.part
      WHERE d.approved=1 AND d.origin=? AND ("""
        + where
        + ") ORDER BY i.id",
        origin(),
        *params,
    )
    for x in data:
        ev = entries(x["id"])
        issues = rows(
            "SELECT id,resolved FROM financial_disputes WHERE earning=?", x["id"]
        )
        x["blocked"] = x["workflow"] in (
            "disputed",
            "cancelled",
            "suspended",
            "no_show",
        ) or any(not r["resolved"] for r in issues)
        x["changes"] = [[(e["id"], e["approved"]) for e in ev], issues]
        x["events"] = ev
        x.update(totals(x, ev))
    return data
