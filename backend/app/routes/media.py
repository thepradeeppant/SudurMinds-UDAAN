import re
from pathlib import Path

from flask import abort, current_app, send_from_directory

from ..publication import asset, gate, visible
from . import api


@api.get("/demo/photos/<key>")
def demo_photo(key):
    if current_app.config["APP_ENV"] not in ("demo", "testing"):
        abort(404)
    from ..config import BACKEND
    from ..demo_photos import PHOTOS, SCENES

    if (key not in PHOTOS and key not in SCENES) or key in {"dodhara", "ghodaghodi"}:
        abort(404)
    return send_from_directory(BACKEND / "demo_media", key + ".jpg")


@api.get("/public/media/<public>")
def media(public):
    rec = gate(public)
    if not visible(rec):
        abort(404)
    image = asset(rec)
    if not image or not re.fullmatch(
        r"[A-Za-z0-9_-]+\.(?:png|jpg|jpeg|webp)", image["filename"]
    ):
        abort(404)
    root = (
        Path(current_app.config["DATABASE"]).parent
        / "media"
        / current_app.config["APP_ENV"]
    )
    if (root / image["filename"]).is_symlink():
        abort(404)
    return send_from_directory(root, image["filename"], conditional=False, etag=False)
