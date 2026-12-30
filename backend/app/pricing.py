"""All amounts are integer paisa. Product weight is expressed in grams."""

from .publication import number

SCALE = {"kg": 1000, "100g": 100}
COSTS = ("transport", "park", "tax", "other", "lodging")


def budget(p):
    return p["budget_paisa"] * (p["travellers"] if p["budget_basis"] == "person" else 1)


def units(offer, guests):
    unit = offer["unit"]
    if unit in ("person", "meal", "person_night"):
        return guests
    if unit == "hour":
        return (offer["duration"] + 59) // 60
    if unit == "room_night" and offer.get("occupancy"):
        n = offer["occupancy"]
        return (guests + n - 1) // n
    return SCALE.get(unit, 1)


def cost(offer, quantity):
    scale = SCALE.get(offer["unit"], 1)
    return (offer["price"] * number(quantity, 1, 1000000) + scale // 2) // scale
