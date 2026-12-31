#!/usr/bin/env python3
"""Tests of the format and its tool. Run: python3 tools/test.py
The roads, the units and the plans are in test_roads.py, the cars in test_traffic.mjs: the three can run at the same time.

1. every example is valid, without a warning;
2. every field of the schema is used by at least one example;
3. every example written in the schema is right;
4. broken files are refused, for the right reason;
5. every thing of example 8 is where expected.json says, also once assembled in one file;
6. drawing, building and converting work, and what is built can be read back;
7. the small checker of place3d.py agrees with the official jsonschema, when it is installed.
"""
import base64
import contextlib
import copy
import io
import json
import os
import random
import shutil
import struct
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import place3d as tool  # noqa: E402

ROOT = os.path.dirname(HERE)
EXAMPLES = os.path.join(ROOT, "examples")
SCHEMA = json.load(open(os.path.join(ROOT, "schema", "place3d.schema.json"), encoding="utf-8"))
failures = []


def check(name, good, detail=""):
    print(("ok    " if good else "FAIL  ") + name + (f": {detail}" if detail and not good else ""))
    if not good:
        failures.append(name)


def run(*args):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = tool.main([str(a) for a in args])
        except SystemExit as stop:
            code = stop.code if isinstance(stop.code, int) else 1
            print(stop.code)
    return code or 0, out.getvalue() + err.getvalue()


def resolve(node):
    while "$ref" in node:
        extra = {k: v for k, v in node.items() if k != "$ref"}
        target = SCHEMA
        for step in node["$ref"][2:].split("/"):
            target = target[step]
        node = {**target, **extra}
    return node


def fields_used(value, node, name, used):
    """Mark every field of the schema met in a value, by (definition, field)."""
    if "$ref" in node:
        fields_used(value, resolve({"$ref": node["$ref"]}), node["$ref"].split("/")[-1], used)
    for branch in node.get("anyOf", []) + node.get("oneOf", []):
        if not tool.Schema(SCHEMA).check(value, branch):
            fields_used(value, branch, name, used)
    if isinstance(value, dict):
        for key, item in value.items():
            if key in node.get("properties", {}):
                used.add((name, key))
                fields_used(item, node["properties"][key], f"{name}.{key}", used)
    elif isinstance(value, list) and isinstance(node.get("items"), dict):
        for item in value:
            fields_used(item, node["items"], name, used)


def fields_defined(node, name, out):
    for branch in node.get("anyOf", []) + node.get("oneOf", []):
        fields_defined(branch, name, out)
    for key, item in node.get("properties", {}).items():
        out.add((name, key))
        fields_defined(item, f"{name}.{key}", out)
    if isinstance(node.get("items"), dict):
        fields_defined(node["items"], name, out)


paths = sorted(os.path.join(EXAMPLES, d, "place3d.json") for d in os.listdir(EXAMPLES) if os.path.isdir(os.path.join(EXAMPLES, d)))
examples = {os.path.basename(os.path.dirname(p)): json.load(open(p, encoding="utf-8")) for p in paths}

# 1
for path in paths:
    code, text = run("validate", "--strict", path)
    check("valid " + os.path.basename(os.path.dirname(path)), code == 0, text.strip())

# 2
used, defined = set(), set()
for data in examples.values():
    fields_used(data, SCHEMA, "file", used)
fields_defined(SCHEMA, "file", defined)
for name, node in SCHEMA["$defs"].items():
    fields_defined(node, name, defined)
missing = sorted(f"{a}.{b}" for a, b in defined - used)
check(f"every field is shown in an example ({len(defined)} fields)", not missing, ", ".join(missing))


# 3
def written(node, path=""):
    if isinstance(node, dict):
        if "examples" in node and isinstance(node["examples"], list):
            yield path, node
        for key, item in node.items():
            if key != "examples":
                yield from written(item, f"{path}/{key}")
    elif isinstance(node, list):
        for i, item in enumerate(node):
            yield from written(item, f"{path}/{i}")


