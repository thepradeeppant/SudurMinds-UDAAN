from flask import abort, g

from .allocation_validation import version
from .audit import audit
from .availability import day, local_now
from .db import execute, one, rows
from .permissions import delegated, owner
from .publication import active
from .security import now
from .validation import fields


def authorize(p):
    if not active(p) or not (owner(p) or delegated(p, "allocation")):
        abort(403)


def eligible(pid, date):
    return bool(
        one(
            """SELECT 1 FROM provider_participation a WHERE a.provider_id=? AND a.enabled=1 AND
       NOT EXISTS(SELECT 1 FROM participation_pauses WHERE provider_id=a.provider_id AND resumed_at IS NULL
       AND start_day<=? AND (end_day IS NULL OR end_day>=?))""",
            pid,
            date,
            date,
        )
    )


def read(p):
    authorize(p)
    return (
        one(
            "SELECT enabled,version FROM provider_participation WHERE provider_id=?",
            p["id"],
        )
        or {"enabled": 0, "version": 0}
    ) | {
        "pauses": rows(
            """SELECT start_day,end_day FROM participation_pauses WHERE provider_id=?
              AND resumed_at IS NULL AND (end_day IS NULL OR end_day>=?)""",
            p["id"],
            local_now().date().isoformat(),
        )
    }


def change(p, action):
    state = read(p)
    version(state)
    pid = p["id"]
    actor = g.user["id"]
    enabled = state["enabled"]
    if action == "pause":
        fields("version", "start", "end")
        first = day(g.data.get("start") or local_now().date().isoformat())
        last = day(g.data["end"]) if g.data.get("end") else None
        if not enabled or last and last < first:
            abort(400)
        execute(
            "INSERT INTO participation_pauses(provider_id,start_day,end_day,actor) VALUES(?,?,?,?)",
            pid,
            str(first),
            str(last) if last else None,
            actor,
        )
    elif action == "resume":
        fields("version")
        execute(
            "UPDATE participation_pauses SET resumed_at=? WHERE provider_id=? AND resumed_at IS NULL",
            now(),
            pid,
        )
    else:
        fields("version", "enabled")
        enabled = g.data.get("enabled")
        if type(enabled) != bool:
            abort(400)
    execute(
        """INSERT INTO provider_participation(provider_id,enabled,actor) VALUES(?,?,?)
       ON CONFLICT(provider_id) DO UPDATE SET enabled=excluded.enabled,version=version+1,
       actor=excluded.actor,updated_at=unixepoch()""",
        pid,
        enabled,
        actor,
    )
    audit(
        "participation." + action,
        p["public_id"],
        p["community_id"],
        provider=pid,
        authority="owner" if owner(p) else delegated(p, "allocation")["public_id"],
    )
    return read(p)
