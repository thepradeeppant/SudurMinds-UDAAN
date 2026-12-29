import re
import unicodedata

from flask import abort, g
from werkzeug.security import generate_password_hash


def fields(*allowed):
    if g.data.keys() - set(allowed):
        abort(400)


def text(key, limit=80):
    value = g.data.get(key)
    if (
        not isinstance(value, str)
        or not 1 <= len(value.strip()) <= limit
        or any(ord(c) < 32 for c in value)
    ):
        abort(400)
    return value.strip()


def choice(key, options):
    value = text(key)
    if value not in options:
        abort(400)
    return value


def contact():
    value = text("identifier", 254).casefold()
    if re.fullmatch(r"[^\s@]+@[^\s@]+\.[^\s@]+", value):
        return "email", value
    phone = re.sub(r"[ ()-]", "", value)
    if re.fullmatch(r"9[0-9]{9}", phone):
        phone = "+977" + phone
    if not re.fullmatch(r"\+[1-9][0-9]{7,14}", phone):
        abort(400)
    return "phone", phone


def password(key="password"):
    value = g.data.get(key)
    if not isinstance(value, str) or len(value) > 256:
        abort(400)
    return unicodedata.normalize("NFC", value)


def hash_password(value):
    common = {
        "password",
        "password1",
        "password123",
        "12345678",
        "123456789",
        "1234567890",
        "qwertyuiop",
        "qwerty123",
        "abcdefgh",
        "sajhayatra",
        "iloveyou",
        "admin123",
        "letmein1",
    }
    if (
        len(value) < 8
        or len(value) > 256
        or len(set(value)) < 2
        or value.strip().casefold() in common
    ):
        abort(422)
    return generate_password_hash(value, method="scrypt:131072:8:1")
