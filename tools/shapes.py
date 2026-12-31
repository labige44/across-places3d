"""shapes: draw a small 3D model with numbers, and write it as a .glb. MIT licence.

For the recipes: a model drawn by a program can be drawn again, better, by the next person or the next AI.
Needs Python 3.9 or later and nothing else. Metres, +X right, +Y up, +Z front. See examples/11-trees-and-cars/recipes.

    m = Model()
    m.material("bark", "#8d8371", rough=0.95)
    m.add("trunk", "bark", tube([(0, 0, 0), (0, 3, 0)], [0.3, 0.2]), smooth=True)
    m.write("models/tree-v2.glb", "Tree", "Marie Example (CC0-1.0)")
"""
import json
import math
import os
import random
import struct
import sys
import zlib

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from places3d import triangulate  # noqa: E402

# A face is three points. Every shape gives a list of faces, seen from outside anticlockwise.


def quad(a, b, c, d):
    return [(a, b, c), (a, c, d)]


def moved(faces, by=(0, 0, 0), turn=0, scale=(1, 1, 1)):
    """Scale, turn by degrees around the vertical, then move."""
    c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
    put = lambda p: (p[0] * scale[0] * c + p[2] * scale[2] * s + by[0], p[1] * scale[1] + by[1], -p[0] * scale[0] * s + p[2] * scale[2] * c + by[2])
    return [tuple(put(p) for p in face) for face in faces]