wrong = [p for p, node in written(SCHEMA) for e in node["examples"] if tool.Schema(SCHEMA).check(e, {k: v for k, v in node.items() if k != "examples"})]
check("examples inside the schema", not wrong, ", ".join(wrong))

# 4
# ---------------------------------------------------------------- positions: the same in every engine

PLACED = os.path.join(EXAMPLES, "8-placement")
with open(os.path.join(PLACED, "expected.json"), encoding="utf-8") as handle:
    WANTED = json.load(handle)


def gaps(world):
    """Worst distance between the marks of an assembled .glb and expected.json."""
    glb, worst, seen = tool.Glb(world), 0, {}
    for root in glb.json["scenes"][0]["nodes"]:
        name = glb.json["nodes"][root]["name"]
        if name not in WANTED["things"]:
            continue
        glb.json["scenes"][0]["nodes"] = [root]
        spot = WANTED["things"][name][seen.setdefault(name, 0)]
        seen[name] += 1
        for mark, at in spot.items():
            low, high = glb.box(mark)
            worst = max([worst] + [abs((low[k] + high[k]) / 2 - at[k]) for k in range(3)])
    return worst, seen == {k: len(v) for k, v in WANTED["things"].items()}


with tempfile.TemporaryDirectory() as folder:
    world = os.path.join(folder, "world.glb")
    code, said = run("assemble", os.path.join(PLACED, "place3d.json"), "--inside", "-o", world)
    worst, whole = gaps(world)
    check("assemble puts every mark where expected.json says", code == 0 and whole and worst < WANTED["tolerance"], f"{worst} {said}")
    listed = os.path.join(folder, "placements.json")
    run("placements", os.path.join(PLACED, "place3d.json"), "--inside", "-o", listed)
    with open(listed, encoding="utf-8") as handle:
        things = json.load(handle)["things"]
    check("placements lists every thing, each time it appears", len(things) == sum(map(len, WANTED["things"].values())))
    sys.path.insert(0, os.path.join(ROOT, "loaders", "unreal"))
    import place3d_unreal
    worst, seen = 0, {}
    for thing in things:
        spot = WANTED["things"][thing["id"]][seen.setdefault(thing["id"], 0)]
        seen[thing["id"]] += 1
        if thing["node"]:
            continue
        (x, y, z), yaw, scale = place3d_unreal.to_unreal(thing)
        source = tool.Glb(os.path.join(PLACED, thing["url"]))
        for mark, at in spot.items():
            low, high = source.box(mark)
            east, up, south = ((low[k] + high[k]) / 2 * scale for k in range(3))
            east, south = tool.turn((east, south), yaw)
            worst = max(worst, abs(x / 100 + east - at[0]), abs(z / 100 + up - at[1]), abs(y / 100 + south - at[2]))
    check("the positions for Unreal are the same", worst < WANTED["tolerance"], str(worst))
    bare = copy.deepcopy(tool.load_json(os.path.join(PLACED, "place3d.json")))
    del bare["properties"]["buildings"][0]["model"]["license"]
    bare["properties"]["buildings"][1]["model"]["url"] = "https://example.org/far.glb"
    shutil.copytree(os.path.join(PLACED, "models"), os.path.join(folder, "models"))
    with open(os.path.join(folder, "place3d.json"), "w", encoding="utf-8") as handle:
        json.dump(bare, handle)
    code, said = run("assemble", os.path.join(folder, "place3d.json"), "-o", world)
    check("assemble leaves out what has no licence or is online, and says it", code == 1 and "straight" in said and "no licence" in said and "--models" in said, said)

