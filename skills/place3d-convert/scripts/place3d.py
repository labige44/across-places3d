#!/usr/bin/env python3
"""place3d: read, check, draw, build and convert place3d.json files.

Needs Python 3.9 or later and nothing else. MIT licence.
https://github.com/labige44/across-places3d

  place3d.py validate FILE...            is the file right? what is missing?
  place3d.py read FILE                   what is in it, what can be reused
  place3d.py credits FILE [ID...]        the credits to show
  place3d.py words [TEXT] [--list NAME]  find the right word
  place3d.py draw FILE -o plan.svg       the place seen from above
  place3d.py draw FILE --level ID ...    the plan of one level
  place3d.py build FILE -o place.glb     plain volumes in 3D, from the numbers
  place3d.py assemble FILE -o all.glb    the shared models in one .glb, all in place, for any 3D engine
  place3d.py placements FILE -o list.json  where every model stands, in metres, for an engine
  place3d.py from-osm DATA -o FILE       a first draft from OpenStreetMap
  place3d.py from-geojson MAP -o FILE    a first draft from outlines and heights
  place3d.py to-geojson FILE -o MAP      a layer for any map
  place3d.py upgrade FILE -o FILE        0.1 or 0.2 to 0.3

Files come from other people: this program only reads them as data.
"""
import argparse
import csv
import difflib
import hashlib
import json
import math
import os
import re
import struct
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

VERSION = "0.3"
HERE = os.path.dirname(os.path.abspath(__file__))
AGENT = "place3d-tool/" + VERSION


# ---------------------------------------------------------------- files

def resource(name):
    """The schema, the words and the registers, beside the script (skill) or in the repository."""
    for path in (os.path.join(HERE, "..", "assets", os.path.basename(name)), os.path.join(HERE, "..", name)):
        if os.path.exists(path):
            return path
    raise SystemExit("Missing file: " + name)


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
    """The part of JSON Schema 2020-12 that place3d.schema.json uses."""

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

        def matrix(node):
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

        def times(a, b):
            return [[sum(a[i][k] * b[k][j] for k in range(4)) for j in range(4)] for i in range(4)]

        def walk(index, parent, taken, depth=0):
            if depth > 100:
                return
            node = nodes[index]
            here = times(parent, matrix(node))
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
    def __init__(self, path):
        self.path = path
        self.folder = os.path.dirname(os.path.abspath(path))
        self.data = load_json(path)
        if isinstance(self.data, dict) and self.data.get("type") == "FeatureCollection":
            raise SystemExit(f"{path}: this is a list of places. Give one place3d.json.")
        self.props = self.data.get("properties", {}) if isinstance(self.data, dict) else {}

    def items(self, name):
        value = self.props.get(name, [])
        return [v for v in value if isinstance(v, dict)] if isinstance(value, list) else []

    def origin(self):
        if "origin" in self.props:
            return self.props["origin"]["lon"], self.props["origin"]["lat"]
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

    def models(self):
        """Every (path, model, owner)."""
        def walk(value, path, owner):
            if isinstance(value, dict):
                if "id" in value:
                    owner = value["id"]
                for key, item in value.items():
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
                      ("viewpoints", "viewpoint"), ("routes", "route")):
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
            link(name, ["viewpoint", "building", "room", "object", "area", "stop"], f"routes[{i}].stops")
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
    for key in ("areas", "ways", "buildings", "objects", "routes"):
        for i, item in enumerate(place.items(key)):
            if "geometry" in item:
                shape(item["geometry"], f"{key}[{i}].geometry")
            if "anchor" in item:
                near((item["anchor"]["lon"], item["anchor"]["lat"]), f"{key}[{i}].anchor")
            if key == "objects":
                if "at" in item or "line" in item:
                    report.add("error", f"objects[{i}]", "is outdoors: use anchor or geometry. at and line are for things on a level")
                elif not any(k in item for k in ("anchor", "repeat", "geometry", "count")):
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


UNITS = {"centimetres": 100, "millimetres": 1000, "inches": 39.37, "feet": 3.281}


def check_models(place, report):
    for path, model, owner in place.models():
        url = model["url"]
        if model.get("origin") == "place" and "origin" not in place.props:
            report.add("error", path, "says origin: place, but the place has no origin")
        if not model.get("credits"):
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
            report.add("warning", path, f"{url} measures {' x '.join(f'{v * scale:.2f}' for v in size)} m, not {' x '.join(map(str, model['size']))}")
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


