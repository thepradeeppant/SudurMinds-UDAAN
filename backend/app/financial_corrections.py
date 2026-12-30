from .db import one, rows
from .finance import entry
from .financial_permissions import independent
from .payment_verification import allowed
from .provenance import origin
from .reconciliation import items


def queue():
    pending = []
    issues = []
    for row in rows(
        """SELECT f.id FROM financial_entries f JOIN financial_allocations a ON a.entry=f.id
        JOIN earning_items i ON i.id=a.earning JOIN data_provenance d ON d.id=i.provenance
        WHERE d.origin=? AND d.approved AND NOT EXISTS(SELECT 1 FROM financial_verifications v WHERE v.entry=f.id) GROUP BY f.id""",
        origin(),
    ):
        e, shares = entry(row["id"])
        if allowed(e, shares):
            proof = one(
                "SELECT reference,note FROM financial_evidence WHERE entry=?", e["id"]
            )
            pending.append(
                {k: e[k] for k in ("id", "amount", "kind", "method", "at")}
                | proof
                | {"order": shares[0]["reference"]}
            )
    for d in rows("SELECT * FROM financial_disputes WHERE resolved IS NULL"):
        for x in items("i.id=?", d["earning"]):
            if independent([x], d["actor"]):
                issues.append(
                    {
                        "issue": d["id"],
                        "earning": x["id"],
                        "reason": d["reason"],
                        "order": x["reference"],
                    }
                )
    return {"pending": pending, "issues": issues}
