from flask import abort, current_app, g, request
from itsdangerous import BadData, URLSafeTimedSerializer

from ..db import execute, uid
from ..imports import preview
from ..marketplace import save
from ..permissions import coordinator, lookup
from ..publication import manager
from ..security import digest, private
from ..validation import fields, text
from . import api


@api.post("/imports/preview")
@api.post("/imports/confirm")
@private
def csv_import():
    fields("csv", "source", "provider", "ticket")
    if current_app.config["APP_ENV"] not in ("testing", "demo"):
        abort(403)
    p = lookup("providers", text("provider"))
    coordinator(p["community_id"])
    auth = manager(p)
    source = text("source").casefold()
    raw = g.data.get("csv")
    records = preview(raw, p["id"], source)
    signer = URLSafeTimedSerializer(
        current_app.extensions["csrf"].secret_key, salt="import-preview"
    )
    proof = [g.user["id"], p["id"], source, digest(raw), auth]
    valid = all("error" not in r for r in records)
    if request.path.endswith("preview"):
        return {"rows": records, "ticket": signer.dumps(proof) if valid else None}
    if not valid:
        abort(409)
    try:
        if signer.loads(text("ticket", 1024), max_age=900) != proof:
            abort(409)
    except BadData:
        abort(409)
    batch = execute(
        "INSERT INTO import_batches(public_id,community_id,source,actor) VALUES(?,?,?,?)",
        uid(),
        p["community_id"],
        source,
        g.user["id"],
    ).lastrowid
    for r in records:
        rec = save(p, r["offer"], auth)
        execute(
            "INSERT INTO import_records VALUES(?,?,?,?,?,?,?)",
            batch,
            p["id"],
            source,
            r["external_id"],
            rec["id"],
            r["verified_on"],
            r["consent"],
        )
    return {"drafts": len(records)}, 201