with open(os.path.join(ROOT, "tools", "samples", "meshopt.json"), encoding="utf-8") as handle:
    for sample in json.load(handle):
        data, count, size = base64.b64decode(sample["data"]), sample["count"], sample["size"]
        if sample["mode"] == "ATTRIBUTES":
            got = bytes(tool.unpack_vertices(data, count, size))
            got = got if sample["filter"] == "NONE" else tool.unfilter(got, count, size, sample["filter"])
        else:
            values = tool.unpack_triangles(data, count) if sample["mode"] == "TRIANGLES" else tool.unpack_list(data, count)
            got = struct.pack(f"<{count}{'H' if size == 2 else 'I'}", *values)
        check(f"Meshopt {sample['mode'].lower()} {sample['filter'].lower()} {size}", got == base64.b64decode(sample["expected"]))

with tempfile.TemporaryDirectory() as folder:
    source, made = os.path.join(folder, "city.geojson"), os.path.join(folder, "place3d.json")
    square = lambda x, y: [[x, y], [x + 0.0002, y], [x + 0.0002, y + 0.0002], [x, y + 0.0002], [x, y]]
    features = [{"type": "Feature", "properties": {"h": 12.5, "n": "3", "title": "Hall"}, "geometry": {"type": "Polygon", "coordinates": [square(2, 48)]}},
                {"type": "Feature", "properties": {"h": None, "n": 2}, "geometry": {"type": "MultiPolygon", "coordinates": [[square(2.001, 48)], [square(2.002, 48)]]}},
                {"type": "Feature", "properties": {"h": 4}, "geometry": {"type": "Point", "coordinates": [2, 48]}}]
    with open(source, "w", encoding="utf-8") as handle:
        json.dump({"type": "FeatureCollection", "features": features}, handle)
    code, said = run("from-geojson", source, "--name", "City", "--height", "h", "--floors", "n", "--title", "title", "--license", "CC-BY-4.0 AND ODbL-1.0", "--credit", "City of Example", "-o", made)
    buildings = tool.load_json(made)["properties"]["buildings"] if code == 0 else []
    check("from-geojson makes buildings from outlines and heights", len(buildings) == 2 and buildings[0]["height"] == 12.5 and buildings[1]["floorsAbove"] == 2 and "height" not in buildings[1], said)
    code, said = run("validate", made)
    check("and its file is valid, a described place", code == 0 and "step 3" in said, said)
    code, said = run("from-geojson", source, "--name", "City", "--height", "nope", "--license", "CC0-1.0", "--credit", "x", "-o", made)
    check("from-geojson names the properties when one is wrong", code == 1 and "title" in said, said)