def check_openness(place, report):
    text = json.dumps({k: v for k, v in place.props.items()}, ensure_ascii=False)
    if re.search(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}", text):
        report.add("warning", "properties", "an e-mail address is written in the file: a public link is enough")
    if "license" not in place.props:
        report.add("note", "license", "no licence for the project: people can look, not reuse")
    if "image" not in place.props:
        report.add("note", "image", "no picture: the place is listed with its name only")
    if place.props["place3d"] == "0.1":
        used = sorted(NEW_IN_02 & set(place.props))
        if used:
            report.add("warning", "place3d", f"says 0.1 but uses {', '.join(used)}: write \"{VERSION}\"")
    if place.props["place3d"] in ("0.1", "0.2"):
        used = NEW_IN_03 & set(place.props) | {k for b in place.items("buildings") for k in ("measured", "illustrated") if k in b}
        if any(" " in one for one in licences(place.props)):
            used.add("several licences")
        if used:
            report.add("warning", "place3d", f"says {place.props['place3d']} but uses {', '.join(sorted(used))}: write \"{VERSION}\"")
    for licence in sorted(licences(place.props)):
        if licence.count("(") != licence.count(")"):
            report.add("error", "license", f"\"{licence}\": a bracket is missing")
    for i, one in enumerate([place.props] + place.items("buildings")):
        spot = f"buildings[{i - 1}]" if i else "measured"
        both = sorted(set(one.get("measured", [])) & set(one.get("illustrated", [])))
        if both:
            report.add("error", spot, f"{', '.join(both)}: both measured and illustrated")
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
    schema = Schema(load_json(resource("schema/place3d.schema.json")))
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
              "register numbers": check_registers, "3D files": check_models, "other files": check_files, "openness": check_openness}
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
    lon, lat = place.origin()
    print(f"{p['name']}  ({p['level']}{', ' + p['kind'] if 'kind' in p else ''}{', ' + p['country'] if 'country' in p else ''})")
    if "description" in p:
        print(p["description"])
    print(f"Where: {lat:.5f}, {lon:.5f}   Time shown: {p.get('period', 'not said')}   Format {p['place3d']}, step {number} of 4 ({name})")
    print("See it: " + (p.get("url") or p.get("repository")))
    for one in p.get("downloads", []):
        print(f"To take: {one['url']} ({one['format']}{', ' + one['description'] if 'description' in one else ''}), {one['license']}: {terms(one['license'])}")
    for key in ("measured", "illustrated"):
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
    chosen = place.items("buildings")
    for building in chosen[:args.limit]:
        size = f"{building['height']} m" if "height" in building else ""
        floors = f"{building['floorsAbove']} floors" if "floorsAbove" in building else ""
        model = building.get("model")
        print(f"  {building['id']}: " + "; ".join(v for v in (building.get("name"), building.get("kind"), size, floors, "" if model else "no model to take") if v))
        for key in ("measured", "illustrated"):
            if key in building:
                print(f"    {key}: {', '.join(building[key])}")
        for one in building.get("downloads", []):
            print(f"    to take: {one['url']} ({one['format']}), {one['license']}: {terms(one['license'])}")
        for path, one, owner in place.models():
            if owner == building["id"]:
                print(f"    model {one['url']}, {one.get('license')}: {terms(one.get('license'))}{measured(place, one)}")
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
        for source in place.props.get("sources", []):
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
              "cemetery": "#c4d4bb", "snow": "#f4f7fa", "vineyard": "#c9d59a", "orchard": "#c3d99c"}
ROOM_COLORS = {"circulation_rooms": "#ece7dc", "home_rooms": "#dfe9f3", "work_rooms": "#dcebdc", "public_rooms": "#f3e3d3", "health_sport_rooms": "#e8def0", "service_rooms": "#dcdcdc"}


def escape(text):
    return str(text).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


class Drawing:
    def __init__(self, box, title, credit, pixels=1100):
        self.x0, self.z0, x1, z1 = box
        margin = max(x1 - self.x0, z1 - self.z0) * 0.04
        self.x0, self.z0, x1, z1 = self.x0 - margin, self.z0 - margin, x1 + margin, z1 + margin
        self.k = pixels / max(x1 - self.x0, z1 - self.z0)
        self.w, self.h = (x1 - self.x0) * self.k, (z1 - self.z0) * self.k
        self.title, self.credit = title, credit
        self.body, self.labels = [], []

    def at(self, p):
        return f"{(p[0] - self.x0) * self.k:.1f},{(p[1] - self.z0) * self.k:.1f}"

    def shape(self, rings, fill, stroke="#6b675f", width=1.0, title=""):
        path = " ".join("M" + " L".join(self.at(p) for p in ring) + " Z" for ring in rings)
        self.body.append(f'<path d="{path}" fill="{fill}" fill-rule="evenodd" stroke="{stroke}" stroke-width="{width}"><title>{escape(title)}</title></path>')

    def line(self, points, color, metres=None, pixels=1.0, title="", dash=""):
        width = max(metres * self.k, 0.8) if metres else pixels
        self.body.append(f'<polyline points="{" ".join(self.at(p) for p in points)}" fill="none" stroke="{color}" stroke-width="{width:.1f}" '
                         f'stroke-linecap="butt" stroke-linejoin="round"{f" stroke-dasharray={chr(34)}{dash}{chr(34)}" if dash else ""}><title>{escape(title)}</title></polyline>')

    def dot(self, p, color, metres=0.5, title=""):
        x, y = self.at(p).split(",")
        self.body.append(f'<circle cx="{x}" cy="{y}" r="{max(metres * self.k, 1.6):.1f}" fill="{color}" fill-opacity=".8"><title>{escape(title)}</title></circle>')

    def label(self, p, text, room=None, size=11):
        """Text, only when it fits in the room given (in metres)."""
        width = len(text) * size * 0.55
        if room and width > room * self.k:
            size = room * self.k / (len(text) * 0.55)
            if size < 6:
                return
        x, y = map(float, self.at(p).split(","))
        half = len(text) * size * 0.28
        if any(abs(x - ox) < half + ohalf and abs(y - oy) < size for ox, oy, ohalf in self.labels):
            return
        self.labels.append((x, y, half))
        place = f'x="{x:.1f}" y="{y + size / 3:.1f}" font-size="{size:.1f}" text-anchor="middle"'
        self.body.append(f'<text {place} fill="#fff" stroke="#fff" stroke-width="2.5" stroke-linejoin="round" opacity=".8" aria-hidden="true">{escape(text)}</text>'
                         f'<text {place} fill="#2b2a27">{escape(text)}</text>')

    def svg(self, north=0):
        step = next(s for s in (1, 2, 5, 10, 20, 50, 100, 200, 500, 1000, 2000, 5000, 10000, 1e9) if s * self.k > 70)
        foot = 44
        y = self.h + 26
        arrow = f'<g transform="translate({self.w - 24:.0f},{self.h + 22:.0f}) rotate({north:.1f})"><path d="M0,-14 L6,8 L0,3 L-6,8 Z" fill="#2b2a27"/></g><text x="{self.w - 44:.0f}" y="{y:.0f}" font-size="12" fill="#2b2a27">N</text>'
        return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w:.0f} {self.h + foot:.0f}" font-family="system-ui, sans-serif">'
                f'<title>{escape(self.title)}</title><rect width="100%" height="100%" fill="#f6f4ef"/>\n' + "\n".join(self.body) +
                f'\n<rect y="{self.h:.0f}" width="{self.w:.0f}" height="{foot}" fill="#fff"/>'
                f'<path d="M14,{y - 8:.0f} v8 h{step * self.k:.0f} v-8" fill="none" stroke="#2b2a27"/><text x="{20 + step * self.k:.0f}" y="{y:.0f}" font-size="12" fill="#2b2a27">{step:g} m</text>'
                f'<text x="{self.w / 2:.0f}" y="{self.h + 18:.0f}" font-size="13" text-anchor="middle" fill="#2b2a27">{escape(self.title)}</text>'
                f'<text x="{self.w / 2:.0f}" y="{self.h + 34:.0f}" font-size="10" text-anchor="middle" fill="#6b675f">{escape(self.credit)}</text>{arrow}</svg>\n')


