#!/usr/bin/env python3
"""places3d: read, check, draw, build and convert places3d.json files.

Needs Python 3.9 or later and nothing else. MIT licence.
https://github.com/labige44/across-places3d

  places3d.py validate FILE...            is the file right? what is missing?
  places3d.py read FILE                   what is in it, what can be reused
  places3d.py credits FILE [ID...]        the credits to show
  places3d.py words [TEXT] [--list NAME]  find the right word
  places3d.py draw FILE -o plan.svg       the place seen from above, with its sizes (--lang fr: metres; --lang en: feet and metres)
  places3d.py draw FILE --level ID ...    the plan of one level
  places3d.py measure FILE -o sizes.md    roads, buildings and rooms in figures
  places3d.py roads FILE -o roads.json    the roads lane by lane, for cars: side, speed, stops, what follows what
  places3d.py build FILE -o place.glb     plain volumes in 3D, from the numbers
  places3d.py assemble FILE -o all.glb    the shared models in one .glb, all in place, for any 3D engine (--quality light: for a phone)
  places3d.py placements FILE -o list.json  where every model stands, in metres, for an engine
  places3d.py terrain FILE                what the slope does: gaps to fill, steepest streets (--download: get the ground)
  places3d.py versions FILE [ID]          the versions of each model, and the one in use
  places3d.py add FILE ID --model NEW.glb the next version of a model, checked, under the same id (--from LINK: someone else's)
  places3d.py quality FILE ID light --model LIGHT.glb   the same version, lighter (or detailed: richer)
  places3d.py use FILE ID NUMBER          put a version in use: forward, or back
  places3d.py outdated FILE               ask the authors: is there something newer?
  places3d.py update FILE ID...           take it, checked; the old version stays
  places3d.py gateways FILE               follow the doors to other places, and see if they lead back
  places3d.py from-osm DATA -o FILE       a first draft from OpenStreetMap
  places3d.py from-geojson MAP -o FILE    a first draft from outlines and heights
  places3d.py to-geojson FILE -o MAP      a layer for any map
  places3d.py upgrade FILE -o FILE       an older file to 0.8 (--next: try the version we are working on)

Files come from other people: this program only reads them as data.
"""
import argparse
import csv
import datetime
import difflib
import hashlib
import http.client
import json
import math
import os
import re
import struct
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zlib

VERSION = "0.8"
HERE = os.path.dirname(os.path.abspath(__file__))
AGENT = "places3d-tool/" + VERSION


# ---------------------------------------------------------------- files

def resource(name):
    """The schema, the words, the registers and the rules of the road, beside the script (skill) or in the repository."""
    for path in (os.path.join(HERE, "..", "assets", os.path.basename(name)), os.path.join(HERE, "..", name)):
        if os.path.exists(path):
            return path
    raise SystemExit("Missing file: " + name)


def merged(base, patch):
    """A JSON Merge Patch (RFC 7396): what changes, and nothing else."""
    if not isinstance(patch, dict):
        return patch
    out = dict(base) if isinstance(base, dict) else {}
    for key, value in patch.items():
        if value is None:
            out.pop(key, None)
        else:
            out[key] = merged(out.get(key), value)
    return out


def schema_for(version):
    """The schema of the current version, or of the one we are working on."""
    current = load_json(resource("schema/places3d.schema.json"))
    return Schema(merged(current, load_json(resource("schema/next/changes.json")))) if version == load_json(resource("schema/versions.json"))["next"] else Schema(current)


def load_json(path):
    try:
        with open(path, encoding="utf-8-sig") as handle:
            return json.load(handle)
    except FileNotFoundError:
        raise SystemExit(f"{path}: no such file")
    except json.JSONDecodeError as error:
        raise SystemExit(f"{path}: not valid JSON, line {error.lineno} column {error.colno}: {error.msg}")


def save(path, data):
    if path in (None, "-"):
        sys.stdout.write(data if isinstance(data, str) else data.decode("latin1"))
        return
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "wb") as handle:
        handle.write(data.encode("utf-8") if isinstance(data, str) else data)
    print(f"Written: {path} ({os.path.getsize(path):,} bytes)")


def pretty(value, indent=0, width=110):
    """JSON with short things on one line, so that a plan stays readable."""
    flat = json.dumps(value, ensure_ascii=False)
    if len(flat) + indent <= width or not isinstance(value, (dict, list)) or not value:
        return flat
    pad = " " * (indent + 2)
    if isinstance(value, dict):
        body = ",\n".join(f"{pad}{json.dumps(k, ensure_ascii=False)}: {pretty(v, indent + 2, width)}" for k, v in value.items())
        return "{\n" + body + "\n" + " " * indent + "}"
    if all(not isinstance(v, (dict, list)) or (isinstance(v, list) and len(json.dumps(v)) < 40) for v in value):
        lines, line = [], ""
        for v in value:
            piece = json.dumps(v, ensure_ascii=False)
            if line and len(line) + len(piece) + indent + 4 > width:
                lines.append(line)
                line = ""
            line += (", " if line else "") + piece
        lines.append(line)
        return "[\n" + ",\n".join(pad + one for one in lines) + "\n" + " " * indent + "]"
    return "[\n" + ",\n".join(pad + pretty(v, indent + 2, width) for v in value) + "\n" + " " * indent + "]"


# ---------------------------------------------------------------- words

class Words:
    # some fields may take the words of a neighbour list
    WITH = {"object": ("object", "building", "area"), "place": ("place", "building", "area"), "material": ("material", "surface")}

    def __init__(self):
        self.lists = {}
        for one in load_json(resource("vocabulary/vocabulary.json"))["lists"]:
            self.lists[one["key"]] = {w["key"]: dict(w, group=g["key"]) for g in one["groups"] for w in g["words"]}

    def known(self, name, word):
        return any(word in self.lists[one] for one in self.WITH.get(name, (name,)))

    def closest(self, name, word):
        keys = [k for one in self.WITH.get(name, (name,)) for k in self.lists[one]]
        found = difflib.get_close_matches(word, keys, 3, 0.6)
        return found or [k for k in keys if word in k or k in word][:3]

    def search(self, text, only=None):
        text = text.lower().replace("_", " ")
        out = []
        for name, words in self.lists.items():
            if only and name != only:
                continue
            for word in words.values():
                names = (word["key"].replace("_", " "), word["en"].lower(), word["fr"].lower())
                if any(text in n for n in names):
                    out.append((min(abs(len(n) - len(text)) for n in names if text in n), name, word))
        if not out and " " in text:  # no such expression: the words that share the most with it
            parts = [p for p in text.split() if len(p) > 2]
            for name, words in self.lists.items():
                for word in () if only and name != only else words.values():
                    known = set(re.findall(r"\w+", f"{word['key'].replace('_', ' ')} {word['en']} {word['fr']}".lower()))
                    if any(p in known for p in parts):
                        out.append((-sum(p in known for p in parts), name, word))
        return [(n, w) for _, n, w in sorted(out, key=lambda r: (r[0], r[1]))]


# ---------------------------------------------------------------- a small JSON Schema checker

TYPES = {"object": dict, "array": list, "string": str, "boolean": bool, "null": type(None)}


class Schema:
    """The part of JSON Schema 2020-12 that places3d.schema.json uses."""

    def __init__(self, root):
        self.root = root

    def resolve(self, ref):
        node = self.root
        for step in ref[2:].split("/"):
            node = node[step]
        return node

    def is_type(self, value, name):
        if name == "number":
            return isinstance(value, (int, float)) and not isinstance(value, bool)
        if name == "integer":
            return self.is_type(value, "number") and float(value).is_integer()
        return isinstance(value, TYPES[name])

    def check(self, value, schema, path=""):
        """List of (path, message)."""
        out = []
        say = lambda text, where=path: out.append((where, text))
        if schema is True:
            return out
        if schema is False:
            return [(path, "is not allowed here")]
        if "$ref" in schema:
            out += self.check(value, self.resolve(schema["$ref"]), path)
        if "type" in schema and not self.is_type(value, schema["type"]):
            say(f"must be {'an' if schema['type'][0] in 'aeiou' else 'a'} {schema['type']}")
            return out
        if "const" in schema and value != schema["const"]:
            say(f"must be {json.dumps(schema['const'])}")
        if "enum" in schema and value not in schema["enum"]:
            say("must be one of: " + ", ".join(map(str, schema["enum"])))
        if isinstance(value, str):
            if len(value) < schema.get("minLength", 0):
                say("must not be empty")
            if "pattern" in schema and not re.search(schema["pattern"], value):
                say(f"{json.dumps(value, ensure_ascii=False)} is not written as expected ({schema['pattern']})")
            if schema.get("format") == "uri" and not re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:[^\s]+$", value):
                say("must be a full address, starting with https://")
        elif self.is_type(value, "number"):
            if "minimum" in schema and value < schema["minimum"]:
                say(f"must be at least {schema['minimum']}")
            if "maximum" in schema and value > schema["maximum"]:
                say(f"must be at most {schema['maximum']}")
            if "exclusiveMinimum" in schema and value <= schema["exclusiveMinimum"]:
                say(f"must be more than {schema['exclusiveMinimum']}")
        elif isinstance(value, list):
            if len(value) < schema.get("minItems", 0):
                say(f"needs at least {schema['minItems']} items")
            if len(value) > schema.get("maxItems", len(value)):
                say(f"has more than {schema['maxItems']} items")
            first = schema.get("prefixItems", [])
            for i, item in enumerate(value):
                rule = first[i] if i < len(first) else schema.get("items", True)
                out += self.check(item, rule, f"{path}[{i}]")
        elif isinstance(value, dict):
            known = schema.get("properties", {})
            for name in schema.get("required", []):
                if name not in value:
                    say(f"needs \"{name}\"")
            for name, needs in schema.get("dependentRequired", {}).items():
                if name in value:
                    out += [(path, f"needs \"{n}\" because it has \"{name}\"") for n in needs if n not in value]
            if len(value) < schema.get("minProperties", 0):
                say("must not be empty")
            for name, item in value.items():
                where = f"{path}.{name}" if path else name
                if name in known:
                    out += self.check(item, known[name], where)
                    continue
                rules = [r for p, r in schema.get("patternProperties", {}).items() if re.search(p, name)]
                for rule in rules:
                    out += self.check(item, rule, where)
                if not rules and schema.get("additionalProperties") is False:
                    near = difflib.get_close_matches(name, known, 1, 0.7)
                    hint = f" Did you mean \"{near[0]}\"?" if near else " Start it with x- if it is your own."
                    out.append((where, "is not a field of the format." + hint))
        for rule in schema.get("allOf", []):
            out += self.check(value, rule, path)
        for key in ("anyOf", "oneOf"):
            if key not in schema:
                continue
            tries = [self.check(value, rule, path) for rule in schema[key]]
            good = sum(1 for t in tries if not t)
            if good == 0:
                needs = [r["required"] for r in schema[key] if set(r) == {"required"}]
                if len(needs) == len(schema[key]):
                    say("needs " + " or ".join(" and ".join(f'"{n}"' for n in group) for group in needs))
                else:  # the closest branch is the one that goes the furthest into the value
                    def score(errors):
                        return (any(p == path and "must be a" in m for p, m in errors),
                                any(p == path + ".type" for p, m in errors), len(errors))
                    out += min(tries, key=score)
            elif key == "oneOf" and good > 1:
                say("matches several forms at once")
        return out

    def vocabulary(self, value, schema, path=""):
        """List of (path, list name, word) for every word taken from a list."""
        out = []
        if not isinstance(schema, dict):
            return out
        if "$ref" in schema:
            out += self.vocabulary(value, self.resolve(schema["$ref"]), path)
        note = schema.get("$comment", "")
        if note.startswith("vocabulary: ") and isinstance(value, str) and not value.startswith("#"):
            out.append((path, note[12:], value))
        if isinstance(value, dict):
            for name, item in value.items():
                if name in schema.get("properties", {}):
                    out += self.vocabulary(item, schema["properties"][name], f"{path}.{name}" if path else name)
        elif isinstance(value, list) and isinstance(schema.get("items"), dict):
            for i, item in enumerate(value):
                out += self.vocabulary(item, schema["items"], f"{path}[{i}]")
        return list(dict.fromkeys(out))


# ---------------------------------------------------------------- geometry

def metres_per_degree(lat):
    a = math.radians(lat)
    return (111412.84 * math.cos(a) - 93.5 * math.cos(3 * a) + 0.118 * math.cos(5 * a),
            111132.954 - 559.822 * math.cos(2 * a) + 1.175 * math.cos(4 * a))


class Frame:
    """Metres around a point: x to the east, z to the south."""

    def __init__(self, lon, lat):
        self.lon, self.lat = lon, lat
        self.kx, self.kz = metres_per_degree(lat)

    def local(self, position):
        return ((position[0] - self.lon) * self.kx, (self.lat - position[1]) * self.kz)

    def world(self, x, z):
        return [round(self.lon + x / self.kx, 7), round(self.lat - z / self.kz, 7)]


def turn(point, heading):
    """Turn clockwise seen from above."""
    a = math.radians(heading or 0)
    c, s = math.cos(a), math.sin(a)
    return (point[0] * c - point[1] * s, point[0] * s + point[1] * c)


def signed_area(ring):
    ox, oz = ring[0][:2]
    ring = [(p[0] - ox, p[1] - oz) for p in ring]
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:] + ring[:1])) / 2


def centroid(ring):
    ox, oz = ring[0][:2]
    ring = [(p[0] - ox, p[1] - oz) for p in ring]  # far from zero, the sums below lose their precision
    area = signed_area(ring)
    if abs(area) < 1e-15:
        return (ox + sum(p[0] for p in ring) / len(ring), oz + sum(p[1] for p in ring) / len(ring))
    x = z = 0
    for a, b in zip(ring, ring[1:] + ring[:1]):
        cross = a[0] * b[1] - b[0] * a[1]
        x += (a[0] + b[0]) * cross
        z += (a[1] + b[1]) * cross
    return (ox + x / 6 / area, oz + z / 6 / area)


def inside(point, ring):
    x, z = point
    hit = False
    for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
        if (az > z) != (bz > z) and x < (bx - ax) * (z - az) / (bz - az) + ax:
            hit = not hit
    return hit


def to_segment(point, a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    size = dx * dx + dz * dz
    t = 0 if size == 0 else max(0, min(1, ((point[0] - a[0]) * dx + (point[1] - a[1]) * dz) / size))
    return math.hypot(point[0] - a[0] - t * dx, point[1] - a[1] - t * dz)


def to_ring(point, ring):
    return min(to_segment(point, a, b) for a, b in zip(ring, ring[1:] + ring[:1]))


def crosses_itself(ring):
    def side(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    edges = list(zip(ring, ring[1:] + ring[:1]))
    if len(edges) > 400:
        return False
    for i, (a, b) in enumerate(edges):
        for j in range(i + 2, len(edges)):
            if i == 0 and j == len(edges) - 1:
                continue
            c, d = edges[j]
            if side(a, b, c) * side(a, b, d) < -1e-12 and side(c, d, a) * side(c, d, b) < -1e-12:
                return True
    return False


def interior_point(ring):
    """A point well inside a shape, for its label."""
    best = centroid(ring)
    if inside(best, ring):
        return best
    zs = sorted({p[1] for p in ring})
    options = []
    for low, high in zip(zs, zs[1:]):
        z = (low + high) / 2
        xs = sorted((b[0] - a[0]) * (z - a[1]) / (b[1] - a[1]) + a[0]
                    for a, b in zip(ring, ring[1:] + ring[:1]) if (a[1] > z) != (b[1] > z))
        options += [((q - p) * (high - low), ((p + q) / 2, z)) for p, q in zip(xs[::2], xs[1::2])]
    return max(options)[1] if options else best


def triangulate(ring, holes=()):
    """Ear clipping. Returns the points and the triangles, by index."""
    ring = list(ring) if signed_area(ring) > 0 else list(ring)[::-1]
    for hole in sorted(holes, key=lambda h: -max(p[0] for p in h)):
        hole = list(hole) if signed_area(hole) < 0 else list(hole)[::-1]
        start = max(range(len(hole)), key=lambda i: hole[i][0])
        hole = hole[start:] + hole[:start]
        edges = list(zip(hole, hole[1:] + hole[:1])) + list(zip(ring, ring[1:] + ring[:1]))

        def free(point):
            for a, b in edges:
                if point in (a, b) or hole[0] in (a, b):
                    continue
                s = lambda p, q, r: (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])
                if s(hole[0], point, a) * s(hole[0], point, b) < 0 and s(a, b, hole[0]) * s(a, b, point) < 0:
                    return False
            return True
        order = sorted(range(len(ring)), key=lambda i: math.dist(ring[i], hole[0]))
        near = next((i for i in order if free(ring[i])), order[0])
        ring = ring[:near + 1] + hole + [hole[0]] + ring[near:]
    left = list(range(len(ring)))
    faces = []
    cross = lambda a, b, c: (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    guard = 0
    while len(left) > 3 and guard < 20000:
        guard += 1
        best = None
        for i in range(len(left)):
            ia, ib, ic = left[i - 1], left[i], left[(i + 1) % len(left)]
            a, b, c = ring[ia], ring[ib], ring[ic]
            if cross(a, b, c) <= 1e-12:
                if abs(cross(a, b, c)) <= 1e-12:
                    best = (i, None)
                    break
                continue
            if any(cross(a, b, ring[k]) >= 0 and cross(b, c, ring[k]) >= 0 and cross(c, a, ring[k]) >= 0
                   and ring[k] not in (a, b, c) for k in left):
                continue
            best = (i, (ia, ib, ic))
            break
        if best is None:
            best = (0, (left[-1], left[0], left[1]))
        if best[1]:
            faces.append(best[1])
        left.pop(best[0])
    if len(left) == 3:
        faces.append(tuple(left))
    return ring, faces


def rings_of(geometry):
    """Every polygon of a geometry as [outer, hole...], in longitude and latitude, not closed."""
    if geometry["type"] == "Polygon":
        groups = [geometry["coordinates"]]
    elif geometry["type"] == "MultiPolygon":
        groups = geometry["coordinates"]
    else:
        return []
    return [[[p[:2] for p in ring[:-1]] for ring in group] for group in groups]


def lines_of(geometry):
    if geometry["type"] == "LineString":
        return [geometry["coordinates"]]
    return geometry["coordinates"] if geometry["type"] == "MultiLineString" else []


def clip_ring(ring, box):
    """The part of a ring inside a box (west, south, east, north)."""
    points = ring[:-1] if ring[0] == ring[-1] else ring
    for axis, limit, keep in ((0, box[0], 1), (0, box[2], -1), (1, box[1], 1), (1, box[3], -1)):
        out = []
        for a, b in zip(points, points[1:] + points[:1]):
            ina, inb = (a[axis] - limit) * keep >= 0, (b[axis] - limit) * keep >= 0
            if ina:
                out.append(a)
            if ina != inb:
                t = (limit - a[axis]) / (b[axis] - a[axis])
                out.append([limit if k == axis else round(a[k] + (b[k] - a[k]) * t, 7) for k in (0, 1)])
        points = out
        if len(points) < 3:
            return None
    points = [p for p, q in zip(points, points[-1:] + points[:-1]) if p != q]
    return points + points[:1] if len(points) >= 3 else None


def clip(geometry, box):
    """A geometry cut to a box, or None."""
    if not box or not geometry:
        return geometry
    if geometry["type"] in ("Polygon", "MultiPolygon"):
        groups = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]]
        kept = []
        for group in groups:
            outer = clip_ring(group[0], box)
            if outer:
                kept.append([outer] + [h for h in (clip_ring(hole, box) for hole in group[1:]) if h])
        if not kept:
            return None
        return {"type": "Polygon", "coordinates": kept[0]} if len(kept) == 1 else {"type": "MultiPolygon", "coordinates": kept}
    pieces, piece = [], []
    inbox = lambda p: box[0] <= p[0] <= box[2] and box[1] <= p[1] <= box[3]
    for a, b in zip(geometry["coordinates"], geometry["coordinates"][1:]):
        low, high = 0.0, 1.0
        for axis, near, far in ((0, box[0], box[2]), (1, box[1], box[3])):
            d = b[axis] - a[axis]
            if d == 0:
                if not near <= a[axis] <= far:
                    low = 2
                continue
            t, u = sorted(((near - a[axis]) / d, (far - a[axis]) / d))
            low, high = max(low, t), min(high, u)
        if low >= high:
            if piece:
                pieces.append(piece)
            piece = []
            continue
        at = lambda t: [round(a[k] + (b[k] - a[k]) * t, 7) for k in (0, 1)]
        if not piece:
            piece = [a if inbox(a) else at(low)]
        piece.append(b if inbox(b) else at(high))
        if not inbox(b):
            pieces.append(piece)
            piece = []
    if piece:
        pieces.append(piece)
    pieces = [q for q in pieces if len(q) > 1 and q[0] != q[-1] or len(q) > 3]
    if not pieces:
        return None
    return {"type": "LineString", "coordinates": pieces[0]} if len(pieces) == 1 else {"type": "MultiLineString", "coordinates": pieces}


def positions_of(geometry):
    if geometry["type"] == "Point":
        return [geometry["coordinates"]]
    out = []

    def walk(value):
        if value and isinstance(value[0], (int, float)):
            out.append(value)
        else:
            for item in value:
                walk(item)
    walk(geometry["coordinates"])
    return out


# ---------------------------------------------------------------- glTF binary

def matrix_of(node):
    if "matrix" in node:
        m = node["matrix"]
        return [[m[r + 4 * c] for c in range(4)] for r in range(4)]
    x, y, z, w = node.get("rotation", (0, 0, 0, 1))
    s = node.get("scale", (1, 1, 1))
    t = node.get("translation", (0, 0, 0))
    r = [[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
         [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
         [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]]
    return [[r[i][j] * s[j] for j in range(3)] + [t[i]] for i in range(3)] + [[0, 0, 0, 1]]


def matrix_times(a, b):
    return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]


class Glb:
    """What can be checked in a .glb without drawing it."""

    def __init__(self, path):
        if isinstance(path, bytes):
            self.data = path
        else:
            with open(path, "rb") as handle:
                self.data = handle.read()
        if len(self.data) < 20 or self.data[:4] != b"glTF":
            raise ValueError("is not a glTF binary file")
        version, length = struct.unpack("<II", self.data[4:12])
        if version != 2:
            raise ValueError(f"is glTF {version}, 2 is needed")
        if length != len(self.data):
            raise ValueError(f"is cut: {len(self.data)} bytes instead of {length}")
        size, kind = struct.unpack("<I4s", self.data[12:20])
        if kind != b"JSON":
            raise ValueError("has no description block")
        self.json = json.loads(self.data[20:20 + size])
        self.body = self.data[28 + size:]
        self.requires = self.json.get("extensionsRequired", [])
        self.names = [n.get("name") for n in self.json.get("nodes", [])]

    def triangles(self):
        total = 0
        uses = {}
        for node in self.json.get("nodes", []):
            if "mesh" in node:
                uses[node["mesh"]] = uses.get(node["mesh"], 0) + 1
        for index, count in uses.items():
            for part in self.json["meshes"][index]["primitives"]:
                source = part.get("indices", part["attributes"].get("POSITION"))
                points = self.json["accessors"][source]["count"]
                mode = part.get("mode", 4)
                total += count * (points // 3 if mode == 4 else max(0, points - 2) if mode in (5, 6) else 0)
        return total

    def box(self, only=None):
        """Lowest and highest corner of the default scene, or of one node."""
        nodes = self.json.get("nodes", [])
        low, high = [math.inf] * 3, [-math.inf] * 3

        def walk(index, parent, taken, depth=0):
            if depth > 100:
                return
            node = nodes[index]
            here = matrix_times(parent, matrix_of(node))
            taken = taken or node.get("name") == only
            if taken and "mesh" in node:
                for part in self.json["meshes"][node["mesh"]]["primitives"]:
                    acc = self.json["accessors"][part["attributes"]["POSITION"]]
                    if "min" not in acc:
                        continue
                    ratio = {5120: 127, 5121: 255, 5122: 32767, 5123: 65535}.get(acc["componentType"], 1) if acc.get("normalized") else 1
                    for corner in range(8):
                        p = [(acc["max"] if corner >> k & 1 else acc["min"])[k] / ratio for k in range(3)] + [1]
                        for k in range(3):
                            v = sum(here[k][j] * p[j] for j in range(4))
                            low[k], high[k] = min(low[k], v), max(high[k], v)
            for child in node.get("children", []):
                walk(child, here, taken, depth + 1)
        scenes = self.json.get("scenes") or [{"nodes": range(len(nodes))}]
        for index in scenes[self.json.get("scene", 0)].get("nodes", []):
            walk(index, [[float(i == j) for j in range(4)] for i in range(4)], only is None)
        return None if low[0] == math.inf else (low, high)


# ---------------------------------------------------------------- the place

class Place:
    def __init__(self, path, data=None):
        self.path = path
        self.folder = os.path.dirname(os.path.abspath(path))
        self.data = load_json(path) if data is None else data
        if isinstance(self.data, dict) and self.data.get("type") == "FeatureCollection":
            raise SystemExit(f"{path}: this is a list of places. Give one places3d.json.")
        self.old_name = isinstance(self.data, dict) and isinstance(self.data.get("properties"), dict) and "place3d" in self.data["properties"] and "places3d" not in self.data["properties"]
        if self.old_name:  # until 0.7 the format had no S
            self.data = {**self.data, "properties": {"places3d" if k == "place3d" else k: v for k, v in self.data["properties"].items()}}
        self.props = self.data.get("properties", {}) if isinstance(self.data, dict) else {}

    def items(self, name):
        value = self.props.get(name, [])
        return [v for v in value if isinstance(v, dict)] if isinstance(value, list) else []

    def origin(self):
        if "origin" in self.props:
            return self.props["origin"]["lon"], self.props["origin"]["lat"]
        if not self.data.get("geometry"):
            raise SystemExit(f"{self.path}: is a collection, it is nowhere: nothing to place or to draw. Its models are listed by `read` and `versions`")
        points = positions_of(self.data["geometry"])
        return (sum(p[0] for p in points) / len(points), sum(p[1] for p in points) / len(points))

    def objects(self):
        """Every object, with the building and the level it is in."""
        for item in self.items("objects"):
            yield item, None, None
        for building in self.items("buildings"):
            for level in building.get("levels", []):
                for item in level.get("objects", []):
                    yield item, building, level

    def filled(self, item, seen=()):
        """An object with what it copies from the one named by `like`."""
        source = item.get("like")
        if not source or source in seen:
            return item
        for other, _, _ in self.objects():
            if other.get("id") == source:
                base = self.filled(other, seen + (source,))
                skip = ("id", "anchor", "at", "repeat", "geometry", "line", "room", "count")
                return {**{k: v for k, v in base.items() if k not in skip}, **item}
        return item

    def models(self, every=False):
        """Every (path, model, owner). With `every`, the versions that are not in use too."""
        def walk(value, path, owner):
            if isinstance(value, dict):
                if "id" in value:
                    owner = value["id"]
                for key, item in value.items():
                    if key == "versions" and not every:
                        continue
                    where = f"{path}.{key}" if path else key
                    if key == "model" and isinstance(item, dict) and "url" in item:
                        yield where, item, owner
                    yield from walk(item, where, owner)
            elif isinstance(value, list):
                for i, item in enumerate(value):
                    yield from walk(item, f"{path}[{i}]", owner)
        yield from walk(self.props, "", None)

    def rung(self):
        """How far the file goes."""
        if not self.data.get("geometry"):
            return 2, "collection"
        if any(b.get("levels") for b in self.items("buildings")):
            return 4, "interior"
        if self.items("areas") or self.items("ways") or self.items("objects"):
            return 3, "described place"
        if any(True for _ in self.models()):
            return 2, "shared models"
        if any("geometry" in b and ("height" in b or "floorsAbove" in b) for b in self.items("buildings")):
            return 3, "described place"
        return 1, "card"


def outline_of(building, level):
    """Outline of a level in the building's own metres."""
    if level.get("outline"):
        return [tuple(p) for p in level["outline"]]
    if building.get("geometry"):
        frame = Frame(building["anchor"]["lon"], building["anchor"]["lat"])
        ring = max((g[0] for g in rings_of(building["geometry"])), key=lambda r: abs(signed_area(r)))
        return [turn(frame.local(p), -(building.get("heading") or 0)) for p in ring]
    return None


# ---------------------------------------------------------------- measures: metres in the file, metres or feet for people

FOOT, MILE = 0.3048, 1609.344


class Units:
    """Writes lengths, areas and speeds for people. The file itself is always in metres and km/h."""

    def __init__(self, system=None, lang="en", speed="km/h"):
        self.lang, self.sign = lang, speed
        self.system = system or ("metric" if lang == "fr" else "both")

    def number(self, value, digits=0):
        text = f"{value:,.{digits}f}"
        if "." in text:
            text = text.rstrip("0").rstrip(".")
        return text.replace(",", "\u202f").replace(".", ",") if self.lang == "fr" else text

    def one(self, metres, imperial):
        if imperial:
            feet = metres / FOOT
            return f"{self.number(metres / MILE, 2)} mi" if feet >= 5280 else f"{self.number(feet, 1 if feet < 10 else 0)} ft"
        return f"{self.number(metres / 1000, 2)} km" if metres >= 1000 else f"{self.number(metres, 1 if metres < 20 else 0)} m"

    def pick(self, write):
        """In English feet come first; in French metres do."""
        order = {"metric": (False,), "imperial": (True,), "both": (False, True) if self.lang == "fr" else (True, False)}[self.system]
        return write(order[0]) + (f" ({write(order[1])})" if len(order) > 1 else "")

    def length(self, metres):
        return self.pick(lambda imperial: self.one(metres, imperial))

    def size(self, *metres):
        """45 x 22 m: the unit is written once when it is the same."""
        def write(imperial):
            parts = [self.one(m, imperial).rsplit(" ", 1) for m in metres]
            return " × ".join(p[0] for p in parts) + " " + parts[0][1] if len({p[1] for p in parts}) == 1 else " × ".join(" ".join(p) for p in parts)
        return self.pick(write)

    def area(self, square):
        def write(imperial):
            if imperial:
                return f"{self.number(square / 4046.856, 2)} acres" if square >= 8000 else f"{self.number(square / FOOT ** 2)} sq ft"
            return f"{self.number(square / 10000, 2)} ha" if square >= 20000 else f"{self.number(square)} m²"
        return self.pick(write)

    def speed(self, kmh):
        """As on the signs of the country, not as the reader likes: a sign is a sign."""
        return f"{self.number(round(kmh / (MILE / 1000)) if self.sign == 'mph' else round(kmh))} {self.sign}"


def box_of(ring):
    """Smallest rectangle around a shape: length, width, and the heading of its long side in the plan."""
    best = None
    for a, b in zip(ring, ring[1:] + ring[:1]):
        if math.dist(a, b) < 0.05:
            continue
        angle = math.atan2(b[1] - a[1], b[0] - a[0])
        c, s = math.cos(-angle), math.sin(-angle)
        xs, zs = [p[0] * c - p[1] * s for p in ring], [p[0] * s + p[1] * c for p in ring]
        w, d = max(xs) - min(xs), max(zs) - min(zs)
        if best is None or w * d < best[0] - 1e-6:
            best = (w * d, max(w, d), min(w, d), angle if w >= d else angle + math.pi / 2)
    return best[1:] if best else (0, 0, 0)


def main_angle(rings):
    """The direction that most walls follow, in degrees from -45 to 45: turn by its opposite and the plan is straight."""
    c = s = 0
    for ring in rings:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            size, angle = math.dist(a, b), math.atan2(b[1] - a[1], b[0] - a[0])
            c, s = c + size * math.cos(4 * angle), s + size * math.sin(4 * angle)
    return math.degrees(math.atan2(s, c) / 4)


# ---------------------------------------------------------------- roads

CLASS_OF_KIND = {"motorway": "motorway", "main_road": "main", "avenue": "secondary", "street": "local", "lane": "shared", "alley": "service",
                 "service_road": "service", "driveway": "service", "roundabout": "local", "track": "track"}
STOPPING = ("stop", "give_way", "traffic_light", "level_crossing")


class Rules:
    """rules/roads.json: classes of roads, sides, units and usual limits."""

    def __init__(self):
        self.data = load_json(resource("rules/roads.json"))
        self.classes = {c["key"]: c for c in self.data["classes"]}
        self.of_osm = {o: c["key"] for c in self.data["classes"] for o in c["osm"]}

    def side(self, place):
        """right, left, or None when the file does not say where it is."""
        said = place.props.get("traffic", {}).get("side")
        country = place.props.get("country")
        if said or not country or country in self.data["unsure"]:
            return said
        return "left" if country in self.data["left"] else "right"

    def unit(self, place):
        return "mph" if place.props.get("country") in self.data["mph"] else "km/h"

    def country(self, place):
        return self.data["countries"].get(place.props.get("country"), {})

    def painted(self, place):
        """How the lines on the ground look: what the country says, and our own choice where nobody read its rules."""
        ours, said = self.data["lines"]["default"], self.data["lines"]["countries"].get(place.props.get("country"), {})
        look = {**ours, **{k: v for k, v in said.items() if v is not None}}
        return {k: {**v, "kind": v["kind"] or ours[k]["kind"]} if isinstance(v, dict) and "kind" in v else v for k, v in look.items()}

    def dashes(self, place, piece, look, key):
        """[mark, gap] of a broken line on this road."""
        speed, limit = piece["speed"] or 0, look.get("fastOver", 0) * (MILE / 1000 if self.unit(place) == "mph" else 1)
        if key + "Express" in look and speed >= 80 and self.class_of(piece["way"]) in ("motorway", "express"):
            return look[key + "Express"]
        return look[key + "Fast"] if key + "Fast" in look and speed > limit + 0.5 else look[key]

    def center(self, piece, look):
        """The line between the two directions: what the file says, else the usual one of the country."""
        said = piece["way"].get("centerLine")
        if said or not piece["way"].get("laneMarkings", True):
            return said or "none"
        if self.class_of(piece["way"]) in ("service", "track") and "laneMarkings" not in piece["way"]:
            return "none"  # a driveway, the aisle of a car park
        if piece["ahead"] + piece["back"] > 3 and "fourLanes" in look:
            return look["fourLanes"]["kind"]
        return "none" if piece["width"] < look.get("noneUnder", 0) else "broken"

    def class_of(self, way):
        return way.get("class") or CLASS_OF_KIND.get(way["kind"])

    def speed(self, place, way):
        """Limit in km/h, and where it comes from: sign, default or unknown."""
        if "maxspeed" in way:
            return way["maxspeed"], way.get("maxspeedFrom", "sign")
        key = self.classes[self.class_of(way)]["speed"]
        built = place.props.get("traffic", {}).get("builtUp")
        if key == "road":
            key = None if built is None else "urban" if built else "rural"
        value = self.country(place).get(key) if key else None
        if value is None:
            return None, "unknown"
        return round(value * MILE / 1000, 2) if self.unit(place) == "mph" else value, "default"

    def profile(self, way):
        """How the width of a road is shared: lanes each way, their width, the total, and what was only supposed."""
        usual = self.classes[self.class_of(way)]
        oneway = bool(way.get("oneway") or way.get("ring"))
        ahead, back, total, width = way.get("lanesForward"), way.get("lanesBackward"), way.get("lanes"), way.get("width")
        supposed = not (total or ahead or back)
        if total and ahead is None and back is not None:
            ahead = max(total - back, 0)
        if oneway:
            back = back or 0
            ahead = ahead or max((total or 0) - back, 0) or usual["lanesEachWay"]
        elif ahead is None and back is None:
            if total == 1 or (not total and ((width and width < 4.6) or way["kind"] == "alley" or self.class_of(way) == "track")):
                ahead = back = 0  # one lane for both directions
            elif total:
                ahead, back = total - total // 2, total // 2
            else:
                ahead = back = usual["lanesEachWay"]
        else:
            back = max((total or 0) - ahead, 0) if back is None else back
        single = ahead == back == 0
        count = 1 if single else ahead + back
        lane = way.get("laneWidth") or (width / count if width and 2 <= width / count <= 5.5 else usual["laneWidth"] * (1.3 if single else 1))
        return {"ahead": ahead, "back": back, "single": single, "oneway": oneway, "lane": lane, "width": width or round(lane * count, 2),
                "lanesFrom": "default" if supposed else "file", "widthFrom": "file" if width else "lanes" if not supposed else "default"}


PLANTED = ("tree", "street_lamp", "bench", "statue", "fountain")  # what never stands where cars drive


def aside(points, distance):
    """The same line, moved to the right of the way it goes (x east, z south)."""
    out = []
    for i, p in enumerate(points):
        near = [(points[j], points[j + 1]) for j in (i - 1, i) if 0 <= j < len(points) - 1]
        sides = []
        for a, b in near:
            size = math.dist(a, b)
            sides.append((-(b[1] - a[1]) / size, (b[0] - a[0]) / size))
        nx, nz = sum(s[0] for s in sides) / len(sides), sum(s[1] for s in sides) / len(sides)
        size = math.hypot(nx, nz)
        reach = distance / max(size, 0.5) if size > 1e-6 else distance  # a corner is cut before it becomes a spike
        nx, nz = (nx / size, nz / size) if size > 1e-6 else sides[0]
        out.append((p[0] + nx * reach, p[1] + nz * reach))
    return out


def clean(points):
    out = []
    for p in points:
        if not out or math.dist(out[-1], p) > 0.02:
            out.append((p[0], p[1]))
    return out


def long(points):
    return sum(math.dist(a, b) for a, b in zip(points, points[1:]))


def along(points, distance):
    """A point of the line and the direction there."""
    left = max(distance, 0)
    for a, b in zip(points, points[1:]):
        size = math.dist(a, b)
        if left <= size and size > 0:
            t = left / size
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), ((b[0] - a[0]) / size, (b[1] - a[1]) / size)
        left -= size
    a, b = points[-2:]
    size = math.dist(a, b) or 1
    return b, ((b[0] - a[0]) / size, (b[1] - a[1]) / size)


def cut_line(points, start, end):
    """The piece of a line between two distances."""
    out, done = [along(points, start)[0]], 0
    for a, b in zip(points, points[1:]):
        done += math.dist(a, b)
        if start < done < end:
            out.append(b)
    out.append(along(points, end)[0])
    return clean(out) if len(clean(out)) > 1 else out


def where_on(points, p):
    """Distance along the line of its point nearest to p, and how far p is."""
    best, done = (float("inf"), 0), 0
    for a, b in zip(points, points[1:]):
        dx, dz = b[0] - a[0], b[1] - a[1]
        size = math.hypot(dx, dz)
        if size:
            t = max(0, min(1, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dz) / size / size))
            best = min(best, (math.dist(p, (a[0] + dx * t, a[1] + dz * t)), done + t * size))
        done += size
    return best[1], best[0]


class RoadNet:
    """The roads of a place cut at their junctions, then lane by lane, each lane in the direction it is driven."""

    def __init__(self, place, frame=None):
        self.place, self.rules = place, Rules()
        self.frame = frame or Frame(*place.origin())
        self.said = self.rules.side(place)
        self.side = self.said or "right"
        self.hand = 1 if self.side == "right" else -1
        self.ways = [w for w in place.items("ways") if self.rules.class_of(w) and w.get("period", "present") == "present"]
        key = lambda p: (round(p[0], 7), round(p[1], 7))
        met = {}
        for way in self.ways:
            for line in lines_of(way["geometry"]):
                for i, p in enumerate(line):
                    met[key(p)] = met.get(key(p), 0) + (2 if i in (0, len(line) - 1) else 1)
        self.pieces, self.nodes = [], {}
        self.surfaces = [[[self.frame.local(p) for p in ring] for ring in group] for a in place.items("areas") if a["kind"] == "road" for group in rings_of(a["geometry"])]
        self.planted = [(self.frame.local(p), item) for item in map(place.filled, place.items("objects")) if item["object"] in PLANTED
                        for p in ([[item["anchor"]["lon"], item["anchor"]["lat"]]] if "anchor" in item else []) + item.get("repeat", [])]
        for way in self.ways:
            share, n = self.rules.profile(way), 0
            for line in lines_of(way["geometry"]):
                start = 0
                for i in range(1, len(line)):
                    if i < len(line) - 1 and met[key(line[i])] < 2:
                        continue
                    points = clean([self.frame.local(p) for p in line[start:i + 1]])
                    a, b = key(line[start]), key(line[i])
                    start = i
                    if len(points) < 2:
                        continue
                    n += 1
                    piece = {"id": f"{way['id']}.{n}", "way": way, "points": points, "from": a, "to": b, **share, "left": share["width"] / 2, "right": share["width"] / 2}
                    self.fit(piece)
                    piece["length"] = long(piece["points"])
                    self.pieces.append(piece)
                    self.nodes.setdefault(a, []).append((piece, True))
                    self.nodes.setdefault(b, []).append((piece, False))
        for piece in self.pieces:
            piece["gapFrom"], piece["gapTo"] = self.gap(piece, True), self.gap(piece, False)
            if piece["gapFrom"] + piece["gapTo"] > piece["length"] * 0.8:
                k = piece["length"] * 0.8 / (piece["gapFrom"] + piece["gapTo"])
                piece["gapFrom"], piece["gapTo"] = piece["gapFrom"] * k, piece["gapTo"] * k
        self.lanes = []
        for piece in self.pieces:
            self.make_lanes(piece)
        self.place_controls()

    def fit(self, piece):
        """A fact wins over a guess: the outline of the roadway, then the trees and lamps that stand beside it.

        The line of a road says where it goes, not where its middle is: the piece is moved to the middle of its roadway.
        """
        way, points = piece["way"], piece["points"]
        if way.get("tunnel") or way.get("bridge") or way.get("layer"):  # what is on the ground says nothing of it
            return
        found, count = self.outline(points) if self.surfaces else None, 1 if piece["single"] else piece["ahead"] + piece["back"]
        if found and piece["oneway"] and not piece["back"] and (piece["lanesFrom"] == "default" and way.get("laneMarkings") is False):
            # no line on the ground and no number in the file: as many as fit side by side
            count = max(1, int(sum(found) / self.rules.classes[self.rules.class_of(way)]["laneWidth"] + 0.1))
            piece["ahead"], piece["lanesFrom"] = count, "width"
        if found and not (0.7 < sum(found) / piece["width"] < 1.4 if piece["widthFrom"] == "file" else 2 <= sum(found) / count <= 5.5):
            found = None  # it is the outline of another road, that this one only crosses
        if found:
            piece["left"], piece["right"], piece["outlined"] = *found, True
            if piece["widthFrom"] == "file":  # the width that someone wrote stays, only the middle moves
                middle, half = (found[1] - found[0]) / 2, piece["width"] / 2
                piece["left"], piece["right"] = half - middle, half + middle
            else:
                piece["widthFrom"] = "outline"
        elif piece["widthFrom"] != "file":
            half, least = piece["width"] / 2, 0.75 * piece["width"]  # a guess may be a quarter too wide, not more
            free = {1: half, -1: half}
            box = [f(p[k] for p in points) + d * half for f, d in ((min, -1), (max, 1)) for k in (0, 1)]
            for spot, _ in self.planted:
                if box[0] < spot[0] < box[2] and box[1] < spot[1] < box[3]:
                    at, far = where_on(points, spot)
                    if far < half and 0 < at < long(points):
                        here, (dx, dz) = along(points, at)
                        side = 1 if (spot[0] - here[0]) * -dz + (spot[1] - here[1]) * dx > 0 else -1
                        free[side] = min(free[side], far - 0.4)
            if free[1] + free[-1] < 2 * half and free[1] + free[-1] >= least and min(free.values()) > 0:
                piece["left"], piece["right"], piece["widthFrom"] = free[-1], free[1], "beside"
        if piece["widthFrom"] in ("outline", "beside"):
            piece["width"] = round(piece["left"] + piece["right"], 2)
            if "laneWidth" not in way or way["laneWidth"] * count > piece["width"]:
                piece["lane"] = piece["width"] / count
        if abs(piece["right"] - piece["left"]) > 0.02:
            piece["points"] = clean(aside(points, (piece["right"] - piece["left"]) / 2))

    def outline(self, points):
        """How far the edge of the roadway is, on the left and on the right of a line that runs in it: the middle values, or None."""
        size, left, right = long(points), [], []
        count = max(3, min(40, int(size / 4)))
        for i in range(count):
            spot, (dx, dz) = along(points, size * (i + 0.5) / count)
            home = next((g for g in self.surfaces if inside(spot, g[0]) and not any(inside(spot, hole) for hole in g[1:])), None)
            if not home:
                continue
            for out, (nx, nz) in ((left, (dz, -dx)), (right, (-dz, dx))):
                best = math.inf
                for ring in home:
                    for a, b in zip(ring, ring[1:] + ring[:1]):
                        ex, ez = b[0] - a[0], b[1] - a[1]
                        cross = nx * ez - nz * ex
                        if abs(cross) < 1e-9:
                            continue
                        reach = ((a[0] - spot[0]) * ez - (a[1] - spot[1]) * ex) / cross
                        along_edge = ((a[0] - spot[0]) * nz - (a[1] - spot[1]) * nx) / cross
                        if reach > 0 and 0 <= along_edge <= 1:
                            best = min(best, reach)
                out.append(best)
        if len(left) < 0.7 * count:
            return None
        middle = lambda values: sorted(values)[len(values) // 2]
        found = middle(left), middle(right)
        return found if max(found) < 60 else None

    def on_the_road(self):
        """What is planted in the way of the cars: [(the thing, the piece of road, how far in)]."""
        out = []
        for piece in self.pieces:
            if piece["way"].get("tunnel") or piece["way"].get("bridge"):
                continue
            half, points = piece["width"] / 2, piece["points"]
            box = [f(p[k] for p in points) + d * half for f, d in ((min, -1), (max, 1)) for k in (0, 1)]
            for spot, item in self.planted:
                if box[0] < spot[0] < box[2] and box[1] < spot[1] < box[3]:
                    far = where_on(points, spot)[1]
                    if far < half - 0.3:
                        out.append((item, piece, round(half - far, 1)))
        return out

    def away(self, piece, start):
        """Direction of a piece when leaving one of its ends."""
        points = piece["points"] if start else piece["points"][::-1]
        return self.toward(points[0], along(points, min(6, piece["length"]))[0])

    @staticmethod
    def toward(a, b):
        size = math.dist(a, b) or 1
        return ((b[0] - a[0]) / size, (b[1] - a[1]) / size)

    def gap(self, piece, start):
        """How far from the middle of the junction a road stops, so that the crossing stays free."""
        ends = self.nodes[piece["from"] if start else piece["to"]]
        if len(ends) < 3:
            return 0
        mine, out = self.away(piece, start), 0
        for other, begins in ends:
            if other is piece and begins == start:
                continue
            theirs = self.away(other, begins)
            beside_right = (mine[1] * theirs[0] - mine[0] * theirs[1] > 0) == begins  # on which side of the other road this one leaves
            half = other["right"] if beside_right else other["left"]
            across, beside = abs(mine[0] * theirs[1] - mine[1] * theirs[0]), mine[0] * theirs[0] + mine[1] * theirs[1]
            if across > 0.45:  # the sharper the angle, the further back
                out = max(out, half + min(8, max(0, (half + min(piece["width"] / 2, 5) * max(beside, 0)) / across - half)))
            elif beside > 0:  # two roads that leave side by side: free only once they are apart
                out = max(out, min(14, (half + min(piece["width"] / 2, 5)) / max(across, 0.1)))
        return out  # a road that goes straight on does not cross

    def make_lanes(self, piece):
        way, half = piece["way"], piece["width"] / 2
        speed, source = self.rules.speed(self.place, way)
        piece["speed"], piece["speedFrom"], piece["lanes"] = speed, source, []
        used = piece["lane"] * (piece["ahead"] + piece["back"])
        edge = min(half, used / 2)
        for forward, count in ((True, piece["ahead"]), (False, piece["back"])) if not piece["single"] else ((True, 1), (False, 1)):
            points = piece["points"] if forward else piece["points"][::-1]
            gaps = (piece["gapFrom"], piece["gapTo"]) if forward else (piece["gapTo"], piece["gapFrom"])
            for i in range(count):
                offset = 0 if piece["single"] else edge - (i + 0.5) * piece["lane"]
                line = aside(cut_line(points, gaps[0], piece["length"] - gaps[1]), offset * self.hand)
                line = clean(line)
                if len(line) < 2:
                    line = [points[0], points[-1]]
                lane = {"id": f"{piece['id']}{'f' if forward else 'b'}{i + 1}", "piece": piece, "forward": forward, "index": i + 1, "count": count, "line": line,
                        "from": piece["from"] if forward else piece["to"], "to": piece["to"] if forward else piece["from"],
                        "reserved": piece["oneway"] and not forward, "stops": []}
                piece["lanes"].append(lane)
                self.lanes.append(lane)

    def arriving(self, piece, end, way):
        """The lanes that come straight to one end of a piece, those of the same road first."""
        goes, out = self.away(piece, end == "from"), []
        for other, begins in self.nodes[piece[end]]:
            back = self.away(other, begins)
            if other is not piece and goes[0] * back[0] + goes[1] * back[1] < -0.7:
                out += [v for v in other["lanes"] if v["to"] == piece[end] and not v["reserved"]]
        return [v for v in out if v["piece"]["way"] is way] or out

    def place_controls(self):
        """Puts each stop, light and crossing on the lanes it is for."""
        self.controls = []
        for way in self.ways:
            mine = [p for p in self.pieces if p["way"] is way]
            for one in way.get("controls", []):
                spot = self.frame.local((one["anchor"]["lon"], one["anchor"]["lat"]))
                if not mine:
                    continue
                piece = min(mine, key=lambda p: where_on(p["points"], spot)[1])
                at = where_on(piece["points"], spot)[0]
                self.controls.append({"one": one, "piece": piece, "at": at, "spot": spot})
                lanes = [v for v in piece["lanes"] if one.get("direction", "both") in ("both", "forward" if v["forward"] else "backward")]
                if one["kind"] in STOPPING:  # on the junction itself, it is for who arrives there, not for who leaves
                    for end, gap, far in (("from", piece["gapFrom"], at), ("to", piece["gapTo"], piece["length"] - at)):
                        if gap and far < gap:
                            lanes = [v for v in lanes if v["to"] == piece[end]] or self.arriving(piece, end, way)
                for lane in lanes:
                    distance = where_on(lane["line"], spot)[0]
                    lane["stops"].append({"kind": one["kind"], "distance": round(distance, 1), **({"inferred": True} if one.get("inferred") else {}), **({"bikesOnRed": one["bikesOnRed"]} if one["kind"] == "traffic_light" and one.get("bikesOnRed") else {})})
        for lane in self.lanes:  # whoever enters a roundabout gives way, even when the sign is not on the map
            piece = lane["piece"]
            enters = any(p["way"].get("ring") == "roundabout" for p, _ in self.nodes[lane["to"]]) and not piece["way"].get("ring")
            if enters and not any(s["kind"] in STOPPING for s in lane["stops"]):
                lane["stops"].append({"kind": "give_way", "distance": round(long(lane["line"]), 1), "inferred": True})
            lane["stops"].sort(key=lambda s: s["distance"])

    def bans(self):
        out = {}
        for one in self.place.props.get("traffic", {}).get("restrictions", []):
            via = self.frame.local((one["via"]["lon"], one["via"]["lat"]))
            out.setdefault(one["from"], []).append((via, one["kind"], one["to"]))
        return out

    def links(self):
        """For each lane, the lanes that follow it: {lane id: [(lane, turn, curve)]}."""
        bans, out = self.bans(), {}
        leaving = {}
        for lane in self.lanes:
            leaving.setdefault(lane["from"], []).append(lane)
        for lane in self.lanes:
            node, piece = lane["to"], lane["piece"]
            junction = len(self.nodes[node]) > 2
            spot = self.frame.local(node)
            groups = {}
            for other in leaving.get(node, []):
                same = other["piece"] is piece and other["forward"] != lane["forward"]
                if not same and not other["reserved"]:
                    groups.setdefault((other["piece"]["id"], other["forward"]), []).append(other)
            came = self.away(piece, not lane["forward"])
            came = (-came[0], -came[1])

            def bend(lanes):
                """How much one turns to go there, clockwise: positive is to the right."""
                goes = self.away(lanes[0]["piece"], lanes[0]["forward"])
                return math.degrees(math.atan2(came[0] * goes[1] - came[1] * goes[0], came[0] * goes[0] + came[1] * goes[1]))
            for via, kind, to in bans.get(piece["way"]["id"], []):
                if math.dist(via, spot) > 1:
                    continue
                # a street that crosses is there on both sides: the sign is about one of them
                wanted = {"left": -90, "right": 90, "straight": 0, "u": 180}[kind.split("_")[1]]
                gap = {k: abs((bend(v) - wanted + 180) % 360 - 180) for k, v in groups.items() if v[0]["piece"]["way"]["id"] == to}
                named = min(gap, key=gap.get, default=None)
                if named is not None and gap[named] < 100:
                    groups = {k: v for k, v in groups.items() if (k == named) == kind.startswith("only")}
            options = []
            for lanes in groups.values():
                first, angle = lanes[0], bend(lanes)
                ring, was = first["piece"]["way"].get("ring"), piece["way"].get("ring")
                turn_ = "enter" if ring and not was else "exit" if was and not ring else "straight" if ring and was else "straight" if abs(angle) < 35 else "u_turn" if abs(angle) > 155 else "right" if angle > 0 else "left"
                options.append((turn_, angle, sorted(lanes, key=lambda v: v["index"])))
            if len(options) > 1:
                options = [o for o in options if o[0] != "u_turn"] or options
            i, n, chosen = lane["index"], lane["count"], []
            for turn_, angle, lanes in options:
                m, ring_ = len(lanes), piece["way"].get("ring") and lanes[0]["piece"]["way"].get("ring")
                straight = [lanes[min(i, m) - 1]] + (lanes[n:] if i == n and m > n else [])
                if not junction or turn_ in ("straight", "enter"):
                    chosen += [(v, turn_) for v in straight]
                    if ring_ and 1 < i <= m:  # on a ring, one can move one lane outwards, or the inner lanes would never leave
                        chosen.append((lanes[i - 2], "outwards"))
                elif turn_ == "exit":
                    chosen += [(lanes[min(i, m) - 1], turn_)] if i <= max(m, 1) else []
                elif turn_ == self.side:
                    chosen += [(lanes[0], turn_)] if i == 1 else []
                else:
                    chosen += [(lanes[-1], turn_)] if i == n else []
            if not chosen:  # an odd junction: better a choice too many than a car that cannot leave
                chosen = [(lanes[min(i, len(lanes)) - 1], turn_) for turn_, _, lanes in options]
            out[lane["id"]] = [(v, turn_, self.curve(lane["line"], v["line"])) for v, turn_ in chosen]
        return out

    @staticmethod
    def curve(a, b):
        """A smooth way from the end of a lane to the start of the next."""
        p, q = a[-1], b[0]
        size = math.dist(p, q)
        if size < 0.5:
            return []
        u, v = along(a, long(a))[1], along(b, 0)[1]
        k = size * 0.4
        c, d = (p[0] + u[0] * k, p[1] + u[1] * k), (q[0] - v[0] * k, q[1] - v[1] * k)
        steps = max(2, min(8, int(size / 3)))
        at = lambda t, i: (1 - t) ** 3 * p[i] + 3 * (1 - t) ** 2 * t * c[i] + 3 * (1 - t) * t * t * d[i] + t ** 3 * q[i]
        return [(at(s / steps, 0), at(s / steps, 1)) for s in range(1, steps)]

    def rule_at(self, node):
        """What decides who goes first at a junction."""
        ends = self.nodes[node]
        if any(p["way"].get("ring") == "roundabout" for p, _ in ends):
            return "roundabout"
        kinds = {s["kind"] for p, begins in ends for v in p["lanes"] if v["to"] == node for s in v["stops"] if long(v["line"]) - s["distance"] < 25}
        for kind, name in (("traffic_light", "lights"), ("stop", "signs"), ("give_way", "signs")):
            if kind in kinds:
                return name
        return "circle" if any(p["way"].get("ring") for p, _ in ends) else "unsigned"

    def across(self, ways, ring):
        """Outside diameter and width of a ring, in metres."""
        middle, mine = centroid(ring), [p for p in self.pieces if any(p["way"] is w for w in ways)]
        spots = [(math.dist(q, middle), p["width"]) for p in mine for q in p["points"]]
        width = max(w for _, w in spots)
        return 2 * (sum(d for d, _ in spots) / len(spots) + width / 2), width

    def rings(self):
        """The closed rings of the place, stitched: (ways, points in metres, in the direction of the traffic)."""
        by_name, out = {}, []
        for way in self.ways:
            if way.get("ring"):
                by_name.setdefault((way.get("name"), way["ring"]), []).append(way)
        for ways in by_name.values():
            pieces = [[tuple(p[:2]) for p in line] for w in ways for line in lines_of(w["geometry"])]
            while pieces:
                line = pieces.pop(0)
                grown = True
                while grown and line[0] != line[-1]:
                    grown = False
                    for i, other in enumerate(pieces):
                        if other[0] == line[-1]:
                            line = line + pieces.pop(i)[1:]
                            grown = True
                            break
                if line[0] == line[-1] and len(line) > 3:
                    out.append((ways, [self.frame.local(p) for p in line[:-1]]))
        return out


def cmd_roads(args):
    """Everything a car needs, in metres, lane by lane."""
    place = Place(args.file)
    net = RoadNet(place)
    if not net.ways:
        raise SystemExit("No road in this file")
    if not net.said and not args.side:
        raise SystemExit("Which side does one drive on? Write \"country\" in the file (\"FR\", \"GB\"), or \"traffic\": {\"side\": \"left\"}, or add --side")
    if args.side and args.side != net.said:
        place.props.setdefault("traffic", {})["side"] = args.side
        net = RoadNet(place)
    links = net.links()
    short = lambda line: [[round(v, 2) for v in p] for p in line]
    names = {node: f"j{i + 1}" for i, node in enumerate(net.nodes)}
    country = net.rules.country(place)
    lon, lat = place.origin()
    data = {"places3d": VERSION, "name": place.props["name"], "origin": {"lat": round(lat, 7), "lon": round(lon, 7)},
            "axes": "metres from the origin: [east, south]. Speeds in km/h.", "country": place.props.get("country"), "side": net.side,
            "roundabouts": net.rules.data["sides"][net.side]["roundabouts"], "signsIn": net.rules.unit(place), "unsigned": country.get("unsigned"),
            "lines": net.rules.data["lines"]["countries"].get(place.props.get("country")), "credits": credit_line(place), "roads": [], "lanes": [], "junctions": []}
    for piece in net.pieces:
        way = piece["way"]
        data["roads"].append({k: v for k, v in {
            "id": piece["id"], "way": way["id"], "name": way.get("name"), "ref": way.get("ref"), "class": net.rules.class_of(way), "rank": net.rules.classes[net.rules.class_of(way)]["rank"],
            "from": names[piece["from"]], "to": names[piece["to"]], "length": round(piece["length"], 1), "width": piece["width"], "widthFrom": piece["widthFrom"],
            "lanesFrom": piece["lanesFrom"], "speed": piece["speed"], "speedFrom": piece["speedFrom"], "oneway": piece["oneway"], "ring": way.get("ring"),
            "layer": way.get("layer"), "bridge": way.get("bridge"), "tunnel": way.get("tunnel"), "surface": way.get("surface"), "laneMarkings": way.get("laneMarkings"), "centerLine": way.get("centerLine"), "kerbLine": way.get("kerbLine"), "parking": way.get("parking"), "shoulder": way.get("shoulder"), "access": way.get("access"), "line": short(piece["points"])}.items() if v is not None})
    for lane in net.lanes:
        data["lanes"].append({"id": lane["id"], "road": lane["piece"]["id"], "index": lane["index"], "width": round(lane["piece"]["lane"], 2), "from": names[lane["from"]], "to": names[lane["to"]],
                              **({"reserved": True} if lane["reserved"] else {}), **({"shared": True} if lane["piece"]["single"] and not lane["piece"]["oneway"] else {}),
                              "line": short(lane["line"]), **({"stops": lane["stops"]} if lane["stops"] else {}),
                              "next": [{"lane": v["id"], "turn": turn_, **({"curve": short(curve)} if curve else {})} for v, turn_, curve in links[lane["id"]]]})
    for node, ends in net.nodes.items():
        data["junctions"].append({"id": names[node], "at": [round(v, 2) for v in net.frame.local(node)], "roads": sorted({p["id"] for p, _ in ends}),
                                  "rule": net.rule_at(node) if len(ends) > 2 else "end" if len(ends) == 1 else "joint"})
    save(args.output, pretty(data, width=160) + "\n")
    guess = sum(p["lanesFrom"] == "default" for p in net.pieces)
    blind = sum(p["speedFrom"] == "unknown" for p in net.pieces)
    real = [j for j in data["junctions"] if j["rule"] not in ("end", "joint")]
    print(f"{len(net.pieces)} pieces of road, {len(net.lanes)} lanes, {len(real)} junctions; one drives on the {net.side}, roundabouts turn {data['roundabouts']}", file=sys.stderr)
    if guess or blind:
        print(f"Not in the file: the number of lanes of {guess} pieces (usual number taken), the speed of {blind} (left empty)", file=sys.stderr)
    return 0


def check_traffic(place, report):
    rules = Rules()
    roads = [(i, w) for i, w in enumerate(place.items("ways")) if isinstance(w.get("kind"), str) and rules.class_of(w)]
    if not roads:
        return
    side, country, mph = rules.side(place), place.props.get("country"), rules.unit(place) == "mph"
    richer = [w for _, w in roads if any(k in w for k in ("class", "lanes", "maxspeed", "controls", "ring", "lanesForward"))]
    if richer and not side:
        report.add("note", "country", "roads with lanes, but not the country: nobody can know on which side to drive. Write \"country\": \"FR\", or \"traffic\": {\"side\": \"right\"}")
    if country in rules.data["left"] and side == "right" or (side == "left" and country and country not in rules.data["left"] + rules.data["unsure"]):
        report.add("warning", "traffic.side", f"one drives on the {'left' if side == 'right' else 'right'} in {country}")
    names = {w["id"] for _, w in roads}
    try:
        planted = RoadNet(place).on_the_road()
    except (KeyError, TypeError, ValueError, IndexError, ZeroDivisionError, SystemExit):
        planted = []  # what is wrong with the file is said elsewhere
    blocked = {}
    for item, piece, deep in planted:
        blocked.setdefault(piece["way"]["id"], []).append((item, piece, deep))
    for name, found in blocked.items():
        item, piece, deep = max(found, key=lambda f: f[2])
        guess = piece["widthFrom"] in ("lanes", "default", "beside")
        what = "its width is a guess: measure it, or draw its outline as an area of kind `road`" if guess else "its width, its outline or their positions are wrong"
        report.add("note" if guess and len(found) < 3 else "warning", name, f"{len(found)} thing{'s' if len(found) > 1 else ''} stand{'' if len(found) > 1 else 's'} where cars drive, such as {item['id']} ({item['object']}), {deep:g} m from the edge: {what}")
    for i, way in roads:
        where = f"ways[{i}]"
        ahead, back, total = way.get("lanesForward"), way.get("lanesBackward"), way.get("lanes")
        if total is not None and (ahead or 0) + (back or 0) > total:
            report.add("error", where, f"lanesForward and lanesBackward make {(ahead or 0) + (back or 0)} lanes, but lanes says {total}")
        if way.get("ring") and way.get("oneway") is False:
            report.add("error", where + ".oneway", "a ring is always one way")
        if way.get("width") and total and way["width"] / total < 2:
            report.add("warning", where + ".width", f"{total} lanes in {way['width']:g} m: a car does not fit")
        speed = way.get("maxspeed")
        if speed and mph and min(speed / (MILE / 1000) % 5, 5 - speed / (MILE / 1000) % 5) > 0.2:
            report.add("warning", where + ".maxspeed", f"signs are in mph in {country}, and {speed:g} km/h is {speed / (MILE / 1000):.1f} mph. The file is in km/h: 20 mph is written 32.19, 30 is 48.28")
        elif speed and speed > 140:
            report.add("warning", where + ".maxspeed", f"{speed:g} km/h is more than any limit in the table")
        for k, one in enumerate(way.get("controls", [])):
            frame = Frame(one["anchor"]["lon"], one["anchor"]["lat"])
            off = min(to_segment((0, 0), frame.local(a), frame.local(b)) for line in lines_of(way["geometry"]) for a, b in zip(line, line[1:]))
            if off > 5:
                report.add("warning", f"{where}.controls[{k}]", f"this {one['kind']} is {off:.0f} m from its road")
    for k, one in enumerate(place.props.get("traffic", {}).get("restrictions", [])):
        for end in ("from", "to"):
            if one[end] not in names:
                near = difflib.get_close_matches(one[end], names, 1)
                report.add("error", f"traffic.restrictions[{k}].{end}", f"no road has the id \"{one[end]}\"" + (f". Did you mean \"{near[0]}\"?" if near else ""))
    if side:
        for ways, points in RoadNet(place).rings():
            clockwise = signed_area(points) > 0  # z goes down: a positive area turns clockwise on a plan
            if clockwise != (side == "left"):
                report.add("warning", f"ways ({ways[0]['id']})", f"this ring turns {'clockwise' if clockwise else 'anticlockwise'}, but one drives on the {side}: its points must follow the traffic")

# ---------------------------------------------------------------- validate

class Report:
    def __init__(self):
        self.lines = []

    def add(self, level, path, text):
        self.lines.append((level, path, text))

    def count(self, level):
        return sum(1 for line in self.lines if line[0] == level)


NEW_IN_02 = {"names", "kind", "authors", "updated", "sameAs", "partOf", "hasPart", "origin", "model", "tiles", "terrain", "areas",
             "ways", "objects", "materials", "viewpoints", "routes", "ambience"}
NEW_IN_03 = {"downloads", "measured", "illustrated"}
NEW_IN_06 = {"qualities"}
NEW_IN_07 = {"ground", "decor", "design"}
NEW_IN_05 = {"versions", "contract", "laneMarkings"}
NEW_IN_04 = {"ref", "class", "ring", "lanesForward", "lanesBackward", "laneWidth", "maxspeed", "maxspeedFrom", "controls"}


def check_ids(place, report):
    """Unique ids and links between things. Returns id -> kind."""
    ids = {}

    def add(item, kind, path):
        name = item.get("id")
        if not isinstance(name, str):
            return
        if name in ids:
            report.add("error", path, f"id \"{name}\" is already used by {ids[name][1]}")
        else:
            ids[name] = (kind, path)

    for key, kind in (("areas", "area"), ("ways", "way"), ("buildings", "building"), ("objects", "object"), ("materials", "material"),
                      ("viewpoints", "viewpoint"), ("routes", "route"), ("gateways", "gateway")):
        for i, item in enumerate(place.items(key)):
            path = f"{key}[{i}]"
            add(item, kind, path)
            if key == "ways":
                for j, stop in enumerate(item.get("stops", [])):
                    add(stop, "stop", f"{path}.stops[{j}]")
            if key != "buildings":
                continue
            for name, sub in (("parts", "part"), ("entrances", "entrance"), ("circulation", "circulation"), ("levels", "level")):
                for j, one in enumerate(item.get(name, [])):
                    add(one, sub, f"{path}.{name}[{j}]")
                    if name == "levels":
                        for inner, deep in (("rooms", "room"), ("openings", "opening"), ("objects", "object")):
                            for k, thing in enumerate(one.get(inner, [])):
                                add(thing, deep, f"{path}.levels[{j}].{inner}[{k}]")
    for i, sound in enumerate(place.props.get("ambience", {}).get("sounds", [])):
        add(sound, "sound", f"ambience.sounds[{i}]")

    def link(name, kinds, path):
        if name not in ids:
            near = difflib.get_close_matches(str(name), [k for k, v in ids.items() if v[0] in kinds], 1, 0.6)
            report.add("error", path, f"no {' or '.join(kinds)} has the id \"{name}\"" + (f". Did you mean \"{near[0]}\"?" if near else ""))
        elif ids[name][0] not in kinds:
            report.add("error", path, f"\"{name}\" is a {ids[name][0]}, not a {' or a '.join(kinds)}")

    for i, building in enumerate(place.items("buildings")):
        path = f"buildings[{i}]"
        own = {level.get("id") for level in building.get("levels", [])}
        for j, entrance in enumerate(building.get("entrances", [])):
            if "level" in entrance:
                link(entrance["level"], ["level"], f"{path}.entrances[{j}].level")
        for j, one in enumerate(building.get("circulation", [])):
            for name in one.get("levels", []):
                link(name, ["level"], f"{path}.circulation[{j}].levels")
                if name in ids and ids[name][0] == "level" and name not in own:
                    report.add("error", f"{path}.circulation[{j}].levels", f"level \"{name}\" is in another building")
        for j, level in enumerate(building.get("levels", [])):
            rooms = {room.get("id") for room in level.get("rooms", [])}
            for k, opening in enumerate(level.get("openings", [])):
                for name in opening.get("between", []):
                    if name != "outside" and name not in rooms and not (name in ids and ids[name][0] == "circulation"):
                        link(name, ["room"], f"{path}.levels[{j}].openings[{k}].between")
            for k, item in enumerate(level.get("objects", [])):
                if "room" in item and item["room"] not in rooms:
                    link(item["room"], ["room"], f"{path}.levels[{j}].objects[{k}].room")
                    if item["room"] in ids and ids[item["room"]][0] == "room":
                        report.add("error", f"{path}.levels[{j}].objects[{k}].room", f"room \"{item['room']}\" is on another level")
    for item, _, _ in place.objects():
        if "like" in item:
            link(item["like"], ["object"], f"object {item.get('id')}.like")
            seen, name = [], item.get("id")
            table = {o.get("id"): o.get("like") for o, _, _ in place.objects()}
            while name and name not in seen:
                seen.append(name)
                name = table.get(name)
            if name:
                report.add("error", f"object {item.get('id')}.like", "copies itself in a circle")
    for i, view in enumerate(place.items("viewpoints")):
        for key in ("building", "level"):
            if key in view:
                link(view[key], [key], f"viewpoints[{i}].{key}")
    for i, route in enumerate(place.items("routes")):
        for name in route.get("stops", []):
            link(name, ["viewpoint", "building", "room", "object", "area", "stop", "gateway"], f"routes[{i}].stops")
    for i, use in enumerate(place.items("uses")):
        if "as" in use:
            link(use["as"], ["building", "object", "area"], f"uses[{i}].as")
    return ids


def check_materials(place, report):
    own = {m.get("id") for m in place.items("materials")}

    def walk(value, path):
        if isinstance(value, dict):
            for key, item in value.items():
                where = f"{path}.{key}" if path else key
                if key in ("material", "floor", "walls", "ceiling") and isinstance(item, str) and item.startswith("#") and item[1:] not in own:
                    report.add("error", where, f"no material has the id \"{item[1:]}\"")
                walk(item, where)
        elif isinstance(value, list):
            for i, item in enumerate(value):
                walk(item, f"{path}[{i}]")
    walk({k: v for k, v in place.props.items() if not k.startswith("x-")}, "")
    for i, item in enumerate(place.items("materials")):
        if "textures" in item and "license" not in item:
            report.add("warning", f"materials[{i}]", "its images have no licence, so nobody can reuse them")


def check_geometry(place, report):
    if not place.data.get("geometry"):
        for i, item in enumerate(place.items("objects")):
            if any(k in item for k in ("anchor", "repeat", "geometry", "at", "line")):
                report.add("warning", f"objects[{i}]", "has a position, in a collection that is nowhere")
        return
    drive = place.props.get("traffic", {}).get("vehicles", [])
    lon, lat = place.origin()
    frame = Frame(lon, lat)
    here = [frame.local(p) for p in positions_of(place.data["geometry"])]
    reach = max(max(abs(v) for p in here for v in p) * 2, {"world": 2e7, "region": 5e5, "city": 6e4, "district": 1e4}.get(place.props["level"], 3e3))

    def shape(geometry, path):
        groups = geometry["coordinates"] if geometry["type"] == "MultiPolygon" else [geometry["coordinates"]] if geometry["type"] == "Polygon" else []
        for group in groups:
            for ring in group:
                if ring[0][:2] != ring[-1][:2]:
                    report.add("error", path, "the outline is not closed: repeat the first point at the end")
                elif crosses_itself([p[:2] for p in ring[:-1]]):
                    report.add("warning", path, "the outline crosses itself")
        for p in positions_of(geometry)[:1]:
            near(p, path)

    def near(position, path):
        x, z = frame.local(position)
        if math.hypot(x, z) <= reach:
            return
        bx, bz = frame.local((position[1], position[0]))
        swapped = " Longitude and latitude look swapped, here or in the geometry of the place." if math.hypot(bx, bz) <= reach else ""
        report.add("warning", path, f"is {math.hypot(x, z) / 1000:.0f} km from the place.{swapped}")

    shape(place.data["geometry"], "geometry")
    for key in ("areas", "ways", "buildings", "objects", "routes", "gateways"):
        for i, item in enumerate(place.items(key)):
            if "geometry" in item:
                shape(item["geometry"], f"{key}[{i}].geometry")
            if "anchor" in item:
                near((item["anchor"]["lon"], item["anchor"]["lat"]), f"{key}[{i}].anchor")
            if key == "objects":
                if "at" in item or "line" in item:
                    report.add("error", f"objects[{i}]", "is outdoors: use anchor or geometry. at and line are for things on a level")
                elif not any(k in item for k in ("anchor", "repeat", "geometry", "count")) and item.get("id") not in drive:
                    report.add("warning", f"objects[{i}]", "has no place: give anchor, repeat or geometry")
                for p in item.get("repeat", [])[:1]:
                    near(p, f"objects[{i}].repeat")
            if key == "buildings" and "geometry" in item:
                rings = [[Frame(item["anchor"]["lon"], item["anchor"]["lat"]).local(p) for p in g[0]] for g in rings_of(item["geometry"])]
                if not any(inside((0, 0), r) or to_ring((0, 0), r) < 2 for r in rings):
                    size = max(math.dist(a, b) for r in rings for a in r for b in r[:1])
                    middle = min(math.hypot(*centroid(r)) for r in rings)
                    if middle > size / 2:
                        report.add("warning", f"buildings[{i}].anchor", f"is {middle:.0f} m from the middle of its outline")


def check_ground(place, report):
    """The shape of the ground, and what stands on it."""
    image = place.props.get("terrain", {}).get("heightmap")
    if image and not re.match(r"^[a-z]+:", image["url"]):
        path = "terrain.heightmap"
        try:
            with open(beside(place, image["url"]), "rb") as handle:
                data = handle.read()
            read_png(data)
        except OSError:
            data = b""  # said by check_files
        except (ValueError, IndexError, struct.error, zlib.error) as error:
            report.add("error", path, f"{image['url']} {error if isinstance(error, ValueError) else 'cannot be read'}")
            return
        if data and data[24] == 8:
            report.add("warning", path, f"{image['url']} has 8 bits: 256 heights only, the ground will look like stairs. Export 16 bits")
        if image["min"] >= image["max"]:
            report.add("error", path, "min must be lower than max")
            return
    if not place.data.get("geometry"):
        return
    frame = Frame(*place.origin())
    try:
        relief = relief_of(place, frame)
    except (OSError, SystemExit, ValueError, KeyError, IndexError, TypeError, struct.error, zlib.error):
        return  # said elsewhere: a missing or a compressed file
    for i, building in enumerate(place.items("buildings")):
        ground = building.get("ground", {})
        if ground.get("depth") and "model" in building:
            real = depth_of(place, {k: v for k, v in building.items() if k != "ground"})
            if real + 0.3 < ground["depth"] and bytes_of(place, building["model"]):
                report.add("warning", f"buildings[{i}].ground", f"says that its walls go down {ground['depth']:g} m, its model goes down {real:.1f} m")
    if not relief:
        return
    far = [frame.local(p) for p in positions_of(place.data["geometry"])]
    if any(not relief.covers(x - math.copysign(min(abs(x) * 0.05, abs(x)), x), z - math.copysign(abs(z) * 0.05, z)) for x, z in far):
        report.add("warning", "terrain", f"covers {relief.wide:.0f} x {relief.deep:.0f} m, less than the place: beyond it, the streets are cut")
    if abs(relief.at(0, 0)) > 3 and "heightmap" in place.props["terrain"]:
        report.add("warning", "origin.altitude", f"says {relief.base:g} m, but the ground is at {relief.at(0, 0) + relief.base:.1f} m there")
    off = []
    for key in ("buildings", "objects"):
        for i, item in enumerate(place.items(key)):
            if "altitude" in item.get("anchor", {}) and item.get("ground", {}).get("fit") != "over":
                x, z = frame.local((item["anchor"]["lon"], item["anchor"]["lat"]))
                if relief.covers(x, z) and abs(relief.at(x, z) + relief.base - item["anchor"]["altitude"]) > 3:
                    off.append(f"{item['id']} ({item['anchor']['altitude']:g} m, ground at {relief.at(x, z) + relief.base:.1f} m)")
            if item.get("ground", {}).get("fit") == "level":
                x, z = frame.local((item["anchor"]["lon"], item["anchor"]["lat"]))
                rings = [[frame.local(p) for p in ring] for ring in footprint(place, item)]
                if rings and relief.covers(x, z):
                    low, high = relief.under(rings)
                    if high - low > 5:
                        report.add("warning", f"{key}[{i}].ground", f"makes the ground flat where it falls {high - low:.0f} m: a cliff around it. Is it not keep?")
    if off:
        report.add("warning", "anchor.altitude", f"{len(off)} do not agree with the ground: {', '.join(off[:4])}{'…' if len(off) > 4 else ''}")


FREEDOM = "https://commons.wikimedia.org/wiki/Commons:Freedom_of_panorama"


def check_facts(place, report):
    """What is only there to fill the scene, and what the author of the real thing may say."""
    year = datetime.date.today().year
    for key in ("areas", "ways", "buildings", "objects"):
        for i, item in enumerate(place.items(key)):
            path = f"{key}[{i}]"
            proof = [k for k in ("sameAs", "measured", "design") if k in item] + [f"basis: {item['basis']}" for _ in "1" if item.get("basis") in ("measured", "official")]
            if item.get("decor") and proof:
                report.add("warning", path + ".decor", f"says that it is only there to fill the scene, but {', '.join(proof)} speaks of a real thing")
            design = item.get("design", {})
            late = [v for v in design.get("by", []) if v.get("died", 0) + 70 >= year and "died" in v]
            if design.get("rights") == "free" and late:
                report.add("warning", path + ".design", f"says free, but {late[0]['name']} died in {late[0]['died']}: in many countries the design is protected for 70 years after")
            if design.get("rights") == "protected" and "model" in item:
                report.add("note", path + ".design", f"its look is protected: may its 3D be shared? It depends on the country. See {FREEDOM}")
    for i, gate in enumerate(place.items("gateways")):
        if len(set(gate.get("to", []))) != len(gate.get("to", [])):
            report.add("warning", f"gateways[{i}].to", "the same address is written twice")


def check_building(building, path, report):
    levels = building.get("levels", [])
    order = sorted(levels, key=lambda v: v["index"])
    for a, b in zip(order, order[1:]):
        if a["index"] == b["index"]:
            report.add("warning", path + ".levels", f"\"{a['id']}\" and \"{b['id']}\" have the same index")
        elif b["y"] <= a["y"]:
            report.add("error", path + ".levels", f"\"{b['id']}\" is above \"{a['id']}\" but its floor is not higher")
        elif "height" in a and a["index"] == int(a["index"]) and b["index"] == a["index"] + 1 and abs(a["y"] + a["height"] - b["y"]) > 0.3:
            report.add("warning", path + ".levels", f"\"{a['id']}\" is {a['height']} m high but the next floor is {b['y'] - a['y']:.2f} m above")
    if levels and "floorsAbove" in building:
        known = len([v for v in levels if v["index"] >= 0 and v["index"] == int(v["index"])])
        if known > building["floorsAbove"]:
            report.add("warning", path + ".floorsAbove", f"says {building['floorsAbove']}, but {known} levels are described")
    if levels and "height" in building and order[-1]["y"] > building["height"]:
        report.add("error", path + ".height", "the top floor is higher than the building")
    shafts = [[tuple(p) for p in c["outline"]] for c in building.get("circulation", []) if c.get("outline")]
    for j, level in enumerate(levels):
        where = f"{path}.levels[{j}]"
        edge = outline_of(building, level)
        rooms = [(r, [tuple(p) for p in r["outline"]], k) for k, r in enumerate(level.get("rooms", [])) if r.get("outline")]
        walls = [(tuple(w["from"]), tuple(w["to"])) for w in level.get("walls", [])]
        edges = [e for _, ring, _ in rooms for e in zip(ring, ring[1:] + ring[:1])] + walls
        edges += [e for ring in shafts for e in zip(ring, ring[1:] + ring[:1])]
        if edge:
            edges += list(zip(edge, edge[1:] + edge[:1]))
        for room, ring, k in rooms:
            spot = f"{where}.rooms[{k}]"
            if abs(signed_area(ring)) < 0.2:
                report.add("warning", spot, f"\"{room['id']}\" is smaller than 0.2 m²")
            if crosses_itself(ring):
                report.add("warning", spot, f"the outline of \"{room['id']}\" crosses itself")
            if edge:
                out = max((to_ring(p, edge) for p in ring if not inside(p, edge)), default=0)
                if out > 0.6:
                    report.add("warning", spot, f"\"{room['id']}\" goes {out:.1f} m out of the level")
            middle = interior_point(ring)
            for other, shape, _ in rooms:
                if other is not room and inside(middle, shape) and abs(signed_area(shape)) >= abs(signed_area(ring)) \
                        and not any(inside(middle, [tuple(p) for p in h]) for h in other.get("holes", [])):
                    report.add("warning", spot, f"\"{room['id']}\" is on top of \"{other['id']}\"")
                    break
        for k, opening in enumerate(level.get("openings", [])):
            if edges:
                gap = min(to_segment(opening["at"], a, b) for a, b in edges)
                if gap > 0.5:
                    report.add("warning", f"{where}.openings[{k}]", f"is {gap:.1f} m from any wall")
        for k, item in enumerate(level.get("objects", [])):
            spot = f"{where}.objects[{k}]"
            if "anchor" in item or "geometry" in item:
                report.add("error", spot, "is indoors: use at, repeat or line")
                continue
            room = next((ring for r, ring, _ in rooms if r["id"] == item.get("room")), None)
            points = [item["at"]] if "at" in item else [p[:2] for p in item.get("repeat", [])]
            if not points and "line" not in item and "count" not in item:
                report.add("warning", spot, f"\"{item['id']}\" has no place: give at, repeat or line")
            far = [p for p in points if (room and not inside(p, room) and to_ring(p, room) > 0.3)
                   or (not room and edge and not inside(p, edge) and to_ring(p, edge) > 0.6)]
            if far:
                report.add("warning", spot, f"\"{item['id']}\" is out of its {'room' if room else 'level'}")


def check_registers(place, report):
    try:
        with open(resource("sources/registers.csv"), encoding="utf-8", newline="") as handle:
            registers = {row["code"]: row for row in csv.DictReader(handle)}
    except SystemExit:
        return

    def numbers(value, path):
        if isinstance(value, dict):
            for key, item in value.items():
                where = f"{path}.{key}" if path else key
                if key == "national":
                    yield from ((where, n, "building") for n in (item if isinstance(item, list) else [item]))
                elif key == "parcels":
                    yield from ((where, n, "parcel") for n in item)
                else:
                    yield from numbers(item, where)
        elif isinstance(value, list):
            for i, item in enumerate(value):
                yield from numbers(item, f"{path}[{i}]")
    for path, number, use in numbers(place.props, ""):
        row = registers.get(number["registry"])
        if not row:
            report.add("warning", path, f"register \"{number['registry']}\" is not in sources/registers.csv")
        elif row["pattern"] and not re.search(row["pattern"], number["id"]):
            report.add("warning", path, f"\"{number['id']}\" is not written like a {number['registry']} number (example: {row['example']})")
        elif use == "building" and row["designates"] == "parcel":
            report.add("error", path, f"{number['registry']} numbers parcels: write it in parcels")
        elif path.startswith("buildings[") and row["designates"] in ("station", "airport") and number.get("relation") != "part":
            report.add("warning", path, f"{number['registry']} numbers a whole {row['designates']}, not this building: put it on the gateway, or add \"relation\": \"part\"")


def check_quays(place, report):
    """Platforms, stops and gates: does what they say hold together?"""
    ways = {w["id"]: w for w in place.items("ways")}
    for key in ("areas", "objects"):
        for i, item in enumerate(place.items(key)):
            quay = item.get("quay")
            if not isinstance(quay, dict):
                continue
            spot = f"{key}[{i}].quay"
            for name in quay.get("along", []):
                if name not in ways:
                    report.add("error", f"{spot}.along", f"no way \"{name}\" in this file")
            if quay.get("height", 0) > 1.5 and quay.get("type") not in ("boatQuay", "ferryLanding", "airlineGate", "telecabinPlatform"):
                report.add("warning", f"{spot}.height", f"{quay['height']:g} m above the rail: the highest we know is 1.25 m. In metres?")
            if quay.get("length") and item.get("geometry"):
                frame = Frame(*next(iter(positions_of(item["geometry"])))[:2])
                points = [frame.local(p) for p in positions_of(item["geometry"])]
                across = max(math.dist(p, q) for p in points for q in points)
                if quay["length"] > across * 1.15 + 5:
                    report.add("warning", f"{spot}.length", f"{quay['length']:g} m, but its outline is {across:.0f} m long: is a part missing?")


UNITS = {"centimetres": 100, "millimetres": 1000, "inches": 39.37, "feet": 3.281}


def every_file(place):
    """Every (path, model, owner, quality): the files of the versions that are not in use too, and the other qualities of each."""
    for path, model, owner in place.models(every=True):
        yield path, model, owner, None
        for name in model.get("qualities", {}):
            yield f"{path}.qualities.{name}", in_quality({"model": model}, name)[0], owner, name


def check_models(place, report):
    seen, weights = [], {}
    for path, model, owner, quality in every_file(place):
        url = model["url"]
        if model in seen:  # the version in use is written twice
            continue
        seen.append(model)
        if model.get("origin") == "place" and "origin" not in place.props:
            report.add("error", path, "says origin: place, but the place has no origin")
        if not model.get("credits") and not quality:
            report.add("warning", path, "has no credits: say who made it")
        if re.match(r"^[a-z]+://", url):
            continue
        file = os.path.normpath(os.path.join(place.folder, urllib.parse.unquote(url)))
        if not (file + os.sep).startswith(place.folder + os.sep):
            report.add("error", path, f"{url} goes out of the folder of the file")
            continue
        if not os.path.exists(file):
            report.add("error", path, f"{url} is not there")
            continue
        try:
            glb = Glb(file)
            box = glb.box(model.get("node"))
            triangles = glb.triangles()
        except (ValueError, KeyError, IndexError, TypeError, struct.error) as error:
            report.add("error", path, f"{url} {error if isinstance(error, ValueError) else 'cannot be read'}")
            continue
        hidden = [e for e in glb.requires if e not in model.get("requires", [])]
        if hidden:
            report.add("error", path, f"{url} cannot be opened without {', '.join(hidden)}: write it in requires, or export without it")
        if "sha256" in model and hashlib.sha256(glb.data).hexdigest() != model["sha256"]:
            report.add("error", path, f"{url} is not the file described: its sha256 differs")
        if "bytes" in model and len(glb.data) != model["bytes"]:
            report.add("warning", path, f"{url} is {len(glb.data)} bytes, not {model['bytes']}")
        if "triangles" in model and "node" not in model and triangles and abs(triangles - model["triangles"]) > 0.02 * triangles:
            report.add("warning", path, f"{url} has {triangles} triangles, not {model['triangles']}")
        if "node" in model and model["node"] not in glb.names:
            report.add("error", path, f"{url} has no node named \"{model['node']}\"")
        if not box:
            report.add("warning", path, f"{url} is empty")
            continue
        size = [box[1][k] - box[0][k] for k in range(3)]
        scale = model.get("adjust", {}).get("scale", 1)
        if "size" in model and any(abs(size[k] * scale - model["size"][k]) > max(0.1, 0.03 * model["size"][k]) for k in range(3)):
            report.add("error" if quality else "warning", path, f"{url} measures {' x '.join(f'{v * scale:.2f}' for v in size)} m, not {' x '.join(map(str, model['size']))}" + (": every quality has the size of the normal one" if quality else ""))
        if quality:
            wrong = lighter(quality, (triangles, len(glb.data)), weights.get(path.rsplit(".qualities.", 1)[0]))
            if wrong:
                report.add("warning", path, f"{url} {wrong}")
        else:
            weights[path] = triangles, len(glb.data)
        if model.get("origin") != "place" and re.match(r"^buildings\[\d+\]\.model$", path):
            building = next(b for b in place.items("buildings") if b.get("id") == owner)
            lift = model.get("adjust", {}).get("offset", [0, 0, 0])[1]
            bottom, top = box[0][1] * scale + lift, box[1][1] * scale + lift
            if bottom > 0.5 + building.get("y", 0):
                report.add("warning", path, f"{url} floats {bottom:.1f} m above the ground")
            if top <= 0:
                report.add("error", path, f"{url} is all under the ground: is +Y up?")
            if "height" in building and top > 0 and not 0.8 < top / building["height"] < 1.25:
                unit = next((name for name, times in UNITS.items() if 0.8 < top / building["height"] / times < 1.25), None)
                report.add("warning", path, f"{url} is {top:.1f} m high, but the building says {building['height']} m" + (f". It looks made in {unit}: adjust.scale {round(1 / UNITS[unit], 4)}" if unit else ""))
            if max(size) * scale < 1 or max(size) * scale > 1000:
                report.add("warning", path, f"{url} is {max(size) * scale:.2f} m wide: is 1 unit = 1 metre?")
            across = max(abs(box[0][0] + box[1][0]), abs(box[0][2] + box[1][2])) / 2 * scale
            if across > max(size[0], size[2]) * scale * 0.5 + 1:
                report.add("warning", path, f"{url} is {across:.0f} m away from its origin")


def check_files(place, report):
    """Pictures, textures, sounds and downloads kept beside the file."""
    def walk(value, path, key=""):
        if isinstance(value, dict):
            for name, item in value.items():
                if not name.startswith("x-") and name != "model":
                    walk(item, f"{path}.{name}" if path else name, name if key != "textures" else "url")
        elif isinstance(value, list):
            for i, item in enumerate(value):
                walk(item, f"{path}[{i}]", key)
        elif key == "url" and isinstance(value, str) and not re.match(r"^[a-z]+:", value):
            file = os.path.normpath(os.path.join(place.folder, urllib.parse.unquote(value)))
            if not (file + os.sep).startswith(place.folder + os.sep):
                report.add("error", path, f"{value} goes out of the folder of the file")
            elif not os.path.exists(file):
                report.add("error", path, f"{value} is not there")
    walk(place.props, "")


def licences(value, inside=False):
    """Every licence written in the file, the ones of the project included."""
    if isinstance(value, dict):
        return {w for k, v in value.items() if not k.startswith("x-") for w in licences(v, inside or k == "license")}
    if isinstance(value, list):
        return {w for v in value for w in licences(v)}
    return {value} if inside and isinstance(value, str) else set()


def check_age(place, report, today=None):
    """Old names, old versions and the working version: said, with the date until which they are read."""
    table, today = load_json(resource("schema/versions.json")), today or datetime.date.today().isoformat()
    version = place.props["places3d"]

    def old(what, until, cure):
        if today <= until:
            report.add("note", "places3d", f"{what}: still read until {until} at least. {cure}")
        else:
            report.add("warning", "places3d", f"{what}: read until {until}, a program may refuse it now. {cure}")
    name = table["names"][0]
    if place.old_name or os.path.basename(str(place.path)) == name["old"] + ".json":
        old(f"\"{name['old']}\" is the old name, it is now \"{name['new']}\"", name["readUntil"], "`upgrade FILE -o places3d.json` writes the new one")
    one = next((v for v in table["versions"] if v["version"] == version), {})
    if one.get("status") == "old":
        old(f"{version} is an old version, the current one is {table['current']}", one["readUntil"], "`upgrade` rewrites it")
    if version == table["next"]:
        report.add("warning", "places3d", f"{version} is the version we are working on: it may change any day. Keep a places3d.json in {table['current']} beside it for everybody else")


def check_openness(place, report):
    text = json.dumps({k: v for k, v in place.props.items()}, ensure_ascii=False)
    if re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}", text):
        report.add("warning", "properties", "an e-mail address is written in the file: a public link is enough")
    if "license" not in place.props:
        report.add("note", "license", "no licence for the project: people can look, not reuse")
    if "image" not in place.props:
        report.add("note", "image", "no picture: the place is listed with its name only")
    if place.props["places3d"] == "0.1":
        used = sorted(NEW_IN_02 & set(place.props))
        if used:
            report.add("warning", "places3d", f"says 0.1 but uses {', '.join(used)}: write \"{VERSION}\"")
    if place.props["places3d"] in ("0.1", "0.2"):
        used = NEW_IN_03 & set(place.props) | {k for b in place.items("buildings") for k in ("measured", "illustrated") if k in b}
        if any(" " in one for one in licences(place.props)):
            used.add("several licences")
        if used:
            report.add("warning", "places3d", f"says {place.props['places3d']} but uses {', '.join(sorted(used))}: write \"{VERSION}\"")
    if place.props["places3d"] in ("0.1", "0.2", "0.3"):
        used = NEW_IN_04 & {k for w in place.items("ways") for k in w} | ({"traffic"} & set(place.props))
        if used:
            report.add("warning", "places3d", f"says {place.props['places3d']} but uses {', '.join(sorted(used))}: write \"{VERSION}\"")
    if place.props["places3d"] in ("0.1", "0.2", "0.3", "0.4"):
        used = {k for t in things(place).values() for k in NEW_IN_05 & set(t)} | {k for _, m, _ in place.models() for k in ("version", "from") if k in m}
        used |= {"copyOf"} & set(place.props) | {"vehicles"} & set(place.props.get("traffic", {}))
        if used:
            report.add("warning", "places3d", f"says {place.props['places3d']} but uses {', '.join(sorted(used))}: write \"{VERSION}\"")
    if place.props["places3d"] in ("0.1", "0.2", "0.3", "0.4", "0.5"):
        used = {k for _, m, _ in place.models(every=True) for k in NEW_IN_06 & set(m)}
        if used:
            report.add("warning", "places3d", f"says {place.props['places3d']} but uses {', '.join(sorted(used))}: write \"{VERSION}\"")
    if place.props["places3d"] in ("0.1", "0.2", "0.3", "0.4", "0.5", "0.6"):
        used = {k for key in ("areas", "ways", "buildings", "objects") for item in place.items(key) for k in NEW_IN_07 & set(item)} | ({"gateways"} & set(place.props))
        if used:
            report.add("warning", "places3d", f"says {place.props['places3d']} but uses {', '.join(sorted(used))}: write \"{VERSION}\"")
    silent = [s["name"] for s in place.props.get("sources", []) if isinstance(s, dict) and "license" not in s]
    for _, model, _ in place.models(every=True):  # the first one named is the maker: the licence of the model says it
        silent += [c["name"] for i, c in enumerate(model.get("credits", [])) if isinstance(c, dict) and "license" not in c and c.get("role") not in ("models", "references") and (i or "role" in c)]
    if silent:
        silent = list(dict.fromkeys(silent))
        report.add("note", "credits", f"no licence written for {', '.join(silent[:5])}{'…' if len(silent) > 5 else ''}: say under which one their data may be used")
    for licence in sorted(licences(place.props)):
        if licence.count("(") != licence.count(")"):
            report.add("error", "license", f"\"{licence}\": a bracket is missing")
    for i, one in enumerate([place.props] + place.items("buildings")):
        spot = f"buildings[{i - 1}]" if i else "measured"
        for first, second in (("measured", "illustrated"), ("measured", "estimated"), ("estimated", "illustrated")):
            both = sorted(set(one.get(first, [])) & set(one.get(second, [])))
            if both:
                report.add("error", spot, f"{', '.join(both)}: both {first} and {second}")
        if one.get("basis") == "estimated" and "height" in one.get("measured", []):
            report.add("warning", spot, "the height is measured, but basis says the sizes are estimated")
    lonely = [b["id"] for b in place.items("buildings") if "sameAs" not in b and "sameAs" not in place.props]
    if lonely:
        report.add("note", "buildings", f"{len(lonely)} without a public number (sameAs), so others cannot tell which building it is: {', '.join(lonely[:5])}{'…' if len(lonely) > 5 else ''}")
    for i, building in enumerate(place.items("buildings")):
        if "model" in building and "detail" not in building:
            report.add("note", f"buildings[{i}]", "say what the model holds: detail")
        if building.get("levels") and building.get("kind") in HOMES and building.get("access", "private") == "private":
            report.add("warning", f"buildings[{i}].levels", "inside of a home: publish it only if the people who live there agreed")


HOMES = {"house", "apartments", "detached_house", "semi_detached_house", "terraced_house", "villa", "bungalow", "farmhouse", "cabin", "houseboat"}


def validate(path):
    report = Report()
    place = Place(path)
    schema = schema_for(place.props.get("places3d") if isinstance(place.props, dict) else None)
    for where, text in schema.check(place.data, schema.root):
        if text == 'needs "license"' and where.endswith("model"):
            text += ": the licence of this 3D file, as an SPDX name such as CC-BY-4.0. The one of the project does not replace it"
        report.add("error", re.sub(r"^properties\.", "", where) or "file", text)
    words = Words()
    for where, name, word in schema.vocabulary(place.data, schema.root):
        if not words.known(name, word):
            near = words.closest(name, word)
            report.add("warning", re.sub(r"^properties\.", "", where),
                       f"\"{word}\" is not in the {name} list" + (f". Close words: {', '.join(near)}" if near else ". It is kept, but other tools will not know it"))
    checks = {"ids and links": check_ids, "materials": check_materials, "positions": check_geometry, "buildings": check_buildings,
              "register numbers": check_registers, "platforms": check_quays, "roads": check_traffic, "3D files": check_models, "versions": check_versions, "other files": check_files, "ground": check_ground, "facts": check_facts, "openness": check_openness, "age": check_age}
    broken, skipped = report.count("error"), []
    for name, check in checks.items():
        try:
            check(place, report)
        except (KeyError, TypeError, ValueError, IndexError, AttributeError, StopIteration, ZeroDivisionError, RecursionError):
            if not broken:
                raise
            skipped.append(name)  # the file has not the right shape yet
    if skipped:
        report.add("note", "file", f"not everything could be checked ({', '.join(skipped)}): repair the errors, then run this again")
    return place, report


def check_buildings(place, report):
    for i, building in enumerate(place.items("buildings")):
        check_building(building, f"buildings[{i}]", report)


def cmd_validate(args):
    failed = False
    results = []
    for path in args.files:
        place, report = validate(path)
        bad = report.count("error") > 0 or (args.strict and report.count("warning") > 0)
        failed |= bad
        if args.json:
            results.append({"file": path, "valid": not report.count("error"), "messages": [dict(zip(("level", "path", "text"), line)) for line in report.lines]})
            continue
        for level in ("error", "warning", "note"):
            for _, where, text in (line for line in report.lines if line[0] == level):
                print(f"  {level.upper():7} {where}: {text}")
        if report.count("error"):
            print(f"NOT VALID  {path}  ({report.count('error')} errors, {report.count('warning')} warnings)")
        else:
            number, name = place.rung()
            print(f"VALID  {path}  (step {number} of 4, {name}; {report.count('warning')} warnings, {report.count('note')} notes)")
    if args.json:
        print(json.dumps(results, ensure_ascii=False, indent=2))
    return 1 if failed else 0


# ---------------------------------------------------------------- read

def credit_text(credit):
    if isinstance(credit, str):
        return credit
    more = ", ".join(v for v in (credit.get("license"), credit.get("url")) if v)
    return credit["name"] + (f" ({more})" if more else "")


def terms(licence):
    """What a licence asks, in short. None when it is not known here."""
    if not licence:
        return "no licence: look, do not reuse"
    names = list(dict.fromkeys(re.findall(r"[A-Za-z0-9.+-]+", re.sub(r" WITH [A-Za-z0-9.+-]+|\b(AND|OR)\b", " ", licence))))
    if len(names) > 1:
        rule = "all of them apply" if " OR " not in licence else "take the one you prefer" if " AND " not in licence else "read how they combine"
        return rule + ": " + "; ".join(f"{name}, {terms(name)}" for name in names)
    if re.match(r"^(CC0-1\.0|Unlicense|0BSD|PDDL-1\.0)$", licence):
        return "free to reuse"
    if licence.startswith("CC-BY"):
        asks = ["keep the credit"]
        if "-NC" in licence:
            asks.append("no commercial use")
        if "-ND" in licence:
            asks.append("do not change it")
        if "-SA" in licence:
            asks.append("same licence for your version")
        return ", ".join(asks)
    if licence.startswith("ODbL"):
        return "keep the credit, same licence for the data or the model you derive from it, and offer that version to those who receive it"
    if re.match(r"^(MIT|Apache-2\.0|BSD-.*|ISC|Zlib|CC-PDDC)$", licence):
        return "keep the credit and the licence text"
    return "read its terms before reusing"


def measured(place, model):
    """The real size of a .glb kept beside the file."""
    if re.match(r"^[a-z]+://", model["url"]):
        return "; online, not measured"
    try:
        box = Glb(os.path.join(place.folder, urllib.parse.unquote(model["url"]))).box(model.get("node"))
    except (OSError, ValueError, KeyError, IndexError, TypeError, struct.error):
        return "; cannot be opened, run validate"
    scale = model.get("adjust", {}).get("scale", 1)
    return "; measures " + " x ".join(f"{(box[1][k] - box[0][k]) * scale:.1f}" for k in range(3)) + " m (x, height, z)" if box else "; empty"


def cmd_read(args):
    place = Place(args.file)
    p = place.props
    if args.json:
        out = {k: p.get(k) for k in ("name", "level", "kind", "country", "period", "url", "repository", "license") if k in p}
        out["buildings"] = [{"id": b["id"], "name": b.get("name"), "kind": b.get("kind"), "sameAs": b.get("sameAs"), "height": b.get("height"),
                             "levels": len(b.get("levels", [])), "model": b.get("model", {}).get("url"), "license": b.get("model", {}).get("license")}
                            for b in place.items("buildings")]
        out["counts"] = {k: len(place.items(k)) for k in ("areas", "ways", "buildings", "objects", "materials", "viewpoints", "routes")}
        print(json.dumps(out, ensure_ascii=False, indent=2))
        return 0
    number, name = place.rung()
    print(f"{p['name']}  ({p['level']}{', ' + p['kind'] if 'kind' in p else ''}{', ' + p['country'] if 'country' in p else ''})")
    if "description" in p:
        print(p["description"])
    where = "Where: {1:.5f}, {0:.5f}".format(*place.origin()) if place.data["geometry"] else "Nowhere: a collection, to take from"
    print(f"{where}   Time shown: {p.get('period', 'not said')}   Format {p['places3d']}, step {number} of 4 ({name})")
    print("See it: " + (p.get("url") or p.get("repository")))
    for one in p.get("downloads", []):
        print(f"To take: {one['url']} ({one['format']}{', ' + one['description'] if 'description' in one else ''}), {one['license']}: {terms(one['license'])}")
    for key in ("measured", "estimated", "illustrated"):
        if key in p:
            print(f"{key.capitalize()}, unless a building says otherwise: {', '.join(p[key])}")
    for key in ("areas", "ways", "buildings", "objects"):
        items = place.items(key)
        if not items:
            continue
        tally = {}
        for item in items:
            word = place.filled(item).get("object") if key == "objects" else item.get("kind", "building")
            tally[word] = tally.get(word, 0) + (len(item["repeat"]) if "repeat" in item else item.get("count", 1))
        ordered = sorted(tally.items(), key=lambda t: -t[1])
        print(f"{key.capitalize()}: " + ", ".join(f"{v} {k}" for k, v in ordered[:14]) + (f" and {len(ordered) - 14} more kinds" if len(ordered) > 14 else ""))
        added = [item["id"] for item in items if item.get("decor")]
        if added:
            print(f"  only there to fill the scene, not facts: {', '.join(added[:8])}{'…' if len(added) > 8 else ''}")
    for gate in place.items("gateways"):
        print(f"Gateway {gate['id']}: " + "; ".join(v for v in (gate.get("name"), " and ".join(gate["by"]), f"lines {', '.join(gate['lines'])}" if gate.get("lines") else "", gate.get("code"), f"leads to {', '.join(gate['to'])}" if gate.get("to") else "leads nowhere yet") if v))
    chosen = place.items("buildings")
    for building in chosen[:args.limit]:
        size = f"{building['height']} m" if "height" in building else ""
        floors = f"{building['floorsAbove']} floors" if "floorsAbove" in building else ""
        model = building.get("model")
        print(f"  {building['id']}: " + "; ".join(v for v in (building.get("name"), building.get("kind"), size, floors, "" if model else "no model to take") if v))
        for key in ("measured", "estimated", "illustrated"):
            if key in building:
                print(f"    {key}: {', '.join(building[key])}")
        if "design" in building:
            one = building["design"]
            print("    design: " + "; ".join(v for v in (", ".join(a["name"] + (f" (died {a['died']})" if "died" in a else "") for a in one.get("by", [])), {"free": "free to show", "protected": "protected: check what the country allows", "unknown": "rights not looked for"}.get(one.get("rights"))) if v))
        for one in building.get("downloads", []):
            print(f"    to take: {one['url']} ({one['format']}), {one['license']}: {terms(one['license'])}")
        for path, one, owner in place.models():
            if owner == building["id"]:
                print(f"    model {one['url']}{', version ' + str(one['version']) if 'version' in one else ''}{also_in(one)}, {one.get('license')}: {terms(one.get('license'))}{measured(place, one)}")
        for one in building.get("circulation", []) if args.rooms else []:
            print(f"    {one['kind']} {one['id']}: levels {', '.join(one['levels'])}")
        for one in building.get("entrances", []) if args.rooms else []:
            print(f"    entrance {one.get('id', '')} {one.get('name', '')}".rstrip() + (f": level {one['level']}" if "level" in one else ""))
        for level in sorted(building.get("levels", []), key=lambda v: -v["index"]):
            rooms = level.get("rooms", [])
            area = sum(abs(signed_area(r["outline"])) - sum(abs(signed_area(h)) for h in r.get("holes", [])) for r in rooms if r.get("outline"))
            things = sum(len(o["repeat"]) if "repeat" in o else o.get("count", 1) for o in level.get("objects", []))
            print(f"    level {level['index']:g} {level.get('name', '')} (id {level['id']}): {len(rooms)} rooms, {area:.0f} m², {things} objects")
            if args.rooms:
                for room in rooms:
                    print(f"      {room['id']}: {room.get('name', '')} [{room['kind']}]" + (f" {abs(signed_area(room['outline'])):.1f} m²" if room.get("outline") else ""))
                for one in level.get("openings", []):
                    print(f"      {one['kind']} at {one['at'][0]:g}, {one['at'][1]:g}: " + (" - ".join(one["between"]) if "between" in one else "rooms not said"))
    if len(chosen) > args.limit:
        print(f"  … and {len(chosen) - args.limit} more buildings (--limit {len(chosen)})")
    for item, _, _ in place.objects():
        model = item.get("model")
        if model:
            print(f"  {item['id']}: {item.get('object', 'like ' + item.get('like', ''))}; model {model['url']}{', version ' + str(model['version']) if 'version' in model else ''}{also_in(model)}, {model.get('license')}: {terms(model.get('license'))}{measured(place, model)}")
    taken = {m["from"]["thing"].partition("#")[0]: 0 for _, m, _ in place.models() if "from" in m}
    for _, model, _ in place.models():
        if "from" in model:
            taken[model["from"]["thing"].partition("#")[0]] += 1
    for address, count in taken.items():
        print(f"Taken from others: {count} models of {address}. Something newer? outdated {args.file}")
    if "copyOf" in p:
        print("Copy of: " + p["copyOf"])
    for use in place.items("uses"):
        print("Taken from others: " + next(use[k] for k in ("building", "object", "area") if k in use) + (" (changed)" if use.get("changed") else ""))
    return 0


def cmd_credits(args):
    place = Place(args.file)
    found = {}
    for _, model, owner in place.models():
        if args.ids and owner not in args.ids:
            continue
        for credit in model.get("credits") or ["author not named"]:
            found.setdefault((credit_text(credit), model.get("license")), []).append(owner or "whole place")
    missing = set(args.ids) - {o for owners in found.values() for o in owners}
    if missing:
        print("No model for: " + ", ".join(sorted(missing)), file=sys.stderr)
    for (text, licence), owners in found.items():
        names = list(dict.fromkeys(owners))
        print(f"{text}  [{licence}: {terms(licence)}]  for {', '.join(names[:6])}{'…' if len(names) > 6 else ''}")
    if not args.ids:
        for source in sources_of(place):
            print("Data of the whole file, to credit when you reuse the file itself: " + credit_text(source))
    return 1 if missing else 0


def cmd_words(args):
    words = Words()
    if args.list and args.list not in words.lists:
        raise SystemExit("Lists: " + ", ".join(words.lists))
    if not args.text:
        for name, entries in words.lists.items():
            if not args.list:
                print(f"{name}: {len(entries)} words")
            elif name == args.list:
                group = None
                for word in entries.values():
                    if word["group"] != group:
                        group = word["group"]
                        print(f"[{group}]")
                    print(f"  {word['key']:24} {word['en']} / {word['fr']}")
        return 0
    found = words.search(args.text, args.list)
    for name, word in found[:30]:
        print(f"{name:10} {word['key']:24} {word['en']} / {word['fr']}")
    if not found:
        near = [(n, k) for n in words.lists if not args.list or n == args.list for k in words.closest(n, args.text.replace(" ", "_"))]
        print("Nothing found." + (" Close: " + ", ".join(f"{k} ({n})" for n, k in near[:8]) if near else ""))
        return 1
    return 0


# ---------------------------------------------------------------- draw

AREA_COLORS = {"water_areas": "#8fc1dd", "natural_ground": "#b9d3a0", "land_use": "#e4e0d8", "grounds": "#dcd8c8"}
AREA_WORDS = {"park": "#bfdcab", "garden": "#bfdcab", "grass": "#c8e0b4", "forest": "#9dc18a", "wood": "#9dc18a", "beach": "#f0e2b6", "sand": "#f0e2b6",
              "swimming_pool": "#7cc4e8", "sports_pitch": "#a5d29a", "square": "#e6dfd3", "pedestrian_area": "#e6dfd3", "car_park": "#d3d3d6",
              "cemetery": "#c4d4bb", "runway": "#5b5d63", "taxiway": "#6d6f73", "apron": "#a9abad", "helipad": "#a9abad", "snow": "#f4f7fa", "vineyard": "#c9d59a", "orchard": "#c3d99c"}
ROOM_COLORS = {"circulation_rooms": "#ece7dc", "home_rooms": "#dfe9f3", "work_rooms": "#dcebdc", "public_rooms": "#f3e3d3", "health_sport_rooms": "#e8def0", "service_rooms": "#dcdcdc"}
WAY_WIDTHS = {"footway": 2, "path": 1.5, "cycle_path": 2.5, "steps": 2, "sidewalk": 2, "pedestrian_street": 6, "crosswalk": 2.5, "corridor": 2, "taxiway": 15}
LINE_COLORS = {"kerb": "#a8a397", "fence": "#6f6a62", "wall": "#6f6a62", "retaining_wall": "#6f6a62", "hedge": "#5f9a4b", "railing": "#6f6a62"}
QUIET = "#8b857a"
INK, GREY, RED = "#2b2a27", "#6b675f", "#c8102e"
SAY = {
    "en": {"data": "Data: ", "stop": "Stop", "give_way": "Give way", "traffic_light": "Traffic light", "crossing": "Crossing", "way": "Direction of travel", "limit": "Speed limit",
           "side": {"right": "Traffic drives on the right", "left": "Traffic drives on the left"}, "map": "Drawn from the map, not measured on site", "ring": "outside diameter", "high": "h", "door": "Door", "window": "Window", "entrance": "Entrance", "contour": "Same altitude: a line every", "gateway": "Way to another place"},
    "fr": {"data": "Données : ", "stop": "Stop", "give_way": "Cédez le passage", "traffic_light": "Feu", "crossing": "Passage piéton", "way": "Sens de circulation", "limit": "Limite de vitesse",
           "side": {"right": "On roule à droite", "left": "On roule à gauche"}, "map": "Tracé d'après la carte, non mesuré sur place", "ring": "diamètre extérieur", "high": "h", "door": "Porte", "window": "Fenêtre", "entrance": "Entrée", "contour": "Courbes de niveau, une ligne tous les", "gateway": "Vers un autre lieu"},
}


def escape(text):
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


class Drawing:
    """A plan in metres, seen from above, with its sizes around it."""

    def __init__(self, box, title, credit, units=None, pixels=1100, notes=()):
        x0, z0, x1, z1 = box
        self.units, self.notes = units or Units(), notes
        self.edge = 34  # room for the sizes, in pixels
        self.k = (pixels - 2 * self.edge) / max(x1 - x0, z1 - z0)
        self.box, self.x0, self.z0 = box, x0 - self.edge / self.k, z0 - self.edge / self.k
        self.w, self.h = (x1 - x0) * self.k + 2 * self.edge, (z1 - z0) * self.k + 2 * self.edge
        self.title, self.credit = title, credit
        self.body, self.over, self.taken, self.legend = [], [], [], []

    def at(self, p):
        return f"{(p[0] - self.x0) * self.k:.1f},{(p[1] - self.z0) * self.k:.1f}"

    def xy(self, p):
        return (p[0] - self.x0) * self.k, (p[1] - self.z0) * self.k

    def shape(self, rings, fill, stroke="#6b675f", width=1.0, title=""):
        path = " ".join("M" + " L".join(self.at(p) for p in ring) + " Z" for ring in rings)
        self.body.append(f'<path d="{path}" fill="{fill}" fill-rule="evenodd" stroke="{stroke}" stroke-width="{width}"><title>{escape(title)}</title></path>')

    def line(self, points, color, metres=None, pixels=1.0, title="", dash="", cap="butt"):
        width = max(metres * self.k, 0.8) if metres else pixels
        tip = f"<title>{escape(title)}</title>" if title else ""
        self.body.append(f'<polyline points="{" ".join(self.at(p) for p in points)}" fill="none" stroke="{color}" stroke-width="{width:.1f}" '
                         f'stroke-linecap="{cap}" stroke-linejoin="round"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}>{tip}</polyline>')

    def dot(self, p, color, metres=0.5, title="", least=1.6):
        x, y = self.at(p).split(",")
        self.body.append(f'<circle cx="{x}" cy="{y}" r="{max(metres * self.k, least):.1f}" fill="{color}" fill-opacity=".8"><title>{escape(title)}</title></circle>')

    def strokes(self, lines, color, metres=None, pixels=1.0, dash="", cap="butt", title=""):
        """Many lines of one look as a single shape: a light file."""
        if not lines:
            return
        path = " ".join("M" + " L".join(self.at(p) for p in line) for line in lines)
        tip = f"<title>{escape(title)}</title>" if title else ""
        width = max(metres * self.k, 0.8) if metres else pixels
        self.body.append(f'<path d="{path}" fill="none" stroke="{color}" stroke-width="{width:.1f}" stroke-linecap="{cap}" stroke-linejoin="round"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}>{tip}</path>')

    def dots(self, points, color, metres=0.5, title="", least=1.6):
        if points:
            path = " ".join(f"M{self.at(p)}h0" for p in points)
            self.body.append(f'<path d="{path}" stroke="{color}" stroke-opacity=".8" stroke-width="{2 * max(metres * self.k, least):.1f}" stroke-linecap="round"><title>{escape(title)}</title></path>')

    def label(self, p, text, room=None, size=11, second="", angle=0, least=6.5):
        """Text, only when it fits in the room given (in metres) and covers no other."""
        longest = max(len(text), len(second) * 0.85)
        if room and longest * size * 0.55 > room * self.k:
            size = room * self.k / (longest * 0.55)
            if size < least:
                return self.label(p, text, room, 11, "", angle, least) if second else False
        x, y = self.xy(p)
        angle = (angle + 90) % 180 - 90  # never upside down
        c, s = math.cos(math.radians(angle)), math.sin(math.radians(angle))
        half, lines = longest * size * 0.28, 2 if second else 1
        if not (self.edge + 2 < x - abs(c) * half and x + abs(c) * half < self.w - self.edge - 2 and self.edge + 2 < y - abs(s) * half - size / 2 and y + abs(s) * half + size / 2 < self.h - self.edge - 2):
            return False
        count = max(2, int(2 * half / size) + 1)
        spots = [(x + c * half * (2 * i / (count - 1) - 1), y + s * half * (2 * i / (count - 1) - 1)) for i in range(count)]
        if any(abs(a - e) < size * 0.45 and abs(b - f) < size * 0.62 * (lines + other) for a, b in spots for e, f, other in self.taken):
            return False
        self.taken += [(a, b, lines) for a, b in spots]
        turned = f' transform="rotate({angle:.1f} {x:.1f} {y:.1f})"' if abs(angle) > 0.5 else ""
        rows = [(text, size, 0 if not second else -size * 0.55, "600" if second else "400")] + ([(second, size * 0.85, size * 0.6, "400")] if second else [])
        for words, tall, down, weight in rows:
            place = f'x="{x:.1f}" y="{y + tall / 3 + down:.1f}" font-size="{tall:.1f}" font-weight="{weight}" text-anchor="middle"{turned}'
            self.over.append(f'<text {place} fill="#fff" stroke="#fff" stroke-width="2.6" stroke-linejoin="round" opacity=".85" aria-hidden="true">{escape(words)}</text><text {place} fill="{INK}">{escape(words)}</text>')
        return True

    def roundel(self, p, text):
        """A speed limit, as on its sign."""
        x, y = self.xy(p)
        if not (self.edge + 10 < x < self.w - self.edge - 10 and self.edge + 10 < y < self.h - self.edge - 10) or any(abs(x - a) < 15 and abs(y - b) < 14 for a, b, _ in self.taken):
            return False
        self.taken += [(x - 6, y, 1), (x + 6, y, 1)]
        self.over.append(self.sign(x, y, text))
        return True

    @staticmethod
    def sign(x, y, text):
        return f'<circle cx="{x:.1f}" cy="{y:.1f}" r="8" fill="#fff" stroke="{RED}" stroke-width="2.4"/><text x="{x:.1f}" y="{y + 3.1:.1f}" font-size="8.6" font-weight="700" text-anchor="middle" fill="{INK}">{text}</text>'

    def measure(self, a, b, text, away=0, inside=False):
        """A size line between two points, moved aside by some pixels, with its text."""
        (x1, y1), (x2, y2) = self.xy(a), self.xy(b)
        size = math.hypot(x2 - x1, y2 - y1)
        if size < 12:
            return
        nx, ny = -(y2 - y1) / size * away, (x2 - x1) / size * away
        x1, y1, x2, y2 = x1 + nx, y1 + ny, x2 + nx, y2 + ny
        ux, uy = (x2 - x1) / size * 4, (y2 - y1) / size * 4
        ticks = "".join(f"M{x - uy:.1f},{y + ux:.1f} L{x + uy:.1f},{y - ux:.1f} " for x, y in ((x1, y1), (x2, y2)))
        angle = (math.degrees(math.atan2(y2 - y1, x2 - x1)) + 90) % 180 - 90
        x, y = (x1 + x2) / 2, (y1 + y2) / 2
        self.over.append(f'<path d="M{x1:.1f},{y1:.1f} L{x2:.1f},{y2:.1f} {ticks}" fill="none" stroke="{INK}" stroke-width="1"/>'
                         f'<g transform="translate({x:.1f} {y:.1f}) rotate({angle:.1f})"><rect x="{-len(text) * 3.4 - 5:.1f}" y="-8" width="{len(text) * 6.8 + 10:.1f}" height="16" fill="#fff"/>'
                         f'<text y="4" font-size="12" font-weight="600" text-anchor="middle" fill="{INK}">{escape(text)}</text></g>')

    def frame(self):
        """Width and depth of the whole drawing."""
        x0, z0, x1, z1 = self.box
        self.measure((x0, z0), (x1, z0), self.units.length(x1 - x0), -17)
        self.measure((x0, z1), (x0, z0), self.units.length(z1 - z0), -17)

    def svg(self, north=0):
        metric = self.units.system != "imperial"
        scales = [(s, self.units.one(s, False)) for s in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 1e9)]
        feet = [(s * FOOT, self.units.one(s * FOOT, True)) for s in (2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000)] + [(s * MILE, f"{s} mi") for s in (1, 2, 5, 1e6)]
        y, bars = self.h + 24, []
        both = [scales] * metric + [feet] * (self.units.system != "metric")
        for n, options in enumerate(both):
            step, text = next(o for o in options if o[0] * self.k > 60)
            reach = 20 + step * self.k + len(text) * 7
            bars.append(f'<path d="M14,{y + n * 18 - 7:.0f} v7 h{step * self.k:.0f} v-7" fill="none" stroke="{INK}"/><text x="{20 + step * self.k:.0f}" y="{y + n * 18:.0f}" font-size="12" fill="{INK}">{escape(text)}</text>')
        middle, lines = self.w / 2, []
        words = [(self.title, 14, INK, 600)] + [(t, 10.5, GREY, 400) for t in (*self.notes, self.credit) if t]
        under = 18 * len(bars) if reach > middle - max(len(t) * size * 0.29 for t, size, _, _ in words) else 0  # a narrow page: the title goes under the scale
        for text, size, color, weight in words:
            lines.append(f'<text x="{middle:.0f}" y="{self.h + 18 + under + 15 * len(lines):.0f}" font-size="{size}" font-weight="{weight}" text-anchor="middle" fill="{color}">{escape(text)}</text>')
        foot = max(34 + 18 * (len(bars) - 1), 12 + under + 15 * len(lines)) + 6
        x, row, items = 14, 0, []
        for mark, text in self.legend:
            wide = 40 + len(text) * 6.1
            if x + wide > self.w - 10:
                x, row = 14, row + 1
            items.append(f'<g transform="translate({x:.0f} {self.h + foot + 14 + row * 20:.0f})">{mark}<text x="30" y="4" font-size="11" fill="{INK}">{escape(text)}</text></g>')
            x += wide
        tall = self.h + foot + (26 + row * 20 if items else 0)
        arrow = f'<g transform="translate({self.w - 24:.0f},{self.h + 22:.0f}) rotate({north:.1f})"><path d="M0,-14 L6,8 L0,3 L-6,8 Z" fill="{INK}"/></g><text x="{self.w - 46:.0f}" y="{self.h + 26:.0f}" font-size="12" fill="{INK}">N</text>'
        clip = f'<clipPath id="map"><rect x="{self.edge}" y="{self.edge}" width="{self.w - 2 * self.edge:.1f}" height="{self.h - 2 * self.edge:.1f}"/></clipPath>'
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w:.0f} {tall:.0f}" font-family="system-ui, sans-serif">'
                f'<title>{escape(self.title)}</title>{clip}<rect width="100%" height="100%" fill="#fff"/><rect x="{self.edge}" y="{self.edge}" width="{self.w - 2 * self.edge:.1f}" height="{self.h - 2 * self.edge:.1f}" fill="#f6f4ef"/>\n'
                '<g clip-path="url(#map)">\n' + "\n".join(self.body) + "\n</g>\n" + "\n".join(self.over) + "\n" + "".join(bars + lines) + arrow + "".join(items) + "</svg>\n")


def sources_of(place):
    """Where the information comes from, the shape of the ground included."""
    ground, out = place.props.get("terrain", {}), list(place.props.get("sources", []))
    for one in ground.get("heightmap", {}).get("credits") or ([ground["source"]] if "heightmap" in ground and "source" in ground else []):
        if (one if isinstance(one, str) else one["name"]) not in [v if isinstance(v, str) else v["name"] for v in out]:
            out.append(one)
    return out


def credit_line(place, start="Data: "):
    names = [s if isinstance(s, str) else s["name"] + (f" ({s['license']})" if "license" in s else "") for s in sources_of(place)]
    return start + ", ".join(names) if names else ""


def title_of(item, lang):
    return item.get("names", {}).get(lang) or item.get("name")


def draw_roads(out, place, net, lang):
    """Roads at their real width, coloured by class, with lanes, directions, stops, lights and crossings."""
    rules, say = net.rules, SAY[lang]
    rank = lambda p: (p["way"].get("layer", 0), -rules.classes[rules.class_of(p["way"])]["rank"])
    shown = sorted((p for p in net.pieces if not p["way"].get("tunnel")), key=rank)
    for layer in sorted({p["way"].get("layer", 0) for p in shown}):
        level = [p for p in shown if p["way"].get("layer", 0) == layer]
        for piece in level:
            out.line(piece["points"], "#9c9483", piece["width"] + 1.6 / out.k, cap="round")
        for piece in level:
            one = rules.classes[rules.class_of(piece["way"])]
            speed = f", {out.units.speed(piece['speed'])}" if piece["speed"] else ""
            out.line(piece["points"], one["color"], piece["width"], cap="round",
                     title=f"{title_of(piece['way'], lang) or piece['way']['id']}: {one[lang].lower()}, {out.units.length(piece['width'])}{speed}")
    near = out.k * 3 > 4.5  # a lane is wide enough on the page to be drawn
    look = net.rules.painted(net.place)
    middles, dashes, stripes, arrows = [], [], [], []
    for piece in shown:
        inner = cut_line(piece["points"], piece["gapFrom"], piece["length"] - piece["gapTo"])
        if len(inner) < 2 or long(inner) < 4 or not near:
            continue
        edge = piece["lane"] * (piece["ahead"] + piece["back"]) / 2
        for i in range(1, piece["ahead"] + piece["back"]):
            middle = i == piece["ahead"]
            if net.rules.center(piece, look) == "none" if middle else not piece["way"].get("laneMarkings", True):
                continue
            (middles if middle else dashes).append(aside(inner, (edge - i * piece["lane"]) * net.hand))
    marks = []
    for control in net.controls:
        piece, one = control["piece"], control["one"]
        if piece["way"].get("tunnel"):
            continue
        spot, (dx, dz) = along(piece["points"], control["at"])
        half = piece["width"] / 2
        if one["kind"] == "crossing":
            if one.get("marked", True):
                for i in range(int(piece["width"] / 1.1)):
                    s = -half + 0.6 + i * 1.1
                    a, b = (spot[0] - dz * s - dx * 1.5, spot[1] + dx * s - dz * 1.5), (spot[0] - dz * s + dx * 1.5, spot[1] + dx * s + dz * 1.5)
                    stripes.append([a, b])
            continue
        marks.append((control, spot, (dx, dz)))
    out.strokes(dashes, "#b3a88f", pixels=0.7, dash="4 4")
    out.strokes(middles, "#8d8065", pixels=1.1)
    out.strokes(stripes, "#fff", 0.95)
    out.strokes(stripes, "#55524b", 0.45, title=say["crossing"])
    for control, spot, (dx, dz) in marks:
        piece, one = control["piece"], control["one"]
        lanes = [v for v in piece["lanes"] if not v["reserved"] and one.get("direction", "both") in ("both", "forward" if v["forward"] else "backward")]
        for lane in lanes:
            at, (ux, uz) = along(lane["line"], where_on(lane["line"], control["spot"])[0])
            h = piece["lane"] / 2
            color = {"stop": RED, "give_way": "#e07b00", "traffic_light": "#1f1e1b"}.get(one["kind"], GREY)
            out.line([(at[0] - uz * h, at[1] + ux * h), (at[0] + uz * h, at[1] - ux * h)], color, pixels=2.6 if one["kind"] == "stop" else 2, dash="3 2" if one["kind"] == "give_way" else "")
            if lane["index"] == 1 and one["kind"] in ("traffic_light", "stop", "give_way"):
                side = net.hand * (h + 1.6)
                x, y = out.xy((at[0] - uz * side, at[1] + ux * side))
                if out.edge < x < out.w - out.edge and out.edge < y < out.h - out.edge:
                    out.over.append(f'<g transform="translate({x:.1f} {y:.1f})">{MARKS[one["kind"]]}</g>')
    for lane in net.lanes:
        piece = lane["piece"]
        size = long(lane["line"])
        if piece["way"].get("tunnel") or lane["reserved"] or size < 9 or not near or piece["single"] and not piece["oneway"]:
            continue
        step = 34
        for i in range(max(1, int(size / step))):
            (x, z), (ux, uz) = along(lane["line"], size * (i + 0.5) / max(1, int(size / step)))
            tip, tail = (x + ux * 2.2, z + uz * 2.2), (x - ux * 2, z - uz * 2)
            wing = [(tip[0] - ux * 2 - uz * s * 1.1, tip[1] - uz * 2 + ux * s * 1.1) for s in (-1, 1)]
            arrows += [[tail, tip], [wing[0], tip, wing[1]]]
    out.strokes(arrows, "#4a463d", pixels=1, title=say["way"])
    limits = {}
    for piece in sorted(shown, key=lambda p: -p["length"]):
        if piece["speed"] and piece["speedFrom"] == "sign" and piece["way"].get("name") and rules.class_of(piece["way"]) not in ("service", "track"):
            limits.setdefault((piece["way"].get("name"), piece["speed"]), piece)
    for (name, speed), piece in limits.items():
        for share in (0.5, 0.3, 0.7, 0.15, 0.85):
            if out.roundel(along(piece["points"], piece["length"] * share)[0], out.units.number(round(speed / 1.609344) if out.units.sign == "mph" else round(speed))):
                break
    used = {rules.class_of(p["way"]) for p in shown}
    out.legend += [(f'<path d="M0,0 h24" stroke="#9c9483" stroke-width="9"/><path d="M0,0 h24" stroke="{c["color"]}" stroke-width="7"/>', c[lang]) for c in rules.data["classes"] if c["key"] in used]
    out.legend.append(('<path d="M2,0 H22 M16,-4 L22,0 L16,4" fill="none" stroke="#4a463d" stroke-width="1.4"/>', say["way"]))
    kinds = {c["one"]["kind"] for c in net.controls}
    out.legend += [(f'<g transform="translate(12 0)">{MARKS[k]}</g>', say[k]) for k in ("traffic_light", "stop", "give_way", "crossing") if k in kinds]
    if limits:
        out.legend.append((Drawing.sign(12, 0, out.units.number(round(max(limits, key=lambda k: k[1])[1] / (1.609344 if out.units.sign == "mph" else 1)))), f"{say['limit']} ({out.units.sign})"))


MARKS = {
    "traffic_light": '<rect x="-3" y="-7" width="6" height="14" rx="1.5" fill="#1f1e1b"/><circle cy="-4" r="1.7" fill="#e5383b"/><circle r="1.7" fill="#f5b301"/><circle cy="4" r="1.7" fill="#2fb344"/>',
    "stop": f'<path d="M-3,-7 h6 l4,4 v6 l-4,4 h-6 l-4,-4 v-6 Z" fill="{RED}" stroke="#fff"/><path d="M-4,0 h8" stroke="#fff" stroke-width="2"/>',
    "give_way": f'<path d="M-7,-6 h14 l-7,12 Z" fill="#fff" stroke="{RED}" stroke-width="2"/>',
    "crossing": '<rect x="-11" y="-6" width="22" height="12" fill="#fff"/><path d="M-9,-6 v12 M-4.5,-6 v12 M0,-6 v12 M4.5,-6 v12 M9,-6 v12" stroke="#55524b" stroke-width="2.2"/>',
}


def frame_box(place, frame):
    """What the drawing shows: the outline of the place, or everything in it."""
    local = lambda ps: [frame.local(p) for p in ps]
    own = local(positions_of(place.data["geometry"]))
    if len(own) > 2:
        every = own
    else:
        every = []
        for key in ("areas", "ways", "buildings", "objects"):
            for item in place.items(key):
                spots = local(item.get("repeat", []))
                if "geometry" in item and key != "areas":
                    every += local(positions_of(item["geometry"]))
                elif "anchor" in item:
                    spots.append(frame.local((item["anchor"]["lon"], item["anchor"]["lat"])))
                half = max(place.filled(item).get("size", [1, 1, 1])) / 2 if key == "objects" else 0  # room for the thing around its point
                every += [(x + s * half, z + s * half) for x, z in spots for s in (-1, 1)]
        if not every:
            every = [p for a in place.items("areas") for p in local(positions_of(a["geometry"]))] or own
    if len(every) == 1:
        every = [(every[0][0] - 50, every[0][1] - 50), (every[0][0] + 50, every[0][1] + 50)]
    return min(p[0] for p in every), min(p[1] for p in every), max(p[0] for p in every), max(p[1] for p in every)


def draw_place(place, units=None, lang="en"):
    words, say = Words(), SAY[lang]
    net = RoadNet(place)
    units = Units(units, lang, net.rules.unit(place))
    frame = net.frame
    local = lambda ps: [frame.local(p) for p in ps]
    measured = "outline" in place.props.get("measured", [])
    notes = [t for t in (say["side"][net.said] if net.said and net.ways else "", "" if measured or not place.items("buildings") + net.ways else say["map"]) if t]
    out = Drawing(frame_box(place, frame), title_of(place.props, lang), credit_line(place, say["data"]), units, notes=[" · ".join(notes)] if notes else ())
    word = lambda name, key: words.lists[name].get(key, {}).get(lang, key)
    sized = lambda item: -sum(abs(signed_area(local(g[0]))) for g in rings_of(item["geometry"]))
    for item in sorted(place.items("areas"), key=sized):
        kind = item["kind"]
        color = item.get("color") or AREA_WORDS.get(kind) or AREA_COLORS.get(words.lists["area"].get(kind, {}).get("group"), "#e4e0d8")
        for group in rings_of(item["geometry"]):
            out.shape([local(r) for r in group], color, "#a8a397", 0.6, title_of(item, lang) or word("area", kind))
    group_of = lambda item: words.lists["way"].get(item["kind"], {}).get("group")
    others = [w for w in sorted(place.items("ways"), key=lambda w: w.get("layer", 0)) if w not in net.ways and not w.get("tunnel")]
    for edge in (True, False):
        for item in others:
            group, name = group_of(item), title_of(item, lang) or word("way", item["kind"])
            width = item.get("width", WAY_WIDTHS.get(item["kind"], 4 if group == "water_ways" else 2))
            for line in lines_of(item["geometry"]):
                points = local(line)
                if group == "rails":
                    if not edge:
                        out.line(points, item.get("color", "#77736b"), pixels=1.6, title=name, dash="6 3")
                elif group == "water_ways":
                    if edge:
                        out.line(points, "#8fc1dd", width, title=name)
                elif item["kind"] != "crosswalk":
                    out.line(points, "#cdc5b4" if edge else "#f3ebdc" if group == "paths" else "#efe7da", width + (0.8 if edge else 0), title=name)
    if net.ways:
        draw_roads(out, place, net, lang)
    relief, heights = ground_of(place, frame), []
    if relief:
        rise = max(relief.heights) - min(relief.heights)
        step = next((v for v in (1, 2, 5, 10, 20, 50, 100, 200) if rise / v <= 16), 500)
        for altitude, points in relief.contours(step) if rise > 2 else ():
            out.line(points, "#a9713f", pixels=1.5 if altitude % (5 * step) == 0 else 0.8, title=units.length(altitude))
            heights.append((altitude, points))
        if heights:
            out.notes = [" · ".join([*out.notes, f"{say['contour']} {units.length(step)}"])]
    tags = []
    for item in place.items("buildings"):
        color = item.get("facade", {}).get("color", "#c9b7a3")
        groups = [[local(r) for r in g] for g in rings_of(item["geometry"])] if "geometry" in item else []
        for rings in groups:
            out.shape(rings, color, "#7d6e5e", 0.8, title_of(item, lang) or item["id"])
        spot = frame.local((item["anchor"]["lon"], item["anchor"]["lat"]))
        if not groups:
            out.dot(spot, "#a0522d", 4, title_of(item, lang) or item["id"])
        if "name" in item:
            big = max(groups, key=lambda g: abs(signed_area(g[0])))[0] if groups else None
            size = ""
            if big:
                width, depth, _ = box_of(big)
                size = units.size(width, depth) + (f" · {say['high']} {units.length(item['height'])}" if "height" in item else "")
            tags.append((abs(signed_area(big)) if big else 0, title_of(item, lang), interior_point(big) if big else (spot[0], spot[1] - 6), box_of(big)[0] * 1.15 if big else None, size))
    for raw in place.items("objects"):
        item = place.filled(raw)
        kind = item.get("object", "")
        group = words.lists["object"].get(kind, {}).get("group")
        green, name = group == "nature", title_of(item, lang) or word("object", kind)
        color = "#5f9a4b" if green else "#8a5a3c" if group in ("landmarks", "art") or kind in ("statue", "sculpture", "fountain", "memorial", "obelisk", "tomb") else LINE_COLORS.get(kind, QUIET)
        points = [frame.local(p) for p in item.get("repeat", [])]
        if "anchor" in item:
            points.append(frame.local((item["anchor"]["lon"], item["anchor"]["lat"])))
        if "geometry" in item:
            if item["geometry"]["type"] == "MultiPoint":
                points += local(item["geometry"]["coordinates"])
            for line in lines_of(item["geometry"]):
                out.line(local(line), color, 1.2 if kind == "hedge" else 0.3, title=name)
            for rings in rings_of(item["geometry"]):
                out.shape([local(r) for r in rings], "#d9cfc0", color, 0.8, name)
        plan = item.get("size")
        boxed = plan and not green and min(plan[0], plan[2]) > 0.2
        if not boxed:
            out.dots(points, color, 2.2 if kind == "tree" else 0.35, name, 1.6 if green else 1.2)
        for p in points if boxed else ():
            corners = [turn((sx * plan[0] / 2, sz * plan[2] / 2), item.get("heading", 0)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            out.shape([[(p[0] + c[0], p[1] + c[1]) for c in corners]], item.get("color", color), color, 0.8, name)
    for item in place.items("routes"):
        if "geometry" in item:
            out.line(local(item["geometry"]["coordinates"]), "#d0305a", pixels=2.4, title=item.get("name", "route"), dash="8 4")
    for item in place.items("viewpoints"):
        if "anchor" in item:
            out.dot(frame.local((item["anchor"]["lon"], item["anchor"]["lat"])), "#d0305a", 1, item.get("name", "viewpoint"))
    for _, name, spot, room, size in sorted(tags, key=lambda t: -t[0]):
        out.label(spot, name, room, 11, size)
    across = {}
    for ways, ring in net.rings():
        across[ways[0].get("name")] = net.across(ways, ring)[0]
    named = {}
    widths = {p["way"]["id"]: p["width"] for p in net.pieces}
    for item in place.items("ways"):
        if "name" in item and not item.get("tunnel") and group_of(item) != "rails":
            named.setdefault(title_of(item, lang), []).extend((long(local(line)), widths.get(item["id"]), local(line), item) for line in lines_of(item["geometry"]) if long(clean(local(line))) > 1)
    rank = lambda item: net.rules.classes[net.rules.class_of(item)]["rank"] if net.rules.class_of(item) else 10
    for name, options in sorted(((n, o) for n, o in named.items() if o), key=lambda n: (min(rank(o[3]) for o in n[1]), -max(o[0] for o in n[1]))):
        placed, best = False, min(rank(o[3]) for o in options)
        for size, width, points, item in sorted((o for o in options if rank(o[3]) == best), key=lambda o: -o[0])[:6]:
            text = f"{name} · {units.length(width)}" if width else name
            if item.get("name") in across:
                text += f" · Ø {units.length(across[item['name']])}"
            for share in (0.5, 0.35, 0.65, 0.2, 0.8):
                for words_ in (text, name):
                    p, (dx, dz) = along(points, size * share)
                    placed = placed or out.label(p, words_, None if item.get("ring") else size * 1.15, 10, angle=math.degrees(math.atan2(dz, dx)))
            if placed:
                break
    for item in place.items("areas"):
        if "name" in item and item["kind"] != "road":  # a roadway has the name of its road
            ring = local(max((g[0] for g in rings_of(item["geometry"])), key=lambda r: abs(signed_area(r))))
            width, depth, _ = box_of(ring)
            out.label(interior_point(ring), title_of(item, lang), max(p[0] for p in ring) - min(p[0] for p in ring), 11, units.size(width, depth))
    for altitude, points in sorted(heights, key=lambda h: -long(h[1])):  # an altitude on the longest lines, where there is room
        for share in (0.5, 0.3, 0.7, 0.15, 0.85) if long(points) > 60 else ():
            p, (dx, dz) = along(points, long(points) * share)
            if out.label(p, units.length(altitude), None, 9, angle=math.degrees(math.atan2(dz, dx))):
                break
    for gate in place.items("gateways"):
        spot = frame.local((gate["anchor"]["lon"], gate["anchor"]["lat"]))
        out.dot(spot, "#1f5fbf", 2, title_of(gate, lang) or gate["id"], 5)
        out.label((spot[0], spot[1] - 9 / out.k), title_of(gate, lang) or gate["id"], None, 10)
    if place.items("gateways"):
        out.legend.append(('<circle cx="12" r="5" fill="#1f5fbf" fill-opacity=".8"/>', say["gateway"]))
    out.frame()
    return out.svg()


def find_level(place, name):
    options = [(b, v) for b in place.items("buildings") for v in b.get("levels", [])]
    for building, level in options:
        if name in (level["id"], f"{building['id']}/{level['id']}"):
            return building, level
    same = [(b, v) for b, v in options if name == format(v["index"], "g")]
    if len(same) == 1:  # its number is enough when only one building has levels
        return same[0]
    raise SystemExit(f"No level \"{name}\". Levels: " + (", ".join(v["id"] for _, v in options) or "none in this file"))


def draw_level(place, name, units=None, lang="en", north_up=False):
    """The plan of one level, turned so that its walls are straight on the page, with the size of each room."""
    words, say = Words(), SAY[lang]
    building, level = find_level(place, name)
    units = Units(units, lang)
    edge = outline_of(building, level)
    rooms = [r for r in level.get("rooms", []) if r.get("outline")]
    shapes = ([edge] if edge else []) + [r["outline"] for r in rooms]
    if not shapes:
        raise SystemExit(f"Level \"{name}\" has no outline and no room with an outline")
    angle = 0 if north_up else main_angle([r["outline"] for r in rooms] or shapes)
    put = lambda p: turn(p, -angle)
    around = lambda: (lambda ps: (min(p[0] for p in ps), min(p[1] for p in ps), max(p[0] for p in ps), max(p[1] for p in ps)))([put(p) for ring in shapes for p in ring])
    box = around()
    if not north_up and box[3] - box[1] > 1.25 * (box[2] - box[0]):  # a long building lies along the page
        angle -= 90
        box = around()
    said = title_of(level, lang) or ("niveau " if lang == "fr" else "level ") + format(level["index"], "g")
    surveyed = "interior" in building.get("measured", place.props.get("measured", []))
    out = Drawing(box, f"{title_of(building, lang) or building['id']}, {said}", credit_line(place, say["data"]), units, notes=() if surveyed else (say["map"],))
    word = lambda key: words.lists["room"].get(key, {}).get(lang, key.replace("_", " "))
    if edge:
        out.shape([[put(p) for p in r] for r in [edge] + level.get("holes", [])], "#fbfaf7", INK, 2.4, said)
    for room in sorted(rooms, key=lambda r: -abs(signed_area(r["outline"]))):
        group = words.lists["room"].get(room["kind"], {}).get("group")
        out.shape([[put(p) for p in r] for r in [room["outline"]] + room.get("holes", [])], ROOM_COLORS.get(group, "#eee"), "#4a4741", 1.4, title_of(room, lang) or word(room["kind"]))
    for one in building.get("circulation", []):
        if level["id"] not in one["levels"] or not one.get("outline"):
            continue
        ring = [put(p) for p in one["outline"]]
        out.shape([ring], "#d9d2c3", "#4a4741", 1.2, one.get("name", one["kind"]))
        if len(ring) == 4 and one["kind"] in ("stair", "escalator"):
            a, b, c, d = ring if math.dist(ring[0], ring[1]) >= math.dist(ring[1], ring[2]) else ring[1:] + ring[:1]
            steps = max(3, int(math.dist(a, b) / 0.3))
            for i in range(1, steps):
                t = i / steps
                out.line([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t), (d[0] + (c[0] - d[0]) * t, d[1] + (c[1] - d[1]) * t)], "#8b8578", pixels=0.7)
        elif one["kind"] == "elevator" and len(ring) >= 4:
            out.line([ring[0], ring[2]], "#8b8578", pixels=0.8)
            out.line([ring[1], ring[3]], "#8b8578", pixels=0.8)
    for wall in level.get("walls", []):
        color = "#5aa0c8" if wall.get("kind") == "glazing" else INK
        out.line([put(wall["from"]), put(wall["to"])], color, wall.get("thickness", 0.1), title=wall.get("kind", "wall"))
    edges = [e for r in rooms for e in zip(r["outline"], r["outline"][1:] + r["outline"][:1])] + [(w["from"], w["to"]) for w in level.get("walls", [])]
    edges += list(zip(edge, edge[1:] + edge[:1])) if edge else []
    for opening in level.get("openings", []):
        a, b = min(edges, key=lambda e: to_segment(opening["at"], *e)) if edges else ((0, 0), (1, 0))
        size = math.dist(a, b) or 1
        half = opening.get("width", 0.9) / 2
        dx, dz = (b[0] - a[0]) / size * half, (b[1] - a[1]) / size * half
        x, z = opening["at"]
        window = words.lists["opening"].get(opening["kind"], {}).get("group") == "windows"
        out.line([put((x - dx, z - dz)), put((x + dx, z + dz))], "#5aa0c8" if window else "#e0873c", 0.22, title=opening["kind"])
    for raw in level.get("objects", []):
        item = place.filled(raw)
        size = item.get("size", [0.5, 1, 0.5])
        for p in ([list(item["at"]) + [item.get("heading", 0)]] if "at" in item else item.get("repeat", [])):
            corners = [turn((sx * size[0] / 2, sz * size[2] / 2), p[2] if len(p) > 2 else item.get("heading", 0)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            out.shape([[put((p[0] + c[0], p[1] + c[1])) for c in corners]], item.get("color", "#b98d6a"), "#6b4c33", 0.6, item.get("name", item.get("object", "")))
        if "line" in item:
            out.line([put(p) for p in item["line"]], "#b98d6a", max(size[2], 0.1), title=item.get("name", item.get("object", "")))
    for room in sorted(rooms, key=lambda r: -abs(signed_area(r["outline"]))):
        ring = [put(p) for p in room["outline"]]
        width, depth, _ = box_of(ring)
        flat = abs(signed_area(ring)) - sum(abs(signed_area(h)) for h in room.get("holes", []))
        text = title_of(room, lang) or room.get("number") or word(room["kind"])
        wide = max(p[0] for p in ring) - min(p[0] for p in ring)
        long_way = max(p[1] for p in ring) - min(p[1] for p in ring)
        size = units.size(width, depth) + (f" · {units.area(flat)}" if units.system != "both" else "")
        upright = long_way > 2.2 * wide
        out.label(interior_point(ring), text, (long_way if upright else wide) * 0.95, 11, size, -90 if upright else 0)
    for entrance in building.get("entrances", []):
        if entrance.get("level") == level["id"]:
            out.dot(put(entrance["at"]), "#d0305a", 0.35, entrance.get("name", "entrance"))
    kinds = {words.lists["opening"].get(o["kind"], {}).get("group") == "windows" for o in level.get("openings", [])}
    out.legend += [(f'<path d="M4,0 h16" stroke="{color}" stroke-width="5"/>', say[key]) for key, color, there in (("door", "#e0873c", False in kinds), ("window", "#5aa0c8", True in kinds)) if there]
    if any(e.get("level") == level["id"] for e in building.get("entrances", [])):
        out.legend.append(('<circle cx="12" r="5" fill="#d0305a" fill-opacity=".8"/>', say["entrance"]))
    out.frame()
    return out.svg(building.get("heading", 0) * -1 - angle)


def facts_only(place):
    """Take away what only fills the scene: neither a map nor a figure may show it as true."""
    for key in ("areas", "ways", "buildings", "objects"):
        if key in place.props:
            place.props[key] = [item for item in place.items(key) if not item.get("decor")]


def cmd_draw(args):
    place = Place(args.file)
    facts_only(place)
    save(args.output, draw_level(place, args.level, args.units, args.lang, args.north_up) if args.level else draw_place(place, args.units, args.lang))
    return 0


# ---------------------------------------------------------------- measure

def cmd_measure(args):
    """The state of the place in figures, for people: sizes of the roads, the buildings, the grounds and the rooms."""
    place, words, lang = Place(args.file), Words(), args.lang
    facts_only(place)
    net = RoadNet(place)
    rules, units, fr = net.rules, Units(args.units, lang, net.rules.unit(place)), lang == "fr"
    t = lambda en, french: french if fr else en
    local = lambda ps: [net.frame.local(p) for p in ps]
    word = lambda name, key: words.lists[name].get(key, {}).get(lang, key)
    out = [f"# {title_of(place.props, lang)}" + t(", in figures", ", état des lieux"), ""]

    def table(title, heads, rows, more=0):
        if rows:
            out.extend([f"## {title}", "", "| " + " | ".join(heads) + " |", "|" + "---|" * len(heads)] + ["| " + " | ".join(str(c).replace("|", "\\|") for c in row) + " |" for row in rows] + [""])
            if more > 0:
                out.extend([t(f"And {more} more: add `--all`.", f"Et {more} de plus : ajouter `--all`."), ""])
    x0, z0, x1, z1 = frame_box(place, net.frame)
    said = net.said and SAY[lang]["side"][net.said]
    out.append(f"{t('Area shown:', 'Zone :')} {units.size(x1 - x0, z1 - z0)}, {units.area((x1 - x0) * (z1 - z0))}." + (f" {said}." if said and net.ways else "")
               + (t(f" Roundabouts turn {rules.data['sides'][net.said]['roundabouts']}.", f" Les ronds-points tournent dans le {rules.data['sides'][net.said]['roundaboutsFr']}.") if said and net.ways else ""))
    out += ["", t("Sizes come from the outlines of the map unless the file says they were measured.", "Les tailles viennent des contours de la carte, sauf si le fichier dit qu'elles ont été mesurées."), ""]
    roads = {}
    for piece in net.pieces:
        way = piece["way"]
        if way.get("tunnel"):
            continue
        key = (title_of(way, lang) or t("(no name)", "(sans nom)"), rules.class_of(way))
        roads.setdefault(key, []).append(piece)
    rows = []
    spread = lambda values, write: write(min(values)) if max(values) - min(values) < 0.3 else t(f"{write(min(values))} to {write(max(values))}", f"{write(min(values))} à {write(max(values))}")
    for (name, kind), pieces in sorted(roads.items(), key=lambda r: (rules.classes[r[0][1]]["rank"], -sum(p["length"] for p in r[1]))):
        guess = any(p["widthFrom"] not in ("file", "outline") for p in pieces)
        unsure = any(p["lanesFrom"] == "default" for p in pieces)
        speeds = sorted({(p["speed"], p["speedFrom"]) for p in pieces if p["speed"]})
        count = sorted({1 if p["single"] else p["ahead"] + p["back"] for p in pieces})
        way_ = {p["oneway"] for p in pieces}
        rows.append([name, rules.classes[kind][lang], units.length(sum(p["length"] for p in pieces)), ("≈ " if guess else "") + spread([p["width"] for p in pieces], units.length),
                     "-".join(map(str, sorted({count[0], count[-1]}))) + (" ?" if unsure else ""), " / ".join(dict.fromkeys(units.speed(s) + (" *" if f == "default" else "") for s, f in speeds)) or "?",
                     t("one way", "sens unique") if way_ == {True} else t("both ways", "double sens") if way_ == {False} else t("mixed", "mixte")])
    shown = rows if args.all else [r for r in rows if not r[0].startswith("(")][:30]
    table(t("Roads", "Routes"), [t("Name", "Nom"), t("Type", "Type"), t("Length", "Longueur"), t("Width", "Largeur"), t("Lanes", "Voies"), t("Limit", "Limite"), t("Direction", "Sens")], shown, len(rows) - len(shown))
    if rows:
        out += [t("Width is from kerb to kerb, without the sidewalks. ≈ and ? : not in the file, usual value for this type of road. * : limit that applies without a sign.",
                  "La largeur va de bordure à bordure, sans les trottoirs. ≈ et ? : absent du fichier, valeur habituelle pour ce type de route. * : limite qui s'applique sans panneau."), ""]
    rings = [[ways[0].get("name", ways[0]["id"]), *(units.length(v) for v in net.across(ways, ring)), t("has priority", "prioritaire") if ways[0]["ring"] == "roundabout" else t("no priority of its own", "sans priorité propre")] for ways, ring in net.rings()]
    relief = ground_of(place, net.frame)
    if relief:
        low, high = (v + relief.base for v in (min(relief.heights), max(relief.heights)))
        out += [f"## {t('The slope', 'La pente')}", "", t(f"The ground goes from {units.length(low)} to {units.length(high)} above the sea: {units.length(high - low)} between the lowest and the highest point.",
                                                          f"Le sol va de {units.length(low)} à {units.length(high)} au-dessus de la mer : {units.length(high - low)} entre le point le plus bas et le plus haut."), ""]
        rows, seen = [], set()
        for grade, _, way in grades(place, net.frame, relief):
            name = title_of(way, lang)
            if name and grade >= 3 and (name, way["kind"]) not in seen:
                seen.add((name, way["kind"]))
                rows.append([name, word("way", way["kind"]), f"{units.number(grade)} %"])
        shown = rows if args.all else rows[:15]
        table(t("The steepest streets and stairs, over 20 m", "Les rues et escaliers les plus raides, sur 20 m"), [t("Name", "Nom"), t("Type", "Type"), t("Slope", "Pente")], shown, len(rows) - len(shown))
    table(t("Roundabouts and circles", "Ronds-points et anneaux"), [t("Name", "Nom"), t("Outside diameter", "Diamètre extérieur"), t("Width of the ring", "Largeur de l'anneau"), t("Ring", "Anneau")], rings)
    counts = {}
    for control in net.controls:
        counts[control["one"]["kind"]] = counts.get(control["one"]["kind"], 0) + 1
    table(t("On the road", "Sur la route"), [t("What", "Quoi"), t("How many", "Combien")], [[SAY[lang].get(k, word("object", k)), n] for k, n in sorted(counts.items(), key=lambda c: -c[1])])
    rows = []
    for item in place.items("buildings"):
        rings = [local(g[0]) for g in rings_of(item["geometry"])] if "geometry" in item else []
        if not rings:
            continue
        big = max(rings, key=lambda r: abs(signed_area(r)))
        width, depth, _ = box_of(big)
        basis = {"measured": t("measured", "mesuré"), "official": t("official", "officiel"), "map": t("map", "carte"), "photo": t("photo", "photo"), "estimated": t("estimated", "estimé")}.get(item.get("basis"), "")
        rows.append((not item.get("name"), -abs(signed_area(big)), [title_of(item, lang) or item["id"], units.size(width, depth), units.area(sum(abs(signed_area(r)) for r in rings)),
                                                                    units.length(item["height"]) if "height" in item else "?", item.get("floorsAbove", "?"), basis]))
    rows = [r for *_, r in sorted(rows, key=lambda r: r[:2])]
    shown = rows if args.all else rows[:20]
    table(t("Buildings", "Bâtiments"), [t("Name", "Nom"), t("Length × width", "Longueur × largeur"), t("Ground", "Emprise"), t("Height", "Hauteur"), t("Floors", "Étages"), t("Height from", "Hauteur d'après")], shown, len(rows) - len(shown))
    rows = []
    for item in place.items("areas"):
        rings = [local(g[0]) for g in rings_of(item["geometry"])]
        ground = sum(abs(signed_area(local(r))) * (1 if i == 0 else -1) for g in rings_of(item["geometry"]) for i, r in enumerate(g))  # without the holes
        rows.append((not item.get("name"), -ground, [title_of(item, lang) or "", word("area", item["kind"]), units.size(*box_of(max(rings, key=lambda r: abs(signed_area(r))))[:2]), units.area(ground)]))
    rows = [r for *_, r in sorted(rows, key=lambda r: r[:2])]
    shown = rows if args.all else rows[:12]
    table(t("Grounds", "Sols et espaces"), [t("Name", "Nom"), t("Type", "Type"), t("Length × width", "Longueur × largeur"), t("Area", "Surface")], shown, len(rows) - len(shown))
    rows = []
    for building in place.items("buildings"):
        for level in building.get("levels", []):
            for room in level.get("rooms", []):
                if room.get("outline"):
                    width, depth, _ = box_of(room["outline"])
                    flat = abs(signed_area(room["outline"])) - sum(abs(signed_area(h)) for h in room.get("holes", []))
                    rows.append([title_of(level, lang) or format(level["index"], "g"), title_of(room, lang) or word("room", room["kind"]), units.size(width, depth), units.area(flat), units.length(room.get("height", level.get("height"))) if room.get("height", level.get("height")) else "?"])
    shown = rows if args.all else rows[:40]
    table(t("Rooms", "Pièces"), [t("Level", "Niveau"), t("Room", "Pièce"), t("Length × width", "Longueur × largeur"), t("Area", "Surface"), t("Height", "Hauteur")], shown, len(rows) - len(shown))
    credit = credit_line(place, SAY[lang]["data"])
    save(args.output, "\n".join(out + ([credit] if credit else [])).rstrip() + "\n")
    return 0


# ---------------------------------------------------------------- the ground, when it is not flat

def read_png(data):
    """Columns, rows and one height per pixel, from 0 to 1. Grey, or red, green, blue as (r, g, b)."""
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("is not a PNG image")
    at, packed, head = 8, [], None
    while at + 8 <= len(data):
        size, kind = struct.unpack(">I4s", data[at:at + 8])
        if kind == b"IHDR":
            head = struct.unpack(">IIBBBBB", data[at + 8:at + 21])
        elif kind == b"IDAT":
            packed.append(data[at + 8:at + 8 + size])
        at += size + 12
    if not head:
        raise ValueError("is a PNG without a head")
    columns, rows, bits, color, _, _, laced = head
    if color not in (0, 2) or bits not in (8, 16) or color == 2 and bits != 8 or laced:
        raise ValueError("must be a grey PNG of 16 bits, not interlaced")
    if columns * rows > 1 << 24:
        raise ValueError(f"has {columns} x {rows} pixels: cut it, 4096 x 4096 is the most")
    step = bits // 8 * (3 if color == 2 else 1)
    wide, raw = columns * step, zlib.decompress(b"".join(packed))
    if len(raw) < (wide + 1) * rows:
        raise ValueError("is cut")
    above, out = bytearray(wide), []
    for r in range(rows):
        way, line = raw[r * (wide + 1)], bytearray(raw[r * (wide + 1) + 1:(r + 1) * (wide + 1)])
        if way == 1:
            for i in range(step, wide):
                line[i] = line[i] + line[i - step] & 255
        elif way == 2:
            line = bytearray(a + b & 255 for a, b in zip(line, above))
        elif way == 3:
            for i in range(wide):
                line[i] = line[i] + ((line[i - step] if i >= step else 0) + above[i] >> 1) & 255
        elif way == 4:
            for i in range(wide):
                a, b, c = line[i - step] if i >= step else 0, above[i], above[i - step] if i >= step else 0
                p, q, s = abs(b - c), abs(a - c), abs(a + b - c - c)
                line[i] = line[i] + (a if p <= q and p <= s else b if q <= s else c) & 255
        if color == 2:
            out += [tuple(line[i:i + 3]) for i in range(0, wide, 3)]
        elif bits == 16:
            out += [v / 65535 for v in struct.unpack(f">{columns}H", line)]
        else:
            out += [v / 255 for v in line]
        above = line
    return columns, rows, out


def write_png(columns, rows, values):
    """A grey PNG of 16 bits. values: from 0 to 1, row by row from the north."""
    lines, wide = [], columns * 2
    for r in range(rows):  # each line says what changes from the one above: far smaller for a ground
        line = struct.pack(f">{columns}H", *(max(0, min(65535, round(v * 65535))) for v in values[r * columns:(r + 1) * columns]))
        lines.append(b"\2" + bytes(a - b & 255 for a, b in zip(line, lines[-1][1] if lines else bytes(wide))))
        lines[-1] = (lines[-1], line)
    chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", columns, rows, 16, 0, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(b"".join(a for a, _ in lines), 9)) + chunk(b"IEND", b"")


class Relief:
    """The ground as a grid. Metres from the origin of the place; heights above the ground at the origin, or above `base`."""
    MOST = 160  # points on the longest side of the grid that is drawn

    def __init__(self, x0, z0, wide, deep, columns, rows, heights, base=None):
        self.x0, self.z0, self.columns, self.rows = x0, z0, columns, rows
        self.sx, self.sz = wide / (columns - 1), deep / (rows - 1)
        self.wide, self.deep, self.heights = wide, deep, heights
        self.base = 0
        self.base = self.at(0, 0) if base is None else base  # altitude of y = 0
        self.heights = [h - self.base for h in heights]

    def covers(self, x, z):
        return 0 <= x - self.x0 <= self.wide and 0 <= z - self.z0 <= self.deep

    def at(self, x, z):
        """Height of the ground, on the very triangles that are drawn. Outside, that of the nearest edge."""
        u, v = min(max((x - self.x0) / self.sx, 0), self.columns - 1), min(max((z - self.z0) / self.sz, 0), self.rows - 1)
        i, j = min(int(u), self.columns - 2), min(int(v), self.rows - 2)
        u, v, k = u - i, v - j, j * self.columns + i
        a, b, c, d = self.heights[k], self.heights[k + 1], self.heights[k + self.columns], self.heights[k + self.columns + 1]
        return a + (b - a) * u + (d - b) * v if u >= v else a + (d - c) * u + (c - a) * v

    def spots(self, ring, step=2):
        """Points along an outline and inside it."""
        for a, b in zip(ring, ring[1:] + ring[:1]):
            n = max(1, math.ceil(math.dist(a, b) / step))
            for i in range(n):
                yield a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n
        for j in range(math.floor((min(p[1] for p in ring) - self.z0) / self.sz), math.ceil((max(p[1] for p in ring) - self.z0) / self.sz) + 1):
            for i in range(math.floor((min(p[0] for p in ring) - self.x0) / self.sx), math.ceil((max(p[0] for p in ring) - self.x0) / self.sx) + 1):
                p = self.x0 + i * self.sx, self.z0 + j * self.sz
                if inside(p, ring):
                    yield p

    def under(self, rings):
        """Lowest and highest ground under outlines."""
        found = [self.at(*p) for ring in rings for p in self.spots(ring)]
        return min(found), max(found)

    def flatten(self, ring, height, bank=0.5):
        """Make the ground flat under an outline. Around it, it comes back to what it was: `bank` metres up for one metre along, more on a steep hill."""
        edge = math.hypot(self.sx, self.sz)  # the triangles that touch the outline are flat too
        low, high = self.under([ring])
        bank = max(bank, 1.5 * (high - low) / max(math.dist(p, q) for p in ring for q in ring))  # steeper than the hill, to join it
        far = edge + max(max(self.heights) - height, height - min(self.heights)) / bank
        x, z = [p[0] for p in ring], [p[1] for p in ring]
        for j in range(self.rows):
            pz = self.z0 + j * self.sz
            if not min(z) - far <= pz <= max(z) + far:
                continue
            for i in range(self.columns):
                p = self.x0 + i * self.sx, pz
                if min(x) - far <= p[0] <= max(x) + far:
                    away = 0 if inside(p, ring) else max(0, to_ring(p, ring) - edge)
                    k = j * self.columns + i
                    self.heights[k] = min(max(self.heights[k], height - away * bank), height + away * bank)

    def faces(self, depth=None):
        """The ground as triangles, with its edges down to `depth` below the lowest point."""
        spot = lambda i, j: (self.x0 + i * self.sx, self.heights[j * self.columns + i], self.z0 + j * self.sz)
        out = []
        for j in range(self.rows - 1):
            for i in range(self.columns - 1):
                a, b, c, d = spot(i, j), spot(i + 1, j), spot(i, j + 1), spot(i + 1, j + 1)
                out += [(a, d, b), (a, c, d)]
        if depth is not None:
            low = min(self.heights) - depth
            tour = ([spot(i, 0) for i in range(self.columns - 1)] + [spot(self.columns - 1, j) for j in range(self.rows - 1)]
                    + [spot(i, self.rows - 1) for i in range(self.columns - 1, 0, -1)] + [spot(0, j) for j in range(self.rows - 1, 0, -1)])
            for a, b in zip(tour, tour[1:] + tour[:1]):
                out += [(a, b, (b[0], low, b[2])), (a, (b[0], low, b[2]), (a[0], low, a[2]))]
        return out

    def contours(self, step):
        """Lines of the same altitude, every `step` metres: (altitude, points)."""
        for n in range(math.floor((min(self.heights) + self.base) / step + 1e-6) + 1, math.floor((max(self.heights) + self.base) / step) + 1):
            level, ends = n * step - self.base + 1e-6, {}
            for j in range(self.rows - 1):
                for i in range(self.columns - 1):
                    k = j * self.columns + i
                    for tri in ((k, k + 1, k + self.columns + 1), (k, k + self.columns + 1, k + self.columns)):
                        cut = []
                        for a, b in zip(tri, tri[1:] + tri[:1]):
                            a, b = min(a, b), max(a, b)
                            if (self.heights[a] < level) != (self.heights[b] < level):
                                cut.append((a, b))
                        if cut:
                            ends.setdefault(cut[0], []).append(cut[1])
                            ends.setdefault(cut[1], []).append(cut[0])
            spot = {}
            for a, b in ends:
                t = (level - self.heights[a]) / (self.heights[b] - self.heights[a])
                p, q = divmod(a, self.columns), divmod(b, self.columns)
                spot[a, b] = (self.x0 + (p[1] + (q[1] - p[1]) * t) * self.sx, self.z0 + (p[0] + (q[0] - p[0]) * t) * self.sz)
            left = set(ends)
            for start in sorted(ends, key=lambda e: (len(ends[e]) > 1, e)):  # the open lines first
                if start not in left:
                    continue
                line, here = [], start
                while here:
                    left.discard(here)
                    line.append(spot[here])
                    here = next((e for e in ends[here] if e in left), None)
                if len(ends[start]) > 1:
                    line.append(line[0])
                if len(clean(line)) > 1:
                    yield n * step, clean(line)

    def drape(self, faces):
        """Lay things on the ground: each face is cut along the triangles of the ground, then goes up with them. Beyond its edges, nothing is kept."""
        out = []

        def keep(points, side):
            """The part of a shape where `side` is not negative."""
            kept = []
            for p, q in zip(points, points[1:] + points[:1]):
                a, b = side(p), side(q)
                if a >= 0:
                    kept.append(p)
                if a * b < 0:
                    t = a / (a - b)
                    kept.append(tuple(m + (n - m) * t for m, n in zip(p, q)))
            return kept
        for face in faces:
            flat = [((p[0] - self.x0) / self.sx, p[1], (p[2] - self.z0) / self.sz) for p in face]
            u, v = [p[0] for p in flat], [p[2] for p in flat]
            for i in range(max(0, math.floor(min(u))), min(self.columns - 2, math.floor(max(u))) + 1):
                band = keep(keep(flat, lambda p: p[0] - i), lambda p: i + 1 - p[0])
                for j in range(max(0, math.floor(min(v))), min(self.rows - 2, math.floor(max(v))) + 1) if len(band) > 2 else ():
                    cell = keep(keep(band, lambda p: p[2] - j), lambda p: j + 1 - p[2])
                    k = j * self.columns + i
                    a, b, c, d = self.heights[k], self.heights[k + 1], self.heights[k + self.columns], self.heights[k + self.columns + 1]
                    for sign in (1, -1) if len(cell) > 2 else ():
                        shape = keep(cell, lambda p: sign * ((p[0] - i) - (p[2] - j)))
                        up = [(self.x0 + p[0] * self.sx, p[1] + (a + (b - a) * (p[0] - i) + (d - b) * (p[2] - j) if sign > 0 else a + (d - c) * (p[0] - i) + (c - a) * (p[2] - j)), self.z0 + p[2] * self.sz) for p in shape]
                        for n in range(1, len(up) - 1):
                            e, f = [up[n][m] - up[0][m] for m in range(3)], [up[n + 1][m] - up[0][m] for m in range(3)]
                            if math.hypot(e[1] * f[2] - e[2] * f[1], e[2] * f[0] - e[0] * f[2], e[0] * f[1] - e[1] * f[0]) > 1e-6:
                                out.append((up[0], up[n], up[n + 1]))
        return out

    def over(self, points, layer=0):
        """Heights of a bridge: straight from one end to the other. Where the ground does not leave room below, it goes up."""
        size, (a, b) = long(points) or 1, (self.at(*points[0]), self.at(*points[-1]))
        room = (a + b) / 2 - self.at(*along(points, size / 2)[0])
        more = 5 * max(layer, 1) if room < 4 else 0
        return lambda x, z: a + (b - a) * where_on(points, (x, z))[0] / size + more

    def stand(self, spot, faces, way=None):
        """Put a thing on the ground, upright. With `way`, it leans with the slope in that direction, as a car does."""
        if not self.covers(*spot):
            return []
        y, lean = self.at(*spot), self.lean(spot, way) if way else 0
        ux, uz = way or (0, 0)
        return [tuple((p[0], p[1] + y + lean * ((p[0] - spot[0]) * ux + (p[2] - spot[1]) * uz), p[2]) for p in face) for face in faces]

    def lean(self, spot, way, reach=1.4):
        ends = [self.at(spot[0] + way[0] * d, spot[1] + way[1] * d) for d in (reach, -reach)]
        return (ends[0] - ends[1]) / reach / 2

    def treads(self, points, half):
        """Real steps along a line: each one is flat, just above the ground."""
        size, faces = long(points), []
        count = max(1, round(size / 0.4))
        for n in range(count):
            piece = [along(points, size * n / count)[0], along(points, size * (n + 1) / count)[0]]
            if math.dist(*piece) < 0.02:
                continue
            (ax, az), (bx, bz) = piece
            k = half / math.dist(*piece)
            nx, nz = -(bz - az) * k, (bx - ax) * k
            ring = [(ax - nx, az - nz), (bx - nx, bz - nz), (bx + nx, bz + nz), (ax + nx, az + nz)]
            if all(self.covers(*p) for p in ring):
                found = [self.at(*p) for p in ring]
                faces += prism([ring], min(found) - 0.3, max(found) + 0.06)
        return faces


def relief_of(place, frame, most=Relief.MOST):
    """The ground of a place, or nothing when the file has none that can be read."""
    ground = place.props.get("terrain", {})
    known = place.props.get("origin", {}).get("altitude")
    if "heightmap" in ground:
        one = ground["heightmap"]
        columns, rows, values = read_png(bytes_at(beside(place, one["url"])))
        if isinstance(values[0], tuple):
            raise ValueError("must be a grey PNG of 16 bits")
        wide, deep = one["size"]
        low, more = one["min"], one["max"] - one["min"]
        full = Relief(-wide / 2, -deep / 2, wide, deep, columns, rows, [low + more * v for v in values], known)
        if max(columns, rows) <= most:
            return full
        nx, nz = (max(2, min(n, round(most * n / max(columns, rows)))) for n in (columns, rows))
        thin = [full.at(-wide / 2 + wide * i / (nx - 1), -deep / 2 + deep * j / (nz - 1)) + full.base for j in range(nz) for i in range(nx)]
        return Relief(-wide / 2, -deep / 2, wide, deep, nx, nz, thin, full.base)
    if "model" in ground:
        model = ground["model"]
        faces = list(faces_of(Glb(beside(place, model["url"])), model))
        if not faces:
            return None
        x, z = [p[0] for f in faces for p in f], [p[2] for f in faces for p in f]
        x0, z0, wide, deep = min(x), min(z), max(x) - min(x), max(z) - min(z)
        step = max(wide, deep) / most
        nx, nz = max(2, round(wide / step) + 1), max(2, round(deep / step) + 1)
        sx, sz, tops = wide / (nx - 1), deep / (nz - 1), {}
        for a, b, c in faces:  # what is seen from the sky
            flat = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2])
            if abs(flat) < 1e-9:
                continue
            for j in range(max(0, math.ceil((min(a[2], b[2], c[2]) - z0) / sz - 1e-6)), min(nz - 1, math.floor((max(a[2], b[2], c[2]) - z0) / sz + 1e-6)) + 1):
                for i in range(max(0, math.ceil((min(a[0], b[0], c[0]) - x0) / sx - 1e-6)), min(nx - 1, math.floor((max(a[0], b[0], c[0]) - x0) / sx + 1e-6)) + 1):
                    px, pz = x0 + i * sx, z0 + j * sz
                    u = ((b[2] - c[2]) * (px - c[0]) + (c[0] - b[0]) * (pz - c[2])) / flat
                    v = ((c[2] - a[2]) * (px - c[0]) + (a[0] - c[0]) * (pz - c[2])) / flat
                    if u >= -1e-6 and v >= -1e-6 and u + v <= 1 + 1e-6:
                        k = j * nx + i
                        tops[k] = max(tops.get(k, -math.inf), u * a[1] + v * b[1] + (1 - u - v) * c[1])
        if not tops:
            return None
        usual, base = min(tops.values()), known if known is not None else ground.get("altitude", 0)
        return Relief(x0, z0, wide, deep, nx, nz, [tops.get(k, usual) + base for k in range(nx * nz)], base)
    return None


def footprint(place, thing):
    """What touches the ground, as positions: outer edges only."""
    own_frame = Frame(thing["anchor"]["lon"], thing["anchor"]["lat"])
    put = lambda ring: [own_frame.world(*turn(p, thing.get("heading") or 0)) for p in ring]
    own = thing.get("ground", {}).get("outline")
    if own:
        return [put(own)]
    shape = thing.get("geometry", {})
    if shape.get("type") in ("Polygon", "MultiPolygon"):
        return [clean_ring(group[0]) for group in rings_of(shape)]
    if "model" in thing:
        size = thing["model"].get("size")
        if size:
            return [put([(size[0] / 2 * a, size[2] / 2 * b) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])]
        if not re.match(r"^[a-z]+://", thing["model"]["url"]):
            try:
                low, high = box_here(Glb(beside(place, thing["model"]["url"])), thing["model"])
                return [put([(low[0], low[2]), (high[0], low[2]), (high[0], high[2]), (low[0], high[2])])]
            except (OSError, ValueError, KeyError, IndexError, TypeError, struct.error):
                pass
    return []


def clean_ring(ring):
    return [p[:2] for p in (ring[:-1] if ring[0][:2] == ring[-1][:2] else ring)]


def depth_of(place, thing):
    """How far a thing goes down below y = 0: what the file says, or what its model shows."""
    said = thing.get("ground", {}).get("depth")
    if said is None and "model" in thing and not re.match(r"^[a-z]+://", thing["model"]["url"]):
        try:
            return max(0, -box_here(Glb(beside(place, thing["model"]["url"])), thing["model"])[0][1])
        except (OSError, ValueError, KeyError, IndexError, TypeError, struct.error):
            return 0
    return said or 0


class Stands:
    """How each thing meets the ground: the same answer for the report, the list and the assembled file."""

    def __init__(self, place, frame, relief):
        self.relief, self.of = relief, {}
        standing = [(t, k == "buildings") for k in ("buildings", "objects") for t in map(place.filled, place.items(k)) if "anchor" in t]
        spot = lambda t: frame.local((t["anchor"]["lon"], t["anchor"]["lat"]))
        words = Words().lists["area"]
        for area in place.items("areas"):  # still water is flat, at the height of its lowest bank. A river that comes down keeps its slope
            if words.get(area["kind"], {}).get("group") == "water_areas":
                for group in rings_of(area["geometry"]):
                    ring = [frame.local(p) for p in clean_ring(group[0])]
                    low, high = relief.under([ring])
                    if high - low < 10 and all(relief.covers(*p) for p in ring):
                        relief.flatten(ring, low, 2)
        for thing, _ in standing:  # first what makes the ground flat, for the others stand on the result
            if thing.get("ground", {}).get("fit") == "level":
                height = relief.at(*spot(thing))
                for ring in footprint(place, thing):
                    relief.flatten([frame.local(p) for p in ring], height)
        for thing, built in standing:
            fit, y = thing.get("ground", {}).get("fit", "keep"), relief.at(*spot(thing))
            if fit == "over" and "altitude" in thing["anchor"]:
                y = thing["anchor"]["altitude"] - relief.base
            told = built or "ground" in thing  # a tree or a bench needs no base
            rings = [[frame.local(p) for p in ring] for ring in footprint(place, thing)] if told and relief.covers(*spot(thing)) else []
            low, high = relief.under(rings) if rings else (y, y)
            need, deep = max(0, y - low), depth_of(place, thing) if told else 0
            self.of[thing["id"]] = {"fit": fit, "y": y, "told": told, "need": need, "buried": max(0, high - y), "depth": deep, "rings": rings,
                                    "gap": fit != "over" and need > deep + 0.05 and not thing.get("y"),
                                    "fill": need + 0.3 if fit != "over" and need > (deep if "model" in thing else 0) + 0.05 and not thing.get("y") else 0}  # a plain volume has no depth

    def bases(self, mesh):
        """The base that closes the gap under the low side of each thing."""
        for name, one in self.of.items():
            if one["fill"]:
                mesh.add(name + "_base", [f for ring in one["rings"] for f in prism([ring], one["y"] - one["fill"], one["y"], cap=False)], STONE)


STONE = "#a8a092"


def ground_for(args, place, frame):
    """The relief and how things stand on it, when --terrain asks for it."""
    if not getattr(args, "terrain", False):
        return None, None
    try:
        relief = relief_of(place, frame)
    except (OSError, ValueError, KeyError, IndexError, TypeError, struct.error, zlib.error) as error:
        raise SystemExit(f"The ground cannot be read: {error}")
    if not relief:
        raise SystemExit("No shape of the ground in this file: `terrain FILE --download` gets one, or write terrain.heightmap")
    return relief, Stands(place, frame, relief)


def ground_of(place, frame):
    """The relief when the file has one that can be read, or nothing: for a plan or a list, that do without."""
    try:
        return relief_of(place, frame)
    except (OSError, SystemExit, ValueError, KeyError, IndexError, TypeError, struct.error, zlib.error):
        return None


def grades(place, frame, relief):
    """The steepest part of each street, path and stair, the steepest first: (percent, where, way)."""
    out = []
    for way in place.items("ways"):
        if way.get("tunnel") or way.get("bridge") or way["kind"] in ("subway", "river", "canal", "stream"):
            continue
        grade, spot = max((grade_of(relief, clean([frame.local(p) for p in line])) for line in lines_of(way["geometry"]) if len(line) > 1), key=lambda v: v[0], default=(0, None))
        if spot and relief.covers(*spot):
            out.append((grade, spot, way))
    return sorted(out, key=lambda v: -v[0])


def grade_of(relief, points, window=20):
    """The steepest part of a line, over 20 metres: in percent, and where."""
    size, best = long(points), (0, None)
    if size < 8:
        return best
    span = min(window, size)
    for n in range(int((size - span) / 5) + 1):
        a, b = along(points, n * 5)[0], along(points, n * 5 + span)[0]
        best = max(best, (abs(relief.at(*a) - relief.at(*b)) / span * 100, along(points, n * 5 + span / 2)[0]), key=lambda v: v[0])
    return best


def cmd_terrain(args):
    """What the slope does to a place, or the shape of its ground from a public service."""
    place = Place(args.file)
    frame = Frame(*place.origin())
    if args.download:
        return get_ground(args, place, frame)
    args.terrain = True
    streets = grades(place, frame, ground_of(place, frame)) if ground_of(place, frame) else []  # on the ground as it is
    relief, stands = ground_for(args, place, frame)
    heights = [h + relief.base for h in relief.heights]
    named = {t["id"]: t.get("name", t["id"]) for k in ("buildings", "objects") for t in place.items(k)}
    out = {"origin": round(relief.base, 2), "low": round(min(heights), 1), "high": round(max(heights), 1), "things": [], "roads": []}
    for name, one in stands.of.items():
        if not one["told"]:
            continue
        out["things"].append({"id": name, "fit": one["fit"], "altitude": round(one["y"] + relief.base, 2), "falls": round(one["need"], 2), "rises": round(one["buried"], 2),
                              "depth": round(one["depth"], 2), "gap": one["gap"]})
    for grade, spot, way in streets:
        lon, lat = frame.world(*spot)
        out["roads"].append({"id": way["id"], "name": way.get("name"), "kind": way["kind"], "grade": round(grade, 1), "at": [round(lon, 6), round(lat, 6)]})
    if args.json or args.output:
        save(args.output or "-", pretty(out, width=160) + "\n")
        return 0
    print(f"The ground goes from {out['low']:g} to {out['high']:g} m above the sea. y = 0 is at {relief.base:.1f} m, a point every {max(relief.sx, relief.sz):.1f} m.")
    held = [t for t in out["things"] if t["gap"]]
    print(f"\n{len(out['things'])} things stand on it. {len(held)} would leave a gap on their low side: a base fills it.")
    for t in sorted(held, key=lambda t: -t["falls"])[:args.limit]:
        print(f"  {named[t['id']]}: the ground falls {t['falls']:.1f} m" + (f", its walls go down {t['depth']:.1f} m" if t["depth"] else "") + (f"; on the other side it rises {t['rises']:.1f} m" if t["rises"] >= 0.5 else ""))
    for fit, text in (("level", "The ground is made flat under"), ("over", "Passing over the ground")):
        some = [named[t["id"]] for t in out["things"] if t["fit"] == fit]
        if some:
            print(f"\n{text}: {', '.join(some[:8])}{'…' if len(some) > 8 else ''}")
    steps = ("steps", "stairs")
    for title, some in (("Steepest streets, over 20 m", [r for r in out["roads"] if r["kind"] not in steps]), ("Steepest stairs", [r for r in out["roads"] if r["kind"] in steps])):
        if some and some[0]["grade"] >= 3:
            print(f"\n{title}:")
            seen = set()
            for r in some:
                if (r["name"] or r["id"]) not in seen and len(seen) < 6:
                    seen.add(r["name"] or r["id"])
                    print(f"  {r['grade']:4.1f} %  {r['name'] or r['id']}")
    return 0


def get_ground(args, place, frame):
    """Heights from a public service, written as an image beside the file."""
    if args.size:
        wide, deep = args.size
    else:
        spots = [frame.local(p) for p in positions_of(place.data["geometry"])]
        wide, deep = (2 * max(abs(p[k]) for p in spots) for k in (0, 1))
    wide, deep = (math.ceil(v / args.step) * args.step for v in (wide, deep))
    if min(wide, deep) < 10:
        raise SystemExit("How big? The place is only a point: add --size WIDTH DEPTH, in metres")
    columns, rows = (round(v / args.step) + 1 for v in (wide, deep))
    if columns * rows > 60000:
        raise SystemExit(f"{columns} x {rows} points are too many for a free service: a bigger --step, or a smaller --size")
    spots = [frame.world(-wide / 2 + wide * i / (columns - 1), -deep / 2 + deep * j / (rows - 1)) for j in range(rows) for i in range(columns)]
    heights = (heights_ign if args.download == "ign" else heights_world)(spots)
    low, high = min(heights), max(heights)
    high = max(high, low + 1)
    folder = os.path.dirname(os.path.abspath(args.output or args.file))
    url = "terrain/height.png"
    os.makedirs(os.path.join(folder, "terrain"), exist_ok=True)
    save(os.path.join(folder, url), write_png(columns, rows, [(h - low) / (high - low) for h in heights]))
    source = SERVICES[args.download]
    place.props["terrain"] = {**{k: v for k, v in place.props.get("terrain", {}).items() if k not in ("model", "versions", "contract")},
                              "heightmap": {"url": url, "size": [wide, deep], "min": round(low, 2), "max": round(high, 2), "license": source["license"], "credits": [{k: source[k] for k in ("name", "url", "license")}]},
                              "source": {k: source[k] for k in ("name", "url", "license")}}
    if "origin" not in place.props:
        lon, lat = place.origin()
        place.props["origin"] = {"lat": round(lat, 7), "lon": round(lon, 7)}
    place.props["origin"]["altitude"] = round(relief_of(Place(os.path.join(folder, "places3d.json"), {**place.data, "properties": {**place.props, "origin": {k: v for k, v in place.props["origin"].items() if k != "altitude"}}}), frame).base, 2)
    if place.props.get("places3d") != load_json(resource("schema/versions.json"))["next"]:
        place.props["places3d"] = VERSION
    save(args.output or args.file, pretty(place.data) + "\n")
    print(f"{columns} x {rows} heights, a point every {args.step:g} m, from {low:.1f} to {high:.1f} m above the sea. Written in {url}. Credit: {source['name']}", file=sys.stderr)
    return 0


SERVICES = {
    "ign": {"name": "IGN, RGE ALTI", "url": "https://geoservices.ign.fr/rgealti", "license": "etalab-2.0"},
    "world": {"name": "Terrain Tiles, Mapzen and its sources", "url": "https://github.com/tilezen/joerd/blob/master/docs/attribution.md", "license": "LicenseRef-Terrain-Tiles"},
}


def heights_ign(spots):
    """France: the national model, one metre or five."""
    out = []
    for n in range(0, len(spots), 3000):
        some = spots[n:n + 3000]
        body = json.dumps({"lon": "|".join(f"{p[0]:.7f}" for p in some), "lat": "|".join(f"{p[1]:.7f}" for p in some), "resource": "ign_rge_alti_wld", "delimiter": "|", "zonly": "true"}).encode()
        request = urllib.request.Request("https://data.geopf.fr/altimetrie/1.0/calcul/alti/rest/elevation.json", body, {"User-Agent": AGENT, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=60) as answer:
                out += json.load(answer)["elevations"]
        except (OSError, ValueError, KeyError) as error:
            raise SystemExit(f"The service did not answer: {error}")
        time.sleep(0.3)
    if len(out) != len(spots) or min(out) < -1000:
        raise SystemExit("The service does not know this ground: it covers France only. Try --download world")
    return out


def heights_world(spots, zoom=14):
    """Everywhere, less sharp: the open tiles of the Terrain Tiles project."""
    tiles, out = {}, []
    size = 256 << zoom

    def pixel(i, j):
        key = i >> 8, j >> 8
        if key not in tiles:
            if len(tiles) > 64:
                raise SystemExit("Too wide for this command: a smaller --size")
            address = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{zoom}/{key[0]}/{key[1]}.png"
            try:
                with urllib.request.urlopen(urllib.request.Request(address, headers={"User-Agent": AGENT}), timeout=30) as answer:
                    tiles[key] = read_png(answer.read())[2]
            except (OSError, ValueError, zlib.error) as error:
                raise SystemExit(f"The service did not answer: {error}")
        r, g, b = tiles[key][(j & 255) * 256 + (i & 255)]
        return r * 256 + g + b / 256 - 32768
    for lon, lat in spots:
        u = (lon + 180) / 360 * size - 0.5
        v = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * size - 0.5
        i, j = math.floor(u), math.floor(v)
        u, v = u - i, v - j
        out.append((pixel(i, j) * (1 - u) + pixel(i + 1, j) * u) * (1 - v) + (pixel(i, j + 1) * (1 - u) + pixel(i + 1, j + 1) * u) * v)
    return out


# ---------------------------------------------------------------- build

MATERIAL_COLORS = {"brick": "#a65b42", "concrete": "#b4b2ac", "stone": "#d3c7ae", "limestone": "#ddd3bb", "glass": "#8fb7c9", "wood": "#a57a4d", "metal": "#9aa0a6",
                   "plaster": "#e9e2d3", "roof_tiles": "#b5573a", "slate": "#565d66", "asphalt": "#55565a", "grass": "#86ad63", "water": "#5b9dc4", "sand": "#e4d3a0"}


class Mesh:
    """Plain coloured volumes, one glTF node for each thing."""

    def __init__(self):
        self.nodes = []

    def add(self, name, triangles, color):
        if triangles:
            self.nodes.append((name, triangles, color))

    def glb(self, title, credit=""):
        chunks, views, accessors, meshes, nodes, materials, table = [], [], [], [], [], [], {}
        offset = 0

        def push(data, target):
            nonlocal offset
            views.append({"buffer": 0, "byteOffset": offset, "byteLength": len(data), "target": target})
            chunks.append(data)
            offset += len(data)
            return len(views) - 1
        for name, triangles, color in self.nodes:
            if color not in table:
                linear = [round(((v / 255 + 0.055) / 1.055) ** 2.4 if v / 255 > 0.04045 else v / 255 / 12.92, 4) for v in bytes.fromhex(color[1:])]
                table[color] = len(materials)
                materials.append({"name": color, "pbrMetallicRoughness": {"baseColorFactor": linear + [1], "metallicFactor": 0, "roughnessFactor": 0.9}, "doubleSided": True})
            points, normals = [], []
            for a, b, c in triangles:
                u, v = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
                n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]
                size = math.hypot(*n)
                if size < 1e-9:
                    continue
                points += [*a, *b, *c]
                normals += [v / size for v in n] * 3
            if not points:
                continue
            count = len(points) // 3
            packed = struct.pack(f"<{len(points)}f", *points)
            stored = struct.unpack(f"<{len(points)}f", packed)
            accessors.append({"bufferView": push(packed, 34962), "componentType": 5126, "count": count, "type": "VEC3",
                              "min": [min(stored[k::3]) for k in range(3)], "max": [max(stored[k::3]) for k in range(3)]})
            accessors.append({"bufferView": push(struct.pack(f"<{len(normals)}f", *normals), 34962), "componentType": 5126, "count": count, "type": "VEC3"})
            meshes.append({"name": name, "primitives": [{"attributes": {"POSITION": len(accessors) - 2, "NORMAL": len(accessors) - 1}, "material": table[color]}]})
            nodes.append({"name": name, "mesh": len(meshes) - 1})
        if not nodes:
            raise SystemExit("Nothing to build: no outline with a height")
        head = json.dumps({"asset": {"version": "2.0", "generator": AGENT, **({"copyright": credit} if credit else {}), "extras": {"title": title}}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}],
                           "nodes": nodes, "meshes": meshes, "materials": materials, "accessors": accessors, "bufferViews": views,
                           "buffers": [{"byteLength": offset}]}, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        head += b" " * (-len(head) % 4)
        body = b"".join(chunks)
        return (struct.pack("<4sII", b"glTF", 2, 28 + len(head) + len(body)) + struct.pack("<I4s", len(head), b"JSON") + head
                + struct.pack("<I4s", len(body), b"BIN\0") + body)


def prism(rings, low, high, cap=True, floor=False):
    """Walls and top of an extruded shape. Rings in metres, outer first."""
    out = []
    for i, ring in enumerate(rings):
        ring = list(ring)
        if (signed_area(ring) > 0) != (i == 0):
            ring.reverse()
        for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
            a, b, c, d = (ax, low, az), (bx, low, bz), (bx, high, bz), (ax, high, az)
            out += [(a, c, b), (a, d, c)]
    if cap or floor:
        points, faces = triangulate(rings[0], rings[1:])
        for a, b, c in faces:
            pa, pb, pc = points[a], points[b], points[c]
            if cap:
                out.append(((pa[0], high, pa[1]), (pc[0], high, pc[1]), (pb[0], high, pb[1])))
            if floor:
                out.append(((pa[0], low, pa[1]), (pb[0], low, pb[1]), (pc[0], low, pc[1])))
    return out


def roof_faces(ring, base, top, shape):
    """Simple roofs: pointed ones on any shape, two slopes on four corners."""
    ring = list(ring) if signed_area(ring) > 0 else list(ring)[::-1]
    middle = centroid(ring)
    edges = list(zip(ring, ring[1:] + ring[:1]))
    if shape in ("gabled", "hipped", "half_hipped", "gambrel", "saltbox", "mansard") and len(ring) == 4:
        if math.dist(ring[0], ring[1]) < math.dist(ring[1], ring[2]):
            ring = ring[1:] + ring[:1]
        a, b, c, d = ring
        pull = 0 if shape in ("gabled", "gambrel", "saltbox") else min(0.45, math.dist(b, c) / 2 / max(math.dist(a, b), 0.1))
        left, right = [(p[0] + q[0]) / 2 for p, q in ((a, d), (b, c))], [(p[1] + q[1]) / 2 for p, q in ((a, d), (b, c))]
        e = (left[0] + (left[1] - left[0]) * pull, right[0] + (right[1] - right[0]) * pull)
        f = (left[1] - (left[1] - left[0]) * pull, right[1] - (right[1] - right[0]) * pull)
        low = lambda p: (p[0], base, p[1])
        high = lambda p: (p[0], top, p[1])
        return [(low(a), high(f), low(b)), (low(a), high(e), high(f)), (low(c), high(e), low(d)), (low(c), high(f), high(e)),
                (low(d), high(e), low(a)), (low(b), high(f), low(c))]
    if shape in ("dome", "onion"):
        out, steps = [], 8
        at = lambda p, t: (middle[0] + (p[0] - middle[0]) * math.cos(t), base + (top - base) * math.sin(t), middle[1] + (p[1] - middle[1]) * math.cos(t))
        for i in range(steps):
            t, u = i * math.pi / 2 / steps, (i + 1) * math.pi / 2 / steps
            for a, b in edges:
                out += [(at(a, t), at(b, u), at(b, t)), (at(a, t), at(a, u), at(b, u))]
        return out
    if shape in ("pyramidal", "cone", "hipped", "tent"):
        return [((a[0], base, a[1]), (middle[0], top, middle[1]), (b[0], base, b[1])) for a, b in edges]
    return None


def volume(mesh, name, rings, low, high, item, default="#e2d8c6"):
    look = item.get("facade", {})
    wall = look.get("color") or MATERIAL_COLORS.get(look.get("material"), default)
    roof = item.get("roof", {})
    cover = roof.get("color") or MATERIAL_COLORS.get(roof.get("material"), "#8b9097")
    rise = min(roof.get("height", 0), high - low - 0.1)
    faces = roof_faces(rings[0], high - rise, high, roof.get("shape")) if rise > 0 and len(rings) == 1 else None
    if faces:
        mesh.add(name, prism(rings, low, high - rise, cap=False), wall)
        mesh.add(name + "_roof", faces, cover)
    else:
        mesh.add(name, prism(rings, low, high, cap=False), wall)
        flat = prism(rings, high - 0.01, high)
        mesh.add(name + "_roof", flat, cover)


def wall_faces(a, b, low, high, thickness, openings):
    """A straight wall with its doors and windows cut out."""
    length = math.dist(a, b)
    if length < 0.02:
        return []
    ux, uz = (b[0] - a[0]) / length, (b[1] - a[1]) / length
    cuts = []
    for opening in openings:
        x, z = opening["at"][0] - a[0], opening["at"][1] - a[1]
        along = x * ux + z * uz
        half = opening.get("width", 0.9) / 2
        if along + half > 0.02 and along - half < length - 0.02:
            sill = opening.get("sill", 0)
            cuts.append((max(0, along - half), min(length, along + half), low + sill, min(high, low + sill + opening.get("height", 2.1))))
    stops = sorted({0, length, *(c[0] for c in cuts), *(c[1] for c in cuts)})
    out = []
    nx, nz = -uz * thickness / 2, ux * thickness / 2
    for s, e in zip(stops, stops[1:]):
        if e - s < 1e-4:
            continue
        spans, middle = [(low, high)], (s + e) / 2
        for c in cuts:
            if c[0] < middle < c[1]:
                spans = [(l, h) for l0, h0 in spans for l, h in ((l0, min(h0, c[2])), (max(l0, c[3]), h0)) if h - l > 1e-3]
        for l, h in spans:
            ring = [(a[0] + ux * t + nx * k, a[1] + uz * t + nz * k) for t, k in ((s, 1), (e, 1), (e, -1), (s, -1))]
            out += prism([ring], l, h, floor=True)
    return out


def build_level(mesh, place, building, level, base, cut=None):
    """Floor, walls and things of one level, in the building's own metres."""
    height = cut or level.get("height", 3) - 0.25
    prefix = level["id"]
    edge = outline_of(building, level)
    rooms = [r for r in level.get("rooms", []) if r.get("outline")]
    openings = level.get("openings", [])
    shafts = [[tuple(p) for p in c["outline"]] for c in building.get("circulation", []) if c.get("outline") and level["id"] in c["levels"]]
    holes = [[tuple(p) for p in h] for h in level.get("holes", [])]
    if edge:
        mesh.add(prefix + "_floor", prism([edge] + holes, base - 0.2, base - 0.02, floor=True), "#cfc9bd")
    for room in rooms:
        rings = [[tuple(p) for p in room["outline"]]] + [[tuple(p) for p in h] for h in room.get("holes", [])]
        color = MATERIAL_COLORS.get(room.get("floor"), ROOM_COLORS.get(Words().lists["room"].get(room["kind"], {}).get("group"), "#e6e0d4"))
        mesh.add(room["id"], prism(rings, base - 0.02, base + room.get("y", 0) + 0.005), color)
    walls, seen = [], set()

    def wall(a, b, thickness, top, color):
        key = tuple(sorted((tuple(round(v, 1) for v in a), tuple(round(v, 1) for v in b))))
        if key in seen:
            return
        seen.add(key)
        near = [o for o in openings if to_segment(o["at"], a, b) < 0.45]
        walls.append((wall_faces(a, b, base, base + min(top, height), thickness, near), color))
    for one in level.get("walls", []):
        wall(tuple(one["from"]), tuple(one["to"]), one.get("thickness", 0.1), one.get("height", height), "#a9cbd9" if one.get("kind") == "glazing" else "#efe9dd")
    if edge:
        for a, b in zip(edge, edge[1:] + edge[:1]):
            wall(a, b, 0.25, height, "#e3d9c8")
    for ring in [[tuple(p) for p in r["outline"]] for r in rooms] + shafts:
        for a, b in zip(ring, ring[1:] + ring[:1]):
            wall(a, b, 0.1, height, "#f1ece1")
    for color in dict.fromkeys(c for _, c in walls):
        mesh.add(f"{prefix}_walls_{color[1:]}", [t for faces, c in walls if c == color for t in faces], color)
    for one in building.get("circulation", []):
        if level["id"] not in one["levels"] or not one.get("outline") or one["kind"] != "stair":
            continue
        ring = [tuple(p) for p in one["outline"]]
        if len(ring) == 4:
            a, b, c, d = ring if math.dist(ring[0], ring[1]) >= math.dist(ring[1], ring[2]) else ring[1:] + ring[:1]
            top = min(level.get("height", 3), height)
            steps = max(3, round(top / one.get("riser", 0.17)))
            faces = []
            for i in range(steps):
                s, e = i / steps, (i + 1) / steps
                mix = lambda p, q, t: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
                faces += prism([[mix(a, b, s), mix(a, b, e), mix(d, c, e), mix(d, c, s)]], base, base + top * (i + 1) / steps)
            mesh.add(f"{prefix}_{one['id']}", faces, "#c7b79c")
    for raw in level.get("objects", []):
        item = place.filled(raw)
        size = item.get("size", [0.5, 0.8, 0.5])
        color = item.get("color") or MATERIAL_COLORS.get(item.get("material"), "#b98d6a")
        spots = [list(item["at"]) + [item.get("heading", 0)]] if "at" in item else item.get("repeat", [])
        faces = []
        for p in spots:
            angle = p[2] if len(p) > 2 else item.get("heading", 0)
            ring = [turn((sx * size[0] / 2, sz * size[2] / 2), angle) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            low = base + item.get("y", 0)
            faces += prism([[(p[0] + c[0], p[1] + c[1]) for c in ring]], low, low + max(size[1], 0.02), floor=True)
        for a, b in zip(item.get("line", []), item.get("line", [])[1:]):  # a counter, a shelf, a rail
            low = base + item.get("y", 0)
            faces += wall_faces(tuple(a), tuple(b), low, low + max(size[1], 0.02), max(size[2], 0.05), [])
        mesh.add(item["id"], faces, color)


def shifted(triangles, dx, dy, dz, heading):
    out = []
    for face in triangles:
        moved = []
        for x, y, z in face:
            tx, tz = turn((x, z), heading)
            moved.append((tx + dx, y + dy, tz + dz))
        out.append(tuple(moved))
    return out


def cmd_build(args):
    place = Place(args.file)
    mesh = Mesh()
    if args.level:
        building, level = find_level(place, args.level)
        build_level(mesh, place, building, level, 0, args.cut)
        save(args.output, mesh.glb(f"{place.props['name']}, {args.level}", credit_line(place)))
        return 0
    chosen = [b for b in place.items("buildings") if not args.building or b["id"] == args.building]
    if args.building and not chosen:
        raise SystemExit(f"No building \"{args.building}\"")
    centre = (chosen[0]["anchor"]["lon"], chosen[0]["anchor"]["lat"]) if args.building else place.origin()
    frame = Frame(*centre)
    usual, guessed = None if args.building else middle_height(place), []
    _, stands = (None, None) if args.building else ground_for(args, place, frame)
    skipped = raise_buildings(mesh, place, chosen, frame, args.building, args.inside, args.cut, usual, guessed, stands)
    tell_guessed(guessed, usual)
    if not args.building:
        raise_ground(mesh, place, frame, cars=args.cars, stands=stands)
        if stands:
            stands.bases(mesh)
    if skipped:
        print(f"No outline or no height, not built: {', '.join(skipped[:8])}{'…' if len(skipped) > 8 else ''}", file=sys.stderr)
    save(args.output, mesh.glb(place.props["name"], credit_line(place)))
    return 0


def middle_height(place):
    """For a building whose height is not known: the middle one around, when enough are known."""
    known = sorted(b["height"] - b.get("y", 0) for b in place.items("buildings") if b.get("height"))
    return round(known[len(known) // 2], 1) if len(known) > 4 else None


def tell_guessed(guessed, usual):
    if guessed:
        print(f"Height not in the file: {len(guessed)} buildings raised at {usual:g} m, the middle height around, in a paler colour ({', '.join(guessed[:4])}{'…' if len(guessed) > 4 else ''})", file=sys.stderr)


def raise_buildings(mesh, place, chosen, frame, alone=False, inside=False, cut=None, usual=None, guessed=None, stands=None):
    """Plain volumes. Returns the ids of those that cannot be raised. With `usual`, a building without a height gets that one and is listed in `guessed`."""
    skipped = []
    for building in chosen:
        spot = frame.local((building["anchor"]["lon"], building["anchor"]["lat"]))
        angle = 0 if alone else building.get("heading", 0)
        inner = Mesh()
        if building.get("levels") and inside:
            for level in building["levels"]:
                build_level(inner, place, building, level, level["y"], cut)
        else:
            own = Frame(building["anchor"]["lon"], building["anchor"]["lat"])
            low = building.get("y", 0)
            high = building.get("height") or (low + 3.2 * building["floorsAbove"] if building.get("floorsAbove") else None)
            parts = [p for p in building.get("parts", []) if p.get("outline") and "height" in p]
            for part in parts:
                volume(inner, part["id"], [[tuple(p) for p in part["outline"]]], part.get("y", 0), part["height"],
                       {"facade": part.get("facade", building.get("facade", {})), "roof": part.get("roof", {})})
            if not parts and not high and usual and "geometry" in building:
                high, building = low + usual, {"facade": {"color": "#ece7dc"}, "roof": {"color": "#b3b7bb"}, **building}
                guessed.append(building["id"])
            if not parts and high and "geometry" in building:
                for n, group in enumerate(rings_of(building["geometry"])):
                    rings = [[turn(own.local(p), -(building.get("heading") or 0)) for p in ring] for ring in group]
                    volume(inner, building["id"] + (f"_{n + 1}" if n else ""), rings, low, high, building)
            elif not parts:
                skipped.append(building["id"])
        for name, faces, color in inner.nodes:
            mesh.add(name, shifted(faces, spot[0], stands.of[building["id"]]["y"] if stands else 0, spot[1], angle), color)
    return skipped


ROAD, KERB, PAINT = 0.2, 0.32, 0.225  # tops of the asphalt, of the sidewalks and of the markings, in metres above the ground
# Usual size and colour of what the file does not measure, so that a lamp is not a red cube. For drawing only: never written in a file.
USUAL = {
    "bollard": (0.18, 0.9, 0.18, "#4a4d52"), "street_lamp": (0.18, 7, 0.18, "#3c4045"), "traffic_light": (0.25, 3.2, 0.25, "#2b2d30"), "road_sign": (0.6, 2.6, 0.08, "#c9ccd1"),
    "bench": (1.6, 0.5, 0.55, "#8a6a4a"), "bin": (0.5, 1, 0.5, "#4f5a50"), "bike_rack": (0.8, 0.8, 0.08, "#6d7278"), "post_box": (0.5, 1.4, 0.4, "#d7b11f"), "phone_box": (0.9, 2.4, 0.9, "#b3261e"),
    "fire_hydrant": (0.3, 0.8, 0.3, "#b3261e"), "street_cabinet": (0.9, 1.3, 0.4, "#6f7d6c"), "info_board": (1, 2, 0.12, "#5b6a78"), "map_board": (1, 2, 0.12, "#5b6a78"), "plaque": (0.4, 0.4, 0.06, "#8a7a4d"),
    "advertising_column": (1.3, 3.6, 1.3, "#3f5a4a"), "public_toilet": (2, 2.8, 3, "#7d8790"), "bike_sharing_station": (0.6, 1.2, 0.6, "#4a6f8f"), "subway_entrance": (2.4, 1, 4, "#55606a"),
    "statue": (0.9, 2.8, 0.9, "#7a8478"), "sculpture": (1.2, 2.4, 1.2, "#7a8478"), "memorial": (1.2, 2.4, 1.2, "#a79f8e"), "drinking_fountain": (0.4, 1.1, 0.4, "#5a6e62"), "fountain": (6, 0.8, 6, "#a9b7bd"),
    "gate": (1.4, 1.4, 0.1, "#4a4d52"), "tomb": (1.2, 0.3, 2, "#a79f8e"), "obelisk": (1.4, 12, 1.4, "#c2b49a"), "traffic_island": (1.6, 0.35, 3, "#c9c4b8"), "security_camera": (0.12, 0.12, 0.25, "#3c4045"),
    "taxi": (0.3, 2.6, 0.3, "#3c4045"), "observation_deck": (0.1, 0.1, 0.1, "#8b857a"), "car_park_barrier": (2.5, 1, 0.12, "#c9ccd1"),
}
OPEN_ROOFS = {"roof": 4.5, "carport": 2.6}  # building=roof in OpenStreetMap, and a usual height in metres
RAILS = ("rail", "tram_line", "metro_line", "light_rail")
GAUGE = 1.435  # metres between the two rails: the most common gauge
RAIL = ROAD  # top of the rail above the ground: level with the asphalt, one drives over it
PLATFORM = 0.55  # top of a platform above the rail, when the file does not say: 0.55 or 0.76 in the European Union (regulation 1299/2014)
LOW_WALLS = {"kerb": (0.2, KERB), "fence": (0.06, 1.1), "wall": (0.3, 1.6), "retaining_wall": (0.35, 1), "hedge": (0.8, 1.2), "railing": (0.06, 1)}


def ribbon(points, left, right, top, low=None):
    """A strip along a line, from `left` to `right` of it (right is positive), without gaps in the bends."""
    a, b = aside(points, left), aside(points, right)
    faces = []
    for i in range(len(points) - 1):
        p, q, r, s = a[i], a[i + 1], b[i + 1], b[i]
        up = lambda v, y: (v[0], y, v[1])
        faces += [(up(p, top), up(s, top), up(r, top)), (up(p, top), up(r, top), up(q, top))]
        if low is not None:
            for u, v in ((p, q), (r, s)):
                faces += [(up(u, low), up(u, top), up(v, top)), (up(u, low), up(v, top), up(v, low))]
    return faces


def raise_rails(mesh, ways, frame, lay):
    """Tracks at their real size: stones, sleepers and two rails, 1.435 m apart. In a street, a tram has its rails only."""
    sleepers = 0
    for item in ways:
        half, street = item.get("gauge", GAUGE) / 2, item["kind"] == "tram_line"
        stones, wood, steel = [], [], []
        for line in lines_of(item["geometry"]):
            points = clean([frame.local(p) for p in line])
            if len(points) < 2:
                continue
            if not street:
                stones += ribbon(points, -1.7, 1.7, RAIL - 0.15, -0.1)
                at, size = 0.3, long(points)
                while at < size and sleepers < 40000:  # one every 60 cm; a whole region would be too heavy
                    (x, z), (ux, uz) = along(points, at)
                    a, b, c, d = [(x + ux * u - uz * v, RAIL - 0.13, z + uz * u + ux * v) for u, v in ((-0.13, -1.3), (-0.13, 1.3), (0.13, 1.3), (0.13, -1.3))]
                    wood += [(a, b, c), (a, c, d)]
                    at, sleepers = at + 0.6, sleepers + 1
            for side in (-half, half):
                steel += ribbon(points, side - 0.036, side + 0.036, RAIL, RAIL - 0.15)
        for part, faces, color in (("stones", stones, "#9a938a"), ("sleepers", wood, "#6b6259"), ("rails", steel, "#5d6167")):
            if faces:
                mesh.add(f'{item["id"]}_{part}', lay(item, faces), color)


def disc(spot, radius, top, sides=20):
    ring = [(spot[0] + radius * math.cos(i * 2 * math.pi / sides), top, spot[1] + radius * math.sin(i * 2 * math.pi / sides)) for i in range(sides)]
    return [((spot[0], top, spot[1]), b, a) for a, b in zip(ring, ring[1:] + ring[:1])]


def block(spot, size, heading, low, faces=None):
    x, z = spot
    ring = [turn((sx * size[0] / 2, sz * size[2] / 2), heading) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return prism([[(x + c[0], z + c[1]) for c in ring]], low, low + size[1], floor=True)


def cars_on(net):
    """Where cars stand on the lanes, to see at a glance how one drives: (spot, direction, heading, piece of road)."""
    n = 0
    for lane in net.lanes:
        size = long(lane["line"])
        if lane["reserved"] or lane["piece"]["way"].get("tunnel") or size < 12 or lane["piece"]["single"] and not lane["forward"] or net.rules.class_of(lane["piece"]["way"]) in ("service", "track"):
            continue
        at = 6 + (lane["index"] * 7 + len(lane["id"]) * 3) % 9
        while at < size - 4:
            spot, (ux, uz) = along(lane["line"], at)
            yield spot, (ux, uz), math.degrees(math.atan2(-ux, uz)), lane["piece"]
            n += 1
            at += 17 + (n * 11) % 23


def bridged(way):
    return bool(way.get("bridge")) and not way.get("tunnel")


def decks_of(place, frame, relief=None):
    """Footbridges that stairs climb to: for each one, its two ends and how high they are above the ground."""
    def ends(way):
        return [line for line in (clean([frame.local(p) for p in line]) for line in lines_of(way["geometry"])) if len(line) > 1]
    feet = [p for way in place.items("ways") if way["kind"] == "steps" and not bridged(way) for line in ends(way) for p in (line[0], line[-1])]
    out = {}
    for way in place.items("ways"):
        if bridged(way) and way["kind"] in ("footway", "path", "cycle_path", "pedestrian_street"):
            for line in ends(way):
                if any(math.dist(foot, end) < 1.5 for foot in feet for end in (line[0], line[-1])):
                    deck = relief.over(line, way.get("layer", 0)) if relief else None
                    out.setdefault(way["id"], []).extend((p, deck(*p) - relief.at(*p) if relief else 5 * max(way.get("layer", 1), 1)) for p in (line[0], line[-1]))
    return out


def flight(points, half, low, high):
    """Stairs in the air, from one height to another: one tread every 17 cm up."""
    size, faces = long(points), []
    count = max(2, round(abs(high - low) / 0.17))
    for n in range(count):
        (ax, az), (bx, bz) = along(points, size * n / count)[0], along(points, size * (n + 1) / count)[0]
        k = half / max(math.dist((ax, az), (bx, bz)), 1e-6)
        nx, nz, y = -(bz - az) * k, (bx - ax) * k, low + (high - low) * (n + (high > low)) / count
        faces += prism([[(ax - nx, az - nz), (bx - nx, bz - nz), (bx + nx, bz + nz), (ax + nx, az + nz)]], y - 0.2, y)
    return faces


def raise_roads(mesh, net, cars=False, relief=None):
    """Roads at their real width: asphalt, lane lines, crossings, stop lines, lights and signs, and cars on the right side of the road."""
    asphalt, white, yellow, sign_red, posts, lamps = [], [], [], [], [], []
    shown, look = [p for p in net.pieces if not p["way"].get("tunnel")], net.rules.painted(net.place)

    def lay(piece, faces):
        """Follow the ground, or pass over it."""
        if not relief:
            return faces
        if piece and bridged(piece["way"]):
            deck = relief.over(piece["points"], piece["way"].get("layer", 0))
            return [tuple((p[0], p[1] + deck(p[0], p[2]), p[2]) for p in face) for face in faces]
        return relief.drape(faces)
    stand = relief.stand if relief else lambda spot, faces, way=None: faces

    def paint_line(piece, line, offset, color, height, half=0.07, dashes=None):
        """One line on the ground, whole or broken into [mark, gap]."""
        size, at = long(line), 0
        pot = yellow if color == "yellow" else white
        while at < size - (1 if dashes else 0):
            end = min(at + dashes[0], size) if dashes else size
            pot.extend(lay(piece, ribbon(cut_line(line, at, end) if dashes else line, offset - half, offset + half, height)))
            at += sum(dashes) if dashes else size
    for piece in shown:
        lift = ROAD + (0 if relief else 5 * max(piece["way"].get("layer", 0), 0) * bool(piece["way"].get("bridge")))
        half = piece["width"] / 2
        soft = piece["way"].get("surface") in ("gravel", "dirt", "grass", "sand")
        mesh_faces = [] if piece.get("outlined") else lay(piece, ribbon(piece["points"], -half, half, lift, lift - 0.3))  # drawn by its own outline
        if soft:
            mesh.add(piece["id"], mesh_faces, "#b9a888")
        else:
            asphalt += mesh_faces
        walk = piece["way"].get("sidewalk", {})
        for side, sign in (("left", -1), ("right", 1)):
            if walk.get(side):
                a, b = sorted((sign * half, sign * (half + walk[side])))
                mesh.add(f"{piece['id']}_sidewalk_{side}", lay(piece, ribbon(piece["points"], a, b, KERB, 0)), "#cfc8ba")
        inner = cut_line(piece["points"], piece["gapFrom"] + 1, piece["length"] - piece["gapTo"] - 1) if piece["length"] > piece["gapFrom"] + piece["gapTo"] + 6 else []
        edge, paint = piece["lane"] * (piece["ahead"] + piece["back"]) / 2, lift + PAINT - ROAD
        for i in range(1, piece["ahead"] + piece["back"]) if inner and not soft else ():
            offset = (edge - i * piece["lane"]) * net.hand
            if i != piece["ahead"]:
                if piece["way"].get("laneMarkings", True):
                    paint_line(piece, inner, offset, "white", paint, dashes=net.rules.dashes(net.place, piece, look, "lane"))
                continue
            kind = net.rules.center(piece, look)  # between the two directions
            if kind == "none":
                continue
            lines = ["solid", "solid"] if kind == "double" else kind.split("_")
            firm = look["fourLanes"]["color"] if kind == look.get("fourLanes", {}).get("kind") else look["noCrossing"]["color"]
            for n, one in enumerate(lines):
                beside = 0 if len(lines) == 1 else (n * 2 - 1) * 0.12
                paint_line(piece, inner, offset + beside, firm if one == "solid" else look["color"], paint, 0.08 if len(lines) == 1 else 0.06, net.rules.dashes(net.place, piece, look, "broken") if one == "broken" else None)
        for side, sign in (("left", -1), ("right", 1)) if inner and not soft else ():
            rule = {"no_stopping": "noStopping", "no_parking": "noParking"}.get(piece["way"].get("kerbLine", {}).get(side))
            for n in range(2 if rule and look[rule]["kind"] == "double" else 1 if rule else 0):
                paint_line(piece, inner, sign * (half - 0.15 - n * 0.2), look[rule]["color"], paint, 0.05, look["broken"] if look[rule]["kind"] == "broken" else None)
    for node, ends in net.nodes.items():  # round the joints
        widths = sorted((p["width"] / 2 for p, _ in ends if not p["way"].get("tunnel") and not p.get("outlined")), reverse=True)
        if len(widths) > 1 and not any(p["way"].get("bridge") for p, _ in ends):
            asphalt += lay(None, disc(net.frame.local(node), widths[1], ROAD))
    mesh.add("roads", asphalt, "#5b5d63")
    for control in net.controls:
        piece, one = control["piece"], control["one"]
        if piece["way"].get("tunnel"):
            continue
        spot, (dx, dz) = along(piece["points"], control["at"])
        half = piece["width"] / 2
        if one["kind"] == "crossing":
            for i in range(int(piece["width"]) if one.get("marked", True) else 0):
                s = -half + 0.5 + i
                centre = (spot[0] - dz * s, spot[1] + dx * s)
                white += lay(piece, ribbon([(centre[0] - dx * 1.5, centre[1] - dz * 1.5), (centre[0] + dx * 1.5, centre[1] + dz * 1.5)], -0.25, 0.25, PAINT + 0.005))
            continue
        if one["kind"] == "speed_bump":
            white += lay(piece, ribbon([(spot[0] - dx * 0.6, spot[1] - dz * 0.6), (spot[0] + dx * 0.6, spot[1] + dz * 0.6)], -half, half, PAINT + 0.06))
            continue
        for lane in piece["lanes"]:
            if lane["reserved"] or one.get("direction", "both") not in ("both", "forward" if lane["forward"] else "backward"):
                continue
            at, (ux, uz) = along(lane["line"], where_on(lane["line"], control["spot"])[0])
            h, back = piece["lane"] / 2, 0.25 if one["kind"] == "stop" else 0.15
            if one["kind"] == "give_way":
                for s in range(int(piece["lane"])):
                    o = -h + 0.5 + s
                    c = (at[0] - uz * o, at[1] + ux * o)
                    white += lay(piece, ribbon([(c[0] - ux * back, c[1] - uz * back), (c[0] + ux * back, c[1] + uz * back)], -0.25, 0.25, PAINT))
            else:
                white += lay(piece, ribbon([(at[0] - ux * back, at[1] - uz * back), (at[0] + ux * back, at[1] + uz * back)], -h, h, PAINT))
            if lane["index"] == 1:
                side = net.hand * (h + 0.7)
                foot = (at[0] - uz * side, at[1] + ux * side)
                heading = math.degrees(math.atan2(-ux, uz))  # its face looks at the driver
                posts += stand(foot, block(foot, (0.1, 3 if one["kind"] == "traffic_light" else 2.2, 0.1), heading, 0))
                front = (foot[0] - ux * 0.08, foot[1] - uz * 0.08)
                if one["kind"] == "traffic_light":
                    posts += stand(foot, block(foot, (0.32, 0.95, 0.26), heading, 2.6))
                    for n, color in enumerate(("#2fb344", "#f5b301", "#e5383b")):
                        lamps.append((color, stand(foot, block((foot[0] - ux * 0.14, foot[1] - uz * 0.14), (0.2, 0.2, 0.04), heading, 2.7 + n * 0.28))))
                elif one["kind"] == "stop":
                    sign_red += stand(foot, block(front, (0.75, 0.75, 0.04), heading, 2.1))
                elif one["kind"] == "give_way":
                    sign_red += stand(foot, block(front, (0.8, 0.18, 0.04), heading, 2.6) + block(front, (0.4, 0.3, 0.04), heading, 2.3))
    mesh.add("markings", white, "#f4f3ee")
    mesh.add("markings_yellow", yellow, "#e9b824")
    mesh.add("signal_posts", posts, "#33363a")
    mesh.add("signs", sign_red, "#c8102e")
    for color in dict.fromkeys(c for c, _ in lamps):
        mesh.add("lamps_" + color[1:], [f for c, faces in lamps if c == color for f in faces], color)
    if cars:
        paints = ("#e9e9ea", "#2f3338", "#8c9196", "#b3352b", "#2f5d8c", "#d9c9a3")
        bodies, glass, front, rear = {}, [], [], []
        for n, (spot, (ux, uz), heading, piece) in enumerate(cars_on(net)):
            ahead = lambda d, s=0: (spot[0] + ux * d - uz * s, spot[1] + uz * d + ux * s)
            rest = lambda faces: lay(piece, faces) if bridged(piece["way"]) else stand(spot, faces, (ux, uz))
            bodies.setdefault(paints[n * 5 % 6], []).extend(rest(block(spot, (1.8, 0.75, 4.3), heading, ROAD + 0.25)))
            glass += rest(block(ahead(-0.25), (1.6, 0.55, 2.3), heading, ROAD + 1))
            for s in (-0.6, 0.6):
                front += rest(block(ahead(2.17, s), (0.4, 0.18, 0.06), heading, ROAD + 0.65))
                rear += rest(block(ahead(-2.17, s), (0.4, 0.18, 0.06), heading, ROAD + 0.65))
        for color, faces in bodies.items():
            mesh.add("cars_" + color[1:], faces, color)
        mesh.add("cars_glass", glass, "#1f2830")
        mesh.add("cars_front", front, "#fff7d6")
        mesh.add("cars_rear", rear, "#d3201f")


def raise_ground(mesh, place, frame, modelled=(), cars=False, stands=None):
    """Ground, streets and things outdoors, as plain volumes. With `stands`, they follow the slope."""
    words, relief = Words(), stands.relief if stands else None
    drape = relief.drape if relief else lambda faces: faces
    stand = relief.stand if relief else lambda spot, faces: faces
    if relief:
        mesh.add("ground", relief.faces(3), "#d5cfc2")
    for n, group in enumerate(rings_of(place.data["geometry"]) if not relief else ()):  # a plain ground under everything, where the place has an outline
        mesh.add("ground" + (f"_{n + 1}" if n else ""), prism([[frame.local(p) for p in ring] for ring in group], -0.8, -0.02), "#d5cfc2")
    tracks = [[frame.local(p) for p in line] for w in place.items("ways") if w["kind"] in RAILS and w["kind"] != "tram_line" for line in lines_of(w["geometry"])]

    def beside_rails(ring):
        """Is there a track along this platform? Its middle is less than 3 m from the edge."""
        ring = [frame.local(p) for p in ring]
        spots = [((1 - u) * a[0] + u * b[0], (1 - u) * a[1] + u * b[1]) for a, b in zip(ring, ring[1:] + ring[:1]) for u in (0, 0.5)]
        return any(to_segment(spot, a, b) < 3 for line in tracks for a, b in zip(line, line[1:]) for spot in spots)
    for n, item in enumerate(sorted(place.items("areas"), key=lambda a: -sum(abs(signed_area(g[0])) for g in rings_of(a["geometry"])))):
        group_name = words.lists["area"].get(item["kind"], {}).get("group")
        color = item.get("color") or AREA_WORDS.get(item["kind"]) or AREA_COLORS.get(group_name, "#e4e0d8")
        if item["kind"] in ("runway", "taxiway") and item.get("surface") in ("grass", "dirt", "gravel", "sand") and "color" not in item:
            color = AREA_WORDS["sports_pitch"] if item["surface"] == "grass" else "#cbbd9f"
        step = 0.008 * min(n, 18) + (0.04 if relief else 0)
        for group in rings_of(item["geometry"]):
            top = item.get("y", 0) + step + (0.02 if group_name == "water_areas" else 0)
            if item["kind"] == "road":
                top, color = item.get("y", 0) + ROAD, item.get("color", "#5b5d63")
            elif item["kind"] == "platform":
                rails, high = beside_rails(group[0]), item.get("quay", {}).get("height")
                top = item.get("y", (RAIL if rails else 0) + high if high is not None else RAIL + PLATFORM if rails else KERB)
            mesh.add(item["id"], drape(prism([[frame.local(p) for p in ring] for ring in group], min(top - 0.4, 0) if item["kind"] == "platform" else top - 0.4, top)), color)
    net = RoadNet(place, frame)
    if net.ways:
        raise_roads(mesh, net, cars, relief)

    def lay(item, faces):
        """Follow the ground, or pass over it."""
        if relief and bridged(item):
            deck = relief.over([p for line in lines_of(item["geometry"]) for p in clean([frame.local(q) for q in line])], item.get("layer", 0))
            return [tuple((p[0], p[1] + deck(p[0], p[2]), p[2]) for p in face) for face in faces]
        return drape(faces)
    raise_rails(mesh, [w for w in place.items("ways") if not w.get("tunnel") and words.lists["way"].get(w["kind"], {}).get("group") == "rails" and w["kind"] in RAILS], frame, lay)
    decks = decks_of(place, frame, relief)
    for item in place.items("ways"):
        group = words.lists["way"].get(item["kind"], {}).get("group")
        if item.get("tunnel") or group == "rails" or item["kind"] == "crosswalk" or item in net.ways:
            continue
        width = item.get("width", WAY_WIDTHS.get(item["kind"], 3)) / 2
        top = 0.16 if group == "water_ways" else 0.18 if item["kind"] == "pedestrian_street" else 0.17
        faces = []
        for line in lines_of(item["geometry"]):
            points = clean([frame.local(p) for p in line])
            if len(points) > 1:
                strip = ribbon(points, -width, width, top, 0)
                climb = [max([high for deck in decks.values() for spot, high in deck if math.dist(spot, end) < 1.5], default=0) for end in (points[0], points[-1])] if item["kind"] == "steps" else [0, 0]
                if climb[0] != climb[1]:
                    strip = flight(points, width, *[high + (relief.at(*end) if relief else 0) + top for high, end in zip(climb, (points[0], points[-1]))])
                elif item["id"] in decks and not relief:
                    high = top + decks[item["id"]][0][1]
                    strip = ribbon(points, -width, width, high, high - 0.3)
                elif relief and bridged(item):
                    deck = relief.over(points, item.get("layer", 0))
                    strip = [tuple((p[0], p[1] + deck(p[0], p[2]), p[2]) for p in face) for face in strip]
                elif relief and item["kind"] == "steps":
                    strip = relief.treads(points, width)
                else:
                    strip = drape(strip)
                faces += strip
        mesh.add(item["id"], faces, "#7fb3d1" if group == "water_ways" else "#cfc8ba" if item["kind"] == "sidewalk" else AREA_WORDS["taxiway"] if item["kind"] == "taxiway" else "#d9cfba")
    for raw in place.items("objects"):
        item = place.filled(raw)
        if item["id"] in modelled:
            continue
        kind = item.get("object")
        spots = [frame.local(p) for p in item.get("repeat", [])]
        if "anchor" in item:
            spots.append(frame.local((item["anchor"]["lon"], item["anchor"]["lat"])))
        faces, trunk = [], []
        usual = USUAL.get(kind, (0.5, 0.9, 0.5, "#8b857a"))
        size, color = item.get("size", usual[:3]), item.get("color", usual[3])
        for n, (x, z) in enumerate(spots):
            if kind == "tree":
                tall = item.get("size") or [5 + n * 7 % 5 * 0.3, 8 + n * 5 % 7 * 0.35, 5]
                circle = lambda r, y=0: [(x + r * math.cos(i * math.pi / 4 + y), z + r * math.sin(i * math.pi / 4 + y)) for i in range(8)]
                trunk += stand((x, z), prism([circle(0.18)], -0.3 if relief else 0, tall[1] * 0.4))
                faces += stand((x, z), prism([circle(tall[0] / 2, n)], tall[1] * 0.35, tall[1] * 0.75, cap=False, floor=True) + roof_faces(circle(tall[0] / 2, n), tall[1] * 0.75, tall[1], "dome"))
            else:
                faces += stand((x, z), block((x, z), size, item.get("heading", 0), item.get("y", 0)))
        if "geometry" in item and kind in LOW_WALLS:
            thick, tall = LOW_WALLS[kind]
            shape = item["geometry"]
            for line in lines_of(shape) + [group[0] + group[0][:1] for group in rings_of(shape)]:
                points = clean([frame.local(p) for p in line])
                top = item.get("size", [0, tall])[1]
                if len(points) > 1 and kind in ("fence", "railing"):  # one sees through a fence: two rails and posts
                    for y in (top, top * 0.45):
                        faces += drape(ribbon(points, -0.03, 0.03, y, y - 0.06))
                    for n in range(int(long(points) / 2.5) + 1):
                        post = along(points, n * 2.5)[0]
                        faces += stand(post, block(post, (0.06, top, 0.06), 0, 0))
                elif len(points) > 1:
                    faces += drape(ribbon(points, -thick / 2, thick / 2, top, 0))
            color = item.get("color", "#6f9a55" if kind == "hedge" else "#bdb6a8" if kind in ("kerb", "wall", "retaining_wall") else "#4a4d52")
        mesh.add(item["id"], faces, "#6f9a55" if kind == "tree" else color)
        mesh.add(item["id"] + "_trunks", trunk, "#7a5b3f")


# ---------------------------------------------------------------- one .glb for every engine

NUMBERS = {5120: ("b", 1, 127), 5121: ("B", 1, 255), 5122: ("h", 2, 32767), 5123: ("H", 2, 65535), 5125: ("I", 4, 1), 5126: ("f", 4, 1)}
WIDTHS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT2": 4, "MAT3": 9, "MAT4": 16}
CLOSED = {"KHR_draco_mesh_compression": "Draco", "KHR_texture_basisu": "KTX2 images", "KHR_meshopt_compression": "a recent Meshopt"}
REMEDY = {"KHR_draco_mesh_compression": "open it in Blender and export it again", "KHR_meshopt_compression": "open it in Blender and export it again",
          "KHR_texture_basisu": "decompress it first, for example with npx @gltf-transform/cli ktxdecompress in.glb out.glb"}


def unpack_vertices(data, count, size):
    """EXT_meshopt_compression, mode ATTRIBUTES."""
    if not data or data[0] != 0xA0 or not 0 < size <= 256 or size % 4:
        raise ValueError("has compressed points this program does not know")
    out = bytearray(count * size)
    last = list(data[len(data) - size:])
    at, step = 1, min((8192 // size) & ~15, 256)
    for start in range(0, count, step):
        rows = min(step, count - start)
        groups = (rows + 15) // 16
        for k in range(size):
            header = at
            at += (groups + 3) // 4
            value, place = last[k], start * size + k
            for g in range(groups):
                bits = data[header + g // 4] >> (g % 4 * 2) & 3
                if bits == 0:
                    group = bytes(16)
                elif bits == 3:
                    group = data[at:at + 16]
                    at += 16
                else:
                    wide = bits * 2
                    top, extra = (1 << wide) - 1, at + 2 * wide
                    group = bytearray()
                    for byte in data[at:at + 2 * wide]:
                        for shift in range(8 - wide, -1, -wide):
                            code = byte >> shift & top
                            if code == top:
                                code = data[extra]
                                extra += 1
                            group.append(code)
                    at = extra
                for code in group[:rows - g * 16]:
                    value = value + ((code >> 1) ^ -(code & 1)) & 255
                    out[place] = value
                    place += size
            last[k] = value
    return out


def unpack_triangles(data, count):
    """EXT_meshopt_compression, mode TRIANGLES. Returns the indices."""
    if not data or data[0] & 0xF0 != 0xE0 or data[0] & 15 > 1 or count % 3 or len(data) < 17 + count // 3:
        raise ValueError("has compressed triangles this program does not know")
    edges, points, out = [(0, 0)] * 16, [0] * 16, []
    e = v = fresh = last = 0
    limit = 13 if data[0] & 15 else 15
    at, table = 1 + count // 3, len(data) - 16

    def free():
        nonlocal at, last
        value = shift = 0
        while True:
            byte = data[at]
            at += 1
            value |= (byte & 127) << shift
            shift += 7
            if byte < 128 or shift > 28:
                break
        last = last + ((value >> 1) ^ -(value & 1)) & 0xFFFFFFFF
        return last

    def keep(point):
        nonlocal v
        points[v & 15] = point
        v += 1

    def edge(a, b):
        nonlocal e
        edges[e & 15] = (a, b)
        e += 1
    for code in data[1:1 + count // 3]:
        if code < 0xF0:
            a, b = edges[(e - 1 - (code >> 4)) & 15]
            low = code & 15
            if low == 0:
                c = fresh
                fresh += 1
                keep(c)
            elif low < limit:
                c = points[(v - 1 - low) & 15]
            else:
                c = free() if low == 15 else last + (1 if low == 14 else -1) & 0xFFFFFFFF
                last = c
                keep(c)
            edge(c, b)
            edge(a, c)
        else:
            first = 0
            if code < 0xFE:
                pair = data[table + (code & 15)]
            else:
                pair = data[at]
                at += 1
                first = 0 if code == 0xFE else 15
                if pair == 0:
                    fresh = 0
            high, low = pair >> 4, pair & 15
            known = list(points)
            a = fresh if first == 0 else 0
            fresh += first == 0
            b = fresh if high == 0 else known[(v - high) & 15]
            fresh += high == 0
            c = fresh if low == 0 else known[(v - low) & 15]
            fresh += low == 0
            if code >= 0xFE:
                a = free() if first == 15 else a
                b = free() if high == 15 else b
                c = free() if low == 15 else c
            keep(a)
            if high in (0, 15) and (high == 0 or code >= 0xFE):
                keep(b)
            if low in (0, 15) and (low == 0 or code >= 0xFE):
                keep(c)
            edge(b, a)
            edge(c, b)
            edge(a, c)
        out += (a, b, c)
    return out


def unpack_list(data, count):
    """EXT_meshopt_compression, mode INDICES."""
    if not data or data[0] & 0xF0 != 0xD0:
        raise ValueError("has a compressed list this program does not know")
    out, last, at = [], [0, 0], 1
    for _ in range(count):
        value = shift = 0
        while True:
            byte = data[at]
            at += 1
            value |= (byte & 127) << shift
            shift += 7
            if byte < 128 or shift > 28:
                break
        side, value = value & 1, value >> 1
        last[side] = last[side] + ((value >> 1) ^ -(value & 1)) & 0xFFFFFFFF
        out.append(last[side])
    return out


def unfilter(raw, count, size, name):
    """The filters of EXT_meshopt_compression."""
    near = lambda x: int(x + (0.5 if x >= 0 else -0.5))
    if name == "EXPONENTIAL":
        words = struct.unpack(f"<{count * size // 4}I", raw)
        return struct.pack(f"<{len(words)}f", *(((w & 0xFFFFFF) - (w >> 23 & 1) * 0x1000000) * 2.0 ** ((w >> 24) - (w >> 31) * 256) for w in words))
    kind, top = ("b", 127) if size == 4 else ("h", 32767)
    values = list(struct.unpack(f"<{count * 4}{kind}", raw))
    for i in range(0, count * 4, 4):
        x, y, z, w = values[i:i + 4]
        if name == "OCTAHEDRAL":
            z -= abs(x) + abs(y)
            fold = min(z, 0)
            x, y = x + (fold if x >= 0 else -fold), y + (fold if y >= 0 else -fold)
            ratio = top / (math.sqrt(x * x + y * y + z * z) or 1)
            values[i:i + 3] = [near(x * ratio), near(y * ratio), near(z * ratio)]
        elif name == "QUATERNION":
            ratio = 1 / math.sqrt(2) / (w | 3)
            x, y, z = x * ratio, y * ratio, z * ratio
            for n, one in enumerate((math.sqrt(max(0, 1 - x * x - y * y - z * z)), x, y, z)):
                values[i + ((w & 3) + n) % 4] = near(one * 32767)
        else:
            raise ValueError(f"needs the unknown filter {name}")
    return struct.pack(f"<{len(values)}{kind}", *values)


class Assembly:
    """Several .glb put in one, without compression, each at its place."""

    def __init__(self):
        self.lists = {k: [] for k in ("accessors", "bufferViews", "images", "samplers", "textures", "materials", "meshes", "nodes", "skins", "animations")}
        self.lights, self.chunks, self.size, self.used, self.required, self.roots = [], [], 0, set(), set(), []

    def add(self, kind, item):
        self.lists[kind].append(item)
        return len(self.lists[kind]) - 1

    def store(self, data, **more):
        pad = b"\0" * (-self.size % 4)
        self.chunks += [pad, bytes(data)]
        view = self.add("bufferViews", {"buffer": 0, "byteOffset": self.size + len(pad), "byteLength": len(data), **more})
        self.size += len(pad) + len(data)
        return view

    def glb(self, title, credit):
        head = {"asset": {"version": "2.0", "generator": AGENT, **({"copyright": credit} if credit else {}), "extras": {"title": title}}, "scene": 0, "scenes": [{"name": title, "nodes": self.roots}],
                **{k: v for k, v in self.lists.items() if v}, "buffers": [{"byteLength": self.size}]}
        if self.lights:
            head["extensions"] = {"KHR_lights_punctual": {"lights": self.lights}}
        if self.used:
            head["extensionsUsed"] = sorted(self.used)
        if self.required:
            head["extensionsRequired"] = sorted(self.required)
        head = json.dumps(head, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        head += b" " * (-len(head) % 4)
        body = b"".join(self.chunks)
        body += b"\0" * (-len(body) % 4)
        return (struct.pack("<4sII", b"glTF", 2, 28 + len(head) + len(body)) + struct.pack("<I4s", len(head), b"JSON") + head
                + struct.pack("<I4s", len(body), b"BIN\0") + body)


class Source:
    """One .glb read to be copied, part by part, in an Assembly. What is used twice is copied once."""

    def __init__(self, glb, into):
        self.json, self.body, self.into, self.done = glb.json, glb.body, into, {}
        for name in glb.requires:
            if name in CLOSED:
                raise ValueError(f"is compressed with {CLOSED[name]}, which this program cannot undo: {REMEDY[name]}")
        packed = {"EXT_meshopt_compression", "KHR_mesh_quantization"}
        self.drop = packed | {"KHR_materials_variants"}
        into.used |= set(self.json.get("extensionsUsed", [])) - self.drop
        into.required |= set(glb.requires) - packed

    def once(self, kind, index, make):
        if (kind, index) not in self.done:
            self.done[kind, index] = make(self.json[kind][index])
        return self.done[kind, index]

    def slim(self, item):
        """The same thing without the extensions that are undone here."""
        item = dict(item)
        if "extensions" in item:
            left = {k: v for k, v in item["extensions"].items() if k not in self.drop}
            item.pop("extensions")
            if left:
                item["extensions"] = left
        return item

    def raw(self, index):
        """The bytes of a view, decompressed, and its stride."""
        def make(view):
            packed = view.get("extensions", {}).get("EXT_meshopt_compression")
            if not packed:
                self.inside(view)
                start = view.get("byteOffset", 0)
                return self.body[start:start + view["byteLength"]], view.get("byteStride")
            self.inside(packed)
            start = packed.get("byteOffset", 0)
            data, count, size = self.body[start:start + packed["byteLength"]], packed["count"], packed["byteStride"]
            if packed["mode"] == "ATTRIBUTES":
                data = unpack_vertices(data, count, size)
                if packed.get("filter", "NONE") != "NONE":
                    data = unfilter(data, count, size, packed["filter"])
                return bytes(data), view.get("byteStride")
            values = unpack_triangles(data, count) if packed["mode"] == "TRIANGLES" else unpack_list(data, count)
            return struct.pack(f"<{count}{'H' if size == 2 else 'I'}", *values), None
        if ("raw", index) not in self.done:
            self.done["raw", index] = make(self.json["bufferViews"][index])
        return self.done["raw", index]

    def inside(self, view):
        if view.get("buffer", 0) != 0 or "uri" in self.json["buffers"][0]:
            raise ValueError("keeps a part of itself in another file")
        if view.get("byteOffset", 0) + view["byteLength"] > len(self.body):
            raise ValueError("is cut")

    def view(self, index):
        def make(view):
            data, stride = self.raw(index)
            return self.into.store(data, **({"byteStride": stride} if stride else {}), **({"target": view["target"]} if "target" in view else {}))
        return self.once("bufferViews", index, make)

    def numbers(self, item):
        """The values of an accessor, one after the other."""
        kind, size, _ = NUMBERS[item["componentType"]]
        wide, count = WIDTHS[item["type"]], item["count"]
        values = [0] * (wide * count)
        if "bufferView" in item:
            data, stride = self.raw(item["bufferView"])
            start, stride = item.get("byteOffset", 0), stride or wide * size
            if stride == wide * size:
                values = list(struct.unpack_from(f"<{wide * count}{kind}", data, start))
            else:
                values = [v for i in range(count) for v in struct.unpack_from(f"<{wide}{kind}", data, start + i * stride)]
        if "sparse" in item:
            few = item["sparse"]
            at = self.numbers({"componentType": few["indices"]["componentType"], "type": "SCALAR", "count": few["count"], "bufferView": few["indices"]["bufferView"], "byteOffset": few["indices"].get("byteOffset", 0)})
            new = self.numbers({"componentType": item["componentType"], "type": item["type"], "count": few["count"], "bufferView": few["values"]["bufferView"], "byteOffset": few["values"].get("byteOffset", 0)})
            for n, i in enumerate(at):
                values[i * wide:i * wide + wide] = new[n * wide:n * wide + wide]
        return values

    def accessor(self, index, role=""):
        def make(item):
            item = self.slim(item)
            whole = item["componentType"] != 5126 and (role in ("POSITION", "NORMAL", "TANGENT") or role.startswith("TEXCOORD") and (item["componentType"] in (5120, 5122) or not item.get("normalized")))
            if whole:
                top = NUMBERS[item["componentType"]][2] if item.get("normalized") else 1
                values = [max(v / top, -1) if top != 1 else float(v) for v in self.numbers(item)]
                wide = WIDTHS[item["type"]]
                packed = struct.pack(f"<{len(values)}f", *values)
                new = {"bufferView": self.into.store(packed, target=34962), "componentType": 5126, "count": item["count"], "type": item["type"]}
                if role == "POSITION" and values:
                    stored = struct.unpack(f"<{len(values)}f", packed)
                    new.update(min=[min(stored[k::wide]) for k in range(wide)], max=[max(stored[k::wide]) for k in range(wide)])
                return self.into.add("accessors", new)
            if "bufferView" in item:
                item["bufferView"] = self.view(item["bufferView"])
            if "sparse" in item:
                item["sparse"] = {**item["sparse"], **{k: {**item["sparse"][k], "bufferView": self.view(item["sparse"][k]["bufferView"])} for k in ("indices", "values")}}
            return self.into.add("accessors", item)
        key = ("accessors", index, role.split("_")[0])
        if key not in self.done:
            self.done[key] = make(self.json["accessors"][index])
        return self.done[key]

    def image(self, index):
        def make(item):
            item = self.slim(item)
            if "bufferView" in item:
                item["bufferView"] = self.view(item["bufferView"])
            elif not item.get("uri", "").startswith("data:"):
                raise ValueError("keeps its images in other files")
            return self.into.add("images", item)
        return self.once("images", index, make)

    def texture(self, index):
        def make(item):
            item = json.loads(json.dumps(item))
            for holder in [item] + list(item.get("extensions", {}).values()):
                if "source" in holder:
                    holder["source"] = self.image(holder["source"])
            if "sampler" in item:
                item["sampler"] = self.once("samplers", item["sampler"], lambda one: self.into.add("samplers", one))
            return self.into.add("textures", item)
        return self.once("textures", index, make)

    def material(self, index):
        def walk(value, name=""):
            if isinstance(value, dict):
                return {k: self.texture(v) if k == "index" and name.lower().endswith("texture") else walk(v, k) for k, v in value.items()}
            return [walk(v, name) for v in value] if isinstance(value, list) else value
        return self.once("materials", index, lambda item: self.into.add("materials", walk(self.slim(item))))

    def mesh(self, index):
        def part(item):
            item = self.slim(item)
            item["attributes"] = {k: self.accessor(v, k) for k, v in item["attributes"].items()}
            if "targets" in item:
                item["targets"] = [{k: self.accessor(v, k) for k, v in one.items()} for one in item["targets"]]
            if "indices" in item:
                item["indices"] = self.accessor(item["indices"])
            if "material" in item:
                item["material"] = self.material(item["material"])
            return item
        return self.once("meshes", index, lambda item: self.into.add("meshes", {**self.slim(item), "primitives": [part(p) for p in item["primitives"]]}))

    def light(self, index):
        key = ("lights", index)
        if key not in self.done:
            self.into.lights.append(self.json["extensions"]["KHR_lights_punctual"]["lights"][index])
            self.done[key] = len(self.into.lights) - 1
        return self.done[key]

    def nodes(self, only=None):
        """Copies the scene, or one node with what its parents do to it. Returns the new roots."""
        nodes, table = self.json.get("nodes", []), {}

        def copy(index, depth=0):
            if depth > 100 or index in table:
                raise ValueError("has nodes that turn in circles")
            item = self.slim(nodes[index])
            table[index] = self.into.add("nodes", item)
            item.pop("camera", None)
            if "mesh" in item:
                item["mesh"] = self.mesh(item["mesh"])
            lamp = item.get("extensions", {}).get("KHR_lights_punctual")
            if lamp:
                item["extensions"] = {**item["extensions"], "KHR_lights_punctual": {"light": self.light(lamp["light"])}}
            if "children" in item:
                item["children"] = [copy(c, depth + 1) for c in item["children"]]
            return table[index]
        scenes = self.json.get("scenes") or [{"nodes": [i for i in range(len(nodes)) if not any(i in n.get("children", []) for n in nodes)]}]
        tops = scenes[self.json.get("scene", 0)].get("nodes", [])
        if only is None:
            roots = [copy(i) for i in tops]
        else:
            above = next((way for top in tops for way in self.way(top, only, [])), None)
            if above is None:
                raise ValueError(f"has no node named \"{only}\"")
            roots = [copy(above[-1])]
            for index in reversed(above[:-1]):
                frame = {k: nodes[index][k] for k in ("name", "matrix", "translation", "rotation", "scale") if k in nodes[index]}
                roots = [self.into.add("nodes", {**frame, "children": roots})]
        for old, new in table.items():
            item = self.into.lists["nodes"][new]
            if "skin" in item:
                skin = dict(self.json["skins"][item.pop("skin")])
                if all(j in table for j in skin["joints"]):
                    skin["joints"] = [table[j] for j in skin["joints"]]
                    if skin.get("skeleton") in table:
                        skin["skeleton"] = table[skin["skeleton"]]
                    else:
                        skin.pop("skeleton", None)
                    if "inverseBindMatrices" in skin:
                        skin["inverseBindMatrices"] = self.accessor(skin["inverseBindMatrices"])
                    item["skin"] = self.into.add("skins", skin)
        for motion in self.json.get("animations", []):
            channels = [c for c in motion["channels"] if c["target"].get("node") in table]
            if channels:
                samplers = [{**one, "input": self.accessor(one["input"]), "output": self.accessor(one["output"])} for one in motion["samplers"]]
                self.into.add("animations", {**motion, "samplers": samplers, "channels": [{**c, "target": {**c["target"], "node": table[c["target"]["node"]]}} for c in channels]})
        return roots

    def way(self, index, only, above):
        """The path of nodes down to the one named `only`."""
        if len(above) > 100:
            return
        node = self.json["nodes"][index]
        if node.get("name") == only:
            yield above + [index]
        for child in node.get("children", []):
            yield from self.way(child, only, above + [index])


def quarter(heading):
    """Rotation of glTF for a heading: clockwise seen from above."""
    half = -math.radians(heading) / 2
    return [0, round(math.sin(half), 9), 0, round(math.cos(half), 9)]


def placements(place, inside=False, altitudes=False, quality="normal", stands=None):
    """Where every model stands, for any engine. Yields (thing, model, position [east, up, south], heading, scale).

    Metres from the origin of the place. What has no point of its own keeps the zero of what holds it:
    a part, a level, a room or a stair stands at the anchor of its building; an area, a way or the terrain at the origin of the place.
    quality: light, normal or detailed. What does not exist in it comes in normal.
    stands: how things meet the ground, to follow the slope.
    """
    frame = Frame(*place.origin())
    base = place.props.get("origin", {}).get("altitude")
    if base is None:
        base = min((t["anchor"]["altitude"] for k in ("buildings", "objects") for t in place.items(k) if "altitude" in t.get("anchor", {})), default=0)

    def one(thing, model, x, z, up=0, heading=0, scale=1):
        model = in_quality(thing, quality)[0]
        if model.get("origin") == "place":
            x = z = up = heading = 0
        return thing, model, [x, up, z], heading or 0, scale

    def up(thing):
        return stands.of[thing["id"]]["y"] if stands else thing["anchor"].get("altitude", base) - base if altitudes else 0
    low = stands.relief.at if stands else lambda x, z: 0
    found = False
    for thing in [{"id": "terrain", **place.props.get("terrain", {})}] + place.items("areas") + place.items("ways"):
        if "model" in thing:
            yield one(thing, thing["model"], 0, 0)
    for building in place.items("buildings"):
        x, z = frame.local((building["anchor"]["lon"], building["anchor"]["lat"]))
        ground, heading = up(building), building.get("heading", 0)
        shown = [building] if "model" in building else [t for t in building.get("parts", []) + building.get("circulation", []) if "model" in t]
        if "model" not in building:
            for level in building.get("levels", []):
                shown += [level] if "model" in level else [r for r in level.get("rooms", []) if "model" in r]
        for thing in shown:
            found = True
            yield one(thing, thing["model"], x, z, ground, heading)
        for level in building.get("levels", []) if inside else []:
            for raw in level.get("objects", []):
                item = place.filled(raw)
                if "model" not in item:
                    continue
                for spot in ([item["at"]] if "at" in item else []) + item.get("repeat", []):
                    dx, dz = turn(spot, heading)
                    own = spot[2] if len(spot) > 2 else item.get("heading", 0)
                    yield one(item, item["model"], x + dx, z + dz, ground + level["y"] + item.get("y", 0), heading + own, item.get("scale", 1))
    for raw in place.items("objects"):
        item = place.filled(raw)
        if "model" not in item:
            continue
        found = True
        if "anchor" in item:
            x, z = frame.local((item["anchor"]["lon"], item["anchor"]["lat"]))
            yield one(item, item["model"], x, z, up(item) + item.get("y", 0), item.get("heading", 0), item.get("scale", 1))
        elif item["model"].get("origin") == "place":
            yield one(item, item["model"], 0, 0)
        for spot in item.get("repeat", []):
            x, z = frame.local(spot)
            yield one(item, item["model"], x, z, low(x, z) + item.get("y", 0), spot[2] if len(spot) > 2 else item.get("heading", 0), item.get("scale", 1))
    if not found and "model" in place.props:  # the whole place in one file: one or the other, never both
        yield one({"id": "place"}, place.props["model"], 0, 0)


def cmd_placements(args):
    place = Place(args.file)
    lon, lat = place.origin()
    out, closed = [], []
    _, stands = ground_for(args, place, Frame(lon, lat))
    for thing, model, position, heading, scale in placements(place, args.inside, args.altitudes, args.quality, stands):
        if not model.get("license"):
            closed.append(thing["id"])
            continue
        adjust = model.get("adjust", {})
        out.append({"id": thing["id"], "url": model["url"], "quality": in_quality(thing, args.quality)[1], **{k: model[k] for k in ("version", "sha256") if k in model}, "node": model.get("node", ""), "position": [round(v, 4) for v in position], "heading": heading, "scale": scale,
                    "adjustScale": adjust.get("scale", 1), "adjustHeading": adjust.get("heading", 0), "adjustOffset": adjust.get("offset", [0, 0, 0]),
                    "requires": model.get("requires", []), "license": model["license"], "credits": [credit_text(c) for c in model.get("credits", [])]})
        if stands and stands.of.get(thing["id"], {}).get("told"):  # to close the gap on the low side
            one = stands.of[thing["id"]]
            out[-1]["ground"] = {"fit": one["fit"], "falls": round(one["need"], 2), "depth": round(one["depth"], 2)}
    head = {"name": place.props["name"], "lat": lat, "lon": lon, "axes": "position and adjustOffset: metres to the east, up, to the south. Angles: degrees, clockwise seen from above."}
    save(args.output, json.dumps(head, ensure_ascii=False)[:-1] + ', "things": [\n' + ",\n".join(json.dumps(o, ensure_ascii=False) for o in out) + "\n]}\n")
    if closed:
        print(f"No licence, left out: {', '.join(closed)}", file=sys.stderr)
    return 0


def cmd_assemble(args):
    place = Place(args.file)
    frame, whole, sources = Frame(*place.origin()), Assembly(), {}
    missing, credits, licences_met, modelled, taken, plainer = [], {}, {}, set(), set(), set()

    names = {}
    for word in re.findall(r'"url": "([a-z]+://[^"]+\.gl(?:b|tf))"', json.dumps(place.data)):
        names.setdefault(os.path.basename(urllib.parse.unquote(urllib.parse.urlparse(word).path)), set()).add(word)

    def find(model):
        url = model["url"]
        if re.match(r"^[a-z]+://", url):
            if not args.models:
                raise ValueError("is online: put it in a folder and give that folder with --models")
            parts = [p for p in urllib.parse.unquote(urllib.parse.urlparse(url).path).split("/") if p not in ("", ".", "..")]
            for start in range(len(parts)):  # the longest address first: many projects call every file lod1.glb
                file = os.path.join(args.models, *parts[start:])
                if os.path.isfile(file):
                    if start == len(parts) - 1 and len(names.get(parts[-1], ())) > 1:
                        raise ValueError(f"has the same name as another model: keep its folder too, as {'/'.join(parts[-2:])}")
                    return file
            raise ValueError("is online: put it in the folder given with --models")
        file = os.path.normpath(os.path.join(place.folder, urllib.parse.unquote(url)))
        if not (file + os.sep).startswith(place.folder + os.sep):
            raise ValueError("goes out of the folder of the file")
        if not os.path.isfile(file):
            raise ValueError("is not there")
        return file

    _, stands = ground_for(args, place, frame)

    def put(item, model, position, heading, size, lean=0):
        if not model.get("license"):
            raise ValueError("has no licence, so it may not be reused")
        file = find(model)
        if file not in sources:
            sources[file] = Source(Glb(file), whole)
        before, stored, chunks = {k: len(v) for k, v in whole.lists.items()}, whole.size, len(whole.chunks)
        try:
            adjust = model.get("adjust", {})
            inner = {"name": item["id"] + "_model", "children": sources[file].nodes(model.get("node"))}
            offset, scale = [v * size for v in adjust.get("offset", [0, 0, 0])], adjust.get("scale", 1) * size
            if any(offset):
                inner["translation"] = offset
            if adjust.get("heading"):
                inner["rotation"] = quarter(adjust["heading"])
            if scale != 1:
                inner["scale"] = [scale] * 3
            outer = {"name": item["id"], "translation": [round(v, 4) for v in position], "children": [whole.add("nodes", inner)],
                     "extras": {"license": model["license"], "credits": [credit_text(c) for c in model.get("credits", [])]}}
            if heading:
                outer["rotation"] = quarter(heading)
            if lean:  # first nose up, then turned
                (_, sy, _, cy), half = quarter(heading), -math.atan(lean) / 2
                outer["rotation"] = [round(v, 9) for v in (cy * math.sin(half), sy * math.cos(half), -sy * math.sin(half), cy * math.cos(half))]
            whole.roots.append(whole.add("nodes", outer))
        except (ValueError, KeyError, IndexError, TypeError, struct.error):
            for kind, count in before.items():  # nothing half copied is left behind
                del whole.lists[kind][count:]
            whole.size = stored
            del whole.chunks[chunks:]
            del sources[file]
            raise
        taken.add(item["id"])
        if in_quality(item, args.quality)[1] != args.quality:
            plainer.add(item["id"])
        if item["id"] not in licences_met.setdefault(model["license"], []):
            licences_met[model["license"]].append(item["id"])
        for credit in model.get("credits") or ["author not named"]:
            credits[credit_text(credit)] = True
    owner = {t["id"]: b["id"] for b in place.items("buildings") for t in [b] + b.get("parts", []) + b.get("circulation", []) + b.get("levels", []) + [r for v in b.get("levels", []) for r in v.get("rooms", [])]}
    failed = set()
    for item, model, position, heading, size in placements(place, args.inside, args.altitudes, args.quality, stands):
        if item["id"] in failed or stands and item["id"] == "terrain":  # its shape is drawn below, made flat where it must be
            continue
        try:
            put(item, model, position, heading, size)
            modelled.add(owner.get(item["id"], item["id"]))
        except (ValueError, KeyError, IndexError, TypeError, struct.error, OSError) as error:
            failed.add(item["id"])
            missing.append(f"{item['id']}: {model.get('url')} {error if isinstance(error, ValueError) else 'cannot be read'}")
    driven = False
    if args.cars:
        objects = {o["id"]: place.filled(o) for o, _, _ in place.objects()}
        fleet = [objects[v] for v in place.props.get("traffic", {}).get("vehicles", []) if "model" in objects.get(v, {})]
        for n, (spot, way, heading, piece) in enumerate(cars_on(RoadNet(place, frame)) if fleet else ()):
            car = fleet[int(n * 0.618034 % 1 * len(fleet))]
            high, lean = ROAD if args.ground else 0, 0
            if stands:
                if not stands.relief.covers(*spot):
                    continue
                over = bridged(piece["way"])
                high += stands.relief.over(piece["points"], piece["way"].get("layer", 0))(*spot) if over else stands.relief.at(*spot)
                lean = 0 if over else stands.relief.lean(spot, way)
            put(car, in_quality(car, args.quality)[0], [spot[0], high, spot[1]], heading, car.get("scale", 1), lean)
            driven = True
    volumes, flat = Mesh(), []
    if not args.only_models and "place" not in taken:
        usual, guessed = middle_height(place) if args.ground else None, []
        flat = raise_buildings(volumes, place, [b for b in place.items("buildings") if b["id"] not in modelled], frame, usual=usual, guessed=guessed, stands=stands)
        tell_guessed(guessed, usual)
    if args.ground:
        raise_ground(volumes, place, frame, modelled, args.cars and not driven, stands)
    elif stands:
        volumes.add("ground", stands.relief.faces(3), "#d5cfc2")
    if stands:
        stands.bases(volumes)
    if volumes.nodes:
        plain = Source(Glb(volumes.glb(place.props["name"])), whole)
        heights = {}
        if args.altitudes and not stands:
            known = [b["anchor"]["altitude"] for k in ("buildings", "objects") for b in place.items(k) if "altitude" in b.get("anchor", {})]
            base = place.props.get("origin", {}).get("altitude", min(known, default=0))
            heights = {b["id"]: b["anchor"].get("altitude", base) - base for b in place.items("buildings")}
        for root in plain.nodes():
            node = whole.lists["nodes"][root]
            high = next((h for name, h in heights.items() if h and (node["name"] == name or node["name"].startswith(name + "_"))), 0)
            if high:
                node["translation"] = [0, high, 0]
            whole.roots.append(root)
        licences_met.setdefault(place.props.get("license", {}).get("data") or "no licence", []).append("the plain volumes")
        for source in sources_of(place):
            credits[credit_text(source)] = True
    if not whole.roots:
        raise SystemExit("Nothing to put together" + ("".join("\n  " + m for m in missing) if missing else ": no model and no outline with a height"))
    packed = whole.glb(place.props["name"], "; ".join(credits))
    save(args.output, packed)
    print(f"{len(taken)} things with their model, {len(volumes.nodes)} plain volumes. Zero is at {frame.lat:.6f}, {frame.lon:.6f}. +X east, +Y up, +Z south, metres.")
    print(f"Quality {args.quality}: {drawn(whole):,} triangles to draw, {len(packed) / 1e6:.1f} MB")
    if plainer:
        print(f"  not made in {args.quality}, so taken in normal: {', '.join(sorted(plainer)[:8])}{'…' if len(plainer) > 8 else ''}")
    print("Credits to show: " + "; ".join(credits))
    for licence, ids in licences_met.items():
        print(f"  {licence}: {terms(None if licence == 'no licence' else licence)}  for {', '.join(ids[:6])}{'…' if len(ids) > 6 else ''}")
        if "-ND" in licence:
            print("    not to be changed: you may look at this file, not share it")
    if whole.required:
        print("The engine still needs: " + ", ".join(sorted(whole.required)))
    if flat:
        print(f"No model, and no outline or no height: {', '.join(flat[:8])}{'…' if len(flat) > 8 else ''}", file=sys.stderr)
    for text in missing:
        print("Left out  " + text, file=sys.stderr)
    return 1 if missing else 0


# ---------------------------------------------------------------- qualities: the same version, lighter or richer

QUALITIES = ("light", "normal", "detailed")


def in_quality(thing, wanted):
    """The model of a thing in this quality, and the quality it really is: the normal one when nobody made the other.

    A quality says its file. All the rest, licence, credits, zero and correction, is as in the model.
    """
    model = thing["model"]
    if wanted == "normal":
        return model, wanted
    other = model.get("qualities", {}).get(wanted)
    if other:
        return {**{k: v for k, v in model.items() if k not in ("qualities", "triangles", "bytes", "sha256", "requires", "animations")}, **other}, wanted
    other = next((v["model"] for v in thing.get("variants", []) if v.get("role") == wanted), None)  # as 0.5 wrote it
    return (other, wanted) if other else (model, "normal")


def also_in(model):
    return f", also in {' and '.join(model['qualities'])}" if model.get("qualities") else ""


def lighter(quality, weight, normal):
    """What is wrong with the weight of a quality, or None. Weights: (triangles, bytes)."""
    if normal and quality == "light" and (weight[0] > normal[0] or weight[1] > normal[1] or weight == normal):
        return f"is not lighter than the normal quality: {weight[0]:,} triangles and {weight[1]:,} bytes, against {normal[0]:,} and {normal[1]:,}"
    if normal and quality == "detailed" and weight[0] <= normal[0] and weight[1] <= normal[1]:
        return f"has no more detail than the normal quality: {weight[0]:,} triangles, against {normal[0]:,}"
    return None


def drawn(whole):
    """The triangles that a computer draws when it shows everything: a tree that stands a hundred times counts a hundred times."""
    lists, known = whole.lists, {}

    def count(index):
        if index not in known:
            node = lists["nodes"][index]
            parts = lists["meshes"][node["mesh"]]["primitives"] if "mesh" in node else []
            own = sum(lists["accessors"][p.get("indices", p["attributes"].get("POSITION"))]["count"] // 3 for p in parts if p.get("mode", 4) == 4)
            known[index] = own + sum(map(count, node.get("children", [])))
        return known[index]
    return sum(map(count, whole.roots))


# ---------------------------------------------------------------- versions: the same id, a better model

BIGGEST = 200_000_000  # bytes read from one address, at most
CHANGES = ("first", "shape", "materials", "light", "animation", "size", "other")
FREE = ("size", "other")  # changes after which the size may differ


def things(place):
    """Every thing that may have a model, by its id. The whole place is "place", its ground "terrain"."""
    out = {}

    def add(items):
        for item in items:
            if isinstance(item, dict) and isinstance(item.get("id"), str):
                out.setdefault(item["id"], item)
    for key in ("areas", "ways", "buildings", "objects"):
        add(place.items(key))
    for building in place.items("buildings"):
        for name in ("parts", "circulation", "levels"):
            add(building.get(name, []))
        for level in building.get("levels", []):
            add(level.get("rooms", []))
            add(level.get("objects", []))
    if isinstance(place.props.get("terrain"), dict):
        out.setdefault("terrain", place.props["terrain"])
    out.setdefault("place", place.props)
    return out


def thing_called(place, name):
    table = things(place)
    if name in table:
        return table[name]
    near = difflib.get_close_matches(name, table, 3, 0.5)
    raise SystemExit(f"{place.path}: nothing has the id \"{name}\"" + (f". Close: {', '.join(near)}" if near else ""))


def versions_of(thing):
    """Its versions, the one in use included even when the file does not list any."""
    known = thing.get("versions", [])
    if not known and "model" in thing:
        return [{"changed": "first", "model": {**thing["model"], "version": thing["model"].get("version", 1)}}]
    return known


def number_of(version):
    return version["model"].get("version", 0)


def fingerprint(data):
    return hashlib.sha256(data).hexdigest()


def beside(place, url):
    """The path of a file kept with the place. Never out of its folder."""
    file = os.path.normpath(os.path.join(place.folder, urllib.parse.unquote(url)))
    if re.match(r"^[a-z]+:", url) or not (file + os.sep).startswith(place.folder + os.sep):
        raise ValueError(f"{url} is not in the folder of the file")
    return file


def bytes_of(place, model):
    """The file of a model kept beside the place, or None."""
    try:
        with open(beside(place, model["url"]), "rb") as handle:
            return handle.read()
    except (OSError, ValueError):
        return None


class Web:
    """Reads what others put online, as data. A mirror reads a folder in place of an address: to work without a network."""

    def __init__(self, mirrors=()):
        self.mirrors, self.kept = [], {}
        for one in mirrors or ():
            start, _, folder = one.rpartition("=")
            if not start or not os.path.isdir(folder):
                raise SystemExit(f"--mirror {one}: write ADDRESS=FOLDER, with a folder that exists")
            self.mirrors.append((start, os.path.abspath(folder)))

    def read(self, address):
        if address not in self.kept:
            try:
                self.kept[address] = self.get(address)
            except (OSError, ValueError, http.client.HTTPException) as error:
                self.kept[address] = ValueError(f"{address}: {error}")
        if isinstance(self.kept[address], ValueError):
            raise self.kept[address]
        return self.kept[address]

    def get(self, address):
        for start, folder in self.mirrors:
            if address.startswith(start):
                file = os.path.normpath(os.path.join(folder, urllib.parse.unquote(address[len(start):]).lstrip("/")))
                if not (file + os.sep).startswith(folder + os.sep) or not os.path.isfile(file):
                    raise ValueError("is not in the mirror")
                with open(file, "rb") as handle:
                    return handle.read()
        if not address.startswith("https://"):
            raise ValueError("only addresses in https are read")
        with urllib.request.urlopen(urllib.request.Request(address, headers={"User-Agent": AGENT}), timeout=30) as answer:
            if not answer.geturl().startswith("https://"):
                raise ValueError("leads to an address that is not in https")
            data = answer.read(BIGGEST + 1)
        if len(data) > BIGGEST:
            raise ValueError("is too big")
        return data

    def place(self, address):
        try:
            data = json.loads(self.read(address).decode("utf-8-sig"))
            place = Place(address, data)
            things(place)
        except (UnicodeDecodeError, json.JSONDecodeError, AttributeError, KeyError, TypeError):
            raise ValueError(f"{address}: is not a places3d.json") from None
        return place

    def thing(self, link):
        address, _, name = link.partition("#")
        thing = things(self.place(address)).get(name)
        if not isinstance(thing, dict) or not isinstance(thing.get("model"), dict) or not isinstance(thing["model"].get("url"), str):
            raise LookupError(f"{address}: \"{name}\" is no longer there, or has no model")
        return thing

    def model(self, link, number=None):
        """Someone's model: (the thing, what they say of this version, the model, its bytes)."""
        thing = self.thing(link)
        said = next((v for v in versions_of(thing) if number_of(v) == (number or thing["model"].get("version", 1))), None)
        if number and not said:
            raise LookupError(f"{link}: has no version {number}. It has {', '.join(str(number_of(v)) for v in versions_of(thing))}")
        model = said["model"] if number else thing["model"]
        if not model.get("license"):
            raise ValueError(f"{link}: has no licence, so it may not be reused")
        data = self.read(urllib.parse.urljoin(link, model["url"]))
        if "sha256" in model and fingerprint(data) != model["sha256"]:
            raise ValueError(f"{link}: the file received is not the one described, its sha256 differs")
        return thing, said or {}, model, data


def put_right(point, adjust):
    x, y, z = (v * adjust.get("scale", 1) for v in point)
    x, z = turn((x, z), adjust.get("heading", 0))
    return tuple(v + d for v, d in zip((x, y, z), adjust.get("offset", (0, 0, 0))))


def box_here(glb, model, node=None):
    """The box of a model, or of one of its nodes, once put right by `adjust`."""
    box = glb.box(node or model.get("node"))
    if not box:
        return None
    corners = [put_right([box[i >> k & 1][k] for k in range(3)], model.get("adjust", {})) for i in range(8)]
    return [min(c[k] for c in corners) for k in range(3)], [max(c[k] for c in corners) for k in range(3)]


def faces_of(glb, model):
    """Every triangle of a model, in metres from its zero."""
    source, nodes = Source(glb, Assembly()), glb.json.get("nodes", [])

    def walk(index, above, taken, depth=0):
        if depth > 100:
            return
        node = nodes[index]
        here = matrix_times(above, matrix_of(node))
        taken = taken or node.get("name") == model.get("node")
        for part in glb.json["meshes"][node["mesh"]]["primitives"] if taken and "mesh" in node else ():
            item = glb.json["accessors"][part["attributes"]["POSITION"]]
            ratio = NUMBERS[item["componentType"]][2] if item.get("normalized") else 1
            flat = source.numbers(item)
            points = [put_right([sum(here[r][k] * flat[i + k] / ratio for k in range(3)) + here[r][3] for r in range(3)], model.get("adjust", {})) for i in range(0, len(flat), 3)]
            order = source.numbers(glb.json["accessors"][part["indices"]]) if "indices" in part else range(len(points))
            mode = part.get("mode", 4)
            for i in range(0, len(order) - 2, 3 if mode == 4 else 1) if mode in (4, 5, 6) else ():
                yield points[order[0 if mode == 6 else i]], points[order[i + 1]], points[order[i + 2]]
        for child in node.get("children", []):
            yield from walk(child, here, taken, depth + 1)
    scenes = glb.json.get("scenes") or [{"nodes": range(len(nodes))}]
    for index in scenes[glb.json.get("scene", 0)].get("nodes", []):
        yield from walk(index, [[float(i == j) for j in range(4)] for i in range(4)], "node" not in model)


def goes_through(face, low, high):
    """Does a triangle enter a box?"""
    if any(max(p[k] for p in face) <= low[k] or min(p[k] for p in face) >= high[k] for k in range(3)):
        return False
    half = [(high[k] - low[k]) / 2 for k in range(3)]
    a, b, c = ([p[k] - low[k] - half[k] for k in range(3)] for p in face)
    sides = [[q[k] - p[k] for k in range(3)] for p, q in ((a, b), (b, c), (c, a))]
    cross = lambda u, v: (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    axes = [cross(sides[0], sides[1])] + [cross(side, axis) for side in sides for axis in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]
    for axis in axes:
        if max(map(abs, axis)) < 1e-9:  # two parallel lines: no direction to look in
            continue
        reach = sum(half[k] * abs(axis[k]) for k in range(3))
        spots = [sum(p[k] * axis[k] for k in range(3)) for p in (a, b, c)]
        if min(spots) >= reach or max(spots) <= -reach:
            return False
    return True


def against(thing, data, model, before=None, changed=None, quality=None):
    """Can this file be a version of this thing? Returns what forbids it, and what is worth knowing.

    before: (bytes, model) of the version in use. changed: the layer that is said to change.
    quality: this file is the light or the detailed one of the version given in before.
    """
    contract, stops, notes = thing.get("contract", {}), [], []
    try:
        glb = Glb(data)
        box = box_here(glb, model)
        triangles = glb.triangles()
    except (ValueError, KeyError, IndexError, TypeError, struct.error) as error:
        return [f"the file {error}" if isinstance(error, ValueError) else "the file cannot be read"], []
    if not box:
        return ["the file is empty"], []
    hidden = [e for e in glb.requires if e not in model.get("requires", [])]
    if hidden:
        notes.append(f"it cannot be opened without {', '.join(hidden)}")
    old = old_box = None
    if before:
        try:
            old = Glb(before[0])
            old_box = box_here(old, before[1])
        except (ValueError, KeyError, IndexError, TypeError, struct.error):
            old = None
    size = [box[1][k] - box[0][k] for k in range(3)]
    old_size = [old_box[1][k] - old_box[0][k] for k in range(3)] if old_box else None
    wanted = None if changed == "size" else contract.get("size") or (old_size if changed != "other" else None)
    margin = contract.get("margin", max(0.1, 0.03 * max(wanted or size)))
    metres = lambda values: " x ".join(f"{v:.1f}" for v in values)
    if wanted and any(abs(size[k] - wanted[k]) > margin for k in range(3)):
        stops.append(f"its size: {metres(size)} m instead of {metres(wanted)} (margin {margin:.2g} m)")
    elif old_size and any(abs(size[k] - old_size[k]) > margin for k in range(3)):
        notes.append(f"it measures {metres(size)} m, the one in use {metres(old_size)}")
    if old_box and changed not in FREE:
        lift = box[0][1] - old_box[0][1]
        slide = [(box[0][k] + box[1][k] - old_box[0][k] - old_box[1][k]) / 2 for k in (0, 2)]
        if abs(lift) > margin or math.hypot(*slide) > margin:
            stops.append(f"its zero: the model stands {math.hypot(*slide):.1f} m aside and {lift:+.1f} m higher than the one in use")
    if quality:
        old_weight = (old.triangles(), len(before[0])) if old else (model["triangles"], model.get("bytes", len(data))) if "triangles" in model else None
        wrong = lighter(quality, (triangles, len(data)), old_weight)
        stops += ["it " + wrong] if wrong else []
    if triangles > contract.get("maxTriangles", math.inf) and quality != "detailed":  # the limits are those of the normal quality
        stops.append(f"its weight: {triangles:,} triangles, {contract['maxTriangles']:,} at most")
    if len(data) > contract.get("maxBytes", math.inf) and quality != "detailed":
        stops.append(f"its weight: {len(data):,} bytes, {contract['maxBytes']:,} at most")
    if old and not quality and "maxTriangles" not in contract and triangles > 4 * max(old.triangles(), 250):
        copies = len(thing.get("repeat", [])) or 1
        notes.append(f"it has {triangles:,} triangles, {triangles / max(old.triangles(), 1):.0f} times more than the one in use" + (f", and it stands {copies} times" if copies > 1 else ""))
    for name in contract.get("nodes", []):
        if name not in glb.names:
            (notes if quality == "light" else stops).append(f"the node \"{name}\" is missing" + (": nothing will move from far" if quality == "light" else ""))
            continue
        here, there = box_here(glb, model, name), box_here(old, before[1], name) if old and name in old.names else None
        if here and there and changed not in FREE:
            away = math.dist([(here[0][k] + here[1][k]) / 2 for k in range(3)], [(there[0][k] + there[1][k]) / 2 for k in range(3)])
            if away > max(margin, 0.1 * max(size)):
                stops.append(f"the node \"{name}\" moved by {away:.1f} m: is the front still the front?")
    moves = [a.get("name") for a in glb.json.get("animations", [])]
    (notes if quality == "light" else stops).extend(f"the animation \"{name}\" is missing" for name in contract.get("animations", []) if name not in moves)
    if contract.get("open"):
        try:
            faces = list(faces_of(glb, model))
            for one in contract["open"]:
                low, high = [min(one[k], one[k + 3]) for k in range(3)], [max(one[k], one[k + 3]) for k in range(3)]
                if any(goes_through(face, low, high) for face in faces):
                    stops.append(f"the way through is blocked, between {', '.join(f'{v:g}' for v in one[:3])} and {', '.join(f'{v:g}' for v in one[3:])}")
        except (ValueError, KeyError, IndexError, TypeError, struct.error):
            notes.append("the ways through could not be checked")
    return stops, notes


def new_version(place, name, thing, data, model, said, use, folder="models"):
    """Writes a file as the next version of a thing. Never over another file. Returns its number."""
    if "versions" not in thing and "model" in thing:
        first = versions_of(thing)
        old = bytes_of(place, thing["model"])
        if old:
            first[0]["model"].setdefault("sha256", fingerprint(old))
        thing["versions"], thing["model"] = first, dict(first[0]["model"])
    known, digest = thing.setdefault("versions", []), fingerprint(data)
    twin = next((v for v in known if v["model"].get("sha256") == digest), None)
    if twin:
        raise SystemExit(f"{name}: this file is already its version {number_of(twin)}")
    number = max(map(number_of, known), default=0) + 1
    url = f"{folder}/{name}-v{number}.glb"
    file = beside(place, url)
    if os.path.exists(file):
        with open(file, "rb") as handle:
            if handle.read() != data:
                raise SystemExit(f"{file} is already there, and is another file: nothing is overwritten")
    else:
        save(file, data)
    glb = Glb(data)
    box = box_here(glb, model)
    facts = {"size": [round(box[1][k] - box[0][k], 2) for k in range(3)], "triangles": glb.triangles(), "bytes": len(data), "sha256": digest}
    kept = {k: v for k, v in model.items() if k not in ("url", "version", "from", "qualities", *facts)}
    if "node" in model:
        facts.pop("triangles")  # of the whole file, not of this node
    if glb.requires:
        kept["requires"] = glb.requires
    record = {**{k: v for k, v in said.items() if v}, "model": {"url": url, "version": number, **({"from": model["from"]} if "from" in model else {}), **kept, **facts}}
    known.append(record)
    if use:
        thing["model"] = json.loads(json.dumps(record["model"]))
    if said.get("changed") == "size" and "size" in thing.get("contract", {}):
        thing["contract"]["size"] = facts["size"]
    return number


def put_quality(place, name, thing, number, quality, data, node=None, replace=False, folder="models"):
    """Writes a file as the light or the detailed quality of a version. Never over another file: a correction gets its own name. Returns what forbids it, and what is worth knowing."""
    models = [v["model"] for v in thing.get("versions", []) if number_of(v) == number]
    if "model" in thing and thing["model"].get("version", 1) == number:
        models.append(thing["model"])
    if not models:
        return [f"there is no version {number}"], []
    normal, digest = models[0], fingerprint(data)
    there = normal.get("qualities", {}).get(quality)
    if there and there.get("sha256") == digest:
        return [], ["it is already there"]
    if there and not replace:
        return [f"version {number} already has a {quality} quality. To correct it, say --replace: the new file gets another name, and the old one stays"], []
    model = {k: v for k, v in normal.items() if k not in ("qualities", "requires")}
    if node:
        model["node"] = node
    plain = bytes_of(place, normal)
    stops, notes = against(thing, data, model, (plain, normal) if plain else None, None, quality)
    if stops:
        return stops, notes
    url, again = f"{folder}/{name}-v{number}-{quality}.glb", 1
    file = beside(place, url)
    while there and os.path.exists(file) and fingerprint(bytes_of(place, {"url": url})) != digest:
        again += 1
        url = f"{folder}/{name}-v{number}-{quality}-{again}.glb"
        file = beside(place, url)
    if os.path.exists(file) and fingerprint(bytes_of(place, {"url": url})) != digest:
        raise SystemExit(f"{file} is already there, and is another file: nothing is overwritten")
    save(file, data)
    glb = Glb(data)
    one = {"url": url, **({"node": node} if node else {}), "triangles": glb.triangles(), "bytes": len(data), "sha256": digest, **({"requires": glb.requires} if glb.requires else {})}
    if "node" in model:
        one.pop("triangles")  # of the whole file, not of this node
    for model in models:
        table = {**model.pop("qualities", {}), quality: one}
        model["qualities"] = {k: json.loads(json.dumps(table[k])) for k in QUALITIES if k in table}
    return [], notes


def bring_qualities(place, name, thing, number, web, link, theirs):
    """The other qualities of a version taken from someone. One that does not fit stays there, and is said. Returns those that came."""
    came = []
    for quality, one in theirs.get("qualities", {}).items():
        if quality not in QUALITIES or quality == "normal":
            continue
        try:
            data = web.read(urllib.parse.urljoin(link, one["url"]))
            if "sha256" in one and fingerprint(data) != one["sha256"]:
                raise ValueError("the file received is not the one described, its sha256 differs")
        except ValueError as error:
            tell(name, [], [f"{quality} quality not taken: {error}"])
            continue
        stops, notes = put_quality(place, name, thing, number, quality, data, one.get("node"))
        tell(name, [], [f"{quality} quality not taken: {text}" for text in stops] + [text for text in notes if text != "it is already there"])
        if not stops:
            came.append(quality)
    return came


def keep(place, output, date):
    if "updated" in place.props:
        place.props["updated"] = date or datetime.date.today().isoformat()
    if place.props.get("places3d") != load_json(resource("schema/versions.json"))["next"]:
        place.props["places3d"] = VERSION
    save(output or place.path, pretty(place.data) + "\n")


def tell(name, stops, notes):
    for text in stops:
        print(f"  REFUSED {name}: {text}")
    for text in notes:
        print(f"  NOTE    {name}: {text}")


def cmd_versions(args):
    place, out = Place(args.file), []
    if args.id:
        thing_called(place, args.id)
    for name, thing in things(place).items():
        if (args.id and name != args.id) or not ("model" in thing or "versions" in thing):
            continue
        used = thing.get("model", {}).get("version", 1 if "model" in thing else 0)
        out.append({"id": name, "inUse": used, "versions": versions_of(thing), **({"contract": thing["contract"]} if "contract" in thing else {})})
        if args.json:
            continue
        print(f"{name}  {thing.get('name', '')}".rstrip() + ("" if used else "  (no model in use: plain volume)"))
        for one in versions_of(thing):
            model = one["model"]
            facts = [f"{model['triangles']:,} triangles" if "triangles" in model else "", f"{model['bytes'] / 1000:,.0f} kB" if "bytes" in model else "", "from " + model["from"]["thing"] if "from" in model else ""]
            print(f"  {'>' if number_of(one) == used else ' '} {number_of(one)}  {one.get('date', ''):10}  {one.get('changed', ''):9}  {one.get('note', '')}  [{', '.join(f for f in facts if f)}]".rstrip())
            for quality, other in model.get("qualities", {}).items():
                print(f"         {quality}: " + ", ".join([f"{other['triangles']:,} triangles"] * ("triangles" in other) + [f"{other['bytes'] / 1000:,.0f} kB"] * ("bytes" in other) or [other["url"]]))
            if "refused" in one:
                print(f"         refused: {one['refused']}")
        for key, value in thing.get("contract", {}).items():
            print(f"    never changes: {key} {json.dumps(value)}")
    if args.json:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    elif not out:
        print("No model in this file, so no version")
    return 0


def in_use(place, thing):
    data = bytes_of(place, thing["model"]) if "model" in thing else None
    return (data, thing["model"]) if data else None


def cmd_add(args):
    place = Place(args.file)
    thing = thing_called(place, args.id)
    first = not versions_of(thing)
    try:
        if args.source:
            _, theirs, model, data = Web(args.mirror).model(args.source, args.version)
            model = {**model, "from": {"thing": args.source, **({"version": model["version"]} if "version" in model else {})}}
            said = {"by": args.by or theirs.get("by"), "note": args.note or theirs.get("note")}
        else:
            with open(args.model, "rb") as handle:
                data = handle.read()
            old = thing.get("model", {})
            model = {"license": args.license or old.get("license"), "credits": [{"name": c} for c in args.credit] if args.credit else old.get("credits")}
            model = {k: v for k, v in model.items() if v}
            said = {"by": args.by, "note": args.note}
            if "license" not in model:
                raise SystemExit("Say its licence: --license CC-BY-4.0, for example")
    except (ValueError, LookupError, OSError) as error:
        raise SystemExit(str(error))
    changed = args.changed or ("first" if first else "other" if args.source else None)
    if not changed:
        raise SystemExit("Say which layer changed, only one: --changed " + ", ".join(CHANGES[1:]))
    stops, notes = against(thing, data, model, in_use(place, thing), changed)
    tell(args.id, stops, notes)
    if stops:
        print("Nothing changed. Repair the model, not the contract.")
        return 1
    others = {q: bytes_at(getattr(args, q)) for q in ("light", "detailed") if getattr(args, q)}
    for quality, other in others.items():
        stops, notes = against(thing, other, model, (data, model), None, quality)
        tell(f"{args.id}, {quality}", stops, notes)
        if stops:
            print("Nothing changed. Repair this quality, or add the version without it.")
            return 1
    number = new_version(place, args.id, thing, data, model, {"date": args.date or datetime.date.today().isoformat(), **said, "changed": changed}, args.use)
    came = bring_qualities(place, args.id, thing, number, Web(args.mirror), args.source, model) if args.source else []
    for quality, other in others.items():
        stops, _ = put_quality(place, args.id, thing, number, quality, other)
        if stops:
            raise SystemExit(f"{args.id}, {quality}: {'; '.join(stops)}")
        came.append(quality)
    if came:
        print(f"{args.id}: version {number} also in {' and '.join(came)}")
    keep(place, args.output, args.date)
    print(f"{args.id}: version {number} {'is in use' if args.use else f'is ready, not in use. To put it in use: use {args.file} {args.id} {number}'}")
    return 0


def bytes_at(path):
    try:
        with open(path, "rb") as handle:
            return handle.read()
    except OSError as error:
        raise SystemExit(str(error))


def cmd_quality(args):
    place = Place(args.file)
    thing = thing_called(place, args.id)
    if "model" not in thing and not args.version:
        raise SystemExit(f"{args.id} has no model in use: say which version, with --version")
    number = args.version or thing["model"].get("version", 1)
    stops, notes = put_quality(place, args.id, thing, number, args.quality, bytes_at(args.model), replace=args.replace)
    tell(f"{args.id}, {args.quality}", stops, notes)
    if stops:
        print("Nothing changed.")
        return 1
    keep(place, args.output, args.date)
    print(f"{args.id}: version {number} is also in {args.quality}. The normal quality did not move")
    return 0


def cmd_use(args):
    place = Place(args.file)
    thing = thing_called(place, args.id)
    if args.version == 0:
        if "versions" not in thing and "model" in thing:
            thing["versions"] = versions_of(thing)
        if thing.pop("model", None) is None:
            raise SystemExit(f"{args.id} has no model in use")
    else:
        one = next((v for v in versions_of(thing) if number_of(v) == args.version), None)
        if not one:
            raise SystemExit(f"{args.id} has no version {args.version}. It has: {', '.join(str(number_of(v)) for v in versions_of(thing)) or 'none'}")
        if "refused" in one:
            raise SystemExit(f"{args.id}: version {args.version} was refused: {one['refused']}. Take `refused` out of the file first if you changed your mind")
        data = bytes_of(place, one["model"])
        if data is None and not re.match(r"^[a-z]+://", one["model"]["url"]):
            raise SystemExit(f"{args.id}: {one['model']['url']} is not there")
        if data and one["model"].get("sha256", fingerprint(data)) != fingerprint(data):
            raise SystemExit(f"{args.id}: {one['model']['url']} is not the file of version {args.version}, its sha256 differs")
        thing["model"] = json.loads(json.dumps(one["model"]))
    keep(place, args.output, args.date)
    print(f"{args.id}: " + (f"version {args.version} is in use" if args.version else "no model in use, the plain volume is shown"))
    return 0


def cmd_refuse(args):
    place = Place(args.file)
    thing = thing_called(place, args.id)
    one = next((v for v in thing.get("versions", []) if number_of(v) == args.version), None)
    if not one:
        raise SystemExit(f"{args.id} has no version {args.version}")
    if thing.get("model", {}).get("version") == args.version:
        raise SystemExit(f"{args.id}: version {args.version} is in use. Put another one in use first")
    last = one.pop("model")
    one["refused"], one["model"] = args.why, last
    keep(place, args.output, args.date)
    print(f"{args.id}: version {args.version} is refused, and stays in the list with its reason")
    return 0


def ask(place, web):
    """What became, at their author's, of the models taken from others. One dict for each."""
    uses = {u["as"]: next(u[k] for k in ("building", "object", "area") if k in u) for u in place.items("uses") if "as" in u and not u.get("changed")}
    whole = place.props.get("copyOf")
    for name, thing in things(place).items():
        model = thing.get("model")
        if not model:
            continue
        source = model.get("from") or ({"thing": uses[name]} if name in uses else None)
        if not source and not whole:
            continue
        link = source["thing"] if source else f"{whole}#{name}"
        have = source.get("version") if source else model.get("version")
        out = {"id": name, "origin": link, "have": have}
        try:
            theirs = web.thing(link)
        except LookupError as error:
            if source:
                yield {**out, "state": "gone", "text": str(error)}
            else:
                yield {**out, "state": "yours", "text": "not in the place it was copied from"}
            continue
        except ValueError as error:
            yield {**out, "state": "unreachable", "text": str(error)}
            continue
        new, mine = theirs["model"], model.get("sha256")
        there, sha = new.get("version"), new.get("sha256")
        shared = {v["model"].get("sha256") for v in versions_of(theirs)}
        numbers = isinstance(have, int) and isinstance(there, int)
        if mine and sha and mine == sha:
            state = "current"
        elif not source and mine and shared - {None} and mine not in shared:
            state = "yours"
        elif numbers and there != have:
            state = "newer" if there > have else "older"
        elif mine and sha:
            state = "changed"
        else:
            state = "current" if numbers else "unknown"
        more = [q for q in new.get("qualities", {}) if q in QUALITIES and q not in model.get("qualities", {})]
        if state == "current" and more:
            state, out["qualities"] = "qualities", more
        if state in ("newer", "changed") and any("refused" in v and sha and v["model"].get("sha256") == sha for v in thing.get("versions", [])):
            state = "refused"
        out.update(state=state, there=there)
        if state in ("newer", "changed", "older"):
            out["what"] = [{"version": number_of(v), **{k: v[k] for k in ("date", "by", "changed", "note") if k in v}} for v in versions_of(theirs)
                           if "refused" not in v and (have < number_of(v) <= there if numbers and state == "newer" else v["model"].get("sha256") == sha)]
            if new.get("license") != model.get("license"):
                out["license"] = [model.get("license"), new.get("license")]
        yield out


def since_the_copy(place, web):
    """For a file that is a copy of another: what else changed there."""
    whole = place.props.get("copyOf")
    if not whole:
        return None
    try:
        there = things(web.place(whole))
    except ValueError as error:
        return {"text": str(error)}
    here = things(place)
    bare = lambda thing: json.dumps({k: v for k, v in thing.items() if k not in ("model", "versions", "contract", "parts", "levels", "circulation")}, sort_keys=True)
    ids = [i for i in there if i not in ("place", "terrain")]
    return {"added": [i for i in ids if i not in here], "removed": [i for i in here if i not in there],
            "described": [i for i in ids if i in here and bare(here[i]) != bare(there[i])]}


SAYS = {"current": "up to date", "newer": "NEWER", "qualities": "QUALITIES", "changed": "CHANGED", "older": "the author went back", "refused": "refused here", "yours": "yours",
        "gone": "GONE", "unreachable": "NO ANSWER", "unknown": "cannot tell: no version and no sha256"}


def cmd_outdated(args):
    place = Place(args.file)
    web = Web(args.mirror)
    found, copied = list(ask(place, web)), since_the_copy(place, web)
    late = [f for f in found if f["state"] in ("newer", "changed")]
    if args.json:
        print(json.dumps({"file": args.file, "models": found, **({"copy": copied} if copied else {})}, ensure_ascii=False, indent=2))
        return 1 if args.strict and late else 0
    if not found and not copied:
        print("Nothing to ask: no model says where it comes from (model.from), and the file is not a copy (copyOf)")
        return 0
    for one in sorted(found, key=lambda f: f["state"] == "current"):
        have, there = one["have"], one.get("there")
        step = f"  {have} -> {there}" if one["state"] in ("newer", "older") else f"  version {have}" if have else ""
        print(f"{SAYS[one['state']]:12}  {one['id']}{step}   {one['origin']}" + (f"   {one['text']}" if "text" in one else ""))
        if "qualities" in one:
            print(f"              the same version, now also in {' and '.join(one['qualities'])}")
        for what in one.get("what", []):
            print(f"              {what['version']}  {what.get('date', '')}  {what.get('note', 'no note')}" + (f"  ({what['by']})" if "by" in what else ""))
        if "license" in one:
            print(f"              LICENCE CHANGED: {one['license'][0]} -> {one['license'][1]}: {terms(one['license'][1])}")
    for key, text in (("added", "New there"), ("removed", "Only here"), ("described", "Described differently there")):
        ids = (copied or {}).get(key)
        if ids:
            print(f"{text}: {len(ids)} ({', '.join(ids[:8])}{'…' if len(ids) > 8 else ''})")
    if "text" in (copied or {}):
        print("NO ANSWER     the place it was copied from: " + copied["text"])
    late_or_more = late + [f for f in found if f["state"] == "qualities"]
    if late_or_more:
        print(f"{len(late_or_more)} to look at. To take one: update {args.file} {late_or_more[0]['id']}")
    return 1 if args.strict and late else 0


def cmd_gateways(args):
    """Where one can go from here, and whether the other side knows this place."""
    place, web, wrong = Place(args.file), Web(args.mirror), 0
    if not place.items("gateways"):
        print("No gateway in this file")
        return 0
    for gate in place.items("gateways"):
        print(f"{gate['id']}: {gate.get('name', 'no name')}, by {' and '.join(gate['by'])}" + ("" if gate.get("to") else "   leads nowhere yet"))
        for link in gate.get("to", []):
            address, _, name = link.partition("#")
            try:
                there = web.place(address)
                other = next((g for g in there.items("gateways") if g.get("id") == name), None)
                if not other:
                    names = [g["id"] for g in there.items("gateways")]
                    raise ValueError(f"has no gateway \"{name}\"" + (f". It has {', '.join(names)}" if names else ""))
                back = any(v.endswith("#" + gate["id"]) for v in other.get("to", []))
                same = set(gate["by"]) & set(other["by"])
                away = math.hypot(*Frame(gate["anchor"]["lon"], gate["anchor"]["lat"]).local((other["anchor"]["lon"], other["anchor"]["lat"]))) / 1000
                text = f"{there.props['name']}, {other.get('name', name)}, {away:,.1f} km as the crow flies" + ("" if back else ". It does not lead back here") + ("" if same else f". One arrives there by {' and '.join(other['by'])}")
                wrong += not back or not same
                print(f"  {'OK  ' if back and same else 'LOOK'}  {text}")
            except (ValueError, KeyError, TypeError) as error:
                wrong += 1
                print(f"  LOST  {link}: {str(error).removeprefix(address + ': ')}")
    return 1 if args.strict and wrong else 0


def cmd_update(args):
    place = Place(args.file)
    if not args.ids and not args.all:
        raise SystemExit("Say which ones, by their id, or --all. To see them first: outdated " + args.file)
    for name in args.ids:
        thing_called(place, name)
    web, taken, failed = Web(args.mirror), 0, 0
    states = {one["id"]: one for one in ask(place, web)}
    for name in args.ids or states:
        one = states.get(name)
        if not one:
            print(f"{name}: does not say where it comes from")
            failed += 1
            continue
        if one["state"] not in ("newer", "changed", "qualities"):
            if args.ids or one["state"] in ("gone", "unreachable"):
                print(f"{name}: {SAYS[one['state']]}" + (f", {one['text']}" if "text" in one else ""))
            failed += one["state"] in ("gone", "unreachable")
            continue
        if "license" in one and not args.new_licence:
            print(f"{name}: not taken, its licence changed: {one['license'][0]} -> {one['license'][1]} ({terms(one['license'][1])}). To accept it: --new-licence")
            failed += 1
            continue
        thing = things(place)[name]
        try:
            _, theirs, model, data = web.model(one["origin"])
        except (ValueError, LookupError) as error:
            print(f"{name}: not taken, {error}")
            failed += 1
            continue
        if one["state"] == "qualities":  # the file is the same: only the light or the detailed one is missing here
            number = thing["model"].get("version", 1)
            came = one["qualities"] if args.look else bring_qualities(place, name, thing, number, web, one["origin"], model)
            taken, failed = taken + bool(came), failed + (not came)
            if came:
                print(f"{name}: version {number} " + ("can also be taken" if args.look else "is now also") + f" in {' and '.join(came)}")
            continue
        there = {"version": model["version"]} if "version" in model else {}
        model = {**model, "from": {"thing": one["origin"], **there}}
        changed = theirs.get("changed") if theirs.get("changed") in CHANGES[1:] else "other"
        layers = {w.get("changed") for w in one.get("what", [])}
        stops, notes = against(thing, data, model, in_use(place, thing), next((c for c in FREE if c in layers), changed))
        tell(name, stops, notes)
        if stops:
            failed += 1
            continue
        if args.look:
            print(f"{name}: version {one.get('there')} can be taken")
            taken += 1
            continue
        said = {"date": args.date or datetime.date.today().isoformat(), "by": theirs.get("by"), "note": theirs.get("note"), "changed": changed}
        before = thing["model"].get("version", 1)
        try:
            number = new_version(place, name, thing, data, model, said, not args.wait)
        except SystemExit:  # brought before, and set aside since: only put it back in use
            number = number_of(next(v for v in thing["versions"] if v["model"].get("sha256") == fingerprint(data)))
            if not args.wait:
                thing["model"] = json.loads(json.dumps(next(v for v in thing["versions"] if number_of(v) == number)["model"]))
        taken += 1
        came = bring_qualities(place, name, thing, number, web, one["origin"], model)
        if came:
            print(f"{name}: version {number} also in {' and '.join(came)}")
        print(f"{name}: version {number} " + ("is ready, not in use" if args.wait else f"is in use. To go back: use {args.file} {name} {before}"))
    if taken and not args.look:
        keep(place, args.output, args.date)
    print(f"{taken} {'can be taken' if args.look else 'taken'}, {failed} not")
    return 1 if failed else 0


def check_versions(place, report):
    if place.data.get("geometry") is None and place.props["level"] != "collection":
        report.add("error", "geometry", "is null: only a collection is nowhere")
    objects = {item.get("id"): place.filled(item) for item, _, _ in place.objects()}
    for name in place.props.get("traffic", {}).get("vehicles", []):
        if name not in objects:
            report.add("error", "traffic.vehicles", f"no object has the id \"{name}\"")
        elif "model" not in objects[name]:
            report.add("warning", "traffic.vehicles", f"\"{name}\" has no model")
    for name, thing in things(place).items():
        model, known = thing.get("model"), thing.get("versions", [])
        numbers = [v["model"].get("version") for v in known]
        if None in numbers:
            report.add("error", f"{name}.versions", "every version needs a number: model.version")
        for number in sorted({n for n in numbers if n and numbers.count(n) > 1}):
            report.add("error", f"{name}.versions", f"two versions have the number {number}")
        files = {}
        for one in known:
            if "sha256" not in one["model"]:
                report.add("warning", f"{name}.versions", f"version {one['model'].get('version')} has no sha256: nobody can see whether its file changed")
            for file in [one["model"], *one["model"].get("qualities", {}).values()]:
                if files.setdefault(file["url"], file.get("sha256")) != file.get("sha256"):
                    report.add("error", f"{name}.versions", f"two versions share the file {file['url']}: once shared, a file does not change")
        for quality, other in (model or {}).get("qualities", {}).items():
            if (other["url"], other.get("node", model.get("node"))) == (model["url"], model.get("node")):
                report.add("error", f"{name}.model.qualities.{quality}", "is the file of the normal quality")
        for one in thing.get("variants", []):
            if one["role"] in QUALITIES:
                report.add("note", f"{name}.variants", f"{one['role']}: write it in model.qualities, so that it follows the version")
        if known and model:
            used = next((v for v in known if v["model"].get("version") == model.get("version")), None)
            if not used:
                report.add("error", f"{name}.model", f"its version, {model.get('version', 'not written')}, is not in versions")
            elif used["model"] != model:
                report.add("error", f"{name}.model", f"is not the same as version {model['version']} in versions. The command `use` writes both")
            elif "refused" in used:
                report.add("error", f"{name}.model", f"version {model['version']} is refused, yet in use")
        data = bytes_of(place, model) if model and "contract" in thing else None
        if data:
            for text in against(thing, data, model)[0]:
                report.add("error", f"{name}.contract", "is broken by the model in use: " + text)


# ---------------------------------------------------------------- convert

def slug(text, used, fallback="item"):
    import unicodedata
    base = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode().lower()
    base = re.sub(r"[^a-z0-9]+", "_", base).strip("_")[:40] or fallback
    name, n = base, 2
    while name in used:
        name, n = f"{base}_{n}", n + 1
    used.add(name)
    return name


def number(text):
    found = re.match(r"^\s*(-?\d+(?:[.,]\d+)?)\s*(m|metres?|meters?|ft|')?", str(text or ""))
    if not found:
        return None
    value = float(found[1].replace(",", "."))
    return round(value * 0.3048, 2) if found[2] in ("ft", "'") else value


def read_osm(path):
    """Elements of an Overpass answer, an OSM API answer or an .osm file, with their geometry."""
    with open(path, "rb") as handle:
        start = handle.read(200).lstrip()
    elements = []
    if start[:1] == b"<":
        for node in ET.parse(path).getroot():
            if node.tag not in ("node", "way", "relation"):
                continue
            item = {"type": node.tag, "id": int(node.get("id")), "tags": {t.get("k"): t.get("v") for t in node.findall("tag")}}
            if node.tag == "node":
                item.update(lat=float(node.get("lat")), lon=float(node.get("lon")))
            elif node.tag == "way":
                item["nodes"] = [int(n.get("ref")) for n in node.findall("nd")]
            else:
                item["members"] = [{"type": m.get("type"), "ref": int(m.get("ref")), "role": m.get("role")} for m in node.findall("member")]
            elements.append(item)
    else:
        elements = load_json(path)["elements"]
    nodes = {e["id"]: (e["lon"], e["lat"]) for e in elements if e["type"] == "node" and "lon" in e}
    ways = {}
    for e in elements:
        if e["type"] == "way":
            if "geometry" in e:
                e["points"] = [(p["lon"], p["lat"]) for p in e["geometry"] if p]
            else:
                e["points"] = [nodes[n] for n in e.get("nodes", []) if n in nodes]
            if e["points"] or e["id"] not in ways:
                ways[e["id"]] = e
    unique = {}
    for e in elements:
        if e["type"] == "relation":
            for side in ("outer", "inner"):
                pieces = []
                for m in e.get("members", []):
                    if m["type"] == "way" and (m.get("role") or "outer") == side:
                        points = [(p["lon"], p["lat"]) for p in m["geometry"] if p] if "geometry" in m else ways.get(m["ref"], {}).get("points", [])
                        if points:
                            pieces.append(list(points))
                e[side] = join(pieces)
        key = (e["type"], e["id"])
        if key not in unique or len(e.get("tags", {})) >= len(unique[key].get("tags", {})):
            unique[key] = e
    return list(unique.values())


def join(pieces):
    """Closed rings from pieces of line."""
    rings = []
    while pieces:
        ring = pieces.pop(0)
        while ring[0] != ring[-1]:
            for i, other in enumerate(pieces):
                if other[0] == ring[-1]:
                    ring += pieces.pop(i)[1:]
                elif other[-1] == ring[-1]:
                    ring += pieces.pop(i)[::-1][1:]
                else:
                    continue
                break
            else:
                break
        if ring[0] == ring[-1] and len(ring) >= 4:
            rings.append(ring)
    return rings


ROADS = {"trunk": "main_road", "primary": "main_road", "secondary": "main_road", "tertiary": "street", "unclassified": "street", "residential": "street",
         "motorway_link": "motorway", "trunk_link": "main_road", "primary_link": "main_road", "secondary_link": "main_road", "tertiary_link": "street"}
SURFACES = {"paved": "asphalt", "sett": "cobble", "cobblestone": "cobble", "unhewn_cobblestone": "cobble", "ground": "dirt", "earth": "dirt", "concrete:plates": "concrete", "pebblestone": "gravel"}


ROADWAYS = {k + end for k in ("motorway", "trunk", "primary", "secondary", "tertiary", "unclassified", "residential", "living_street", "service", "road") for end in ("", "_link")}  # area:highway: where cars drive


class FromOsm:
    def __init__(self, elements, args):
        self.args = args
        self.box = None
        if args.bbox:
            s, w, n, e = map(float, args.bbox.split(","))
            self.box = (w, s, e, n)
        self.words = Words()
        self.used = set()
        self.elements = [e for e in elements if e.get("tags")]
        self.rules = Rules()
        self.from_way, self.restrictions = {}, []
        self.index = {}
        for name, entries in self.words.lists.items():
            for word in entries.values():
                if "osm" in word:
                    self.index.setdefault(name, {}).setdefault(word["osm"], word["key"])

    def word(self, name, tags, order=()):
        table = self.index.get(name, {})
        for key in list(order) + [k for k in tags if k not in order]:
            if key in tags and f"{key}={tags[key]}" in table:
                return table[f"{key}={tags[key]}"]
            if (key in order or name != "object") and tags.get(key) in self.words.lists[name]:
                return tags[key]  # many values are already words of the list
        return None

    def geometry(self, e):
        close = lambda ring: [[round(p[0], 7), round(p[1], 7)] for p in ring]
        if e["type"] == "way" and len(e["points"]) >= 4 and e["points"][0] == e["points"][-1]:
            return {"type": "Polygon", "coordinates": [close(e["points"])]}
        if e["type"] == "relation" and e.get("outer"):
            groups = [[ring] for ring in e["outer"]]
            for hole in e["inner"]:
                home = next((g for g in groups if inside(hole[0], g[0][:-1])), groups[0])
                home.append(hole)
            groups = [[close(r) for r in g] for g in groups]
            return {"type": "Polygon", "coordinates": groups[0]} if len(groups) == 1 else {"type": "MultiPolygon", "coordinates": groups}
        return None

    def common(self, e, item):
        tags = e["tags"]
        if "name" in tags:
            item["name"] = tags["name"]
        item_id = f"{e['type']}/{e['id']}"
        item["sameAs"] = {"osm": item_id}
        if re.match(r"^Q\d+$", tags.get("wikidata", "")):
            item["sameAs"]["wikidata"] = tags["wikidata"]
        national = []
        names = "stop or platform" if "platform" in (tags.get("railway"), tags.get("public_transport")) else "building"
        for row in self.registers():
            if row["osm_key"] and tags.get(row["osm_key"]) and row["designates"] == names:
                national += [{"registry": row["code"], "id": v.strip()} for v in tags[row["osm_key"]].split(";") if not row["pattern"] or re.search(row["pattern"], v.strip())]
        if national:
            item["sameAs"]["national"] = national
        return item

    def registers(self):
        if not hasattr(self, "_registers"):
            with open(resource("sources/registers.csv"), encoding="utf-8", newline="") as handle:
                self._registers = list(csv.DictReader(handle))
        return self._registers

    def quay(self, tags):
        """What the map says of a platform, in the words of NeTEx."""
        kinds = (("train", "railPlatform"), ("subway", "metroPlatform"), ("light_rail", "railPlatform"), ("tram", "tramPlatform"), ("bus", "busPlatform"), ("ferry", "ferryLanding"))
        kind = next((name for key, name in kinds if tags.get(key) == "yes"), "railPlatform" if tags.get("railway") == "platform" else None)
        sign = tags.get("local_ref") or tags.get("ref")
        if kind == "railPlatform" and ";" in (sign or ""):
            kind = "railIslandPlatform"
        out = {"type": kind, "number": sign and sign.replace(";", "/"), "height": number(tags.get("height")), "length": number(tags.get("length"))}
        return {k: v for k, v in out.items() if v}

    def look(self, tags):
        out = {}
        roof = {}
        shape = self.word("roof", {"roof:shape": tags.get("roof:shape", "")})
        if shape:
            roof["shape"] = shape
        if number(tags.get("roof:height")):
            roof["height"] = number(tags["roof:height"])
        elif shape and shape != "flat" and number(tags.get("roof:levels")):
            roof["height"] = round(number(tags["roof:levels"]) * 3.2, 1)
        cover = self.word("material", {"roof:material": tags.get("roof:material", "")})
        if cover:
            roof["material"] = cover
        if re.match(r"^#[0-9a-fA-F]{6}$", tags.get("roof:colour", "")):
            roof["color"] = tags["roof:colour"]
        facade = {}
        wall = self.word("material", {"building:material": tags.get("building:material", "")})
        if wall:
            facade["material"] = wall
        if re.match(r"^#[0-9a-fA-F]{6}$", tags.get("building:colour", "")):
            facade["color"] = tags["building:colour"]
        if roof:
            out["roof"] = roof
        if facade:
            out["facade"] = facade
        return out

    def building(self, e):
        geometry = self.geometry(e)
        tags = e["tags"]
        kind = self.word("building", tags, ("historic", "amenity", "tourism", "railway", "aeroway", "public_transport", "man_made", "leisure", "shop", "office", "building")) or "building"
        rings = rings_of(geometry)
        ring = max((g[0] for g in rings), key=lambda r: abs(signed_area(r)))
        lon, lat = centroid(ring)
        item = {"id": slug(tags.get("name") or f"{e['type'][0]}{e['id']}", self.used)}
        self.common(e, item)
        item["kind"] = kind
        item["anchor"] = {"lat": round(lat, 7), "lon": round(lon, 7)}
        item["geometry"] = geometry
        floors, height = number(tags.get("building:levels")), number(tags.get("height"))
        if floors is not None:
            item["floorsAbove"] = int(floors) + int(number(tags.get("roof:levels")) or 0)
        if number(tags.get("building:levels:underground")):
            item["floorsBelow"] = int(number(tags["building:levels:underground"]))
        if height:
            item["height"], item["basis"] = height, "map"
        elif floors:
            item["height"], item["basis"] = round(item["floorsAbove"] * 3.2, 1), "estimated"
        if number(tags.get("min_height")):
            item["y"] = number(tags["min_height"])
        if tags["building"] in OPEN_ROOFS:  # a roof on posts, nothing below: over a platform, at a fuel station
            if "height" not in item:
                item["height"], item["basis"] = OPEN_ROOFS[tags["building"]], "estimated"
            item.setdefault("y", round(item["height"] - 0.4, 1))
        if re.match(r"^\d{4}$", tags.get("start_date", "")):
            item["built"] = tags["start_date"]
        if tags.get("wheelchair") in ("yes", "limited", "no"):
            item["wheelchair"] = tags["wheelchair"]
        item.update(self.look(tags))
        return item

    def road(self, e, tags, item):
        """What a driver needs: importance, lanes, direction, speed, and what stops them."""
        if number(tags.get("width")):
            item["width"] = number(tags["width"])
        kind = self.rules.of_osm.get(tags.get("highway"))
        if not kind:
            if tags.get("oneway") == "yes":
                item["oneway"] = True
            return
        item["class"] = kind
        if tags.get("ref"):
            item["ref"] = tags["ref"]
        whole = lambda key: int(tags[key]) if re.match(r"^\d+$", tags.get(key, "")) else None
        lanes, ahead, back = whole("lanes"), whole("lanes:forward"), whole("lanes:backward")
        against = tags.get("oneway") == "-1"
        if against:  # drawn against the traffic: turn it round
            ahead, back = back, ahead
            for line in lines_of(item["geometry"]):
                line.reverse()
        if tags.get("junction") in ("roundabout", "circular"):
            item["ring"] = "roundabout" if tags["junction"] == "roundabout" else "circle"
        if lanes is None and ahead is not None and back is not None:
            lanes = ahead + back
        if (ahead or 0) + (back or 0) > (lanes or 0):
            ahead = back = None
        for key, value in (("lanes", lanes), ("lanesForward", ahead), ("lanesBackward", back)):
            if value is not None:
                item[key] = value
        if tags.get("lane_markings") in ("yes", "no"):
            item["laneMarkings"] = tags["lane_markings"] == "yes"
        if tags.get("oneway") in ("yes", "-1", "1", "true") or "ring" in item or (kind == "motorway" and tags.get("oneway") != "no"):
            item["oneway"] = True
        found = re.match(r"^(\d+)(?: ?(mph))?$", tags.get("maxspeed", ""))
        if found:
            item["maxspeed"], item["maxspeedFrom"] = round(int(found[1]) * MILE / 1000, 2) if found[2] else int(found[1]), "sign"
        self.from_way[e["id"]] = (item, e, against)

    def on_the_road(self):
        """Stops, lights and crossings are points of the roads in OpenStreetMap: hang each on its road. Returns the points used."""
        used, signs = set(), {}
        for e in self.elements:
            if e["type"] != "node":
                continue
            tags = e["tags"]
            kind = {"stop": "stop", "give_way": "give_way", "traffic_signals": "traffic_light", "crossing": "crossing"}.get(tags.get("highway")) or ("speed_bump" if tags.get("traffic_calming") in ("bump", "hump", "table", "cushion") else None) \
                or ("level_crossing" if tags.get("railway") == "level_crossing" else None)
            if kind:
                signs[(round(e["lon"], 7), round(e["lat"], 7))] = (kind, e)
        meets, middle = {}, {}
        for item, e, _ in self.from_way.values():
            for i, p in enumerate(e["points"]):
                key = (round(p[0], 7), round(p[1], 7))
                meets[key] = meets.get(key, 0) + (1 if i in (0, len(e["points"]) - 1) else 2)
        for item, e, against in self.from_way.values():
            points = [(round(p[0], 7), round(p[1], 7)) for p in e["points"]]
            points = points[::-1] if against else points
            frame = Frame(*points[0])
            metres = [frame.local(p) for p in points]
            controls = []
            for i, p in enumerate(points):
                if p not in signs:
                    continue
                if self.box and not (self.box[0] <= p[0] <= self.box[2] and self.box[1] <= p[1] <= self.box[3]):
                    continue
                kind, node = signs[p]
                tags = node["tags"]
                if kind in ("crossing", "speed_bump", "level_crossing") and node["id"] in used:
                    continue
                used.add(node["id"])
                one = {"kind": kind, "anchor": {"lat": p[1], "lon": p[0]}}
                if kind in ("stop", "give_way", "traffic_light"):
                    said = tags.get("traffic_signals:direction") or tags.get("direction")
                    if said in ("forward", "backward"):
                        one["direction"] = {"forward": "backward", "backward": "forward"}[said] if against else said
                    elif said == "both":
                        one["direction"] = "both"
                    elif meets[p] > 2:  # at the crossing itself: for whoever arrives
                        one["direction"], one["inferred"] = "forward" if i == len(points) - 1 else "backward" if i == 0 else "both", True
                    elif item.get("oneway"):
                        one["direction"] = "forward"
                    else:  # for whoever is about to reach the nearest junction
                        ahead = next((sum(math.dist(a, b) for a, b in zip(metres[i:j], metres[i + 1:j + 1])) for j in range(i + 1, len(points)) if meets[points[j]] > 2 or j == len(points) - 1), 1e9)
                        behind = next((sum(math.dist(a, b) for a, b in zip(metres[j:i], metres[j + 1:i + 1])) for j in range(i - 1, -1, -1) if meets[points[j]] > 2 or j == 0), 1e9)
                        one["direction"], one["inferred"] = "forward" if ahead <= behind else "backward", True
                    if item.get("oneway") and one["direction"] == "both":
                        one["direction"] = "forward"
                    if meets[p] > 1 and (i == 0 and one["direction"] == "forward" or i == len(points) - 1 and one["direction"] == "backward"):
                        continue  # the other road, on that side, has it
                if kind == "crossing" and (tags.get("crossing") == "unmarked" or tags.get("crossing:markings") == "no"):
                    one["marked"] = False
                controls.append(one)
            if controls:
                item["controls"] = controls
        for e in self.elements:
            if e["type"] != "relation" or e["tags"].get("type") != "restriction":
                continue
            kind = e["tags"].get("restriction", "")
            role = lambda name, sort: [m["ref"] for m in e.get("members", []) if m.get("role") == name and m["type"] == sort]
            start, end, via = role("from", "way"), role("to", "way"), [m for m in e.get("members", []) if m.get("role") == "via" and m["type"] == "node"]
            if not re.match(r"^(no|only)_(left_turn|right_turn|straight_on|u_turn)$", kind) or len(start) != 1 or len(end) != 1 or not via or start[0] not in self.from_way or end[0] not in self.from_way:
                continue
            spot = (via[0]["lon"], via[0]["lat"]) if "lon" in via[0] else next(((n["lon"], n["lat"]) for n in self.elements if n["type"] == "node" and n["id"] == via[0]["ref"]), None)
            if spot:
                self.restrictions.append({"kind": kind, "from": self.from_way[start[0]][0]["id"], "via": {"lat": round(spot[1], 7), "lon": round(spot[0], 7)}, "to": self.from_way[end[0]][0]["id"]})
        return used

    def levels_of(self, tags, key="level"):
        out = []
        for piece in str(tags.get(key, "")).split(";"):
            span = re.match(r"^\s*(-?\d+(?:\.\d+)?)\s*-\s*(-?\d+(?:\.\d+)?)\s*$", piece)
            if span:
                low, high = sorted((float(span[1]), float(span[2])))
                out += [low + i for i in range(int(high - low) + 1)]
            elif re.match(r"^\s*-?\d+(\.\d+)?\s*$", piece):
                out.append(float(piece))
        return out

    def parts(self, building, shell):
        """The building:part shapes drawn inside a building."""
        frame = Frame(building["anchor"]["lon"], building["anchor"]["lat"])
        rings = [g[0] for g in rings_of(building["geometry"])]
        out = []
        for e in self.elements:
            tags = e["tags"]
            if e is shell or tags.get("building:part", "no") == "no" or e["type"] == "node":
                continue
            geometry = self.geometry(e)
            if not geometry:
                continue
            for group in rings_of(geometry):
                middle = interior_point(group[0])
                if not any(inside(middle, ring) or to_ring(middle, ring) * 1e5 < 1 for ring in rings):
                    continue
                floors = (number(tags.get("building:levels")) or 0) + (number(tags.get("roof:levels")) or 0)
                height = number(tags.get("height")) or round(floors * 3.2, 1)
                low = number(tags.get("min_height")) or round((number(tags.get("building:min_level")) or 0) * 3.2, 1)
                kind = self.word("part", {"building:part": tags["building:part"]}) or {"chapel": "extension", "tower": "tower", "roof": "roof", "porch": "porch"}.get(tags["building:part"], "tower" if tags.get("roof:shape") in ("cone", "pyramidal", "onion", "dome") else "main_body")
                item = {"id": slug(tags.get("name") or building["id"] + "_part", self.used), "part": kind, "outline": [[round(v, 2) for v in frame.local(p)] for p in group[0]]}
                if "name" in tags:
                    item["name"] = tags["name"]
                if low:
                    item["y"] = low
                if height > low:
                    item["height"] = height
                item.update(self.look(tags))
                out.append(item)
        if out:
            building["parts"] = out

    def raise_to(self, building):
        """A building is at least as high as its parts and its top level."""
        tops = [p["height"] for p in building.get("parts", []) if "height" in p]
        tops += [v["y"] + v["height"] for v in building.get("levels", [])]
        if tops and max(tops) > building.get("height", 0):
            building["height"], building["basis"] = round(max(tops), 1), "estimated"
        floors = len([v for v in building.get("levels", []) if v["index"] >= 0 and v["index"] == int(v["index"])])
        if floors > building.get("floorsAbove", floors):
            building["floorsAbove"] = floors

    def inside(self, building, shell):
        """Levels, rooms, doors and stairs drawn with the OpenStreetMap indoor tags."""
        frame = Frame(building["anchor"]["lon"], building["anchor"]["lat"])
        ring = max((g[0] for g in rings_of(building["geometry"])), key=lambda r: abs(signed_area(r)))
        local = lambda p: [round(v, 2) for v in frame.local(p)]
        levels, circulation, entrances = {}, [], []
        level_height = self.args.level_height

        def level(index):
            if index not in levels:
                name = f"{building['id']}_{'b' if index < 0 else 'l'}{abs(index):g}".replace(".", "_")
                self.used.add(name)
                levels[index] = {"id": name, "index": int(index) if index == int(index) else index, "y": round(index * level_height, 2), "height": level_height, "rooms": [], "openings": []}
            return levels[index]
        inner = []
        for e in self.elements:
            tags = e["tags"]
            if e is shell or not ("indoor" in tags or "door" in tags or "entrance" in tags or "level" in tags or tags.get("highway") in ("elevator", "steps")):
                continue
            points = [(e["lon"], e["lat"])] if e["type"] == "node" else e.get("points") or [p for r in e.get("outer", []) for p in r]
            if points and (inside(centroid(points) if len(points) > 2 else points[0], ring) or to_ring(points[0], ring) * 1e5 < 0.7):
                inner.append((e, tags, points))
        for e, tags, points in inner:
            if e["type"] == "node" or tags.get("indoor") not in ("room", "area", "corridor", "yes") and tags.get("highway") not in ("steps", "elevator") and tags.get("stairs") != "yes":
                continue
            geometry = self.geometry(e)
            spans = self.levels_of(tags)
            moves = tags.get("stairs") == "yes" or tags.get("highway") in ("elevator", "steps") or tags.get("room") in ("stairs", "elevator")
            if not spans:
                continue
            outline = holes = None
            if geometry:
                group = rings_of(geometry)[0]
                outline, holes = [local(p) for p in group[0]], [[local(p) for p in h] for h in group[1:]]
            elif tags.get("highway") == "steps" and len(points) >= 2:
                a, b = frame.local(points[0]), frame.local(points[-1])
                size, half = math.dist(a, b), (number(tags.get("width")) or 1.4) / 2
                if size > 0.3:
                    nx, nz = -(b[1] - a[1]) / size * half, (b[0] - a[0]) / size * half
                    outline = [[round(v, 2) for v in p] for p in ((a[0] + nx, a[1] + nz), (b[0] + nx, b[1] + nz), (b[0] - nx, b[1] - nz), (a[0] - nx, a[1] - nz))]
            if not outline:
                continue
            name = tags.get("name") or tags.get("ref")
            if moves:
                kind = "elevator" if "elevator" in (tags.get("highway"), tags.get("room")) else "escalator" if tags.get("conveying") else "stair"
                item = {"id": slug(name or kind, self.used), "kind": kind, "levels": [level(i)["id"] for i in sorted(spans)], "outline": outline}
                circulation.append(item)
                continue
            for index in spans:
                kind = self.word("room", tags, ("room", "amenity", "indoor")) if tags.get("room") or tags.get("amenity") else None
                if not kind or kind == "room":
                    kind = "shop" if "shop" in tags else "office" if "office" in tags else "corridor" if tags.get("indoor") == "corridor" else kind or "room"
                item = {"id": slug(tags.get("name") or tags.get("ref") or kind, self.used)}
                if tags.get("name"):
                    item["name"] = tags["name"]
                item["kind"] = kind
                if tags.get("ref") and tags.get("ref") != tags.get("name"):
                    item["number"] = tags["ref"]
                item["outline"] = outline
                if holes:
                    item["holes"] = holes
                access = {"yes": "public", "public": "public", "permissive": "public", "customers": "customers", "private": "private", "no": "private"}.get(tags.get("access"))
                if access:
                    item["access"] = access
                item["sameAs"] = {"osm": f"{e['type']}/{e['id']}"}
                level(index)["rooms"].append(item)
        for e, tags, points in inner:
            if e["type"] != "node" or not ("door" in tags or "entrance" in tags):
                continue
            spot = local(points[0])
            width = number(tags.get("width") or tags.get("door:width"))
            if "entrance" in tags and tags["entrance"] != "no" and "indoor" not in tags:
                kind = {"main": "main", "service": "service", "emergency": "emergency", "garage": "garage"}.get(tags["entrance"], "secondary")
                item = {"id": slug(tags.get("name") or "entrance", self.used), "kind": kind, "at": spot}
                spans = [i for i in self.levels_of(tags) if i in levels] or ([0.0] if 0.0 in levels else [])
                if spans:
                    item["level"] = levels[spans[0]]["id"]
                if width:
                    item["width"] = width
                if tags.get("wheelchair") in ("yes", "limited", "no"):
                    item["wheelchair"] = tags["wheelchair"]
                entrances.append(item)
            for index in dict.fromkeys(self.levels_of(tags) + self.levels_of(tags, "repeat_on")):
                if index not in levels or tags.get("door", "yes") == "no" and "entrance" not in tags:
                    continue
                sides = [r["id"] for r in levels[index]["rooms"] if to_ring(spot, r["outline"]) < 0.25]
                item = {"kind": self.word("opening", {"door": tags.get("door", "")}) or "door", "at": spot}
                if width:
                    item["width"] = width
                if len(sides) == 2:
                    item["between"] = sides
                elif len(sides) == 1 and "entrance" in tags and index == 0:  # upstairs, it may be a terrace or a stair
                    item["between"] = [sides[0], "outside"]
                levels[index]["openings"].append(item)
        if not levels:
            return
        for one in levels.values():
            shapes = sorted((r for r in one["rooms"]), key=lambda r: abs(signed_area(r["outline"])))
            for i, small in enumerate(shapes):
                for big in shapes[i + 1:]:
                    if inside(interior_point(small["outline"]), big["outline"]) and all(inside(p, big["outline"]) or to_ring(p, big["outline"]) < 0.05 for p in small["outline"]):
                        big.setdefault("holes", []).append(small["outline"])
                        break
            edges = [q for r in one["rooms"] for q in zip(r["outline"], r["outline"][1:] + r["outline"][:1])]
            edges += list(zip(*(lambda k: (k, k[1:] + k[:1]))([frame.local(p) for p in ring])))
            one["openings"] = [o for o in one["openings"] if min(to_segment(o["at"], a, b) for a, b in edges) <= 0.5]
        ordered = [levels[i] for i in sorted(levels)]
        served = {name for one in circulation for name in one["levels"]}
        ordered = [one for one in ordered if one["rooms"] or one["id"] in served]
        for one in ordered:
            for key in ("rooms", "openings"):
                if not one[key]:
                    del one[key]
        building["levels"] = ordered
        if circulation:
            building["circulation"] = circulation
        if entrances:
            building["entrances"] = entrances
        building.setdefault("basis", "estimated")

    def run(self):
        areas, ways, buildings, points, held = [], [], [], {}, {}
        wanted = self.args.building
        counts = {"left out": 0}
        for e in sorted(self.elements, key=lambda e: e["tags"].get("building", "no") == "no"):
            tags = e["tags"]
            geometry = self.geometry(e) if e["type"] != "node" else None
            deep = tags.get("location") == "underground" or any(re.match(r"^-\d", tags.get(k, "")) for k in ("layer", "level"))
            if tags.get("building", "no") != "no" and geometry and deep and not wanted:
                counts["underground"] = counts.get("underground", 0) + 1
                continue
            if tags.get("building", "no") != "no" and geometry:
                middle = centroid(rings_of(geometry)[0][0])
                if self.box and not (self.box[0] <= middle[0] <= self.box[2] and self.box[1] <= middle[1] <= self.box[3]):
                    continue
                if wanted and f"{e['type']}/{e['id']}" != wanted:
                    continue
                item = self.building(e)
                if tags["building"] not in OPEN_ROOFS:
                    self.inside(item, e)
                    self.parts(item, e)
                self.raise_to(item)
                buildings.append(item)
                continue
            along_way = e["type"] == "way" and tags.get("area") != "yes" and (tags.get("highway") or tags.get("railway") or tags.get("waterway"))
            if deep and (not along_way or along_way == "platform"):  # tunnels stay: a road goes on under the ground
                counts["underground"] = counts.get("underground", 0) + 1
                continue
            if wanted or tags.get("indoor", "no") != "no" or tags.get("building:part") or tags.get("boundary") or tags.get("type") in ("route", "boundary"):
                continue
            if e["type"] == "node" and self.box and not (self.box[0] <= e["lon"] <= self.box[2] and self.box[1] <= e["lat"] <= self.box[3]):
                continue
            strip = e["type"] == "way" and tags.get("aeroway") in ("runway", "taxiway") and tags.get("area") != "yes" and len(e["points"]) > 1 and e["points"][0] != e["points"][-1]
            if strip and tags["aeroway"] == "runway":  # a line down its middle: give it its real shape
                wide = number(tags.get("width"))
                if not wide:
                    wide, counts["runway"] = 30, counts.get("runway", 0) + 1
                here = Frame(*e["points"][0][:2])
                middle = clean([here.local(p) for p in e["points"]])
                ring = [here.world(*p) for p in aside(middle, -wide / 2) + aside(middle, wide / 2)[::-1]]
                geometry, strip = {"type": "Polygon", "coordinates": [ring + ring[:1]]}, False
            elif e["type"] == "way" and (strip or tags.get("highway") or tags.get("railway") or tags.get("waterway")) and tags.get("area") != "yes" and len(e["points"]) > 1:
                kind = ("crosswalk" if tags.get("footway") == "crossing" else ROADS.get(tags.get("highway"))) or self.word("way", tags, ("service", "footway", "junction", "highway", "railway", "waterway", "aeroway"))
                if not kind:
                    counts["left out"] += 1
                    continue
                line = clip({"type": "LineString", "coordinates": [[round(p[0], 7), round(p[1], 7)] for p in e["points"]]}, self.box)
                if not line:
                    continue
                item = {"id": slug(tags.get("name") or f"w{e['id']}", self.used)}
                self.common(e, item)
                item["kind"] = kind
                item["geometry"] = line
                self.road(e, tags, item)
                surface = SURFACES.get(tags.get("surface")) or self.word("surface", {"surface": tags.get("surface", "")})
                if surface:
                    item["surface"] = surface
                for key in ("bridge", "tunnel"):
                    if tags.get(key, "no") not in ("no", ""):
                        item[key] = True
                if re.match(r"^-?\d+$", tags.get("layer", "")):
                    item["layer"] = int(tags["layer"])
                if self.args.next and kind in RAILS:
                    if re.match(r"^\d{3,4}$", tags.get("gauge", "")):  # in millimetres on the map
                        item["gauge"] = int(tags["gauge"]) / 1000
                    if tags.get("railway:track_ref"):
                        item["trackNumber"] = tags["railway:track_ref"]
                ways.append(item)
                continue
            if geometry:
                geometry = clip(geometry, self.box)
                if not geometry:
                    continue
                kind = "road" if tags.get("area:highway") in ROADWAYS else self.word("area", tags, ("water", "wetland", "place", "leisure", "amenity", "natural", "landuse", "highway"))
                if kind:
                    item = {"id": slug(tags.get("name") or f"a{e['id']}", self.used)}
                    self.common(e, item)
                    item["kind"], item["geometry"] = kind, geometry
                    surface = SURFACES.get(tags.get("surface")) or self.word("surface", {"surface": tags.get("surface", "")})
                    if surface:
                        item["surface"] = surface
                    sport = self.word("sport", {"sport": tags.get("sport", "").split(";")[0]})
                    if sport:
                        item["sport"] = sport
                    if self.args.next and kind == "platform" and self.quay(tags):
                        item["quay"] = self.quay(tags)
                    areas.append(item)
                    continue
            word = self.word("object", tags, ("artwork_type", "memorial", "historic", "amenity", "highway", "natural", "tourism"))
            if not word:
                counts["left out"] += 1
                continue
            if e["type"] == "node":
                species = next((self.index["species"].get(f"{k}={tags[k]}") for k in ("species", "genus", "leaf_type") if k in tags and f"{k}={tags[k]}" in self.index["species"]), None)
                spot = [round(e["lon"], 7), round(e["lat"], 7)]
                if word in ("traffic_light", "crossing", "speed_bump", "level_crossing_gate", "road_sign"):
                    held[e["id"]] = (word, spot)  # perhaps a point of a road: seen below
                    continue
                if "name" in tags or "wikidata" in tags:
                    item = {"id": slug(tags.get("name") or word, self.used), "object": word}
                    self.common(e, item)
                    item["anchor"] = {"lat": spot[1], "lon": spot[0]}
                    points[(word, e["id"])] = item
                else:
                    points.setdefault((word, species), {"id": None, "object": word, **({"species": species} if species else {}), "repeat": []})["repeat"].append(spot)
            elif e["type"] == "way" and len(e["points"]) > 1:
                shape = geometry or clip({"type": "LineString", "coordinates": [[round(p[0], 7), round(p[1], 7)] for p in e["points"]]}, self.box)
                if not shape or shape["type"] not in ("LineString", "Polygon"):
                    continue
                item = {"id": slug(tags.get("name") or word, self.used), "object": word}
                self.common(e, item)
                item["geometry"] = shape
                points[("way", e["id"])] = item
        used = self.on_the_road()
        for ref, (word, spot) in held.items():
            if ref not in used:
                points.setdefault((word, None), {"id": None, "object": word, "repeat": []})["repeat"].append(spot)
        for item in points.values():
            if item["id"] is None:
                item["id"] = slug(item.get("species", "") + ("_" if "species" in item else "") + item["object"] + "s", self.used)
        return areas, ways, buildings, list(points.values()), counts


def cmd_from_osm(args):
    source = args.data
    if args.download:
        if not args.bbox:
            raise SystemExit("--download needs --bbox south,west,north,east")
        s, w, n, e = map(float, args.bbox.split(","))
        if (n - s) * (e - w) > 0.0004:
            raise SystemExit("Take a smaller area (about 1 km by 1 km at most)")
        query = f"[out:json][timeout:60];(node({s},{w},{n},{e});way({s},{w},{n},{e});rel[type=multipolygon]({s},{w},{n},{e});rel[type=restriction]({s},{w},{n},{e}););out geom;"
        request = urllib.request.Request("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": query}).encode(), {"User-Agent": AGENT})
        with urllib.request.urlopen(request, timeout=90) as answer, open(source, "wb") as handle:
            handle.write(answer.read())
        print("OpenStreetMap data kept in " + source)
    elements = read_osm(source)
    if args.country and not re.match(r"^[A-Z]{2}$", args.country):
        raise SystemExit("--country takes two capital letters, such as FR, GB or US")
    reader = FromOsm(elements, args)
    areas, ways, buildings, objects, counts = reader.run()
    every = [p for item in areas + ways + buildings for p in positions_of(item["geometry"])]
    every += [p for o in objects for p in o.get("repeat", [])] + [(o["anchor"]["lon"], o["anchor"]["lat"]) for o in objects if "anchor" in o]
    if args.bbox:
        s, w, n, e = map(float, args.bbox.split(","))
    elif every:
        w, s, e, n = min(p[0] for p in every), min(p[1] for p in every), max(p[0] for p in every), max(p[1] for p in every)
    else:
        raise SystemExit("Nothing to convert in this data" + (f": no building {args.building}" if args.building else ""))
    if args.building:
        a = buildings[0]["anchor"]
        geometry = {"type": "Point", "coordinates": [a["lon"], a["lat"]]}
    else:
        geometry = {"type": "Polygon", "coordinates": [[[round(x, 6), round(y, 6)] for x, y in ((w, s), (e, s), (e, n), (w, n), (w, s))]]}
    props = {"places3d": load_json(resource("schema/versions.json"))["next"] if args.next else VERSION, "name": args.name or (buildings[0].get("name") if args.building else None) or "New place",
             "level": "building" if args.building else args.place_level, "period": "present", "repository": args.repository,
             "license": {"data": "ODbL-1.0"},
             "sources": [{"name": "OpenStreetMap contributors", "url": "https://www.openstreetmap.org/copyright", "license": "ODbL-1.0", "used": "outlines, names and positions"}]}
    if not args.building:  # the zero of every file made for the whole place: the middle of the frame
        props["origin"] = {"lat": round((s + n) / 2, 7), "lon": round((w + e) / 2, 7)}
    if args.country:
        props = {**{k: props[k] for k in ("places3d", "name")}, "country": args.country, **props}
    traffic = {**({"builtUp": args.built_up == "yes"} if args.built_up else {}), **({"restrictions": reader.restrictions} if reader.restrictions else {})}
    for key, value in (("traffic", traffic), ("areas", areas), ("ways", ways), ("buildings", buildings), ("objects", objects)):
        if value:
            props[key] = value
    save(args.output, pretty({"type": "Feature", "geometry": geometry, "properties": props}) + "\n")
    print(f"{len(areas)} areas, {len(ways)} ways, {len(buildings)} buildings, {len(objects)} objects; {counts['left out']} elements without a matching word left out" + (f", {counts['underground']} underground" if "underground" in counts else "") + (f"; {counts['runway']} runway without a width, drawn 30 m wide: check it" if "runway" in counts else ""), file=sys.stderr)
    if not args.country and any("class" in w for w in ways):
        print("Add --country (FR, GB...): without it nobody knows on which side to drive, nor the unit of the signs", file=sys.stderr)
    if any(b.get("basis") == "estimated" for b in buildings):
        print("Heights with basis \"estimated\" are floors x 3.2 m or a usual level height: replace them when you know better", file=sys.stderr)
    return 0


def cmd_from_geojson(args):
    data = load_json(args.data)
    features = data.get("features") if isinstance(data, dict) else None
    if not isinstance(features, list):
        raise SystemExit(f"{args.data}: a GeoJSON FeatureCollection is needed")
    asked = [v for v in (args.height, args.floors, args.title) if v]
    seen = {k for f in features if isinstance(f, dict) for k in (f.get("properties") or {})}
    for name in asked:
        if name not in seen:
            raise SystemExit(f"No property \"{name}\" in this file. It has: {', '.join(sorted(seen)[:20])}")

    def number(value):
        try:
            value = float(value)
        except (TypeError, ValueError):
            return None
        return value if math.isfinite(value) and value > 0 else None
    buildings, used, left, flat = [], set(), 0, 0
    west, south, east, north = 180.0, 90.0, -180.0, -90.0
    for feature in features:
        shape = feature.get("geometry") if isinstance(feature, dict) else None
        if not isinstance(shape, dict) or shape.get("type") not in ("Polygon", "MultiPolygon") or not shape.get("coordinates"):
            left += 1
            continue
        trim = lambda ring: [[round(p[0], 7), round(p[1], 7)] for p in ring]
        try:
            groups = [[trim(ring) for ring in group] for group in ([shape["coordinates"]] if shape["type"] == "Polygon" else shape["coordinates"])]
            points = [p for group in groups for ring in group for p in ring]
            if any(abs(p[0]) > 180 or abs(p[1]) > 90 for p in points):
                raise SystemExit(f"{args.data}: its positions are not longitudes and latitudes. Convert it to WGS84 (EPSG:4326) first.")
            lon, lat = centroid(max((g[0] for g in groups), key=lambda ring: abs(signed_area(ring)))[:-1])
        except (TypeError, IndexError, ValueError, ZeroDivisionError):
            left += 1
            continue
        more = feature.get("properties") or {}
        title = more.get(args.title) if args.title else None
        item = {"id": slug(title or f"b{len(buildings) + 1}", used, "building")}
        if title:
            item["name"] = str(title)
        item["anchor"] = {"lat": round(lat, 7), "lon": round(lon, 7)}
        item["geometry"] = {"type": shape["type"], "coordinates": groups[0] if shape["type"] == "Polygon" else groups}
        height, floors = number(more.get(args.height)), number(more.get(args.floors))
        if height:
            item["height"] = round(height, 2)
        if floors and floors >= 1:
            item["floorsAbove"] = int(floors)
        flat += not height and "floorsAbove" not in item
        buildings.append(item)
        west, east = min([west] + [p[0] for p in points]), max([east] + [p[0] for p in points])
        south, north = min([south] + [p[1] for p in points]), max([north] + [p[1] for p in points])
    if not buildings:
        raise SystemExit("No outline of a building in this file")
    ring = [[round(x, 6), round(y, 6)] for x, y in ((west, south), (east, south), (east, north), (west, north), (west, south))]
    props = {"places3d": VERSION, "name": args.name, "level": args.place_level, "period": "present", "repository": args.repository,
             "license": {"data": args.license}, "sources": [{"name": args.credit, "license": args.license, "used": "outlines and heights"}], "buildings": buildings}
    save(args.output, pretty({"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [ring]}, "properties": props}) + "\n")
    print(f"{len(buildings)} buildings; {left} elements without an outline left out; {flat} buildings with neither height nor floors", file=sys.stderr)
    print("Say what is known with \"measured\" and what is drawn with \"illustrated\": this program cannot guess it", file=sys.stderr)
    return 0


def cmd_to_geojson(args):
    place = Place(args.file)
    out = []

    def add(item, layer, geometry, **more):
        flat = {k: v for k, v in item.items() if isinstance(v, (str, int, float, bool)) and k != "id"}
        out.append({"type": "Feature", "id": item["id"], "geometry": geometry, "properties": {"layer": layer, **flat, **more}})
    for key in ("areas", "ways", "buildings", "objects", "routes", "viewpoints", "gateways"):
        for raw in place.items(key):
            item = place.filled(raw) if key == "objects" else raw
            if item.get("decor") and not args.decor:  # a map shows facts
                continue
            point = {"type": "Point", "coordinates": [item["anchor"]["lon"], item["anchor"]["lat"]]} if "anchor" in item else None
            geometry = item.get("geometry") or point
            if "repeat" in item:
                geometry = {"type": "MultiPoint", "coordinates": [p[:2] for p in item["repeat"]]}
            if not geometry:
                continue
            more = {}
            if key == "buildings":
                more = {"height": item.get("height"), "min_height": item.get("y", 0), "model": item.get("model", {}).get("url"), "license": item.get("model", {}).get("license"), **item.get("sameAs", {})}
                more = {k: v for k, v in more.items() if v is not None and not isinstance(v, (dict, list))}
            add(item, key, geometry, **more)
            if key == "buildings" and args.rooms:
                frame = Frame(item["anchor"]["lon"], item["anchor"]["lat"])
                for level in item.get("levels", []):
                    for room in level.get("rooms", []):
                        if room.get("outline"):
                            rings = [[frame.world(*turn(p, item.get("heading", 0))) for p in ring + ring[:1]] for ring in [room["outline"]] + room.get("holes", [])]
                            add(room, "rooms", {"type": "Polygon", "coordinates": rings}, level=level["index"], building=item["id"])
    save(args.output, json.dumps({"type": "FeatureCollection", "features": out}, ensure_ascii=False, indent=1) + "\n")
    return 0


def cmd_upgrade(args):
    """Older files to the current version: same content, new name, clearer credits, registers as a list. Also to the working version, and back."""
    place, following = Place(args.file), load_json(resource("schema/versions.json"))["next"]
    if args.next or place.props.get("places3d") == following:
        place.props["places3d"] = following if args.next else VERSION
        schema = schema_for(place.props["places3d"])
        wrong = schema.check(place.data, schema.root)
        if wrong and not args.next:
            raise SystemExit(f"{args.file}: not possible yet, {VERSION} does not know this:\n" + "\n".join(f"  {where}: {text}" for where, text in wrong[:10]))
    place.props["places3d"] = following if args.next else VERSION

    def walk(value):
        if isinstance(value, dict):
            if isinstance(value.get("sameAs"), dict) and isinstance(value["sameAs"].get("national"), dict):
                value["sameAs"]["national"] = [value["sameAs"]["national"]]
            if isinstance(value.get("credits"), list):
                value["credits"] = [{"name": c} if isinstance(c, str) else c for c in value["credits"]]
            for item in value.values():
                walk(item)
        elif isinstance(value, list):
            for item in value:
                walk(item)
    walk(place.props)
    if isinstance(place.props.get("sources"), list):
        place.props["sources"] = [{"name": s} if isinstance(s, str) else s for s in place.props["sources"]]
    save(args.output, pretty(place.data) + "\n")
    return 0


# ---------------------------------------------------------------- command line

def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(prog="places3d.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True, metavar="COMMAND")

    def command(name, run, text):
        one = sub.add_parser(name, help=text, description=text)
        one.set_defaults(run=run)
        return one
    c = command("validate", cmd_validate, "Check files. Errors make the file wrong; warnings are likely mistakes; notes are missing extras.")
    c.add_argument("files", nargs="+")
    c.add_argument("--strict", action="store_true", help="fail on warnings too")
    c.add_argument("--json", action="store_true", help="answer in JSON")
    c = command("read", cmd_read, "Say what a file holds and what can be reused.")
    c.add_argument("file")
    c.add_argument("--rooms", action="store_true", help="list every room, door, stair and entrance")
    c.add_argument("--limit", type=int, default=20, help="number of buildings listed")
    c.add_argument("--json", action="store_true", help="answer in JSON")
    c = command("credits", cmd_credits, "Print the credits to show for the whole file or for some things.")
    c.add_argument("file")
    c.add_argument("ids", nargs="*")
    c = command("words", cmd_words, "Find the word of the format for something, in English or French.")
    c.add_argument("text", nargs="?")
    c.add_argument("--list", help="only this list")
    c = command("draw", cmd_draw, "Draw the place from above, or the plan of a level, as an SVG image.")
    c.add_argument("file")
    c.add_argument("--level", help="id of a level")
    c.add_argument("--lang", choices=["en", "fr"], default="en", help="language of the plan")
    c.add_argument("--units", choices=["metric", "imperial", "both"], help="metres, feet or both. By default metres in French, both in English")
    c.add_argument("--north-up", action="store_true", help="plan of a level: keep the north at the top instead of making the walls straight")
    c.add_argument("-o", "--output", default="-")
    c = command("measure", cmd_measure, "Write the sizes of the roads, the buildings, the grounds and the rooms, as a page to read.")
    c.add_argument("file")
    c.add_argument("--lang", choices=["en", "fr"], default="en")
    c.add_argument("--units", choices=["metric", "imperial", "both"], help="by default metres in French, both in English")
    c.add_argument("--all", action="store_true", help="every line, not only the first ones")
    c.add_argument("-o", "--output", default="-")
    c = command("roads", cmd_roads, "Write the roads lane by lane, in metres, for anything that drives: direction, speed, stops, next lanes.")
    c.add_argument("file")
    c.add_argument("--side", choices=["right", "left"], help="drive on this side, whatever the country")
    c.add_argument("-o", "--output", default="-")
    c = command("build", cmd_build, "Make a .glb of plain volumes from the outlines and heights.")
    c.add_argument("file")
    c.add_argument("--building", help="one building alone, its anchor at zero: a file ready to share")
    c.add_argument("--level", help="one level alone, with its rooms, doors and things (nothing from outdoors)")
    c.add_argument("--inside", action="store_true", help="show levels and rooms instead of plain volumes")
    c.add_argument("--cut", type=float, help="cut the walls at this height, in metres, to look inside")
    c.add_argument("--cars", action="store_true", help="put cars on the lanes, to see at a glance that they drive on the right side")
    c.add_argument("-o", "--output", required=True)
    c.add_argument("--terrain", action="store_true", help="follow the slope of the ground that the file describes (terrain): streets, trees and buildings go up with it")
    c = command("assemble", cmd_assemble, "Put every shared model in one .glb, at its place, without compression: any 3D engine opens it.")
    c.add_argument("file")
    c.add_argument("--models", help="folder where you put the models that the file keeps online")
    c.add_argument("--inside", action="store_true", help="add the furniture and the things indoors that have a model")
    c.add_argument("--ground", action="store_true", help="add the ground, the streets and the things outdoors, as plain volumes")
    c.add_argument("--cars", action="store_true", help="put the vehicles of the file (traffic.vehicles) on the lanes, or plain cars when it names none")
    c.add_argument("--terrain", action="store_true", help="follow the slope of the ground that the file describes (terrain): streets, trees and buildings go up with it")
    c.add_argument("--only-models", action="store_true", help="leave out the buildings that have no model, instead of raising plain volumes")
    c.add_argument("--quality", choices=QUALITIES, default="normal", help="light: for a phone or from far. detailed: for a picture or from near. What does not exist in it comes in normal")
    c.add_argument("--altitudes", action="store_true", help="place each thing at its altitude above the origin of the place, instead of on flat ground")
    c.add_argument("-o", "--output", required=True)
    c = command("placements", cmd_placements, "List where every shared model stands, in metres: the only thing an engine needs to load them.")
    c.add_argument("file")
    c.add_argument("--inside", action="store_true", help="with the furniture and the things indoors")
    c.add_argument("--quality", choices=QUALITIES, default="normal", help="the files of this quality, where they exist")
    c.add_argument("--altitudes", action="store_true", help="with the altitudes, instead of flat ground")
    c.add_argument("-o", "--output", default="-")
    c.add_argument("--terrain", action="store_true", help="with the height of the ground under each thing (terrain)")
    c = command("terrain", cmd_terrain, "Say what the slope does: altitude of each building, gaps to fill under the low side, steepest streets. With --download, get the shape of the ground first.")
    c.add_argument("file")
    c.add_argument("--download", choices=list(SERVICES), help="ign: France, sharp. world: everywhere, less sharp. Written beside the file, with its licence and its credit")
    c.add_argument("--size", type=float, nargs=2, metavar=("WIDTH", "DEPTH"), help="with --download: metres covered. By default the whole place")
    c.add_argument("--step", type=float, default=5, help="with --download: metres between two points (5)")
    c.add_argument("--limit", type=int, default=12, help="number of buildings listed")
    c.add_argument("--json", action="store_true", help="answer in JSON")
    c.add_argument("-o", "--output", help="write here: the answer, or with --download the file")
    c = command("versions", cmd_versions, "List the versions of each model, the one in use (>), and what never changes.")
    c.add_argument("file")
    c.add_argument("id", nargs="?", help="only this thing. The whole place is called place")
    c.add_argument("--json", action="store_true", help="answer in JSON")

    def writes(c):
        c.add_argument("--date", help="day to write, as 2026-12-31. By default today")
        c.add_argument("-o", "--output", help="write another file, instead of this one")

    def asks(c):
        c.add_argument("--mirror", action="append", metavar="ADDRESS=FOLDER", help="read this folder instead of this address, to work without a network")
    c = command("add", cmd_add, "Add the next version of a model, under the same id. It is checked first, and the older ones stay.")
    c.add_argument("file")
    c.add_argument("id")
    source = c.add_mutually_exclusive_group(required=True)
    source.add_argument("--model", help="the new .glb")
    source.add_argument("--from", dest="source", metavar="LINK", help="take the model of someone else: address of their places3d.json, #, id")
    c.add_argument("--version", type=int, help="with --from: this version, instead of the one they use")
    c.add_argument("--changed", choices=CHANGES[1:], help="the only layer that changed")
    c.add_argument("--note", help="what is different, in one line for everyone")
    c.add_argument("--by", help="who made it")
    c.add_argument("--license", help="its licence, when it is not the one of the version in use")
    c.add_argument("--credit", action="append", help="whom to credit, when it is not the same")
    c.add_argument("--light", metavar="FILE", help="the same version, lighter")
    c.add_argument("--detailed", metavar="FILE", help="the same version, richer")
    c.add_argument("--use", action="store_true", help="put it in use at once")
    asks(c)
    writes(c)
    c = command("quality", cmd_quality, "Give a version another quality: the same thing, the same size, lighter or richer. The model stays the normal one.")
    c.add_argument("file")
    c.add_argument("id")
    c.add_argument("quality", choices=("light", "detailed"))
    c.add_argument("--model", required=True, help="its .glb")
    c.add_argument("--version", type=int, help="of this version, instead of the one in use")
    c.add_argument("--replace", action="store_true", help="correct the one that is there: the new file gets another name, the old one stays")
    writes(c)
    c = command("use", cmd_use, "Put a version in use, forward or back. Nothing else changes. 0: no model, the plain volume.")
    c.add_argument("file")
    c.add_argument("id")
    c.add_argument("version", type=int)
    writes(c)
    c = command("refuse", cmd_refuse, "Say why a version is not wanted. It stays in the list, and is not offered again.")
    c.add_argument("file")
    c.add_argument("id")
    c.add_argument("version", type=int)
    c.add_argument("--why", required=True)
    writes(c)
    c = command("outdated", cmd_outdated, "Ask the author of each model taken from elsewhere whether there is something newer. Changes nothing.")
    c.add_argument("file")
    c.add_argument("--strict", action="store_true", help="fail when something newer exists, for an automatic check")
    c.add_argument("--json", action="store_true", help="answer in JSON")
    asks(c)
    c = command("gateways", cmd_gateways, "Follow the doors to other places, and check that they lead back. Changes nothing.")
    c.add_argument("file")
    c.add_argument("--strict", action="store_true", help="fail when a door leads nowhere or does not lead back")
    asks(c)
    c = command("update", cmd_update, "Take what is newer, once checked. The version you had stays, one command away.")
    c.add_argument("file")
    c.add_argument("ids", nargs="*")
    c.add_argument("--all", action="store_true", help="everything that is newer")
    c.add_argument("--look", action="store_true", help="only say what could be taken")
    c.add_argument("--wait", action="store_true", help="bring it without putting it in use, to compare first")
    c.add_argument("--new-licence", action="store_true", help="accept a licence that changed")
    asks(c)
    writes(c)
    c = command("from-osm", cmd_from_osm, "Make a first draft from OpenStreetMap data (Overpass JSON or .osm), indoor rooms included.")
    c.add_argument("data", help="file to read; with --download, file where the data is kept")
    c.add_argument("--bbox", help="keep only this area: south,west,north,east")
    c.add_argument("--download", action="store_true", help="get the area from OpenStreetMap first (overpass-api.de)")
    c.add_argument("--building", help="only this building, for example way/123")
    c.add_argument("--name")
    c.add_argument("--country", help="two letters, such as FR or GB: gives the side of the road and the unit of the signs")
    c.add_argument("--built-up", choices=["yes", "no"], help="inside a town? gives the speed limit where there is no sign")
    c.add_argument("--place-level", default="district", choices=["city", "district", "street"])
    c.add_argument("--level-height", type=float, default=3.5, help="metres from one floor to the next, when unknown")
    c.add_argument("--next", action="store_true", help="write the version we are working on, with the platforms and the gauge of the rails. Name the file places3d.next.json")
    c.add_argument("--repository", default="https://example.org/change-me")
    c.add_argument("-o", "--output", required=True)
    c = command("from-geojson", cmd_from_geojson, "Make a first draft from a GeoJSON file of building outlines, with their heights.")
    c.add_argument("data")
    c.add_argument("--name", required=True, help="name of the place")
    c.add_argument("--height", help="name of the property that holds the height, in metres")
    c.add_argument("--floors", help="name of the property that holds the number of floors")
    c.add_argument("--title", help="name of the property that holds the name of a building")
    c.add_argument("--license", required=True, help="licence of the data, for example \"CC-BY-4.0 AND ODbL-1.0\"")
    c.add_argument("--credit", required=True, help="who made the data")
    c.add_argument("--place-level", default="city", choices=["region", "city", "district", "street"])
    c.add_argument("--repository", default="https://example.org/change-me")
    c.add_argument("-o", "--output", required=True)
    c = command("to-geojson", cmd_to_geojson, "Write everything as a GeoJSON layer for a map.")
    c.add_argument("file")
    c.add_argument("--rooms", action="store_true", help="with the rooms")
    c.add_argument("--decor", action="store_true", help="with what is only there to fill the scene")
    c.add_argument("-o", "--output", default="-")
    c = command("upgrade", cmd_upgrade, f"Rewrite an older file as {VERSION}.")
    c.add_argument("file")
    c.add_argument("--next", action="store_true", help="write the version we are working on, to try it. Name the file places3d.next.json")
    c.add_argument("-o", "--output", required=True)
    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