BASE = examples["7-every-field"]
hall = lambda d: d["properties"]["buildings"][0]
CASES = [
    ("no name", lambda d: d["properties"].pop("name"), "needs \"name\""),
    ("no address at all", lambda d: (d["properties"].pop("url"), d["properties"].pop("repository")), "needs \"url\" or \"repository\""),
    ("unknown field", lambda d: d["properties"].update(licence={}), "Did you mean \"license\"?"),
    ("model without a licence", lambda d: hall(d)["model"].pop("license"), "needs \"license\""),
    ("wrong type", lambda d: hall(d).update(height="12"), "must be a number"),
    ("wrong choice", lambda d: hall(d).update(basis="guess"), "must be one of"),
    ("same id twice", lambda d: d["properties"]["areas"][1].update(id="green"), "already used"),
    ("room that does not exist", lambda d: hall(d)["levels"][0]["objects"][0].update(room="ofice"), "Did you mean \"office\"?"),
    ("material that does not exist", lambda d: hall(d)["facade"].update(material="#warm"), "no material has the id"),
    ("outline left open", lambda d: d["properties"]["areas"][0]["geometry"]["coordinates"][0].pop(), "not closed"),
    ("floors upside down", lambda d: hall(d)["levels"][1].update(y=-1), "its floor is not higher"),
    ("copy of a copy of itself", lambda d: hall(d)["levels"][0]["objects"][0].update(like="desk_2"), "in a circle"),
    ("things of a level put on the map", lambda d: hall(d)["levels"][0]["objects"][0].update(anchor={"lat": 40, "lon": -30}), "is indoors"),
    ("file not there", lambda d: hall(d)["model"].update(url="models/hal.glb"), "is not there"),
    ("file out of the folder", lambda d: hall(d)["model"].update(url="../../x.glb"), "goes out of the folder"),
    ("model at the origin of no place", lambda d: (d["properties"].pop("origin"), d["properties"].pop("model"), hall(d)["model"].update(origin="place")), "the place has no origin"),
    ("parcel number given to a building", lambda d: hall(d)["sameAs"]["national"].append({"registry": "CH-EGRID", "id": "CH123456789012"}), "numbers parcels"),
]
DOUBTS = [
    ("latitude and longitude swapped", lambda d: hall(d)["anchor"].update(lat=-30, lon=40), "look swapped"),
    ("unknown word", lambda d: hall(d)["levels"][0]["objects"][0].update(object="deskk"), "Close words: desk"),
    ("chair through the wall", lambda d: hall(d)["levels"][0]["objects"][2].update(repeat=[[30, 0]]), "is out of its room"),
    ("door in the air", lambda d: hall(d)["levels"][0]["openings"][0].update(at=[2, 3]), "from any wall"),
    ("height that disagrees with the model", lambda d: hall(d).update(height=50), "but the building says 50 m"),
    ("e-mail address in the file", lambda d: d["properties"].update(description="Write to someone@example.org"), "e-mail"),
    ("number badly written", lambda d: hall(d)["sameAs"]["national"][0].update(id="12"), "is not written like a FR-RNB number"),
]
with tempfile.TemporaryDirectory() as folder:
    os.makedirs(os.path.join(folder, "models"))
    with open(os.path.join(EXAMPLES, "7-every-field", "models", "hall.glb"), "rb") as source, open(os.path.join(folder, "models", "hall.glb"), "wb") as copyfile:
        copyfile.write(source.read())
    path = os.path.join(folder, "place3d.json")
    for level, cases in (("ERROR", CASES), ("WARNING", DOUBTS)):
        for name, change, words in cases:
            data = copy.deepcopy(BASE)
            change(data)
            with open(path, "w", encoding="utf-8") as handle:
                json.dump(data, handle)
            code, text = run("validate", path)
            found = any(level in line and words in line for line in text.splitlines())
            check(f"{'refused' if level == 'ERROR' else 'warned'}: {name}", found and (code == 1) == (level == "ERROR"), text.strip())

    data = copy.deepcopy(BASE)  # a first error does not hide the others
    hall(data)["model"].pop("license")
    data["properties"]["areas"][1].update(id="green")
    hall(data)["model"].update(url="models/hal.glb")
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle)
    code, text = run("validate", path)
    check("all the errors at once", code == 1 and all(w in text for w in ("SPDX", "already used", "is not there")), text)
    data = copy.deepcopy(BASE)
    hall(data)["model"].update(size=[1, 1, 1])
    hall(data)["height"] = 14 / 100
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle)
    check("model made in centimetres", "adjust.scale 0.01" in run("validate", path)[1], run("validate", path)[1])
    data = copy.deepcopy(BASE)
    hall(data)["anchor"] = "here"
    data["properties"]["areas"] = [3]
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle)
    code, text = run("validate", path)
    check("a very broken file is refused, not a crash", code == 1 and "NOT VALID" in text and "not everything could be checked" in text, text)

    # 5
    data = copy.deepcopy(BASE)
    ground = hall(data)["levels"][0]
    ground["objects"] = [{"id": "long_counter", "object": "counter", "line": [[-2, 0], [2, 0]], "size": [4, 1.1, 0.6]}]
    with open(path, "w", encoding="utf-8") as handle:
        json.dump(data, handle)
    code, text = run("build", path, "--level", ground["id"], "-o", os.path.join(folder, "level.glb"))
    glb = tool.Glb(os.path.join(folder, "level.glb"))
    check("a counter along a line is built, and the credit is inside", code == 0 and abs(glb.box("long_counter")[1][1] - 1.1) < 0.01 and glb.json["asset"].get("copyright", "").startswith("Data: "), text)
    check("words in any order", "bike_rack" in run("words", "bicycle rack")[1])
    code, text = run("read", os.path.join(EXAMPLES, "5-interior", "place3d.json"), "--rooms")
    check("read shows the levels, the doors and every model", all(w in text for w in ("(id chateau_de_chenonceau_l0)", "door at", "castle-open.glb", "measures 53.5")), text)
    for name in ("4-square", "6-complete"):
        code, text = run("build", os.path.join(EXAMPLES, name, "place3d.json"), "-o", os.path.join(folder, "all.glb"))
        glb = tool.Glb(os.path.join(folder, "all.glb"))
        check(f"build {name}", code == 0 and glb.triangles() > 1000 and glb.box()[1][1] > 5, text)
    code, text = run("to-geojson", os.path.join(EXAMPLES, "5-interior", "place3d.json"), "--rooms", "-o", os.path.join(folder, "map.geojson"))
    rooms = [f for f in json.load(open(os.path.join(folder, "map.geojson"), encoding="utf-8"))["features"] if f["properties"]["layer"] == "rooms"]
    check("rooms on a map", code == 0 and len(rooms) > 20 and abs(rooms[0]["geometry"]["coordinates"][0][0][0] - 1.07) < 0.01, text)
    code, text = run("draw", os.path.join(EXAMPLES, "5-interior", "place3d.json"), "--level", "nowhere")
    check("draw an unknown level", code == 1 and "Levels:" in text, text)
    osm = {"elements": [{"type": "way", "id": 1, "tags": {"building": "church", "name": "Test", "height": "12 m", "roof:shape": "gabled"},
                         "geometry": [{"lat": 45.0, "lon": 6.0}, {"lat": 45.0, "lon": 6.0002}, {"lat": 45.0001, "lon": 6.0002}, {"lat": 45.0001, "lon": 6.0}, {"lat": 45.0, "lon": 6.0}]}]}
    json.dump(osm, open(os.path.join(folder, "osm.json"), "w"))
    code, text = run("from-osm", os.path.join(folder, "osm.json"), "-o", path)
    building = json.load(open(path, encoding="utf-8"))["properties"]["buildings"][0]
    check("from OpenStreetMap", code == 0 and building["kind"] == "church" and building["height"] == 12 and abs(building["anchor"]["lat"] - 45.00005) < 1e-6, json.dumps(building))
    old = json.load(open(os.path.join(ROOT, "schema", "0.1", "place3d.schema.json"), encoding="utf-8"))
    first = {"type": "Feature", "geometry": {"type": "Point", "coordinates": [6, 45]}, "properties": {"place3d": "0.1", "name": "Old", "level": "building", "url": "https://example.org",
             "buildings": [{"id": "a", "anchor": {"lat": 45, "lon": 6}, "sameAs": {"national": {"registry": "CH-EGID", "id": "927377"}}, "model": {"url": "https://example.org/a.glb", "license": "MIT", "credits": ["Someone"]}}]}}
    json.dump(first, open(path, "w"))
    was = not tool.Schema(old).check(first, old)
    still = run("validate", path)[0] == 0
    code, text = run("upgrade", path, "-o", path)
    after = json.load(open(path, encoding="utf-8"))["properties"]
    check("0.1 is still read, and becomes 0.5", was and still and code == 0 and after["place3d"] == "0.5" and isinstance(after["buildings"][0]["sameAs"]["national"], list) and run("validate", path)[0] == 0, text)
    base = {"id": "a", "anchor": {"lat": 45, "lon": 6}, "height": 9, "basis": "official", "measured": ["outline", "height"], "illustrated": ["windows", "colors"]}
    city = {"type": "Feature", "geometry": {"type": "Point", "coordinates": [6, 45]}, "properties": {"place3d": "0.5", "name": "City", "level": "city", "url": "https://example.org", "license": {"data": "CC-BY-4.0 AND ODbL-1.0"},
            "downloads": [{"url": "https://example.org/b.geojson", "format": "geojson", "license": "CC-BY-4.0 AND ODbL-1.0"}], "measured": ["outline"], "buildings": [base]}}

    def says(change=None):
        data = copy.deepcopy(city)
        if change:
            change(data["properties"])
        json.dump(data, open(path, "w"))
        return run("validate", path)
    code, text = says()
    check("a city that shares its data, with two licences", code == 0 and "0 warnings" in text, text)
    code, text = run("read", path)
    check("read says what is made up and what may be taken", code == 0 and "illustrated: windows, colors" in text and "all of them apply" in text and "b.geojson" in text, text)
    code, text = says(lambda p: p["buildings"][0].update(illustrated=["height"]))
    check("measured and illustrated at once", code == 1 and "both measured and illustrated" in text, text)
    code, text = says(lambda p: p.update(place3d="0.2"))
    check("0.2 with fields of 0.3", code == 0 and "says 0.2 but uses" in text, text)
    refused = [w for w in ("CC BY 4.0", "CC-BY-4.0 and ODbL-1.0", "MIT AND", "(MIT OR CC0-1.0", "MIT, CC0-1.0") if says(lambda p: p["license"].update(data=w))[0] == 0]
    taken = [w for w in ("MIT", "(MIT OR CC0-1.0) AND ODbL-1.0", "GPL-3.0-only WITH Classpath-exception-2.0", "LicenseRef-mine") if says(lambda p: p["license"].update(data=w))[0]]
    check("how licences are written", not refused and not taken, f"{refused} {taken}")
    for number in ("0.2", "0.3", "0.4"):
        earlier = json.load(open(os.path.join(ROOT, "schema", number, "place3d.schema.json"), encoding="utf-8"))
        card = copy.deepcopy(examples["1-card"])
        card["properties"].pop("image", None)
        card["properties"]["place3d"] = number
        json.dump(card, open(path, "w", encoding="utf-8"))
        check(number + " is still read", not tool.Schema(earlier).check(card, earlier) and run("validate", path)[0] == 0)

