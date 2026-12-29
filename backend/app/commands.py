import secrets

import click
from flask import current_app, g
from werkzeug.exceptions import HTTPException

from .audit import audit
from .db import execute, get_db, one, uid
from .migrations import backup, current_version, scripts, upgrade
from .routes.auth import issue_codes
from .security import now
from .validation import contact, hash_password


def register_commands(app):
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
            for letter in ("A", "B"):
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
            audit("demo.seed")
        click.echo("Fictional accounts. Store the following locally and privately.")
        for address, pwd in output:
            click.echo(f"{address}  {pwd}")

    @app.cli.command("cleanup-expired")
    def cleanup():
        day = 86400
        with get_db():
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
