from backend.app.db import execute
from backend.app.security import now
from test_marketplace import content, offer


def test_publication(market):
    m = market
    m.setup()
    r = m.create()
    public = r["public_id"]
    path = "public/listings/" + public
    m.guest.get(path, 404)
    submit = "listings/" + public + "/submit"
    m.local.api(
        submit, 400, version=r["version"], authority={}, days=90, confirmed=True
    )
    s = m.local.api(
        submit,
        version=r["version"],
        authority={"provider": "proof"},
        days=90,
        confirmed=True,
    )
    action = "reviews/" + public + "/decision"
    for c in (m.local, m.other):
        c.api(action, 403, version=s["version"], decision="published", checked=True)
    fix = m.admin.api(action, version=s["version"], decision="changes", note="Revise")
    changed = m.local.api(
        "listings/" + public,
        200,
        "PATCH",
        version=fix["version"],
        offer={**offer(), "content": content("Revised")},
    )
    live = m.publish(changed)
    assert m.guest.get(path)["title"] == "Revised"
    with m.db:
        execute(
            "UPDATE publication_permissions SET expires_at=? WHERE public_id=?",
            now() - 1,
            public,
        )
    m.guest.get(path, 404)
    assert m.guest.get("public/listings")["total"] == 0

    live = m.publish(m.local.get("listings/" + public))
    m.local.api(
        "publication-permissions/" + public + "/withdraw", version=live["version"]
    )
    m.guest.get(path, 404)
    assert m.guest.get("public/listings")["total"] == 0

    # The slot can be reused after withdrawal. Renewed consent must recheck it.
    m.create()
    withdrawn = m.local.get("listings/" + public)
    m.local.api(
        submit,
        409,
        version=withdrawn["version"],
        authority={"provider": "renewed"},
        days=30,
        confirmed=True,
    )


def test_parent_and_delegation(market):
    m = market
    m.setup()
    m.publish(m.create())
    with m.db:
        execute("UPDATE marketplace_delegations SET revoked_at=?", now())
    assert m.guest.get("public/listings")["total"] == 1
    with m.db:
        execute(
            "UPDATE publication_permissions SET verified_at=? WHERE kind='community'",
            now() - 91 * 86400,
        )
    assert m.guest.get("public/listings")["total"] == 0


def test_media_access_and_expiry(market):
    import base64

    from flask import current_app

    m = market
    m.setup()
    root = current_app.config["DATABASE"].parent / "media" / "testing"
    root.mkdir(parents=True)
    (root / "example.png").write_bytes(
        base64.b64decode(
            "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAusB9Wl2oOAAAAAASUVORK5CYII="
        )
    )
    with m.db:
        execute(
            "INSERT INTO media_assets(public_id,community_id,filename,rights_reference,expires_at) VALUES('sample',1,'example.png','fixture',?)",
            now() + 86400,
        )
    r = m.create()
    key = r["public_id"]
    changed = m.local.api(
        "listings/" + key,
        200,
        "PATCH",
        version=r["version"],
        offer={
            **offer(),
            "content": {
                **content("Example"),
                "image": "sample",
                "image_alt": "Example image",
            },
        },
    )
    url = "public/media/" + key
    m.guest.get(url, 404)
    live = m.publish(changed)
    response = m.guest.c.get("/api/" + url)
    assert (
        response.status_code == 200 and response.headers["Cache-Control"] == "no-store"
    )
    response.close()
    with m.db:
        execute("UPDATE media_assets SET revoked_at=?", now())
    m.guest.get(url, 404)
    assert "image_alt" not in m.guest.get("public/listings/" + key)
    with m.db:
        execute("UPDATE media_assets SET revoked_at=NULL")
    m.local.api("publication-permissions/" + key + "/withdraw", version=live["version"])
    m.guest.get(url, 404)


def test_suspension_and_reapproval(market):
    m = market
    m.setup()
    live = m.publish(m.create())
    key = live["public_id"]
    view = "public/listings/" + key
    m.guest.get(view)
    m.admin.api(m.path + "/suspend")
    m.guest.get(view, 404)
    assert m.guest.get("public/listings")["total"] == 0
    m.admin.api(m.path + "/restore")
    m.guest.get(view, 404)
    m.local.get("listings/" + key, 403)