# 6
try:
    import jsonschema
    official = jsonschema.Draft202012Validator(SCHEMA)
    ours = tool.Schema(SCHEMA)
    random.seed(3)
    bases = [examples[n] for n in ("1-card", "2-building", "3-shared-models", "7-every-field")]

    def spots(value, out):
        items = value.items() if isinstance(value, dict) else enumerate(value) if isinstance(value, list) else ()
        for key, item in items:
            out.append((value, key))
            spots(item, out)
        return out
    apart, refused, total = [], 0, 700
    for n in range(total):
        data = copy.deepcopy(random.choice(bases))
        for _ in range(random.choice((1, 1, 2))):
            holder, key = random.choice(spots(data, []))
            act = random.choice(("drop", "swap", "add", "number"))
            if act == "drop":
                del holder[key]
            elif act == "swap":
                holder[key] = random.choice(("", "x", None, True, [], {}, -1, 0, 1.5, "0.2", "2026-12-31", [1, 2], {"id": "a"}))
            elif act == "add" and isinstance(holder, dict):
                holder[random.choice(("id", "x-note", "name", "height", "zz"))] = random.choice(("a", 1, [1]))
            elif isinstance(holder[key], (int, float)):
                holder[key] = random.choice((-holder[key], holder[key] * 1000, int(holder[key])))
        theirs, mine = official.is_valid(data), not ours.check(data, SCHEMA)
        refused += not theirs
        if theirs != mine and not (theirs and all("full address" in m for _, m in ours.check(data, SCHEMA))):
            apart.append((next((e.message[:150] for e in official.iter_errors(data)), "valid"), ours.check(data, SCHEMA)[:2]))
    check(f"same verdict as jsonschema on {total} altered files ({refused} refused)", not apart and refused > 100, str(apart[:3]))
except ImportError:
    print("skip  jsonschema is not installed")

print(f"\n{len(failures)} failures" if failures else "\nAll good")
sys.exit(1 if failures else 0)
