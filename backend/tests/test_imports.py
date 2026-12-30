from backend.app.db import one
from backend.app.imports import COLUMNS


def test_preview_confirm_and_duplicates(market):
    m = market
    header = ",".join(COLUMNS) + "\n"
    row = "ext1,नमुना,Fiction,ne,workshop,person,12.50,no,5,1,30,1,0,,,,,2025-01-01,granted\n"
    data = {"source": "demo", "provider": m.path.split("/")[1]}

    def preview(raw):
        return m.local.api("imports/preview", csv=header + raw, **data)

    assert preview(row + row)["rows"][1]["error"] == "duplicate"
    assert not preview(row.replace("12.50", "-1"))["ticket"]
    assert not one("SELECT 1 FROM listings")
    ticket = preview(row)["ticket"]
    m.local.api(
        "imports/confirm",
        409,
        csv=header + row.replace("ext1", "other"),
        ticket=ticket,
        **data,
    )
    m.local.api("imports/confirm", 201, csv=header + row, ticket=ticket, **data)
    assert not preview(row)["ticket"]
    m.local.api("imports/confirm", 409, csv=header + row, ticket=ticket, **data)
    assert one("SELECT count(*) n FROM listings")["n"] == 1
    assert m.guest.get("public/listings")["total"] == 0


def test_import_environment_and_scope(market, app):
    data = {"provider": market.path.split("/")[1], "csv": "fictional", "source": "demo"}
    market.other.api("imports/preview", 403, **data)
    for mode in ("development", "production", "staging"):
        app.config["APP_ENV"] = mode
        try:
            market.local.api("imports/preview", 403, **data)
            market.local.api("imports/confirm", 403, **data)
        finally:
            app.config["APP_ENV"] = "testing"
    assert not one("SELECT 1 FROM import_batches")
