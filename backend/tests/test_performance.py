"""A repeatable single-host burst rehearsal with disposable identities."""

import json
import math
import os
import secrets
from concurrent.futures import ThreadPoolExecutor
from http.client import HTTPConnection
from threading import Barrier, Thread
from time import perf_counter

from backend.app.db import execute, get_db, one, uid
from backend.app.security import digest, now
from flask import g
from test_bookings import login, payload
from test_earnings_demo import draft
from test_regional_routes import load_region
from waitress import create_server


def p95(samples):
    return round(sorted(samples)[math.ceil(len(samples) * 0.95) - 1])


def test_burst(app):
    from test_itinerary_demo import fixture_data

    counters = []

    @app.after_request
    def observe(response):
        counters.append(g.get("busy_retries", 0))
        return response

    with app.app_context():
        fixture_data(app)
        measure(app, counters)


def measure(app, counters):
    load_region(app)
    if os.getenv("REHEARSE_WAL") == "1":
        assert (
            app.testing
            and get_db().execute("PRAGMA journal_mode=WAL").fetchone()[0] == "wal"
        )
    print("journal", get_db().execute("PRAGMA journal_mode").fetchone()[0])
    assert get_db().execute("PRAGMA synchronous").fetchone()[0] == 2
    c = login(app)
    c.provider = login(app, "provider-a")
    visitor = login(app, "traveller-a")
    order = payload(visitor, visitor.get("requests/options")["sample"])
    cid = c.get("account")["memberships"][0]["community"]
    payment = draft(c)

    def identity(client):
        return "; ".join(
            k + "=" + client.c.get_cookie(k).value for k in ("sy_session", "sy_nonce")
        )

    people = []
    with get_db():
        for i in range(100):
            u = execute(
                "INSERT INTO users(public_id,display_name,email,password_hash) VALUES(?,'Fixture',?,'disabled')",
                uid(),
                f"load{i}@example.invalid",
            ).lastrowid
            val = secrets.token_urlsafe(32)
            execute(
                "INSERT INTO sessions(public_id,user_id,token_hash,created_at,last_seen,expires_at) VALUES(?,?,?,?,?,?)",
                uid(),
                u,
                digest(val),
                now(),
                now(),
                now() + 3600,
            )
            people.append("sy_session=" + val)
    server = create_server(
        app,
        host="127.0.0.1",
        port=0,
        threads=4,
        connection_limit=80,
        asyncore_loop_timeout=0.2,
    )
    thread = Thread(target=server.run, daemon=True)
    thread.start()
    poll = "notifications?poll=1"
    path = "coordinator/earnings?community=" + cid

    def call(i, action, sync):
        client, url, body = action
        headers = {"Cookie": prepared[client][0] if client else people[i]}
        if body:
            headers.update(
                {
                    "X-CSRF-Token": prepared[client][1],
                    "Content-Type": "application/json",
                }
            )

        conn = HTTPConnection("127.0.0.1", int(server.effective_port), timeout=25)
        try:
            if sync:
                sync.wait(timeout=20)
            t = perf_counter()
            conn.request(
                "POST" if body else "GET",
                "/api/" + url,
                json.dumps(body) if body else None,
                headers=headers,
            )
            res = conn.getresponse()
            res.read()
            return (
                bool(body),
                (perf_counter() - t) * 1000,
                res.status,
                url.split("?")[0],
            )
        finally:
            conn.close()

    try:
        # Never share a Flask test client's cookie jar between worker threads.
        def prepare(client):
            csrf = client.c.get("/api/auth/csrf").json["csrf"]
            return identity(client), csrf

        prepared = {x: prepare(x) for x in [c, visitor, c.provider]}
        for n, writers in [(10, 5), (25, 5), (50, 10)]:
            output = []
            counters.clear()
            with ThreadPoolExecutor(max_workers=n) as pool:
                for j in range(3):
                    sync = Barrier(n)
                    writes = [
                        (visitor, "requests", order | {"key": uid()})
                        for _ in range(writers)
                    ]
                    if j == 0 and n == 10:
                        writes[-1] = (c.provider, "payments", payment)
                    reads = [
                        (c, path, None),
                        (None, poll, None),
                        (None, "discovery/places", None),
                        (None, "account", None),
                        (None, "public/listings?category=guide", None),
                        (c, "coordinator/requests", None),
                    ]
                    actions = writes + [
                        reads[i % len(reads)] for i in range(n - writers)
                    ]
                    jobs = [
                        pool.submit(call, i, a, sync) for i, a in enumerate(actions)
                    ]
                    output.extend(t.result() for t in jobs)
            reads = [v for w, v, s, k in output if not w]
            writes = [v for w, v, s, k in output if w]
            errors = [(s, k) for _, _, s, k in output if s not in (200, 201)]
            print(
                n,
                writers,
                len(output),
                "read/write p95 ms",
                p95(reads),
                p95(writes),
                "busy retries",
                sum(counters),
                "errors",
                errors[:4],
                len(errors),
                flush=True,
            )
            assert not errors
            if n <= 25:
                assert p95(reads) <= (500 if n == 10 else 3000)
                assert p95(writes) <= (1500 if n == 10 else 3000)
        assert one("SELECT count(*) n FROM booking_requests")["n"] == 59
        assert (
            one("SELECT count(*) n FROM financial_entries WHERE part='DEMO-CRAFT'")["n"]
            == 1
        )
    finally:
        server.close()
        thread.join(timeout=3)