def credit_line(place):
    names = [s if isinstance(s, str) else s["name"] + (f" ({s['license']})" if "license" in s else "") for s in place.props.get("sources", [])]
    return "Data: " + ", ".join(names) if names else ""


def draw_place(place):
    words = Words()
    frame = Frame(*place.origin())
    local = lambda ps: [frame.local(p) for p in ps]
    every = []
    for key in ("areas", "ways", "buildings", "objects"):
        for item in place.items(key):
            if "geometry" in item and key != "areas":
                every += local(positions_of(item["geometry"]))
            elif "anchor" in item:
                every.append(frame.local((item["anchor"]["lon"], item["anchor"]["lat"])))
            every += local(item.get("repeat", []))
            if key == "objects":  # room for the thing around its point
                half = max(place.filled(item).get("size", [1, 1, 1])) / 2
                spots = local(item.get("repeat", [])) + ([frame.local((item["anchor"]["lon"], item["anchor"]["lat"]))] if "anchor" in item else [])
                every += [(x + s * half, z + s * half) for x, z in spots for s in (-1, 1)]
    own = local(positions_of(place.data["geometry"]))
    if len(own) > 2:
        every = own  # the outline of the place is the frame of the drawing
    if not every:
        every = [p for a in place.items("areas") for p in local(positions_of(a["geometry"]))] or own
    if len(every) == 1:
        every = [(every[0][0] - 50, every[0][1] - 50), (every[0][0] + 50, every[0][1] + 50)]
    box = (min(p[0] for p in every), min(p[1] for p in every), max(p[0] for p in every), max(p[1] for p in every))
    out = Drawing(box, place.props["name"], credit_line(place))
    sized = lambda item: -sum(abs(signed_area(local(g[0]))) for g in rings_of(item["geometry"]))
    for item in sorted(place.items("areas"), key=sized):
        word = item["kind"]
        color = item.get("color") or AREA_WORDS.get(word) or AREA_COLORS.get(words.lists["area"].get(word, {}).get("group"), "#e4e0d8")
        for group in rings_of(item["geometry"]):
            out.shape([local(r) for r in group], color, "#a8a397", 0.6, item.get("name", word))
    ways = sorted(place.items("ways"), key=lambda w: w.get("layer", 0))
    group_of = lambda item: words.lists["way"].get(item["kind"], {}).get("group")
    default = {"motorway": 14, "main_road": 9, "avenue": 12, "street": 6, "lane": 4, "service_road": 4, "driveway": 3, "footway": 2, "path": 1.5, "cycle_path": 2.5, "steps": 2, "sidewalk": 2}
    for edge in (True, False):
        for item in ways:
            if item.get("tunnel"):
                continue
            width = item.get("width", default.get(item["kind"], 2 if group_of(item) != "water_ways" else 4))
            for line in lines_of(item["geometry"]):
                points = local(line)
                name = item.get("name", item["kind"])
                if group_of(item) == "rails":
                    if not edge:
                        out.line(points, item.get("color", "#77736b"), pixels=1.6, title=name, dash="6 3")
                elif group_of(item) == "water_ways":
                    if edge:
                        out.line(points, "#8fc1dd", width, title=name)
                else:
                    out.line(points, "#b5afa3" if edge else "#efe3cf" if group_of(item) == "paths" else "#ffffff", width + (0.8 if edge else 0), title=name)
    for item in place.items("buildings"):
        color = item.get("facade", {}).get("color", "#c9b7a3")
        groups = [[local(r) for r in g] for g in rings_of(item["geometry"])] if "geometry" in item else []
        for rings in groups:
            out.shape(rings, color, "#7d6e5e", 0.8, item.get("name", item["id"]))
        spot = frame.local((item["anchor"]["lon"], item["anchor"]["lat"]))
        if not groups:
            out.dot(spot, "#a0522d", 4, item.get("name", item["id"]))
        if "name" in item:
            wide = max((max(p[0] for p in g[0]) - min(p[0] for p in g[0]) for g in groups), default=None)
            out.label(interior_point(max(groups, key=lambda g: abs(signed_area(g[0])))[0]) if groups else (spot[0], spot[1] - 6), item["name"], wide and wide * 1.3)
    for raw in place.items("objects"):
        item = place.filled(raw)
        word = item.get("object", "")
        green = words.lists["object"].get(word, {}).get("group") == "nature"
        color = "#5f9a4b" if green else "#c0562f"
        size = 2.2 if word == "tree" else item.get("size", [1])[0] / 2
        points = [frame.local(p) for p in item.get("repeat", [])]
        if "anchor" in item:
            points.append(frame.local((item["anchor"]["lon"], item["anchor"]["lat"])))
        if "geometry" in item:
            if item["geometry"]["type"] == "MultiPoint":
                points += local(item["geometry"]["coordinates"])
            for line in lines_of(item["geometry"]):
                out.line(local(line), color, 0.5, title=item.get("name", word))
            for rings in rings_of(item["geometry"]):
                out.shape([local(r) for r in rings], "#d9b9a6", color, 0.6, item.get("name", word))
        plan = item.get("size")
        for p in points:
            if plan and not green and min(plan[0], plan[2]) > 0.2:
                corners = [turn((sx * plan[0] / 2, sz * plan[2] / 2), item.get("heading", 0)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                out.shape([[(p[0] + c[0], p[1] + c[1]) for c in corners]], item.get("color", color), color, 0.8, item.get("name", word))
            else:
                out.dot(p, color, size, item.get("name", word))
    for item in place.items("routes"):
        if "geometry" in item:
            out.line(local(item["geometry"]["coordinates"]), "#d0305a", pixels=2.4, title=item.get("name", "route"), dash="8 4")
    for item in place.items("viewpoints"):
        if "anchor" in item:
            out.dot(frame.local((item["anchor"]["lon"], item["anchor"]["lat"])), "#d0305a", 1, item.get("name", "viewpoint"))
    named = {}
    for item in ways:
        for line in lines_of(item["geometry"]):
            points = local(line)
            size = sum(math.dist(a, b) for a, b in zip(points, points[1:]))
            if "name" in item and size > named.get(item["name"], (0,))[0]:
                named[item["name"]] = (size, points[len(points) // 2] if len(points) > 2 else tuple((a + b) / 2 for a, b in zip(*points)))
    for name, (size, spot) in named.items():
        out.label(spot, name, size, 10)
    for item in place.items("areas"):
        if "name" in item:
            ring = local(max((g[0] for g in rings_of(item["geometry"])), key=lambda r: abs(signed_area(r))))
            out.label(interior_point(ring), item["name"], max(p[0] for p in ring) - min(p[0] for p in ring))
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


def draw_level(place, name):
    words = Words()
    building, level = find_level(place, name)
    edge = outline_of(building, level)
    rooms = [r for r in level.get("rooms", []) if r.get("outline")]
    every = (edge or []) + [p for r in rooms for p in r["outline"]]
    if not every:
        raise SystemExit(f"Level \"{name}\" has no outline and no room with an outline")
    box = (min(p[0] for p in every), min(p[1] for p in every), max(p[0] for p in every), max(p[1] for p in every))
    out = Drawing(box, f"{building.get('name', building['id'])}, {level.get('name') or 'level ' + format(level['index'], 'g')}", credit_line(place))
    if edge:
        out.shape([edge] + level.get("holes", []), "#fbfaf7", "#2b2a27", 2.4, level.get("name", level["id"]))
    for room in sorted(rooms, key=lambda r: -abs(signed_area(r["outline"]))):
        group = words.lists["room"].get(room["kind"], {}).get("group")
        out.shape([room["outline"]] + room.get("holes", []), ROOM_COLORS.get(group, "#eee"), "#4a4741", 1.4, room.get("name", room["kind"]))
    for one in building.get("circulation", []):
        if level["id"] not in one["levels"] or not one.get("outline"):
            continue
        out.shape([one["outline"]], "#d9d2c3", "#4a4741", 1.2, one.get("name", one["kind"]))
        ring = one["outline"]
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
        color = "#5aa0c8" if wall.get("kind") == "glazing" else "#2b2a27"
        out.line([wall["from"], wall["to"]], color, wall.get("thickness", 0.1), title=wall.get("kind", "wall"))
    edges = [e for r in rooms for e in zip(r["outline"], r["outline"][1:] + r["outline"][:1])] + [(w["from"], w["to"]) for w in level.get("walls", [])]
    edges += list(zip(edge, edge[1:] + edge[:1])) if edge else []
    for opening in level.get("openings", []):
        a, b = min(edges, key=lambda e: to_segment(opening["at"], *e)) if edges else ((0, 0), (1, 0))
        size = math.dist(a, b) or 1
        half = opening.get("width", 0.9) / 2
        dx, dz = (b[0] - a[0]) / size * half, (b[1] - a[1]) / size * half
        x, z = opening["at"]
        window = words.lists["opening"].get(opening["kind"], {}).get("group") == "windows"
        out.line([(x - dx, z - dz), (x + dx, z + dz)], "#5aa0c8" if window else "#e0873c", 0.22, title=opening["kind"])
    for raw in level.get("objects", []):
        item = place.filled(raw)
        size = item.get("size", [0.5, 1, 0.5])
        for p in ([list(item["at"]) + [item.get("heading", 0)]] if "at" in item else item.get("repeat", [])):
            angle = p[2] if len(p) > 2 else item.get("heading", 0)
            corners = [turn((sx * size[0] / 2, sz * size[2] / 2), angle) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            out.shape([[(p[0] + c[0], p[1] + c[1]) for c in corners]], item.get("color", "#b98d6a"), "#6b4c33", 0.6, item.get("name", item.get("object", "")))
        if "line" in item:
            out.line(item["line"], "#b98d6a", max(size[2], 0.1), title=item.get("name", item.get("object", "")))
    for room in rooms:
        ring = room["outline"]
        text = room.get("name") or room.get("number") or room["kind"].replace("_", " ")
        out.label(interior_point(ring), text, (max(p[0] for p in ring) - min(p[0] for p in ring)) * 0.95)
    for entrance in building.get("entrances", []):
        if entrance.get("level") == level["id"]:
            out.dot(entrance["at"], "#d0305a", 0.35, entrance.get("name", "entrance"))
    return out.svg(building.get("heading", 0) * -1)


def cmd_draw(args):
    place = Place(args.file)
    save(args.output, draw_level(place, args.level) if args.level else draw_place(place))
    return 0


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


def volume(mesh, name, rings, low, high, item, default="#d8cfc0"):
    look = item.get("facade", {})
    wall = look.get("color") or MATERIAL_COLORS.get(look.get("material"), default)
    roof = item.get("roof", {})
    cover = roof.get("color") or MATERIAL_COLORS.get(roof.get("material"), "#9b8f82")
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
    skipped = raise_buildings(mesh, place, chosen, frame, args.building, args.inside, args.cut)
    if not args.building:
        raise_ground(mesh, place, frame)
    if skipped:
        print(f"No outline or no height, not built: {', '.join(skipped[:8])}{'…' if len(skipped) > 8 else ''}", file=sys.stderr)
    save(args.output, mesh.glb(place.props["name"], credit_line(place)))
    return 0


def raise_buildings(mesh, place, chosen, frame, alone=False, inside=False, cut=None):
    """Plain volumes. Returns the ids of those that cannot be raised."""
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
            if not parts and high and "geometry" in building:
                for n, group in enumerate(rings_of(building["geometry"])):
                    rings = [[turn(own.local(p), -(building.get("heading") or 0)) for p in ring] for ring in group]
                    volume(inner, building["id"] + (f"_{n + 1}" if n else ""), rings, low, high, building)
            elif not parts:
                skipped.append(building["id"])
        for name, faces, color in inner.nodes:
            mesh.add(name, shifted(faces, spot[0], 0, spot[1], angle), color)
    return skipped


def raise_ground(mesh, place, frame, modelled=()):
    """Ground, streets and things outdoors, as plain volumes."""
    words = Words()
    for n, group in enumerate(rings_of(place.data["geometry"])):  # a plain ground under everything, where the place has an outline
        mesh.add("ground" + (f"_{n + 1}" if n else ""), prism([[frame.local(p) for p in ring] for ring in group], -0.8, -0.42), "#d5cfc2")
    for n, item in enumerate(sorted(place.items("areas"), key=lambda a: -sum(abs(signed_area(g[0])) for g in rings_of(a["geometry"])))):
        color = item.get("color") or AREA_WORDS.get(item["kind"]) or AREA_COLORS.get(words.lists["area"].get(item["kind"], {}).get("group"), "#e4e0d8")
        for group in rings_of(item["geometry"]):
            top = -0.3 + 0.01 * min(n, 20) if words.lists["area"].get(item["kind"], {}).get("group") == "water_areas" else item.get("y", 0) + 0.01 * min(n, 20)
            mesh.add(item["id"], prism([[frame.local(p) for p in ring] for ring in group], top - 0.4, top), color)
    for item in place.items("ways"):
        group = words.lists["way"].get(item["kind"], {}).get("group")
        if item.get("tunnel") or group in ("rails",):
            continue
        width = item.get("width", 3) / 2
        faces = []
        for line in lines_of(item["geometry"]):
            points = [frame.local(p) for p in line]
            for a, b in zip(points, points[1:]):
                size = math.dist(a, b)
                if size > 0.01:
                    nx, nz = -(b[1] - a[1]) / size * width, (b[0] - a[0]) / size * width
                    faces += prism([[(a[0] + nx, a[1] + nz), (b[0] + nx, b[1] + nz), (b[0] - nx, b[1] - nz), (a[0] - nx, a[1] - nz)]], 0, 0.24)
        mesh.add(item["id"], faces, "#7fb3d1" if group == "water_ways" else "#d9d2c2" if group == "paths" else "#8a8a8d")
    for raw in place.items("objects"):
        item = place.filled(raw)
        if item["id"] in modelled:
            continue
        spots = [frame.local(p) for p in item.get("repeat", [])]
        if "anchor" in item:
            spots.append(frame.local((item["anchor"]["lon"], item["anchor"]["lat"])))
        faces, trunk = [], []
        size = item.get("size", [0.6, 1, 0.6])
        for x, z in spots:
            if item.get("object") == "tree":
                tall = item.get("size", [5, 8, 5])
                circle = lambda r: [(x + r * math.cos(i * math.pi / 4), z + r * math.sin(i * math.pi / 4)) for i in range(8)]
                trunk += prism([circle(0.18)], 0, tall[1] * 0.4)
                faces += prism([circle(tall[0] / 2)], tall[1] * 0.35, tall[1] * 0.75, cap=False, floor=True) + roof_faces(circle(tall[0] / 2), tall[1] * 0.75, tall[1], "dome")
            else:
                low = item.get("y", 0)
                ring = [turn((sx * size[0] / 2, sz * size[2] / 2), item.get("heading", 0)) for sx, sz in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                faces += prism([[(x + c[0], z + c[1]) for c in ring]], low, low + size[1], floor=True)
        mesh.add(item["id"], faces, "#6f9a55" if item.get("object") == "tree" else item.get("color", "#b0603c"))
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


def placements(place, inside=False, altitudes=False):
    """Where every model stands, for any engine. Yields (thing, model, position [east, up, south], heading, scale).

    Metres from the origin of the place. What has no point of its own keeps the zero of what holds it:
    a part, a level, a room or a stair stands at the anchor of its building; an area, a way or the terrain at the origin of the place.
    """
    frame = Frame(*place.origin())
    base = place.props.get("origin", {}).get("altitude")
    if base is None:
        base = min((t["anchor"]["altitude"] for k in ("buildings", "objects") for t in place.items(k) if "altitude" in t.get("anchor", {})), default=0)

    def one(thing, model, x, z, up=0, heading=0, scale=1):
        if model.get("origin") == "place":
            x = z = up = heading = 0
        return thing, model, [x, up, z], heading or 0, scale

    def up(anchor):
        return anchor.get("altitude", base) - base if altitudes else 0
    found = False
    for thing in [{"id": "terrain", **place.props.get("terrain", {})}] + place.items("areas") + place.items("ways"):
        if "model" in thing:
            yield one(thing, thing["model"], 0, 0)
    for building in place.items("buildings"):
        x, z = frame.local((building["anchor"]["lon"], building["anchor"]["lat"]))
        ground, heading = up(building["anchor"]), building.get("heading", 0)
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
            yield one(item, item["model"], x, z, up(item["anchor"]) + item.get("y", 0), item.get("heading", 0), item.get("scale", 1))
        elif item["model"].get("origin") == "place":
            yield one(item, item["model"], 0, 0)
        for spot in item.get("repeat", []):
            x, z = frame.local(spot)
            yield one(item, item["model"], x, z, item.get("y", 0), spot[2] if len(spot) > 2 else item.get("heading", 0), item.get("scale", 1))
    if not found and "model" in place.props:  # the whole place in one file: one or the other, never both
        yield one({"id": "place"}, place.props["model"], 0, 0)


def cmd_placements(args):
    place = Place(args.file)
    lon, lat = place.origin()
    out, closed = [], []
    for thing, model, position, heading, scale in placements(place, args.inside, args.altitudes):
        if not model.get("license"):
            closed.append(thing["id"])
            continue
        adjust = model.get("adjust", {})
        out.append({"id": thing["id"], "url": model["url"], "node": model.get("node", ""), "position": [round(v, 4) for v in position], "heading": heading, "scale": scale,
                    "adjustScale": adjust.get("scale", 1), "adjustHeading": adjust.get("heading", 0), "adjustOffset": adjust.get("offset", [0, 0, 0]),
                    "requires": model.get("requires", []), "license": model["license"], "credits": [credit_text(c) for c in model.get("credits", [])]})
    head = {"name": place.props["name"], "lat": lat, "lon": lon, "axes": "position and adjustOffset: metres to the east, up, to the south. Angles: degrees, clockwise seen from above."}
    save(args.output, json.dumps(head, ensure_ascii=False)[:-1] + ', "things": [\n' + ",\n".join(json.dumps(o, ensure_ascii=False) for o in out) + "\n]}\n")
    if closed:
        print(f"No licence, left out: {', '.join(closed)}", file=sys.stderr)
    return 0


def cmd_assemble(args):
    place = Place(args.file)
    frame, whole, sources = Frame(*place.origin()), Assembly(), {}
    missing, credits, licences_met, modelled, taken = [], {}, {}, set(), set()

    def find(model):
        url = model["url"]
        if re.match(r"^[a-z]+://", url):
            file = os.path.join(args.models, os.path.basename(urllib.parse.unquote(urllib.parse.urlparse(url).path))) if args.models else None
            if not file or not os.path.isfile(file):
                raise ValueError("is online: put it in a folder and give that folder with --models")
            return file
        file = os.path.normpath(os.path.join(place.folder, urllib.parse.unquote(url)))
        if not (file + os.sep).startswith(place.folder + os.sep):
            raise ValueError("goes out of the folder of the file")
        if not os.path.isfile(file):
            raise ValueError("is not there")
        return file

    def put(item, model, position, heading, size):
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
            whole.roots.append(whole.add("nodes", outer))
        except (ValueError, KeyError, IndexError, TypeError, struct.error):
            for kind, count in before.items():  # nothing half copied is left behind
                del whole.lists[kind][count:]
            whole.size = stored
            del whole.chunks[chunks:]
            del sources[file]
            raise
        taken.add(item["id"])
        if item["id"] not in licences_met.setdefault(model["license"], []):
            licences_met[model["license"]].append(item["id"])
        for credit in model.get("credits") or ["author not named"]:
            credits[credit_text(credit)] = True
    owner = {t["id"]: b["id"] for b in place.items("buildings") for t in [b] + b.get("parts", []) + b.get("circulation", []) + b.get("levels", []) + [r for v in b.get("levels", []) for r in v.get("rooms", [])]}
    failed = set()
    for item, model, position, heading, size in placements(place, args.inside, args.altitudes):
        if item["id"] in failed:
            continue
        try:
            put(item, model, position, heading, size)
            modelled.add(owner.get(item["id"], item["id"]))
        except (ValueError, KeyError, IndexError, TypeError, struct.error, OSError) as error:
            failed.add(item["id"])
            missing.append(f"{item['id']}: {model.get('url')} {error if isinstance(error, ValueError) else 'cannot be read'}")
    volumes, flat = Mesh(), []
    if not args.only_models and "place" not in taken:
        flat = raise_buildings(volumes, place, [b for b in place.items("buildings") if b["id"] not in modelled], frame)
    if args.ground:
        raise_ground(volumes, place, frame, modelled)
    if volumes.nodes:
        plain = Source(Glb(volumes.glb(place.props["name"])), whole)
        heights = {}
        if args.altitudes:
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
        for source in place.props.get("sources", []):
            credits[credit_text(source)] = True
    if not whole.roots:
        raise SystemExit("Nothing to put together" + ("".join("\n  " + m for m in missing) if missing else ": no model and no outline with a height"))
    save(args.output, whole.glb(place.props["name"], "; ".join(credits)))
    print(f"{len(taken)} things with their model, {len(volumes.nodes)} plain volumes. Zero is at {frame.lat:.6f}, {frame.lon:.6f}. +X east, +Y up, +Z south, metres.")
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
        for row in self.registers():
            if row["osm_key"] and tags.get(row["osm_key"]) and row["designates"] == "building":
                national += [{"registry": row["code"], "id": v.strip()} for v in tags[row["osm_key"]].split(";") if not row["pattern"] or re.search(row["pattern"], v.strip())]
        if national:
            item["sameAs"]["national"] = national
        return item

    def registers(self):
        if not hasattr(self, "_registers"):
            with open(resource("sources/registers.csv"), encoding="utf-8", newline="") as handle:
                self._registers = list(csv.DictReader(handle))
        return self._registers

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
        if re.match(r"^\d{4}$", tags.get("start_date", "")):
            item["built"] = tags["start_date"]
        if tags.get("wheelchair") in ("yes", "limited", "no"):
            item["wheelchair"] = tags["wheelchair"]
        item.update(self.look(tags))
        return item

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
        areas, ways, buildings, points = [], [], [], {}
        wanted = self.args.building
        counts = {"left out": 0}
        for e in sorted(self.elements, key=lambda e: e["tags"].get("building", "no") == "no"):
            tags = e["tags"]
            geometry = self.geometry(e) if e["type"] != "node" else None
            if tags.get("building", "no") != "no" and geometry:
                middle = centroid(rings_of(geometry)[0][0])
                if self.box and not (self.box[0] <= middle[0] <= self.box[2] and self.box[1] <= middle[1] <= self.box[3]):
                    continue
                if wanted and f"{e['type']}/{e['id']}" != wanted:
                    continue
                item = self.building(e)
                self.inside(item, e)
                self.parts(item, e)
                self.raise_to(item)
                buildings.append(item)
                continue
            if wanted or "indoor" in tags or tags.get("building:part") or tags.get("boundary") or tags.get("type") in ("route", "boundary"):
                continue
            if e["type"] == "node" and self.box and not (self.box[0] <= e["lon"] <= self.box[2] and self.box[1] <= e["lat"] <= self.box[3]):
                continue
            if e["type"] == "way" and (tags.get("highway") or tags.get("railway") or tags.get("waterway")) and tags.get("area") != "yes" and len(e["points"]) > 1:
                kind = ROADS.get(tags.get("highway")) or self.word("way", tags, ("service", "footway", "junction", "highway", "railway", "waterway"))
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
                for key, tag in (("width", "width"),):
                    if number(tags.get(tag)):
                        item[key] = number(tags[tag])
                if re.match(r"^\d+$", tags.get("lanes", "")):
                    item["lanes"] = int(tags["lanes"])
                if tags.get("oneway") == "yes":
                    item["oneway"] = True
                surface = SURFACES.get(tags.get("surface")) or self.word("surface", {"surface": tags.get("surface", "")})
                if surface:
                    item["surface"] = surface
                for key in ("bridge", "tunnel"):
                    if tags.get(key, "no") not in ("no", ""):
                        item[key] = True
                if re.match(r"^-?\d+$", tags.get("layer", "")):
                    item["layer"] = int(tags["layer"])
                ways.append(item)
                continue
            if geometry:
                geometry = clip(geometry, self.box)
                if not geometry:
                    continue
                kind = self.word("area", tags, ("water", "wetland", "place", "leisure", "amenity", "natural", "landuse", "highway"))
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
                    areas.append(item)
                    continue
            word = self.word("object", tags, ("artwork_type", "memorial", "historic", "amenity", "highway", "natural", "tourism"))
            if not word:
                counts["left out"] += 1
                continue
            if e["type"] == "node":
                species = next((self.index["species"].get(f"{k}={tags[k]}") for k in ("species", "genus", "leaf_type") if k in tags and f"{k}={tags[k]}" in self.index["species"]), None)
                spot = [round(e["lon"], 7), round(e["lat"], 7)]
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
        query = f"[out:json][timeout:60];(node({s},{w},{n},{e});way({s},{w},{n},{e});rel[type=multipolygon]({s},{w},{n},{e}););out geom;"
        request = urllib.request.Request("https://overpass-api.de/api/interpreter", urllib.parse.urlencode({"data": query}).encode(), {"User-Agent": AGENT})
        with urllib.request.urlopen(request, timeout=90) as answer, open(source, "wb") as handle:
            handle.write(answer.read())
        print("OpenStreetMap data kept in " + source)
    elements = read_osm(source)
    areas, ways, buildings, objects, counts = FromOsm(elements, args).run()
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
    props = {"place3d": VERSION, "name": args.name or (buildings[0].get("name") if args.building else None) or "New place",
             "level": "building" if args.building else args.place_level, "period": "present", "repository": args.repository,
             "license": {"data": "ODbL-1.0"},
             "sources": [{"name": "OpenStreetMap contributors", "url": "https://www.openstreetmap.org/copyright", "license": "ODbL-1.0", "used": "outlines, names and positions"}]}
    for key, value in (("areas", areas), ("ways", ways), ("buildings", buildings), ("objects", objects)):
        if value:
            props[key] = value
    save(args.output, pretty({"type": "Feature", "geometry": geometry, "properties": props}) + "\n")
    print(f"{len(areas)} areas, {len(ways)} ways, {len(buildings)} buildings, {len(objects)} objects; {counts['left out']} elements without a matching word left out", file=sys.stderr)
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
    props = {"place3d": VERSION, "name": args.name, "level": args.place_level, "period": "present", "repository": args.repository,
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
    for key in ("areas", "ways", "buildings", "objects", "routes", "viewpoints"):
        for raw in place.items(key):
            item = place.filled(raw) if key == "objects" else raw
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
    """0.1 or 0.2 to 0.3: same content, clearer credits, registers as a list."""
    place = Place(args.file)
    place.props["place3d"] = VERSION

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
    parser = argparse.ArgumentParser(prog="place3d.py", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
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
    c.add_argument("-o", "--output", default="-")
    c = command("build", cmd_build, "Make a .glb of plain volumes from the outlines and heights.")
    c.add_argument("file")
    c.add_argument("--building", help="one building alone, its anchor at zero: a file ready to share")
    c.add_argument("--level", help="one level alone, with its rooms, doors and things (nothing from outdoors)")
    c.add_argument("--inside", action="store_true", help="show levels and rooms instead of plain volumes")
    c.add_argument("--cut", type=float, help="cut the walls at this height, in metres, to look inside")
    c.add_argument("-o", "--output", required=True)
    c = command("assemble", cmd_assemble, "Put every shared model in one .glb, at its place, without compression: any 3D engine opens it.")
    c.add_argument("file")
    c.add_argument("--models", help="folder where you put the models that the file keeps online")
    c.add_argument("--inside", action="store_true", help="add the furniture and the things indoors that have a model")
    c.add_argument("--ground", action="store_true", help="add the ground, the streets and the things outdoors, as plain volumes")
    c.add_argument("--only-models", action="store_true", help="leave out the buildings that have no model, instead of raising plain volumes")
    c.add_argument("--altitudes", action="store_true", help="place each thing at its altitude above the origin of the place, instead of on flat ground")
    c.add_argument("-o", "--output", required=True)
    c = command("placements", cmd_placements, "List where every shared model stands, in metres: the only thing an engine needs to load them.")
    c.add_argument("file")
    c.add_argument("--inside", action="store_true", help="with the furniture and the things indoors")
    c.add_argument("--altitudes", action="store_true", help="with the altitudes, instead of flat ground")
    c.add_argument("-o", "--output", default="-")
    c = command("from-osm", cmd_from_osm, "Make a first draft from OpenStreetMap data (Overpass JSON or .osm), indoor rooms included.")
    c.add_argument("data", help="file to read; with --download, file where the data is kept")
    c.add_argument("--bbox", help="keep only this area: south,west,north,east")
    c.add_argument("--download", action="store_true", help="get the area from OpenStreetMap first (overpass-api.de)")
    c.add_argument("--building", help="only this building, for example way/123")
    c.add_argument("--name")
    c.add_argument("--place-level", default="district", choices=["city", "district", "street"])
    c.add_argument("--level-height", type=float, default=3.5, help="metres from one floor to the next, when unknown")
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
    c.add_argument("-o", "--output", default="-")
    c = command("upgrade", cmd_upgrade, "Rewrite a 0.1 or 0.2 file as 0.3.")
    c.add_argument("file")
    c.add_argument("-o", "--output", required=True)
    args = parser.parse_args(argv)
    return args.run(args)


if __name__ == "__main__":
    sys.exit(main())