def box(centre, size):
    """centre: middle of the bottom. size: x, y, z."""
    (x, y, z), (w, h, d) = centre, (size[0] / 2, size[1], size[2] / 2)
    p = [(x + i * w, y + j * h, z + k * d) for j in (0, 1) for i, k in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    return (quad(p[0], p[1], p[5], p[4]) + quad(p[1], p[2], p[6], p[5]) + quad(p[2], p[3], p[7], p[6]) + quad(p[3], p[0], p[4], p[7])
            + quad(p[4], p[5], p[6], p[7]) + quad(p[3], p[2], p[1], p[0]))


def sheet(outline, place, holes=()):
    """A flat piece. outline: [(u, v)], anticlockwise. place: (u, v) -> point in space."""
    points, faces = triangulate(outline, holes)
    return [tuple(place(*p) for p in face) for face in upright([tuple(points[i] for i in face) for face in faces])]


def upright(faces):
    turned = lambda f: (f[1][0] - f[0][0]) * (f[2][1] - f[0][1]) - (f[1][1] - f[0][1]) * (f[2][0] - f[0][0])
    return [f if turned(f) > 0 else (f[0], f[2], f[1]) for f in faces]


def band(line, place, low, high):
    """A line pulled from low to high. place: (u, v, depth) -> point. Its right side is outside."""
    out = []
    for a, b in zip(line, line[1:]):
        out += quad(place(*a, low), place(*b, low), place(*b, high), place(*a, high))
    return out


def loft(rings, close=(True, True)):
    """A skin over rings that have the same number of points, each anticlockwise seen from the end of the row."""
    out = []
    for a, b in zip(rings, rings[1:]):
        for i in range(len(a)):
            j = (i + 1) % len(a)
            out += quad(a[i], a[j], b[j], b[i])
    for ring, end, wanted in ((rings[0], False, close[0]), (rings[-1], True, close[1])):
        middle = tuple(sum(p[k] for p in ring) / len(ring) for k in range(3))
        for i in range(len(ring)) if wanted else ():
            j = (i + 1) % len(ring)
            out.append((middle, ring[i], ring[j]) if end else (middle, ring[j], ring[i]))
    return out


def tube(line, radii, sides=8):
    """A pipe along a line: a trunk, a branch, a pole."""
    rings = []
    for n, (p, r) in enumerate(zip(line, radii)):
        a, b = line[max(n - 1, 0)], line[min(n + 1, len(line) - 1)]
        d = [b[k] - a[k] for k in range(3)]
        size = math.hypot(*d) or 1
        d = [v / size for v in d]
        side = (0, 0, 1) if abs(d[1]) > 0.9 else (0, 1, 0)
        u = (d[1] * side[2] - d[2] * side[1], d[2] * side[0] - d[0] * side[2], d[0] * side[1] - d[1] * side[0])
        size = math.hypot(*u)
        u = [v / size for v in u]
        v = (d[1] * u[2] - d[2] * u[1], d[2] * u[0] - d[0] * u[2], d[0] * u[1] - d[1] * u[0])
        rings.append([tuple(p[k] + r * (math.cos(t) * u[k] + math.sin(t) * v[k]) for k in range(3)) for t in (2 * math.pi * i / sides for i in range(sides))])
    return loft(rings)


def disc(centre, axis, radius, thick, sides=16, inner=0.0):
    """A wheel, a shield or a lamp: a short cylinder. axis: 0 x, 1 y, 2 z. inner: radius of the front face, for a rounded edge."""
    inner = inner or radius

    def ring(r, t):
        out = []
        for i in range(sides):
            a = 2 * math.pi * i / sides
            p = [0, 0, 0]
            p[axis], p[(axis + 1) % 3], p[(axis + 2) % 3] = t, r * math.cos(a), r * math.sin(a)
            out.append(tuple(centre[k] + p[k] for k in range(3)))
        return out
    return loft([ring(inner, -thick / 2), ring(radius, -thick * 0.3), ring(radius, thick * 0.3), ring(inner, thick / 2)])


def ball(centre, radii, detail=2, rough=0.0, seed=0):
    """A ball, or a lump when rough is more than 0: leaves, stone figures."""
    t = (1 + 5 ** 0.5) / 2
    corners = [(-1, t, 0), (1, t, 0), (-1, -t, 0), (1, -t, 0), (0, -1, t), (0, 1, t), (0, -1, -t), (0, 1, -t), (t, 0, -1), (t, 0, 1), (-t, 0, -1), (-t, 0, 1)]
    flat = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8),
            (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    unit = lambda p: tuple(v / math.hypot(*p) for v in p)
    faces = [tuple(unit(corners[i]) for i in f) for f in flat]
    for _ in range(detail):
        halves = []
        for a, b, c in faces:
            ab, bc, ca = (unit([p[k] + q[k] for k in range(3)]) for p, q in ((a, b), (b, c), (c, a)))
            halves += [(a, ab, ca), (ab, b, bc), (ca, bc, c), (ab, bc, ca)]
        faces = halves
    dice = random.Random(seed)
    waves = [([dice.uniform(-1, 1) * (3 + n * 2) for _ in range(3)], dice.uniform(0, 6.3), 1 / (1 + n)) for n in range(4)] if rough else []

    def put(p):
        swell = 1 + rough * sum(size * math.sin(sum(w[k] * p[k] for k in range(3)) + start) for w, start, size in waves)
        return tuple(centre[k] + radii[k] * p[k] * swell for k in range(3))
    return [tuple(put(p) for p in f) for f in faces]


def fitted(groups, size):
    """Several lists of faces, stretched together so that they measure exactly size (x, y, z), standing on zero."""
    every = [p for faces in groups for face in faces for p in face]
    low, high = [min(p[k] for p in every) for k in range(3)], [max(p[k] for p in every) for k in range(3)]
    middle = ((low[0] + high[0]) / 2, low[1], (low[2] + high[2]) / 2)
    ratio = [size[k] / (high[k] - low[k]) for k in range(3)]
    return [[tuple(tuple((p[k] - middle[k]) * ratio[k] for k in range(3)) for p in face) for face in faces] for faces in groups]


def picture(width, height, color):
    """A PNG image. color: (column, row) -> (red, green, blue), from 0 to 255."""
    rows = b"".join(b"\0" + bytes(max(0, min(255, round(v))) for x in range(width) for v in color(x, y)) for y in range(height))
    chunk = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)) + chunk(b"IDAT", zlib.compress(rows, 9)) + chunk(b"IEND", b"")


