#!/usr/bin/env python3
"""Tests of the ground that is not flat, of what only fills the scene, of the architects and of the gateways. No network."""
import contextlib
import io
import json
import math
import os
import random
import sys
import tempfile
import zlib

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import places3d as tool  # noqa: E402

failed = 0
FAR = "https://other.example/town/"


def check(name, good, detail=""):
    global failed
    print(("ok    " if good else "FAIL  ") + name + ("" if good else f"  {detail}"))
    failed += not good


def run(*words):
    out, code = io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            code = tool.main([str(w) for w in words]) or 0
        except SystemExit as stop:
            code = stop.code if isinstance(stop.code, int) else 1
            if isinstance(stop.code, str):
                print(stop.code)
    return code, out.getvalue()


def write(path, data):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(tool.pretty(data) + "\n")
    return path


FRAME = tool.Frame(2, 48)
anchor = lambda x, z, **more: {"lon": FRAME.world(x, z)[0], "lat": FRAME.world(x, z)[1], **more}


def square(x, z, side):
    h = side / 2
    return {"type": "Polygon", "coordinates": [[FRAME.world(x + a * h, z + b * h) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))]]}


def hill(folder, slope=0.2, bits=16, **more):
    """A place of 100 x 100 m that climbs to the east, from 100 m at its west edge."""
    n = 51
    high = 100 * slope
    data = tool.write_png(n, n, [i / (n - 1) for _ in range(n) for i in range(n)])
    os.makedirs(os.path.join(folder, "terrain"), exist_ok=True)
    with open(os.path.join(folder, "terrain", "height.png"), "wb") as handle:
        handle.write(data)
    house = lambda name, x, z, **k: {"id": name, "anchor": anchor(x, z), "geometry": square(x, z, 10), "height": 8, **k}
    line = lambda *points: {"type": "LineString", "coordinates": [FRAME.world(*p) for p in points]}
    props = {"places3d": "0.8", "name": "Hill", "level": "street", "url": "https://example.org", "country": "FR", "license": {"data": "CC0-1.0"}, "origin": {"lat": 48, "lon": 2, "altitude": 100 + high / 2},
             "terrain": {"heightmap": {"url": "terrain/height.png", "size": [100, 100], "min": 100, "max": 100 + high, "license": "CC0-1.0", "credits": ["The surveyor"]}},
             "ways": [{"id": "climb", "kind": "street", "name": "Climb", "geometry": line((-45, 40), (45, 40))}, {"id": "flight", "kind": "steps", "geometry": line((-10, -40), (10, -40))}],
             "buildings": [house("kept", -20, 0), house("deep", 0, 0, ground={"depth": 3}), house("flat", 25, 0, ground={"fit": "level"}),
                           {**house("deck", 0, 25, ground={"fit": "over"}), "anchor": anchor(0, 25, altitude=100 + high / 2 + 7)}],
             "objects": [{"id": "trees", "object": "tree", "repeat": [FRAME.world(-30, -20), FRAME.world(30, -20)]}, {"id": "post", "object": "bollard", "anchor": anchor(40, -30)}], **more}
    return write(os.path.join(folder, "places3d.json"), {"type": "Feature", "geometry": square(0, 0, 96), "properties": props})


