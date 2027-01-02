#!/usr/bin/env python3
"""Tests of the format and its tool. Run: python3 tools/test.py
The roads, the units and the plans are in test_roads.py, the cars in test_traffic.mjs: the three can run at the same time.

1. every example is valid, without a warning;
2. every field of the schema is used by at least one example;
3. every example written in the schema is right;
4. broken files are refused, for the right reason;
5. every thing of example 8 is where expected.json says, also once assembled in one file;
6. drawing, building and converting work, and what is built can be read back;
7. the small checker of places3d.py agrees with the official jsonschema, when it is installed.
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
import places3d as tool  # noqa: E402

ROOT = os.path.dirname(HERE)
EXAMPLES = os.path.join(ROOT, "examples")
SCHEMA = json.load(open(os.path.join(ROOT, "schema", "places3d.schema.json"), encoding="utf-8"))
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


paths = sorted(os.path.join(EXAMPLES, d, "places3d.json") for d in os.listdir(EXAMPLES) if os.path.isdir(os.path.join(EXAMPLES, d)))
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
    code, said = run("assemble", os.path.join(PLACED, "places3d.json"), "--inside", "-o", world)
    worst, whole = gaps(world)
    check("assemble puts every mark where expected.json says", code == 0 and whole and worst < WANTED["tolerance"], f"{worst} {said}")
    listed = os.path.join(folder, "placements.json")
    run("placements", os.path.join(PLACED, "places3d.json"), "--inside", "-o", listed)
    with open(listed, encoding="utf-8") as handle:
        things = json.load(handle)["things"]
    check("placements lists every thing, each time it appears", len(things) == sum(map(len, WANTED["things"].values())))
    sys.path.insert(0, os.path.join(ROOT, "loaders", "unreal"))
    import places3d_unreal
    worst, seen = 0, {}
    for thing in things:
        spot = WANTED["things"][thing["id"]][seen.setdefault(thing["id"], 0)]
        seen[thing["id"]] += 1
        if thing["node"]:
            continue
        (x, y, z), yaw, scale = places3d_unreal.to_unreal(thing)
        source = tool.Glb(os.path.join(PLACED, thing["url"]))
        for mark, at in spot.items():
            low, high = source.box(mark)
            east, up, south = ((low[k] + high[k]) / 2 * scale for k in range(3))
            east, south = tool.turn((east, south), yaw)
            worst = max(worst, abs(x / 100 + east - at[0]), abs(z / 100 + up - at[1]), abs(y / 100 + south - at[2]))
    check("the positions for Unreal are the same", worst < WANTED["tolerance"], str(worst))
    bare = copy.deepcopy(tool.load_json(os.path.join(PLACED, "places3d.json")))
    del bare["properties"]["buildings"][0]["model"]["license"]
    bare["properties"]["buildings"][1]["model"]["url"] = "https://example.org/far.glb"
    shutil.copytree(os.path.join(PLACED, "models"), os.path.join(folder, "models"))
    with open(os.path.join(folder, "places3d.json"), "w", encoding="utf-8") as handle:
        json.dump(bare, handle)
    code, said = run("assemble", os.path.join(folder, "places3d.json"), "-o", world)
    check("assemble leaves out what has no licence or is online, and says it", code == 1 and "straight" in said and "no licence" in said and "--models" in said, said)
    # many projects call every file lod1.glb: the folder of the file tells them apart
    import shutil
    marks = [b for b in json.load(open(os.path.join(PLACED, "places3d.json"), encoding="utf-8"))["properties"]["buildings"] if b.get("model")][:2]
    twins = {"type": "Feature", "geometry": {"type": "Point", "coordinates": [marks[0]["anchor"]["lon"], marks[0]["anchor"]["lat"]]}, "properties": {"places3d": tool.VERSION, "name": "Twins", "buildings": []}}
    for name, mark in zip(("tower", "church"), marks):
        os.makedirs(os.path.join(folder, "theirs", name), exist_ok=True)
        shutil.copy(os.path.join(PLACED, mark["model"]["url"]), os.path.join(folder, "theirs", name, "lod1.glb"))
        twins["properties"]["buildings"].append({"id": name, "anchor": mark["anchor"], "model": {"url": f"https://example.org/data/{name}/lod1.glb", "license": "MIT"}})
    json.dump(twins, open(os.path.join(folder, "twins.json"), "w"))
    code, said = run("assemble", os.path.join(folder, "twins.json"), "--models", os.path.join(folder, "theirs"), "-o", world)
    check("two models with the same file name are told apart by their folder", code == 0 and "Left out" not in said, said)
    shutil.move(os.path.join(folder, "theirs", "tower", "lod1.glb"), os.path.join(folder, "theirs", "lod1.glb"))
    code, said = run("assemble", os.path.join(folder, "twins.json"), "--models", os.path.join(folder, "theirs"), "-o", world)
    check("and never mixed up", "tower" in said and "same name as another model" in said and "tower/lod1.glb" in said, said)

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
    source, made = os.path.join(folder, "city.geojson"), os.path.join(folder, "places3d.json")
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
    path = os.path.join(folder, "places3d.json")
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
    code, text = run("read", os.path.join(EXAMPLES, "5-interior", "places3d.json"), "--rooms")
    check("read shows the levels, the doors and every model", all(w in text for w in ("(id chateau_de_chenonceau_l0)", "door at", "castle-open.glb", "measures 53.5")), text)
    for name in ("4-square", "6-complete"):
        code, text = run("build", os.path.join(EXAMPLES, name, "places3d.json"), "-o", os.path.join(folder, "all.glb"))
        glb = tool.Glb(os.path.join(folder, "all.glb"))
        check(f"build {name}", code == 0 and glb.triangles() > 1000 and glb.box()[1][1] > 5, text)
    code, text = run("to-geojson", os.path.join(EXAMPLES, "5-interior", "places3d.json"), "--rooms", "-o", os.path.join(folder, "map.geojson"))
    rooms = [f for f in json.load(open(os.path.join(folder, "map.geojson"), encoding="utf-8"))["features"] if f["properties"]["layer"] == "rooms"]
    check("rooms on a map", code == 0 and len(rooms) > 20 and abs(rooms[0]["geometry"]["coordinates"][0][0][0] - 1.07) < 0.01, text)
    code, text = run("draw", os.path.join(EXAMPLES, "5-interior", "places3d.json"), "--level", "nowhere")
    check("draw an unknown level", code == 1 and "Levels:" in text, text)
    osm = {"elements": [{"type": "way", "id": 1, "tags": {"building": "church", "name": "Test", "height": "12 m", "roof:shape": "gabled"},
                         "geometry": [{"lat": 45.0, "lon": 6.0}, {"lat": 45.0, "lon": 6.0002}, {"lat": 45.0001, "lon": 6.0002}, {"lat": 45.0001, "lon": 6.0}, {"lat": 45.0, "lon": 6.0}]}]}
    json.dump(osm, open(os.path.join(folder, "osm.json"), "w"))
    # a station and an airfield: platforms marked "not indoors", a roof without walls, a runway drawn as a line
    at = lambda *spots: [{"lat": 48 + z / 110950, "lon": 7 + x / 74500} for x, z in spots]
    way = lambda n, tags, *spots: {"type": "way", "id": n, "tags": tags, "geometry": at(*spots)}
    with open(os.path.join(folder, "station.json"), "w") as f:
        json.dump({"elements": [
            way(1, {"railway": "rail", "gauge": "1435", "railway:track_ref": "6"}, (0, 0), (0, 200)),
            way(2, {"railway": "platform", "public_transport": "platform", "indoor": "no", "level": "0", "area": "yes", "name": "Quai A", "train": "yes", "ref": "6", "height": "0.38", "length": "155", "ref:IFOPT": "de:10041:8000323:4:800032306"}, (1.7, 20), (7, 20), (7, 180), (1.7, 180), (1.7, 20)),
            way(3, {"highway": "platform", "public_transport": "platform", "bus": "yes", "area": "yes", "name": "Bus 1"}, (40, 20), (43, 20), (43, 50), (40, 50), (40, 20)),
            way(4, {"building": "roof", "layer": "1"}, (2, 40), (7, 40), (7, 160), (2, 160), (2, 40)),
            way(5, {"aeroway": "runway", "ref": "09/27", "width": "45", "surface": "asphalt"}, (100, 0), (100, 900)),
            way(6, {"aeroway": "taxiway"}, (160, 0), (160, 900))]}, f)
    station = os.path.join(folder, "station.places3d.json")
    code, text = run("from-osm", os.path.join(folder, "station.json"), "-o", station, "--name", "Station")
    drawn = json.load(open(station, encoding="utf-8"))["properties"]
    kinds = sorted(a["kind"] for a in drawn.get("areas", []))
    check("from-osm keeps the platforms and the runway of a station and an airfield", kinds == ["platform", "platform", "runway"] and sorted(w["kind"] for w in drawn["ways"]) == ["rail", "taxiway"], str(kinds) + text)
    ring = next(a for a in drawn["areas"] if a["kind"] == "runway")["geometry"]["coordinates"][0]
    check("a runway drawn as a line gets its real width", abs((max(p[0] for p in ring) - min(p[0] for p in ring)) * 74500 - 45) < 0.5, str(ring))
    cover = drawn["buildings"][0]
    check("a roof without walls is open below", cover["y"] == 4.1 and cover["height"] == 4.5 and cover["basis"] == "estimated", str(cover))
    code, text = run("build", station, "-o", os.path.join(folder, "station.glb"))
    with open(os.path.join(folder, "station.glb"), "rb") as f:
        raw = f.read()
    drawing = json.loads(raw[20:20 + int.from_bytes(raw[12:16], "little")])
    tops = {n["name"]: max(drawing["accessors"][p["attributes"]["POSITION"]]["max"][1] for p in drawing["meshes"][n["mesh"]]["primitives"]) for n in drawing["nodes"] if "mesh" in n}
    rail = next((v for k, v in tops.items() if k.endswith("_rails")), 0)
    check("rails are drawn, and a train platform is 55 cm above them", rail > 0 and abs(tops.get("quai_a", 0) - rail - 0.55) < 0.02, str(tops))
    check("a bus platform is as low as a sidewalk", 0 < tops.get("bus_1", 9) < 0.4, str(tops))
    check("the number of a platform is kept, in the official register", [a["sameAs"].get("national") for a in drawn["areas"] if a["kind"] == "platform"] == [[{"registry": "INT-IFOPT", "id": "de:10041:8000323:4:800032306"}], None], str(drawn["areas"]))
    check("the current version says nothing of what is being prepared", not any("quay" in a for a in drawn["areas"]) and not any(k in w for w in drawn["ways"] for k in ("gauge", "trackNumber")))
    later = os.path.join(folder, "station.places3d.next.json")
    code, text = run("from-osm", os.path.join(folder, "station.json"), "-o", later, "--name", "Station", "--next")
    data = json.load(open(later, encoding="utf-8"))
    quay, track = (next(i for i in data["properties"][k] if i["kind"] == kind) for k, kind in (("areas", "platform"), ("ways", "rail")))
    check("from-osm --next writes the platform in the words of NeTEx, and the gauge in metres", quay["quay"] == {"type": "railPlatform", "number": "6", "height": 0.38, "length": 155} and track["gauge"] == 1.435 and track["trackNumber"] == "6", str(quay))

    def says_quay(change=None):
        one = copy.deepcopy(data)
        one["properties"]["license"] = {"data": "CC0-1.0"}
        item = next(a for a in one["properties"]["areas"] if a["kind"] == "platform")
        item["quay"]["along"] = [track["id"]]
        if change:
            change(item["quay"], one["properties"])
        with open(later, "w", encoding="utf-8") as out:
            json.dump(one, out)
        return run("validate", later)
    check("a platform along its track is valid", says_quay()[0] == 0, says_quay()[1])
    check("a platform along a track that is not there is refused", says_quay(lambda q, p: q.update(along=["nowhere"]))[0] == 1)
    check("a kind of platform that NeTEx does not have is refused", says_quay(lambda q, p: q.update(type="train_platform"))[0] == 1)
    for name, change, words in (("a platform 76 m high", lambda q, p: q.update(height=76), "In metres?"), ("a platform longer than its outline", lambda q, p: q.update(length=400), "is a part missing?"),
                                ("the number of the station on its building", lambda q, p: p["buildings"][0]["sameAs"].update(national=[{"registry": "INT-UIC", "id": "8025391"}]), "numbers a whole station")):
        code, text = says_quay(change)
        check(f"warned: {name}", code == 0 and words in text, text)
    says_quay()
    code, text = run("build", later, "-o", os.path.join(folder, "station.glb"))
    with open(os.path.join(folder, "station.glb"), "rb") as f:
        raw = f.read()
    drawing = json.loads(raw[20:20 + int.from_bytes(raw[12:16], "little")])
    tops = {n["name"]: max(drawing["accessors"][p["attributes"]["POSITION"]]["max"][1] for p in drawing["meshes"][n["mesh"]]["primitives"]) for n in drawing["nodes"] if "mesh" in n}
    check("a platform is drawn at its own height above the rail", abs(tops["quai_a"] - next(v for k, v in tops.items() if k.endswith("_rails")) - 0.38) < 0.02, str(tops))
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
    check("0.1 is still read, and becomes 0.8", was and still and code == 0 and "place3d" not in after and after["places3d"] == "0.8" and isinstance(after["buildings"][0]["sameAs"]["national"], list) and run("validate", path)[0] == 0, text)
    base = {"id": "a", "anchor": {"lat": 45, "lon": 6}, "height": 9, "basis": "official", "measured": ["outline", "height"], "illustrated": ["windows", "colors"]}
    city = {"type": "Feature", "geometry": {"type": "Point", "coordinates": [6, 45]}, "properties": {"places3d": "0.8", "name": "City", "level": "city", "url": "https://example.org", "license": {"data": "CC-BY-4.0 AND ODbL-1.0"},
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
    code, text = says(lambda p: p.update(places3d="0.2"))
    check("0.2 with fields of 0.3", code == 0 and "says 0.2 but uses" in text, text)
    refused = [w for w in ("CC BY 4.0", "CC-BY-4.0 and ODbL-1.0", "MIT AND", "(MIT OR CC0-1.0", "MIT, CC0-1.0") if says(lambda p: p["license"].update(data=w))[0] == 0]
    taken = [w for w in ("MIT", "(MIT OR CC0-1.0) AND ODbL-1.0", "GPL-3.0-only WITH Classpath-exception-2.0", "LicenseRef-mine") if says(lambda p: p["license"].update(data=w))[0]]
    check("how licences are written", not refused and not taken, f"{refused} {taken}")
    for number in ("0.2", "0.3", "0.4", "0.5", "0.6", "0.7"):
        earlier = json.load(open(os.path.join(ROOT, "schema", number, "place3d.schema.json"), encoding="utf-8"))
        card = copy.deepcopy(examples["1-card"])
        card["properties"].pop("image", None)
        card["properties"] = {"place3d": number, **{k: v for k, v in card["properties"].items() if k != "places3d"}}  # the name it had then
        json.dump(card, open(path, "w", encoding="utf-8"))
        code, text = run("validate", path)
        check(number + " is still read, and says until when", not tool.Schema(earlier).check(card, earlier) and code == 0 and f"{number} is an old version" in text and "old name" in text and "2027-12-31" in text, text)
    table = json.load(open(os.path.join(ROOT, "schema", "versions.json"), encoding="utf-8"))
    known = tool.load_json(os.path.join(ROOT, "schema", "places3d.schema.json"))["properties"]["properties"]["properties"]["places3d"]["enum"]
    check("every version is in the table, with its end", table["current"] == tool.VERSION and sorted(v["version"] for v in table["versions"]) == sorted(known)
          and all(v["readUntil"] >= str(int(v["replaced"][:4]) + 1) + v["replaced"][4:] for v in table["versions"] if v["status"] == "old") and all(os.path.isdir(os.path.join(ROOT, "schema", v["version"])) for v in table["versions"] if v["status"] == "old"))
    late = tool.Report()
    tool.check_age(tool.Place(path), late, today="2028-01-01")
    check("after that date, it is a warning, never an error", late.count("warning") == 2 and not late.count("error"))
    drawn = [open(os.path.join(ROOT, ".github", "img", one), encoding="utf-8").read() for one in ("rule.svg", "rule.fr.svg")]
    check("the pictures show the file under its present name", all("places3d.json" in one and "place3d.json" not in one for one in drawn))
    check("the name of the file counts too", (json.dump(city, open(os.path.join(folder, "place3d.json"), "w")), run("validate", os.path.join(folder, "place3d.json")))[1][1].count("old name") == 1)
    code, text = says()
    check("a file of today says nothing about its age", "old " not in text and "working on" not in text, text)
    # the working version, beside the one everybody reads
    json.dump(city, open(path, "w"))
    trial = os.path.join(folder, "places3d.next.json")
    code, text = run("upgrade", path, "--next", "-o", trial)
    following = json.load(open(trial, encoding="utf-8"))
    check("upgrade --next writes the working version", code == 0 and following["properties"]["places3d"] == table["next"], text)
    code, text = run("validate", trial)
    check("it is valid, with a warning", code == 0 and "may change any day" in text, text)
    shared = {"url": "https://example.org/a.glb", "license": "PolyForm-Small-Business-1.0.0", "paidUse": "https://example.org/licence"}
    following["properties"]["buildings"][0]["model"] = shared
    json.dump(following, open(trial, "w"))
    code, text = run("validate", trial)
    check("a new field is accepted there", code == 0, text)
    code, text = run("upgrade", trial, "-o", os.path.join(folder, "back.json"))
    check("and stops the way back while the current version does not know it", code == 1 and "paidUse" in text and not os.path.exists(os.path.join(folder, "back.json")), text)
    code, text = says(lambda p: p["buildings"][0].update(model=shared))
    check("the current version refuses it", code == 1 and "paidUse" in text, text)
    following["properties"]["buildings"][0]["model"].pop("paidUse")
    json.dump(following, open(trial, "w"))
    code, text = run("upgrade", trial, "-o", os.path.join(folder, "back.json"))
    check("without it, the way back is open", code == 0 and json.load(open(os.path.join(folder, "back.json"), encoding="utf-8"))["properties"]["places3d"] == tool.VERSION, text)
    # one part that is a guess: between what is measured and what is drawn
    guess = copy.deepcopy(following)
    guess["properties"]["estimated"] = ["floors"]
    guess["properties"]["buildings"][0]["estimated"] = ["roof"]
    json.dump(guess, open(trial, "w"))
    code, text = run("validate", trial)
    told = run("read", trial)[1]
    check("a part can be estimated in the working version", code == 0 and "estimated: roof" in told and "Estimated, unless a building says otherwise: floors" in told, text + told)
    guess["properties"]["buildings"][0]["estimated"] = ["height", "colors"]
    json.dump(guess, open(trial, "w"))
    code, text = run("validate", trial)
    check("but not measured or drawn at the same time", code == 1 and "height: both measured and estimated" in text and "colors: both estimated and illustrated" in text, text)
    code, text = says(lambda p: p["buildings"][0].update(estimated=["roof"]))
    check("the current version does not know it", code == 1 and "estimated" in text, text)
    # every source says under which licence its data may be used
    named = {"url": "https://example.org/a.glb", "license": "MIT", "credits": [{"name": "Maker"}, {"name": "City survey", "role": "outlines"}, {"name": "12 photos", "role": "references"}]}
    code, text = says(lambda p: p["buildings"][0].update(model=named))
    check("a source without a licence is told", code == 0 and "no licence written for City survey:" in text, text)
    named["credits"][1]["license"] = "CC-BY-4.0"
    code, text = says(lambda p: p["buildings"][0].update(model=named))
    check("and nothing is said once it has one", code == 0 and "no licence written" not in text, text)
    wheel = {"id": "wheel", "object": "ferris_wheel", "anchor": {"lat": 47.6, "lon": -122.3}, "replaces": ["way/396606878"]}
    code, text = says(lambda p: p.setdefault("objects", []).append(wheel))
    check("an object cannot hide the map in the current version", code == 1 and "replaces" in text, text)
    following["properties"].setdefault("objects", []).append(wheel)
    json.dump(following, open(trial, "w"))
    code, text = run("validate", trial)
    check("it can in the working version", code == 0, text)
    # beside the road: places to park, the hard shoulder, the bike that may go on red
    road = {"id": "avenue", "kind": "street", "class": "main", "width": 11, "lanes": 2, "laneWidth": 3.5, "geometry": {"type": "LineString", "coordinates": [[6.1800, 48.6930], [6.1830, 48.6930]]},
            "parking": {"left": {"layout": "none"}, "right": {"layout": "parallel", "width": 2}}, "shoulder": {"right": 3}, "centerLine": "broken_solid", "kerbLine": {"left": "no_stopping"},
            "controls": [{"kind": "traffic_light", "anchor": {"lon": 6.1828, "lat": 48.6930}, "direction": "forward", "bikesOnRed": ["right"]}]}
    street = {"type": "Feature", "geometry": {"type": "Point", "coordinates": [6.1815, 48.6930]}, "properties": {"places3d": table["next"], "name": "Avenue", "level": "street", "country": "FR", "repository": "https://github.com/example/avenue", "ways": [road]}}
    beside, lanes_file = os.path.join(folder, "beside.json"), os.path.join(folder, "beside-roads.json")

    def says_beside(change=None, version=None):
        one = copy.deepcopy(street)
        one["properties"]["places3d"] = version or table["next"]
        if change:
            change(one["properties"]["ways"][0])
        json.dump(one, open(beside, "w"))
        return run("validate", beside)
    code, text = says_beside(version=tool.VERSION)
    check("parking, shoulder, painted lines and bikesOnRed are not in the current version", code == 1 and all(w in text for w in ("parking", "shoulder", "centerLine", "kerbLine", "bikesOnRed")), text)
    layout, way_to_go = says_beside(lambda w: w["parking"]["right"].update(layout="sideways")), says_beside(lambda w: w["controls"][0].update(bikesOnRed=["back"]))
    check("a wrong layout or a wrong way to go is refused", layout[0] == 1 and layout[1].count("ERROR") == 1 and "layout" in layout[1] and way_to_go[0] == 1 and way_to_go[1].count("ERROR") == 1 and "bikesOnRed" in way_to_go[1], layout[1] + way_to_go[1])
    middle, kerb = says_beside(lambda w: w.update(centerLine="dotted")), says_beside(lambda w: w["kerbLine"].update(left="yellow"))
    check("a wrong line is refused", middle[0] == 1 and middle[1].count("ERROR") == 1 and "centerLine" in middle[1] and kerb[0] == 1 and kerb[1].count("ERROR") == 1 and "kerbLine" in kerb[1], middle[1] + kerb[1])
    code, text = says_beside()
    check("they are in the working version", code == 0, text)
    code, text = run("roads", beside, "-o", lanes_file)
    game = json.load(open(lanes_file, encoding="utf-8"))
    lights = [v.get("stops", []) for v in game["lanes"]]
    check("a game finds them in roads.json", code == 0 and game["roads"][0]["parking"] == road["parking"] and game["roads"][0]["shoulder"] == {"right": 3}
          and game["roads"][0]["centerLine"] == "broken_solid" and game["roads"][0]["kerbLine"] == {"left": "no_stopping"} and game["lines"]["color"] == "white" and game["lines"]["broken"] is None
          and [s.get("bikesOnRed") for stops in lights for s in stops] == [["right"]], text + str(lights))
    game_before = json.load(open(os.path.join(EXAMPLES, "9-paris-etoile", "roads.json"), encoding="utf-8"))
    check("nothing about them where the file says nothing", not any(k in r for r in game_before["roads"] for k in ("parking", "shoulder", "centerLine", "kerbLine")))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import places3d as tool

    def painted(country, **more):
        """Where there is paint, across and along the road: {colour: {across: [(from, to), ...]}}."""
        one = copy.deepcopy(street)
        one["properties"]["country"] = country
        way = one["properties"]["ways"][0]
        for k in ("centerLine", "kerbLine", "controls"):
            way.pop(k, None)
        way.update(more)
        json.dump(one, open(beside, "w"))
        net, kept = tool.RoadNet(tool.Place(beside)), {}

        class Pots:
            def add(self, name, faces, color):
                if name.startswith("markings") and faces:
                    strips = {}
                    for a, b in zip(faces[::2], faces[1::2]):
                        points = a + b
                        strips.setdefault(round(sum(p[2] for p in points) / 6, 1), []).append((min(p[0] for p in points), max(p[0] for p in points)))
                    kept["yellow" if name.endswith("yellow") else "white"] = strips
        tool.raise_roads(Pots(), net)
        return kept
    marks = lambda strips: [round(v, 1) for v in (strips[0][1] - strips[0][0], strips[1][0] - strips[0][1])]
    us, gb, fast, fr = painted("US"), painted("GB"), painted("GB", maxspeed=96.56), painted("FR")
    check("the middle line of the country: yellow 3/9 m in the US, white 2/4 m in Britain, 3/6 m on a fast road", list(us) == ["yellow"] and marks(us["yellow"][0]) == [3.0, 9.1] and list(gb) == ["white"] and marks(gb["white"][0]) == [2, 4] and marks(fast["white"][0]) == [3, 6], str((us, gb, fast))[:600])
    check("a country whose lengths nobody checked: our own 3/5 m", list(fr) == ["white"] and marks(fr["white"][0]) == [3, 5], str(fr)[:300])
    four = painted("US", lanes=4, width=14)
    check("four lanes in the US: a double yellow line, and broken white ones", sorted(four) == ["white", "yellow"] and sorted(four["yellow"]) == [-0.1, 0.1] and all(len(v) == 1 for v in four["yellow"].values()) and len(four["white"]) == 2, str(four)[:600])
    check("no line in the middle when the file says so", painted("US", centerLine="none") == {} and painted("US", laneMarkings=False) == {})
    check("a line that the file tells is painted even so", list(painted("FR", laneMarkings=False, centerLine="solid")["white"]) == [0])
    two = painted("JP", centerLine="broken_solid", kerbLine={"left": "no_stopping"})
    check("in Japan, a white broken line on the left and a yellow solid one on the right", len(two["white"][-0.1]) > 1 and len(two["yellow"][0.1]) == 1 and len(two["yellow"]) == 2, str(two)[:600])
    for name in ("london", "seattle"):
        path_of = os.path.join(ROOT, "trials", name, "places3d")
        now, later = (json.load(open(path_of + end, encoding="utf-8"))["properties"] for end in (".json", ".next.json"))
        for thing in later["objects"]:
            thing.pop("replaces", None)
        later["places3d"] = now["places3d"]
        check(f"the trial of {name} says the same in both versions", now == later)
    now, later = (json.load(open(os.path.join(ROOT, "trials", "saarbruecken", "places3d" + end), encoding="utf-8"))["properties"] for end in (".json", ".next.json"))
    check("the ten platforms of Saarbrücken have a height, a length and an official number", len(later["areas"]) == 10 and all(
        {"number", "height", "length"} <= set(a["quay"]) and a["sameAs"]["national"][0]["id"].startswith("de:10041:8000323:") for a in later["areas"]))
    check("the trial of Saarbrücken puts them at the same height in both versions", [a["y"] for a in now["areas"]] == [round(tool.RAIL + a["quay"]["height"], 2) for a in later["areas"]])
    now, later = (json.load(open(os.path.join(ROOT, "trials", "coueron", "places3d" + end), encoding="utf-8"))["properties"] for end in (".json", ".next.json"))
    quays = [a for a in later["areas"] if a["kind"] == "platform"]
    check("the two platforms of Couëron are lower than usual, and say that it is an estimate", len(quays) == 2 and all(0.2 < q["quay"]["height"] < 0.35 and q["quay"]["basis"] == "estimated" for q in quays))
    check("the trial of Couëron puts them at the same height in both versions", [a["y"] for a in now["areas"] if a["kind"] == "platform"] == [round(tool.RAIL + q["quay"]["height"], 2) for q in quays])

    def high(file, name):
        """Lowest and highest point of one thing in the 3D, on flat ground."""
        place, mesh = tool.Place(os.path.join(ROOT, "trials", "coueron", file)), tool.Mesh()
        tool.raise_ground(mesh, place, tool.Frame(*place.origin()))
        found = [p[1] for title, faces, _ in mesh.nodes if title == name for face in faces for p in face]
        return round(min(found), 1), round(max(found), 1)
    check("the footbridge of Couëron is above the trains, and its stairs climb to it", high("places3d.json", "footbridge")[0] > 4.5 and high("places3d.json", "footbridge_stairs_south")[1] > 4.5 and high("places3d.json", "footbridge_stairs_south")[0] < 0.5)
    place = tool.Place(os.path.join(ROOT, "trials", "coueron", "places3d.json"))
    net = tool.RoadNet(place, tool.Frame(*place.origin()))
    lines = {p["way"]["kind"]: net.rules.center(p, {}) for p in net.pieces}
    check("no line in the middle of a driveway or of a car park, one in the middle of a street", lines["driveway"] == lines["service_road"] == "none" and lines["street"] == "broken", str(lines))
    code, text = says(lambda p: p.update(places3d="0.8-next"))
    check("a working version that is over is refused", code == 1, text)
    import subprocess
    was = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "place3d.py"), "validate", os.path.join(EXAMPLES, "1-card", "places3d.json")], capture_output=True, text=True)
    check("the old command still works, and says so", was.returncode == 0 and "now called places3d.py" in was.stderr, was.stderr)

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