class Model:
    def __init__(self):
        self.materials, self.images, self.nodes = {}, [], {}

    def material(self, name, color, rough=0.9, metal=0.0, glow=None, image=None, span=(1, 1)):
        """image: a PNG, repeated every span = (metres across, metres up)."""
        linear = lambda c: [round(((v / 255 + 0.055) / 1.055) ** 2.4 if v / 255 > 0.04045 else v / 255 / 12.92, 4) for v in bytes.fromhex(c[1:])]
        item = {"name": name, "pbrMetallicRoughness": {"baseColorFactor": linear(color) + [1], "metallicFactor": metal, "roughnessFactor": rough}}
        if glow:
            item["emissiveFactor"] = linear(glow)
        if image:
            self.images.append(image)
            item["pbrMetallicRoughness"]["baseColorTexture"] = {"index": len(self.images) - 1}
        self.materials[name] = (len(self.materials), item, span if image else None)

    def add(self, node, material, faces, smooth=False):
        """The same node may take several materials. smooth: round, instead of facets."""
        self.nodes.setdefault(node, []).append((material, faces, smooth))

    def glb(self, title, credit=""):
        views, accessors, meshes, nodes, chunks, size = [], [], [], [], [], 0

        def push(data, target=None):
            nonlocal size
            data += b"\0" * (-len(data) % 4)
            views.append({"buffer": 0, "byteOffset": size, "byteLength": len(data), **({"target": target} if target else {})})
            chunks.append(data)
            size += len(data)
            return len(views) - 1

        def store(values, kind, wide):
            packed = struct.pack(f"<{len(values)}f", *values)
            item = {"bufferView": push(packed, 34962), "componentType": 5126, "count": len(values) // wide, "type": kind}
            if kind == "VEC3":
                back = struct.unpack(f"<{len(values)}f", packed)
                item.update(min=[min(back[k::3]) for k in range(3)], max=[max(back[k::3]) for k in range(3)])
            accessors.append(item)
            return len(accessors) - 1
        for name, parts in self.nodes.items():
            pieces = []
            for material, faces, smooth in parts:
                index, _, span = self.materials[material]
                table, points, normals, spots, order, around = {}, [], [], [], [], {}
                flat = []
                for a, b, c in faces:
                    u, v = [b[k] - a[k] for k in range(3)], [c[k] - a[k] for k in range(3)]
                    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
                    long = math.hypot(*n)
                    if long < 1e-9:
                        continue
                    flat.append(((a, b, c), n, long))
                    for p in (a, b, c) if smooth else ():
                        total = around.setdefault(tuple(round(q, 4) for q in p), [0, 0, 0])
                        for k in range(3):
                            total[k] += n[k]
                for face, n, long in flat:
                    for p in face:
                        way = around[tuple(round(q, 4) for q in p)] if smooth else n
                        far = math.hypot(*way) or 1
                        way = tuple(round(q / far, 4) for q in way)
                        spot = ()
                        if span:  # the image is laid flat on the side the face looks at
                            up = abs(n[1]) > 0.8 * long
                            across = p[0] if up or abs(n[2]) >= abs(n[0]) else p[2]
                            spot = (round(across / span[0], 4), round(-(p[2] if up else p[1]) / span[1], 4))
                        key = (tuple(round(q, 4) for q in p), way, spot)
                        if key not in table:
                            table[key] = len(table)
                            points += key[0]
                            normals += way
                            spots += spot
                        order.append(table[key])
                if not order:
                    continue
                attributes = {"POSITION": store(points, "VEC3", 3), "NORMAL": store(normals, "VEC3", 3)}
                accessors[-1].pop("min"), accessors[-1].pop("max")
                if span:
                    attributes["TEXCOORD_0"] = store(spots, "VEC2", 2)
                short = len(table) < 65536
                accessors.append({"bufferView": push(struct.pack(f"<{len(order)}{'H' if short else 'I'}", *order), 34963), "componentType": 5123 if short else 5125, "count": len(order), "type": "SCALAR"})
                pieces.append({"attributes": attributes, "indices": len(accessors) - 1, "material": index})
            meshes.append({"name": name, "primitives": pieces})
            nodes.append({"name": name, "mesh": len(meshes) - 1})
        images = [{"mimeType": "image/png", "bufferView": push(data)} for data in self.images]
        head = {"asset": {"version": "2.0", "generator": "places3d shapes", **({"copyright": credit} if credit else {}), "extras": {"title": title}}, "scene": 0, "scenes": [{"nodes": list(range(len(nodes)))}],
                "nodes": nodes, "meshes": meshes, "materials": [item for _, item, _ in self.materials.values()], "accessors": accessors, "bufferViews": views, "buffers": [{"byteLength": size}]}
        if images:
            head.update(images=images, samplers=[{"wrapS": 10497, "wrapT": 10497, "magFilter": 9729, "minFilter": 9987}], textures=[{"source": i, "sampler": 0} for i in range(len(images))])
        head = json.dumps(head, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        head += b" " * (-len(head) % 4)
        body = b"".join(chunks)
        return struct.pack("<4sII", b"glTF", 2, 28 + len(head) + len(body)) + struct.pack("<I4s", len(head), b"JSON") + head + struct.pack("<I4s", len(body), b"BIN\0") + body

    def write(self, path, title, credit=""):
        data = self.glb(title, credit)
        os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
        with open(path, "wb") as handle:
            handle.write(data)
        print(f"Written: {path} ({len(data):,} bytes)")