def image(folder):
    """The reader of PNG understands every way of writing one, and refuses what it cannot read."""
    random.seed(7)
    w, h = 9, 7
    values = [random.random() for _ in range(w * h)]
    back = tool.read_png(tool.write_png(w, h, values))
    check("an image of heights is written and read again", back[:2] == (w, h) and max(abs(a - b) for a, b in zip(back[2], values)) < 1 / 65000)
    rows = [bytes(random.randrange(256) for _ in range(w * 2)) for _ in range(h)]

    def packed(way):
        out, above = b"", bytes(w * 2)
        for row in rows:
            out += bytes([way])
            for i, v in enumerate(row):
                a, b, c = row[i - 2] if i > 1 else 0, above[i], above[i - 2] if i > 1 else 0
                p = a + b - c
                near = min((abs(p - a), 0, a), (abs(p - b), 1, b), (abs(p - c), 2, c))[2]
                out += bytes([v - (0, a, b, (a + b) // 2, near)[way] & 255])
            above = row
        chunk = lambda kind, data: len(data).to_bytes(4, "big") + kind + data + zlib.crc32(kind + data).to_bytes(4, "big")
        return b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", w.to_bytes(4, "big") + h.to_bytes(4, "big") + bytes([16, 0, 0, 0, 0])) + chunk(b"IDAT", zlib.compress(out)) + chunk(b"IEND", b"")
    truth = [int.from_bytes(row[i:i + 2], "big") / 65535 for row in rows for i in range(0, w * 2, 2)]
    check("the five filters of PNG give the same heights", all(tool.read_png(packed(way))[2] == truth for way in range(5)))
    for name, data in (("a text", b"hello"), ("a cut image", packed(0)[:60]), ("a colour palette", packed(0)[:25] + b"\3" + packed(0)[26:])):
        try:
            tool.read_png(data)
            check(f"{name} is refused", False)
        except (ValueError, zlib.error):
            check(f"{name} is refused", True)


def ground(folder):
    """Heights, and things laid on them."""
    place = tool.Place(hill(folder))
    relief = tool.relief_of(place, FRAME)
    check("y = 0 is at the altitude of the origin", abs(relief.at(0, 0)) < 0.01 and abs(relief.at(-50, 0) + 10) < 0.01 and abs(relief.at(50, 30) - 10) < 0.01)
    check("beyond the edges, the height of the edge", abs(relief.at(500, 0) - 10) < 0.01 and not relief.covers(51, 0))
    random.seed(3)
    rough = tool.Relief(-50, -50, 100, 100, 26, 26, [random.random() * 9 for _ in range(676)], 0)
    face = ((-31, 0.2, -22), (27, 0.2, -9), (3, 0.2, 38))
    laid = rough.drape([face])
    area = lambda t: abs((t[1][0] - t[0][0]) * (t[2][2] - t[0][2]) - (t[2][0] - t[0][0]) * (t[1][2] - t[0][2])) / 2
    check("a street laid on rough ground keeps its area, seen from above", abs(sum(map(area, laid)) - area(face)) < 0.01, sum(map(area, laid)))
    inner = [tuple(sum(p[k] for p in t) / 3 for k in range(3)) for t in laid]
    check("it is 20 cm above the ground everywhere, not only at its corners", all(abs(p[1] - 0.2 - rough.at(p[0], p[2])) < 1e-6 for p in inner + [p for t in laid for p in t]))
    check("what goes beyond the ground is cut", all(abs(p[0]) <= 50.001 for t in rough.drape([((40, 0, 0), (90, 0, 0), (40, 0, 30))]) for p in t))
    ring = [(-6, -6), (6, -6), (6, 6), (-6, 6)]
    relief.flatten(ring, 0)
    check("ground made flat is flat under the whole building", max(abs(relief.at(*p)) for p in relief.spots(ring, 0.5)) < 1e-9)
    check("around it, it comes back to the slope without a cliff", abs(relief.at(40, 0) - 8) < 0.01 and max(abs(a - b) for a, b in zip(relief.heights, relief.heights[1:]) if abs(a - b) < 9) <= 1.2)
    lines = list(tool.relief_of(place, FRAME).contours(5))
    check("contour lines: one altitude each, straight on a plain slope", sorted(a for a, _ in lines) == [105, 110, 115] and all(max(p[0] for p in line) - min(p[0] for p in line) < 0.01 and tool.long(line) > 99 for _, line in lines), [(a, len(line)) for a, line in lines])


def standing(folder):
    """keep, level, over: in the report, the list and the 3D."""
    file = hill(folder)
    code, text = run("terrain", file, "--json")
    told = json.loads(text)
    by = {t["id"]: t for t in told["things"]}
    check("the ground under each building: how much it falls", code == 0 and abs(by["kept"]["falls"] - 1) < 0.05 and abs(by["kept"]["rises"] - 1) < 0.05 and by["kept"]["gap"], by)
    check("walls that go down deep enough leave no gap, ground made level neither", not by["deep"]["gap"] and not by["flat"]["gap"] and by["flat"]["falls"] < 0.01)
    check("a bridge keeps the altitude of its file", by["deck"]["altitude"] == 117 and not by["deck"]["gap"])
    check("the slope of a street in percent", next(r for r in told["roads"] if r["id"] == "climb")["grade"] == 20.0, told["roads"])
    out = os.path.join(folder, "all.glb")
    code, text = run("assemble", file, "--ground", "--terrain", "--cars", "-o", out)
    glb = tool.Glb(out)
    low = lambda name: glb.box(name)[0][1]
    check("in one file, everything is on the slope", code == 0 and abs(low("kept") + 4) < 0.05 and abs(low("deck") - 7) < 0.05 and abs(low("flat") - 5) < 0.05, text)
    check("a base goes from the zero of the house to below the ground", abs(glb.box("kept_base")[1][1] + 4) < 0.05 and glb.box("kept_base")[0][1] < -5 and "flat_base" not in glb.names and "deck_base" not in glb.names)
    check("streets, trees and steps climb too", glb.box("roads")[1][1] - low("roads") > 17 and glb.box("trees_trunks")[1][1] - low("trees_trunks") > 11 and glb.box("flight")[1][1] - low("flight") > 3.5)
    check("the credit of the ground is in the file", "The surveyor" in glb.json["asset"]["copyright"], glb.json["asset"])
    code, _ = run("assemble", file, "--ground", "-o", out)
    flat = tool.Glb(out)
    check("without --terrain, all is flat as before", code == 0 and abs(flat.box("kept")[0][1]) < 0.01 and flat.box("roads")[1][1] < 0.5 and "kept_base" not in flat.names)
    code, _ = run("build", file, "--terrain", "-o", out)
    check("build follows the slope as well", code == 0 and abs(tool.Glb(out).box("kept")[0][1] + 4) < 0.05)
    code, text = run("draw", file, "-o", os.path.join(folder, "plan.svg"))
    with open(os.path.join(folder, "plan.svg"), encoding="utf-8") as handle:
        check("the plan has contour lines and says so", "Same altitude: a line every" in handle.read())
    code, text = run("measure", file, "--lang", "fr")
    check("the figures say how steep it is", "La pente" in text and "| Climb |" in text and "20 %" in text, text[-900:])
    data = json.load(open(file, encoding="utf-8"))
    data["properties"].pop("terrain")
    code, text = run("assemble", write(os.path.join(folder, "bare.json"), data), "--terrain", "-o", out)
    check("no shape of the ground: it says how to get one", code == 1 and "--download" in text, text)


def models(folder):
    """A shared model on a slope: its place in the list, its base, and what its walls really do."""
    file = hill(folder)
    run("build", file, "--building", "kept", "-o", os.path.join(folder, "house.glb"))
    data = json.load(open(file, encoding="utf-8"))
    shared = {"url": "house.glb", "license": "CC0-1.0"}
    houses = data["properties"]["buildings"]
    houses[0]["model"], houses[1]["model"] = shared, shared
    data["properties"]["objects"] += [{"id": "stone", "object": "bollard", "repeat": [FRAME.world(20, 20)], "model": shared}]
    write(file, data)
    code, text = run("placements", file, "--terrain")
    things = {t["id"]: t for t in json.loads(text)["things"]}
    check("the list gives the height of each model, and how much the ground falls", abs(things["kept"]["position"][1] + 4) < 0.01 and abs(things["stone"]["position"][1] - 4) < 0.01 and things["kept"]["ground"]["falls"] == 1 and "ground" not in things["stone"], things)
    code, text = run("validate", file)
    check("depth is checked against the model", "says that its walls go down 3 m, its model goes down 0.0 m" in text, text)
    code, text = run("assemble", file, "--terrain", "-o", os.path.join(folder, "all.glb"))
    check("a model gets its base too", "kept_base" in tool.Glb(os.path.join(folder, "all.glb")).names, text)


def warnings(folder):
    """What the checker says."""
    def says(change=None, **more):
        file = hill(folder, **more)
        if change:
            data = json.load(open(file, encoding="utf-8"))
            change(data["properties"])
            write(file, data)
        return run("validate", file)
    code, text = says()
    check("a good hill has no warning", code == 0 and "WARNING" not in text, text)
    code, text = says(lambda p: p["buildings"][0]["anchor"].update(altitude=150))
    check("an altitude that does not agree with the ground", "kept (150 m, ground at 106.0 m)" in text, text)
    code, text = says(slope=0.8)
    check("level on a steep slope", "a cliff around it" in text, text)
    code, text = says(lambda p: p["terrain"]["heightmap"].update(size=[50, 50]))
    check("a ground smaller than the place", "less than the place" in text, text)
    code, text = says(lambda p: p["terrain"]["heightmap"].update(min=200))
    check("min above max", code == 1 and "min must be lower than max" in text, text)
    code, text = says(lambda p: p["origin"].update(altitude=50))
    check("an origin that floats", "origin.altitude" in text, text)
    code, text = says(lambda p: p.update(places3d="0.6"))
    check("a 0.6 file that uses the new fields is told", "uses ground: write \"0.8\"" in text, text)
    code, text = says(lambda p: p["buildings"][0].update(decor=True, sameAs={"osm": "way/1"}))
    check("decor with the number of a real thing", "speaks of a real thing" in text, text)
    code, text = says(lambda p: p["buildings"][0].update(design={"by": [{"name": "Someone", "died": 2001}], "rights": "free"}))
    check("a design said free too early", "Someone died in 2001" in text, text)
    code, text = says(lambda p: p["buildings"][0].update(design={"by": [{"name": "Someone", "died": 1884}], "rights": "free"}))
    check("a design that is really old", "died in" not in text, text)
    code, text = says(lambda p: p["buildings"][0].update(ground={"fit": "float"}))
    check("a word that is not in the list", code == 1, text)
    with open(os.path.join(folder, "terrain", "height.png"), "wb") as handle:
        handle.write(b"not an image")
    code, text = run("validate", os.path.join(folder, "places3d.json"))
    check("an image that is not one", code == 1 and "is not a PNG" in text, text)


def decor(folder):
    """What only fills the scene is drawn, and is not a fact."""
    crowd = [{"id": "crowd", "object": "flag", "decor": True, "repeat": [FRAME.world(0, 10)]}, {"id": "bench", "object": "bench", "anchor": anchor(5, 10)}]
    file = hill(folder, objects=crowd)
    data = json.load(open(file, encoding="utf-8"))
    data["properties"]["buildings"][0].update(decor=True, name="Film set")
    write(file, data)
    _, text = run("to-geojson", file)
    ids = [f["id"] for f in json.loads(text)["features"]]
    _, text = run("to-geojson", file, "--decor")
    more = [f["id"] for f in json.loads(text)["features"]]
    check("a map leaves it out, unless asked", "crowd" not in ids and "kept" not in ids and "bench" in ids and "crowd" in more and "kept" in more)
    run("draw", file, "-o", os.path.join(folder, "plan.svg"))
    with open(os.path.join(folder, "plan.svg"), encoding="utf-8") as handle:
        check("the plan leaves it out", "Film set" not in handle.read())
    check("the figures leave it out", "Film set" not in run("measure", file)[1])
    check("read says it", "not facts: crowd" in run("read", file)[1])
    out = os.path.join(folder, "all.glb")
    run("assemble", file, "--ground", "-o", out)
    check("the 3D shows it", "crowd" in tool.Glb(out).names)


def gateways(folder):
    """A door has two sides."""
    here, there = os.path.join(folder, "here"), os.path.join(folder, "there")
    os.mkdir(here), os.mkdir(there)
    door = lambda name, to, by="train", x=0: {"id": name, "name": name.title(), "by": [by], "anchor": anchor(x, 0), **({"to": to} if to else {})}
    mine = hill(here, gateways=[door("north", [FAR + "places3d.json#south"])])
    hill(there, gateways=[door("south", ["https://me.example/places3d.json#north"], x=3000)], name="Other town")
    ask = lambda *words: run("gateways", mine, "--mirror", f"{FAR}={there}", *words)
    code, text = ask("--strict")
    check("two doors that know each other", code == 0 and "OK" in text and "Other town" in text and "3.0 km" in text, text)
    hill(there, gateways=[door("south", None, x=3000)])
    code, text = ask("--strict")
    check("a door that does not lead back", code == 1 and "does not lead back" in text, text)
    check("only said, without --strict", ask()[0] == 0)
    hill(there, gateways=[door("east", None)])
    check("a door that is not there: the others are named", "It has east" in ask()[1], ask()[1])
    hill(there, gateways=[door("south", ["https://me.example/places3d.json#north"], by="ship")])
    check("a train that arrives in a port", "by ship" in ask()[1], ask()[1])
    os.remove(os.path.join(there, "places3d.json"))
    check("nobody answers", "LOST" in ask()[1])
    run("draw", mine, "-o", os.path.join(folder, "plan.svg"))
    with open(os.path.join(folder, "plan.svg"), encoding="utf-8") as handle:
        check("the plan shows the door and explains the dot", "Way to another place" in handle.read())
    check("a door is on the map and in read", '"north"' in run("to-geojson", mine)[1] and "Gateway north" in run("read", mine)[1])


def examples(folder):
    """The real hill, the three ways to stand, and the door between Montmartre and the Étoile."""
    path = lambda name: os.path.join(ROOT, "examples", name, "places3d.json")
    told = json.loads(run("terrain", path("13-paris-montmartre"), "--json")[1])
    check("Montmartre: 66 m between the boulevard and the top", 65 < told["high"] - told["low"] < 67, (told["low"], told["high"]))
    grade = max(r["grade"] for r in told["roads"] if r["name"] == "Rue Foyatier")
    check("the stairs of the Rue Foyatier: 43 %", 42 < grade < 44, grade)
    three = {t["id"]: t for t in json.loads(run("terrain", path("14-slope"), "--json")[1])["things"]}
    check("example 14: keep leaves a gap, level and over do not", three["house_keep"]["gap"] and not three["house_level"]["gap"] and not three["bridge_over"]["gap"], three)
    raw = "https://raw.githubusercontent.com/labige44/across-places3d/master/"
    for name in ("13-paris-montmartre", "9-paris-etoile"):
        code, text = run("gateways", path(name), "--strict", "--mirror", f"{raw}={ROOT}")
        check(f"the door of {name} leads there and back", code == 0 and "OK" in text, text)


PARTS = (image, ground, standing, models, warnings, decor, gateways, examples)
with tempfile.TemporaryDirectory() as temporary:
    for part in [p for p in PARTS if not sys.argv[1:] or p.__name__ in sys.argv[1:]]:  # names: only these parts, to run several at once
        inside = os.path.join(temporary, part.__name__)
        os.mkdir(inside)
        part(inside)
print("All good" if not failed else f"{failed} failed")
sys.exit(1 if failed else 0)
