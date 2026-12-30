"""Detached historical examples, never operational bookings or stock movements."""

import click
from flask import current_app, g

from .db import execute, get_db, one, uid
from .demo_allocations import SUPPLY
from .demo_bookings import PRICES
from .provenance import source
from .security import now


def seed():
    if current_app.config["APP_ENV"] != "demo":
        raise click.ClickException("Demo only")
    with get_db():
        execute("BEGIN IMMEDIATE")
        if one("SELECT 1 FROM earning_items") or not one(
            "SELECT 1 FROM offering_specifications WHERE name LIKE 'Trip · %'"
        ):
            raise click.ClickException("Requires fresh workflow demo")

        def user(role):
            return one(
                "SELECT id FROM users WHERE email=?", role + "-a@example.invalid"
            )["id"]

        owner = user("traveller")
        actor = user("coordinator")
        reviewer = one("SELECT id FROM users WHERE is_admin ORDER BY id LIMIT 1")
        if not reviewer:
            raise click.ClickException("Create the demo reviewer first")
        reviewer = reviewer["id"]
        m = one(
            "SELECT * FROM memberships WHERE user_id=? AND role='coordinator'", actor
        )
        cid = m["community_id"]
        household = execute(
            "INSERT INTO households(public_id,community_id,reference_label,consent_reference) VALUES(?,?,?,?)",
            uid(),
            cid,
            "Example household",
            "fictional",
        ).lastrowid
        tag = source("demo")
        stamp = now()

        def share(ref, pid, category, title, unit, qty, amount, h=None, group=False):
            key = uid()
            execute(
                "INSERT INTO earning_items VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
                key,
                None,
                uid(),
                ref,
                ref,
                cid,
                pid,
                h,
                owner,
                "group" if group else "saved",
                20 if group else 1,
                category,
                title,
                unit,
                qty,
                amount,
                amount,
                amount,
                stamp,
                stamp,
                tag,
                0,
                actor,
            )
            return key

        def pay(ref, kind, shares, parent=None, issuer=actor):
            key = uid()
            execute(
                "INSERT INTO financial_entries VALUES(?,?,?,?,?,?,?,?,?,?)",
                key,
                ref,
                kind,
                parent,
                issuer,
                "cash",
                sum(shares.values()),
                stamp,
                "fictional",
                uid(),
            )
            execute(
                "INSERT INTO financial_evidence VALUES(?,?,?)", key, "demo receipt", ""
            )
            execute(
                "INSERT INTO financial_verifications VALUES(?,?,?,?,?)",
                key,
                reviewer,
                1,
                "demo",
                stamp,
            )
            for i, n in shares.items():
                execute("INSERT INTO financial_allocations VALUES(?,?,?)", key, i, n)
            if parent:
                execute(
                    "INSERT INTO financial_corrections VALUES(?,?,?)",
                    key,
                    "sample adjustment",
                    parent,
                )
            return key

        shares = {}
        for j, (name, index, cap) in enumerate(SUPPLY[:6]):
            title, category, unit, price = PRICES[index]
            pid = one(
                "SELECT id FROM providers WHERE community_id=? AND display_name=?",
                cid,
                name,
            )["id"]
            execute(
                "INSERT INTO financial_delegations VALUES(?,?,?,?,?,?,NULL)",
                uid(),
                pid,
                m["id"],
                reviewer,
                "fictional",
                stamp + 90 * 86400,
            )
            qty = 1 if unit == "group" else cap
            shares[
                share(
                    "DEMO-20",
                    pid,
                    category,
                    title,
                    unit,
                    qty,
                    qty * price,
                    household if j < 2 else None,
                    True,
                )
            ] = qty * price
        pay("DEMO-20", "payment", shares)
        for i, n in shares.items():
            pay("DEMO-20", "settlement", {i: n})
        provider = user("provider")
        pid = one("SELECT id FROM providers WHERE owner_user_id=?", provider)["id"]
        for ref, cat, title, value, paid, adjust in [
            ("DEMO-WALK", "guide", "Village walk", 50000, 50000, ""),
            ("DEMO-ROOM", "stay", "Homestay", 120000, 60000, ""),
            ("DEMO-CRAFT", "workshop", "Bamboo workshop", 40000, 0, ""),
            ("DEMO-FARM", "farm", "Farm visit", 30000, 30000, "refund"),
            ("DEMO-FOOD", "meal", "Local lunch", 35000, 35000, "reverse"),
        ]:
            i = share(ref, pid, cat, title, "person", 1, value)
            if paid:
                key = pay(ref, "payment", {i: paid}, issuer=provider)
                if adjust:
                    pay(ref, adjust, {i: paid if adjust == "reverse" else 5000}, key)
        key = share(
            "DEMO-DUE",
            one("SELECT id FROM providers WHERE display_name='Artisan A'")["id"],
            "product",
            "Handmade bag",
            "piece",
            1,
            50000,
            household,
            True,
        )
        pay("DEMO-DUE", "payment", {key: 50000})
        rehearse_import(cid, m["id"], actor, reviewer)


def rehearse_import(cid, member, actor, reviewer):
    from .availability import local_now
    from .imports import COLUMNS
    from .pilot_imports import prepare

    p = one(
        "SELECT id, public_id FROM providers WHERE community_id=? AND display_name='Artisan A'",
        cid,
    )
    execute(
        """INSERT INTO marketplace_delegations
        (public_id,community_id,provider_id,membership_id,permission,consent_reference,granted_at,expires_at,recorded_by)
        VALUES(?,?,?,?,'listing','fictional',?,?,?)""",
        uid(),
        cid,
        p["id"],
        member,
        now(),
        now() + 90 * 86400,
        reviewer,
    )
    header = ",".join(COLUMNS) + "\n"
    row = f"sample1,Weaving practice,Fictional example,en,workshop,person,400,no,5,1,30,1,0,,,,,{local_now().date()},granted\n"
    original = g.get("user"), g.get("data")
    try:
        g.user = one("SELECT * FROM users WHERE id=?", actor)
        for value in [row + row, row]:
            g.data = {
                "provider": p["public_id"],
                "source": "demo",
                "origin": "fictional",
                "csv": header + value,
            }
            prepare()
    finally:
        g.user, g.data = original
