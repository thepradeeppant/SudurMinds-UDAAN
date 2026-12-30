import json
import secrets
from datetime import timedelta

import click
from flask import current_app, g
from werkzeug.exceptions import HTTPException

from .audit import audit
from .db import execute, get_db, one, uid
from .migrations import backup, current_version, scripts, upgrade
from .routes.auth import issue_codes
from .security import now
from .validation import contact, hash_password

DEMO_INTROS = {
    "Reed Valley": ("Learn to weave a bamboo tray and pick up a basket at the shared desk.", "बाँसको नाङ्लो बुन्न सिक्नुहोस् र साझा केन्द्रबाट टोकरी लिनुहोस्।"),
    "Orchard Hill": ("Walk the orchard with a grower and take home a box of seasonal fruit.", "किसानसँग बगैँचा घुम्नुहोस् र मौसमी फलफूलको बाकस लैजानुहोस्।"),
    "Clay Bend": ("Join the potters for a short class and collect a handmade clay cup.", "कुमालेसँग माटोको काम सिक्नुहोस् र हातले बनाएको कप लिनुहोस्।"),
}


def demo_catalog(cid, letter):
    """Fictional examples in the demo transaction only."""
    from . import publication as pub
    from .availability import calendar, local_now
    from .marketplace import save, validate

    if current_app.config["APP_ENV"] != "demo":
        raise click.ClickException("Demo only")
    coordinator = one(
        "SELECT user_id id FROM memberships WHERE community_id=? AND role='coordinator'",
        cid,
    )
    provider = one(
        "SELECT * FROM providers WHERE community_id=? AND participation_mode='self'",
        cid,
    )
    author = {"id": provider["owner_user_id"]}

    def copy(title, ne, description, translation):
        return {
            "title": title,
            "alt_title": ne,
            "description": description,
            "alt_description": translation,
            "language": "en",
            "languages": "English, नेपाली",
        }

    def example(rec):
        proofs = {scope: "fictional demo" for scope in pub.scopes(rec)}
        execute(
            """UPDATE publication_permissions SET state='published',authority=?,verified_at=?,expires_at=?,
            submitted_by=editor WHERE id=?""",
            json.dumps(proofs),
            now(),
            now() + 90 * pub.DAY,
            rec["id"],
        )
        pub.log(rec, "demo.example", "fictional")

    g.user = coordinator
    community = pub.create("community", cid)
    valley = letter == "A"
    name = ("Reed Valley", "नर्कट उपत्यका") if valley else ("Orchard Hill", "फलबारी डाँडा")
    if letter == "C":
        name = ("Clay Bend", "माटो गाउँ")
    execute(
        "INSERT INTO community_profiles VALUES(?,?,?)",
        community["id"],
        cid,
        json.dumps(
            copy(
                *name,
                *DEMO_INTROS[name[0]],
            )
        ),
    )
    example(community)
    g.user = author
    maker = pub.create("provider", cid, provider["id"])
    title = (
        ("Valley weavers", "उपत्यकाका बुनकर")
        if valley
        else ("Hill growers", "डाँडाका किसान")
    )
    if letter == "C":
        title = ("River potters", "नदी किनारका कुमाले")
    execute(
        "INSERT INTO provider_profiles VALUES(?,?,?)",
        maker["id"],
        provider["id"],
        json.dumps(copy(*title, "A fictional local group.", "काल्पनिक स्थानीय समूह।")),
    )
    example(maker)
    start = local_now().date() + timedelta(days=1)
    for product in (False, True):
        if valley:
            details = (
                copy(
                    "Bamboo basket",
                    "बाँसको टोकरी",
                    "Collect a handwoven basket at the community desk.",
                    "सामुदायिक केन्द्रमा हातले बुनेको टोकरी लिनुहोस्।",
                )
                if product
                else copy(
                    "Bamboo weaving",
                    "बाँस बुन्ने कार्यशाला",
                    "Learn to weave a small tray.",
                    "सानो नाङ्लो बुन्न सिक्नुहोस्।",
                )
            )
        else:
            details = (
                copy(
                    "Seasonal fruit box",
                    "मौसमी फलफूल",
                    "A box of seasonal fruit.",
                    "मौसमी फलफूलको बाकस।",
                )
                if product
                else copy(
                    "Orchard walk",
                    "फलबारी भ्रमण",
                    "Take a guided walk among fruit trees.",
                    "सहयोगीसँग फलबारी घुम्नुहोस्।",
                )
            )
        if letter == "C":
            details = (
                copy(
                    "Clay cup",
                    "माटोको कप",
                    "Pick up a handmade cup.",
                    "हातले बनाएको कप लिनुहोस्।",
                )
                if product
                else copy(
                    "Pottery class",
                    "माटोको कला",
                    "Shape a cup with a local potter.",
                    "कुमालेसँग कप बनाउनुहोस्।",
                )
            )
        data = {
            "content": details,
            "category": "product"
            if product
            else ("farm" if letter == "B" else "workshop"),
            "price": 30000 if product else 45000,
            "unit": "piece" if product else "person",
            "free": False,
            "duration": 0 if product else 60,
            "capacity": 1 if product else 8,
            "notice": 2,
            "point": "Demo community desk",
            "instructions": "Show up during the pickup window.",
        }
        rec = save(provider, validate(data), "demo")
        if product:
            execute("UPDATE inventory SET quantity=12 WHERE listing_id=?", rec["id"])
        calendar(
            rec,
            data | {"minimum": 1},
            [
                {
                    "resource": "desk" if product else "host",
                    "first_day": start.isoformat(),
                    "last_day": (start + timedelta(days=84)).isoformat(),
                    "weekday": start.weekday(),
                    "start_min": 600,
                    "end_min": 720,
                    "capacity": data["capacity"],
                }
            ],
            [],
            author["id"],
        )
        example(rec)
    g.pop("user", None)


