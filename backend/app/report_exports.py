import csv
import io

from flask import abort, current_app, g

from .db import execute, uid
from .report_privacy import redacted
from .security import now
from .validation import choice


def export(cid, report):
    if not current_app.config["REPORT_EXPORT_ENABLED"]:
        abort(403)
    safe = redacted(report)
    kind = choice("format", ("csv", "print"))
    execute(
        "INSERT INTO report_exports VALUES(?,?,?,?,?,?,?)",
        uid(),
        cid,
        g.user["id"],
        report["from"],
        report["to"],
        kind,
        now(),
    )
    if safe.get("suppressed"):
        return safe
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(["Source", "From", "To", "Contributors", "Local revenue (paisa)"])
    writer.writerow(
        [safe[k] for k in ("origin", "from", "to", "contributors", "revenue")]
    )
    return safe | {"csv": out.getvalue()}
