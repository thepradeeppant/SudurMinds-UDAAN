"""Directed fastest paths on the compact, attributed road extract. No external calls."""

from collections import defaultdict
from functools import lru_cache
from heapq import heappop, heappush
from itertools import pairwise

from .regional_data import directory, read


@lru_cache(maxsize=1)
def graph():
    roads = read("routes")
    adjacency = defaultdict(list)
    for a, b, ms, meters, shape in roads["edges"]:
        adjacency[a].append((b, ms, meters, shape))
    nodes = {p["id"]: p["node"] for p in read("places")}
    access = {tuple(p["road"]): p["node"] for p in read("places") if p["host"]}
    return adjacency, nodes, access


@lru_cache(maxsize=128)
def tree(start):
    adj = graph()[0]
    work = [(0, start)]
    time = {start: 0}
    prev = {}
    while work:
        ms, a = heappop(work)
        if ms != time[a]:
            continue
        for b, cost, length, shape in adj[a]:
            if ms + cost < time.get(b, float("inf")):
                time[b] = ms + cost
                prev[b] = a, length, shape
                heappush(work, (time[b], b))
    return time, prev


@lru_cache(maxsize=256)
def leg(a, b):
    from .routing import RouteError

    time, prev = tree(a)
    if b not in time:
        raise RouteError("unreachable")
    total = time[b]
    path = []
    distance = 0
    while b != a:
        b, m, idx = prev[b]
        distance += m
        path.append(idx)
    return total, distance, path[::-1]


def road(points):
    from decimal import Decimal

    from .routing import RouteError

    _, nodes, access = graph()
    ids = [
        nodes.get(p["public_id"])
        if k in (0, len(points) - 1)
        else access.get((p["latitude"], p["longitude"]))
        for k, p in enumerate(points)
    ]
    if None in ids or ids[0] == ids[-1]:
        raise RouteError("unreachable")
    legs = []
    distance = 0
    shapes = read("routes")["geometry"]
    geometry = []
    boundaries = [0]
    for a, b in pairwise(ids):
        ms, length, path = leg(a, b)
        legs.append(Decimal(ms) / 1000)
        distance += length
        for i in path:
            line = shapes[abs(i) - 1]
            if i < 0:
                line = line[::-1]
            geometry.extend(line[1:] if geometry else line)
        boundaries.append(max(0, len(geometry) - 1))
    return {
        "source": "osm-local",
        "seconds": sum(legs),
        "legs": legs,
        "meters": round(distance),
        "geometry": geometry,
        "boundaries": boundaries,
    }


def preview(a, b):
    from flask import abort

    from .routing import seconds

    places = directory()
    if a not in places or b not in places or a == b:
        abort(400)
    path = road([places[a], places[b]])
    return {
        "source": "osm-local",
        "mode": "regional",
        "total": seconds(path["seconds"]),
        "baseline": seconds(path["seconds"]),
        "extra": 0,
        "selected": [],
        "direct": path["geometry"],
        "geometry": path["geometry"],
        "meters": path["meters"],
        "matches": [],
        "within": True,
        "removed": 0,
        "inaccessible": 0,
    }