def register_commands(app):
    @app.cli.command("ops-check")
    def ops_check():
        from .operations import probe
        report=probe()
        click.echo(json.dumps(report))
        if report["alerts"]:
            raise click.ClickException("Operator review required")

    @app.cli.command("seed-region-demo")
    def seed_region():
        from .demo_sudurpaschim import seed
        seed()
        click.echo("Regional demo loaded. No real providers or bookings.")

    @app.cli.command("db-status")
    def status():
        click.echo(f"{current_version(get_db())}/{len(list(scripts()))}")

    @app.cli.command("db-backup")
    def save():
        click.echo(f"Verified backup: {backup().name}")

    @app.cli.command("db-upgrade")
    def migrate():
        db = get_db()
        if current_version(db) < len(list(scripts())):
            click.echo(f"Verified backup: {backup().name}")
        click.echo(f"Schema version {upgrade()}")

    @app.cli.command("create-admin")
    def create_admin():
        name = click.prompt("Display name").strip()
        g.data = {"identifier": click.prompt("Email or phone")}
        if not 1 <= len(name) <= 80:
            raise click.ClickException("Invalid name")
        try:
            col, address = contact()
            hashed = hash_password(
                click.prompt("Password", hide_input=True, confirmation_prompt=True)
            )
        except HTTPException as exc:
            raise click.ClickException("Invalid identifier or weak password") from exc
        with get_db():
            execute("BEGIN IMMEDIATE")
            if one(
                "SELECT id FROM users WHERE is_admin=1 OR email=? OR phone=?",
                address,
                address,
            ):
                raise click.ClickException("Administrator or account already exists")
            public = uid()
            admin_id = execute(
                f"INSERT INTO users(public_id,display_name,{col},password_hash,is_admin) VALUES(?,?,?,?,1)",
                public,
                name,
                address,
                hashed,
            ).lastrowid
            codes = issue_codes(admin_id)
            audit("admin.bootstrap", public)
        click.echo("Keep these recovery codes private. Each works once.")
        click.echo("\n".join(codes))

    @app.cli.command("seed-demo")
    def seed():
        if current_app.config["APP_ENV"] != "demo":
            raise click.ClickException("Demo only")
        output = []
        with get_db():
            execute("BEGIN IMMEDIATE")
            if one("SELECT 1 FROM communities LIMIT 1") or one(
                "SELECT 1 FROM users WHERE is_admin=0 LIMIT 1"
            ):
                raise click.ClickException(
                    "Requires an empty demo environment except for the administrator"
                )
            from .demo_routes import seed_points

            for letter in ("A", "B", "C"):
                cid = execute(
                    "INSERT INTO communities(public_id,name_en,name_ne,district) VALUES(?,?,?,?)",
                    uid(),
                    "Demo " + letter,
                    "नमुना " + letter,
                    "Kanchanpur",
                ).lastrowid
                for role in ("coordinator", "provider", "traveller"):
                    address = f"{role}-{letter.lower()}@example.invalid"
                    pwd = secrets.token_urlsafe(18)
                    name = f"Demo {role} {letter}"
                    user = execute(
                        "INSERT INTO users(public_id,email,display_name,password_hash) VALUES(?,?,?,?)",
                        uid(),
                        address,
                        name,
                        hash_password(pwd),
                    ).lastrowid
                    output.append((address, pwd))
                    if role != "traveller":
                        execute(
                            "INSERT INTO memberships(public_id,user_id,community_id,role,status) VALUES(?,?,?,?,'active')",
                            uid(),
                            user,
                            cid,
                            role,
                        )
                    if role == "provider":
                        execute(
                            """INSERT INTO providers(public_id,owner_user_id,community_id,display_name,
                            participation_mode,verification_status,consent_status,consent_reference)
                            VALUES(?,?,?,?,'self','verified','granted','demo')""",
                            uid(),
                            user,
                            cid,
                            name,
                        )
                execute(
                    """INSERT INTO providers(public_id,community_id,display_name,participation_mode,
                    verification_status,consent_status,consent_reference)
                    VALUES(?,?,?,'assisted','verified','granted','demo')""",
                    uid(),
                    cid,
                    "Demo assisted " + letter,
                )
                demo_catalog(cid, letter)
                seed_points(cid, letter)
            audit("demo.seed")
        click.echo("Fictional accounts. Store the following locally and privately.")
        for address, pwd in output:
            click.echo(f"{address}  {pwd}")

    @app.cli.command("seed-itinerary-demo")
    def seed_itinerary():
        from .demo_itineraries import seed

        seed()
        click.echo("Fictional itinerary examples added.")

    @app.cli.command("seed-booking-demo")
    def seed_booking():
        from .demo_bookings import seed

        seed()
        click.echo("Fictional group request available for review.")

    @app.cli.command("seed-allocation-demo")
    def seed_allocations():
        from .demo_allocations import seed
        seed()
        click.echo("Fictional allocation examples added.")

    @app.cli.command("process-workflows")
    def workflows():
        from .workflow_deadlines import process
        with get_db():
            execute("BEGIN IMMEDIATE")
            process()
        click.echo("Workflow deadlines processed")

    @app.cli.command("process-notifications")
    @click.option("--simulate-failure",is_flag=True)
    def deliveries(simulate_failure):
        from .notification_queue import process
        with get_db():
            execute("BEGIN IMMEDIATE")
            count=process(simulate_failure)
        click.echo(f"Simulated deliveries processed: {count}")

    @app.cli.command("seed-workflow-demo")
    def workflow_demo():
        from .demo_workflows import seed
        seed()
        click.echo("Fictional workflow examples enabled")

    @app.cli.command("seed-earnings-demo")
    def earning_demo():
        from .demo_earnings import seed
        seed()
        click.echo("Fictional earnings rehearsal created")

    @app.cli.command("cleanup-expired")
    def cleanup():
        from .workflow_deadlines import process
        day = 86400
        with get_db():
            execute("BEGIN IMMEDIATE")
            process()
            from .finance import cleanup_finance
            cleanup_finance()
            execute("DELETE FROM allocation_delegations WHERE revoked_at<=? OR expires_at<=?",now()-180*day,now()-180*day)
            execute("""DELETE FROM booking_requests WHERE closed_at<=? AND NOT EXISTS(
              SELECT 1 FROM booking_disputes d JOIN workflow_items i ON i.id=d.item_id JOIN request_parts p ON p.id=i.part_id
              WHERE p.request_id=booking_requests.id AND d.resolved IS NULL) AND NOT EXISTS(
              SELECT 1 FROM workflow_events e JOIN request_parts p ON p.id=e.part_id
              WHERE p.request_id=booking_requests.id AND e.event='turn_requested' AND NOT EXISTS(
                SELECT 1 FROM workflow_events x WHERE x.item_id=e.item_id AND x.event IN ('turn_corrected','turn_rejected')))""", now() - 180 * day)
            execute("DELETE FROM itineraries WHERE expires_at<=?", now())
            execute(
                "DELETE FROM sessions WHERE expires_at<=? OR revoked_at<=? OR last_seen<=?",
                now() - 7 * day,
                now() - 7 * day,
                now() - 7 * day - 3600,
            )
            execute(
                "DELETE FROM invitations WHERE used_at IS NOT NULL OR expires_at<=?",
                now(),
            )
            execute("DELETE FROM recovery_requests WHERE expires_at<=?", now())
            execute("DELETE FROM auth_attempts WHERE created_at<=?", now() - 30 * day)
            execute(
                "DELETE FROM audit_events WHERE created_at<=? OR (outcome='denied' AND created_at<=?)",
                now() - 180 * day,
                now() - 30 * day,
            )
            execute(
                "DELETE FROM delegations WHERE revoked_at<=? OR expires_at<=?",
                now() - 180 * day,
                now() - 180 * day,
            )
            execute(
                "DELETE FROM marketplace_delegations WHERE revoked_at<=? OR expires_at<=?",
                now() - 180 * day,
                now() - 180 * day,
            )
            execute(
                """UPDATE providers SET display_name='Closed', contact_reference=NULL,consent_reference='removed'
                WHERE owner_user_id IN (SELECT id FROM users WHERE closed_at<=?)""",
                now() - 30 * day,
            )
            execute(
                "UPDATE users SET display_name='Closed', email=NULL,phone=NULL WHERE closed_at<=?",
                now() - 30 * day,
            )
        click.echo("Expired records cleaned")
