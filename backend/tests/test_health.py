def test_health(app):
    response = app.test_client().get("/api/health")
    assert response.status_code == 200
    assert response.json == {"status": "ok", "database": "connected"}
    assert response.cache_control.no_store


def test_corrupt_database(app):
    app.config["DATABASE"].write_bytes(b"invalid database" * 20)
    response = app.test_client().get("/api/health")
    assert response.status_code == 503
    assert response.json == {"status": "unavailable", "database": "unavailable"}
