#!/usr/bin/env python3
"""Tests of the roads, the units and the plans. Run: python3 tools/test_roads.py

1. rules/roads.json is whole, and the countries are on the right side;
2. metres become feet and miles exactly, in English and in French;
3. the plans show sizes, in the right units, and the inside is straight;
4. roads.json: side, rings, lanes, stops, speeds and turns, on two cities and on a small crossroads turned both ways;
5. wrong roads are seen, and a fact wins over a guess: outline of the roadway, trees beside it;
6. from OpenStreetMap: classes, one-way, mph, stops and roundabouts;
7. what is committed in examples/ is what the tool makes today.
"""
import contextlib
import copy
import io
import json
import math
import os
import re
import sys
import tempfile

sys.dont_write_bytecode = True
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import places3d as tool  # noqa: E402

ROOT = os.path.dirname(HERE)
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


def example(name, file="places3d.json"):
    return os.path.join(ROOT, "examples", name, file)


def read(path):
    with open(path, encoding="utf-8") as handle:
        return handle.read()


# 1
rules = tool.Rules()
data = rules.data
check("nine classes, from the biggest to the smallest", [c["rank"] for c in data["classes"]] == list(range(1, 10)))
check("each class has a width, a colour and two names", all(c["laneWidth"] > 1 and re.fullmatch("#[0-9a-f]{6}", c["color"]) and c["en"] and c["fr"] for c in data["classes"]))
check("known sides", all(c in data["left"] for c in ("GB", "IE", "JP", "AU", "NZ", "IN", "ZA", "TH", "CY", "MT")) and not any(c in data["left"] for c in ("FR", "US", "DE", "CN", "SE", "BR", "HU")))
check("no country twice, none both sure and unsure", len(set(data["left"])) == len(data["left"]) and not set(data["left"]) & set(data["unsure"]))
check("every code has a name", all(c in data["names"] or c in data["countries"] for c in data["left"] + data["unsure"] + data["mph"]))
check("limits that make sense", all(v is None or 5 <= v <= 140 for one in data["countries"].values() for v in (one[k] for k in ("urban", "rural", "express", "motorway", "living"))))
check("what is said of nobody's priority is known", all(one["unsigned"] in ("right", "none", "same_time", None) for one in data["countries"].values()))
lines = data["lines"]["countries"]
check("painted lines: a known country, a colour, an official text", all(c in data["countries"] and one["color"] in ("white", "yellow") and one["from"] and all(f["url"].startswith("https://") and "wikipedia" not in f["url"] for f in one["from"]) for c, one in lines.items()))
check("marks and gaps that make sense, or null", all(v is None or (len(v) == 2 and 0.5 <= v[0] <= 12 and 0.5 <= v[1] <= 15) for one in lines.values() for k, v in one.items() if re.match("broken|lane|danger", k)))
check("not checked stays not checked: France and Germany have no length", all(lines[c][k] is None for c in ("FR", "DE") for k in ("broken", "lane", "stop", "giveWay")))

# 2
english, french, metric = tool.Units(), tool.Units(lang="fr"), tool.Units("metric")
WRITTEN = [
    (english.length(49.4), "162 ft (49 m)"), (english.length(3.048), "10 ft (3 m)"), (english.length(1609.344 * 2), "2 mi (3.22 km)"),
    (french.length(49.4), "49 m"), (french.length(8.15), "8,2 m"), (french.length(1234), "1,23 km"), (metric.length(8.15), "8.2 m"),
    (english.size(94, 47), "308 × 154 ft (94 × 47 m)"), (french.size(94, 47), "94 × 47 m"), (tool.Units("imperial").length(0.3048), "1 ft"),
    (tool.Units("both", "fr").length(49.4), "49 m (162 ft)"),
]
wrong = [f"{got!r}, not {want!r}" for got, want in WRITTEN if got.replace("\u202f", " ") != want]
check("feet, metres and miles", not wrong, "; ".join(wrong))
check("one foot and one mile are exact", tool.FOOT == 0.3048 and tool.MILE == 1609.344 and abs(tool.MILE / tool.FOOT - 5280) < 1e-9)

# 3
paris, london = example("9-paris-etoile"), example("10-london-trafalgar")
with tempfile.TemporaryDirectory() as folder:
    made = lambda name: os.path.join(folder, name)

    def drawn(path, *more):
        code, said = run("draw", path, *more, "-o", made("plan.svg"))
        return re.sub(r"<title>.*?</title>", "", read(made("plan.svg"))) if code == 0 else said
    plan, plan_fr, plan_m = drawn(london), drawn(london, "--lang", "fr"), drawn(london, "--units", "metric")
    check("an English plan is in feet and metres", " ft" in plan and " m)" in plan and "not measured on site" in plan)
    check("a French plan is in metres only", " ft" not in plan_fr and " m" in plan_fr and "non mesuré sur place" in plan_fr, plan_fr[:200])
    check("an English plan can be in metres only", " ft" not in plan_m and "not measured on site" in plan_m)
    check("the plan says on which side one drives", "drives on the left" in plan and "drives on the right" in drawn(paris))
    castle = example("5-interior")
    level = drawn(castle, "--level", "chateau_de_chenonceau_l0")
    lines = [list(map(float, m)) for m in re.findall(r'<line x1="([-\d.]+)" y1="([-\d.]+)" x2="([-\d.]+)" y2="([-\d.]+)"', level)]
    shapes = re.findall(r'(?:points|d)="([^"]+)"', level)
    turns = {}
    for shape in shapes:
        points = [tuple(map(float, p)) for p in re.findall(r"(-?[\d.]+)[ ,](-?[\d.]+)", shape)]
        for a, b in zip(points, points[1:]):
            size = math.dist(a, b)
            if size > 25:
                angle = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 90
                turns[size > 60] = turns.get(size > 60, []) + [min(angle, 90 - angle)]
    longest = sorted(turns.get(True, [90]))
    check("the long walls of Chenonceau are level on the page", len(longest) > 4 and longest[len(longest) // 2] < 2, str(longest[:9]))
    code, said = run("measure", castle, "--lang", "fr")
    check("the sizes of the rooms, in French", code == 0 and "La Galerie | 64 × 8,1 m" in said, said[-300:])
    code, said = run("measure", london)
    check("limits as on the signs", code == 0 and "20 mph" in said and "km/h" not in said.split("## Buildings")[0], said[:300])
    check("and in km/h in Paris", "30 km/h" in run("measure", paris)[1])

    # 4
    def network(path, *more):
        code, said = run("roads", path, *more, "-o", made("roads.json"))
        return json.loads(read(made("roads.json"))) if code == 0 else check("roads " + str(path), False, said)

    def around(net, side):
        """Do the rings turn as they should? Positive area = clockwise, with z to the south."""
        bad = []
        for lane in net["lanes"]:
            road = next(r for r in net["roads"] if r["id"] == lane["road"])
            if road.get("ring") and len(lane["line"]) > 2:
                points = lane["line"]
                bend = sum((b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0]) for a, b, c in zip(points, points[1:], points[2:]))
                if bend and (bend > 0) != (side == "left"):
                    bad.append(lane["id"])
        return bad

    def offset(net):
        """On two-way roads, how far the two directions are apart, on the side of the country: worst case, in metres."""
        worst = 9
        for road in net["roads"]:
            lanes = [l for l in net["lanes"] if l["road"] == road["id"] and not l.get("shared")]
            if road["oneway"] or road.get("ring") or len(lanes) < 2:
                continue
            across = {True: [], False: []}
            for lane in lanes:
                a, b = lane["line"][0], lane["line"][1]
                p, q = min(zip(road["line"], road["line"][1:]), key=lambda s: tool.to_segment(a, *s))
                size = math.dist(p, q)
                right = ((q[0] - p[0]) * (a[1] - p[1]) - (q[1] - p[1]) * (a[0] - p[0])) / size  # positive = to the right of the road
                across[(b[0] - a[0]) * (q[0] - p[0]) + (b[1] - a[1]) * (q[1] - p[1]) > 0].append(right if net["side"] == "right" else -right)
            if across[True] and across[False]:
                worst = min(worst, min(across[True]) - max(across[False]))
        return worst
    for name, path, side, unit in (("Paris", paris, "right", "km/h"), ("London", london, "left", "mph"), ("the hamlet", example("7-every-field"), "right", "km/h")):
        net = network(path)
        check(f"{name}: on the {side}, signs in {unit}", net["side"] == side and net["signsIn"] == unit and net["roundabouts"] == ("clockwise" if side == "left" else "anticlockwise"), str((net["side"], net["signsIn"])))
        check(f"{name}: rings turn the right way", not around(net, side), str(around(net, side)[:3]))
        check(f"{name}: the two directions are on their side, apart", 1 < offset(net) < 9, str(offset(net)))
        ids = {l["id"] for l in net["lanes"]}
        spots = {j["id"] for j in net["junctions"]}
        check(f"{name}: every link leads somewhere", all(n["lane"] in ids for l in net["lanes"] for n in l["next"]) and all(l["from"] in spots and l["to"] in spots for l in net["lanes"]))
        check(f"{name}: stops are on their lane", all(0 <= s["distance"] <= sum(map(math.dist, l["line"], l["line"][1:])) + 0.2 for l in net["lanes"] for s in l.get("stops", [])))
        check(f"{name}: a speed is known and explained, or empty", all(("speed" in r) == (r["speedFrom"] in ("sign", "default")) for r in net["roads"]), str({(r.get("speed"), r["speedFrom"]) for r in net["roads"]}))
        kept = example(os.path.basename(os.path.dirname(path)), "roads.json")
        check(f"{name}: the roads.json of the example is up to date", json.loads(read(kept)) == net)

    def degrees(x, z):
        return [round(2 + x / 111320 / math.cos(math.radians(48)), 7), round(48 - z / 111200, 7)]

    def crossroads(country, **more):
        """Two streets that cross at zero, 100 m each way; the one from the south has a stop sign."""
        line = lambda *points: {"type": "LineString", "coordinates": [degrees(*p) for p in points]}
        return {"type": "Feature", "geometry": {"type": "Point", "coordinates": degrees(0, 0)}, "properties": {
            "places3d": "0.8", "name": "Crossroads", "level": "district", "url": "https://example.org", "country": country, "origin": {"lat": 48, "lon": 2}, "traffic": {"builtUp": True},
            "ways": [{"id": "west_east", "kind": "street", "class": "main", "lanes": 2, "width": 6.5, "geometry": line((-100, 0), (0, 0), (100, 0))},
                     {"id": "south_north", "kind": "street", "class": "local", "lanes": 2, "width": 6, "geometry": line((0, 100), (0, 0), (0, -100)),
                      "controls": [{"kind": "stop", "anchor": dict(zip(("lon", "lat"), degrees(0, 6))), "direction": "forward"}]}], **more}}

    def cross(country, change=None, **more):
        place = crossroads(country, **more)
        if change:
            change(place["properties"])
        with open(made("places3d.json"), "w", encoding="utf-8") as handle:
            json.dump(place, handle)
        return made("places3d.json")
    for country, side, limit in (("FR", 1, 50), ("GB", -1, 48.28)):
        net = network(cross(country))
        north = next(l for l in net["lanes"] if l["road"].startswith("south_north") and l["line"][0][1] > 90)
        check(f"{country}: who goes north is {'east' if side > 0 else 'west'} of the middle", all(abs(x - side * 1.5) < 0.1 for x, _ in north["line"]), str(north["line"]))
        stop = north.get("stops", [])
        check(f"{country}: and only that driver stops", len(stop) == 1 and stop[0]["kind"] == "stop" and abs(north["line"][0][1] - stop[0]["distance"] - 6) < 1.1 and sum(len(l.get("stops", [])) for l in net["lanes"]) == 1, str(stop))
        turns = {n["turn"]: n["lane"] for n in north["next"]}
        ahead = {l["id"]: l for l in net["lanes"]}
        check(f"{country}: left goes west, right goes east", set(turns) >= {"left", "right", "straight"} and ahead[turns["left"]]["line"][-1][0] < -90 and ahead[turns["right"]]["line"][-1][0] > 90, str(turns))
        speed = next(r for r in net["roads"] if r["id"].startswith("west_east"))
        check(f"{country}: usual limit in town, {limit} km/h", abs(speed["speed"] - limit) < 0.01 and speed["speedFrom"] == "default", str(speed["speed"]))
        check(f"{country}: the junction has signs", any(j["rule"] == "signs" for j in net["junctions"]))
    zero = {"lat": 48, "lon": 2}
    net = network(cross("FR", lambda p: p["traffic"].update(restrictions=[{"kind": "no_left_turn", "from": "south_north", "via": zero, "to": "west_east"}])))
    north = next(l for l in net["lanes"] if l["road"].startswith("south_north") and l["line"][0][1] > 90)
    check("a forbidden turn is not offered", {n["turn"] for n in north["next"]} == {"straight", "right"}, str(north["next"]))
    net = network(cross("FR", lambda p: p["traffic"].update(restrictions=[{"kind": "only_straight_on", "from": "south_north", "via": zero, "to": "south_north"}])))
    north = next(l for l in net["lanes"] if l["road"].startswith("south_north") and l["line"][0][1] > 90)
    check("a compulsory way is the only one", {n["turn"] for n in north["next"]} == {"straight"}, str(north["next"]))
    net = network(cross("FR", lambda p: p["traffic"].update(restrictions=[{"kind": "no_u_turn", "from": "south_north", "via": zero, "to": "south_north"}])))
    north = next(l for l in net["lanes"] if l["road"].startswith("south_north") and l["line"][0][1] > 90)
    check("a forbidden half turn does not stop who goes straight on", {n["turn"] for n in north["next"]} == {"left", "straight", "right"}, str(north["next"]))
    net = network(cross("FR", lambda p: p["traffic"].pop("builtUp")))
    check("no sign, town or not unknown: no speed", "speed" not in net["roads"][0] and net["roads"][0]["speedFrom"] == "unknown")
    code, said = run("roads", cross("FR", lambda p: (p.pop("country"), p["traffic"].pop("side", None))), "-o", made("x.json"))
    check("no country: the tool asks, it does not choose", code == 1 and "--side" in said, said)
    check("and takes the side it is given", network(made("places3d.json"), "--side", "left")["side"] == "left")
    bridge = lambda p: p["ways"][1].update(layer=1, geometry={"type": "LineString", "coordinates": [degrees(0.4, 100), degrees(0.4, -100)]}, controls=[])
    check("a bridge does not meet the road below", not any(len(j["roads"]) > 1 for j in network(cross("FR", bridge))["junctions"]))

    # 5
    ring = lambda clockwise: {"id": "ring", "kind": "street", "ring": "roundabout", "oneway": True, "geometry": {"type": "LineString", "coordinates": [degrees(300 + 15 * math.cos(a), 15 * math.sin(a)) for a in [(1 if clockwise else -1) * k * math.pi / 6 for k in range(12)] + [0]]}}
    WRONG = [
        ("a ring that turns the wrong way", "FR", lambda p: p["ways"].append(ring(True)), "this ring turns clockwise"),
        ("a ring that turns the wrong way, on the left", "GB", lambda p: p["ways"].append(ring(False)), "this ring turns anticlockwise"),
        ("a side against the country", "GB", lambda p: p["traffic"].update(side="right"), "drives on the left in GB"),
        ("a stop away from its road", "FR", lambda p: p["ways"][1]["controls"][0]["anchor"].update(lat=48.001), "from its road"),
        ("lanes that do not add up", "FR", lambda p: p["ways"][0].update(lanesForward=2, lanesBackward=1), "but lanes says 2"),
        ("a street too narrow for its lanes", "FR", lambda p: p["ways"][0].update(width=2.5), "a car does not fit"),
        ("a limit written in mph", "GB", lambda p: p["ways"][0].update(maxspeed=30), "signs are in mph"),
        ("a turn towards nothing", "FR", lambda p: p["traffic"].update(restrictions=[{"kind": "no_left_turn", "from": "south_north", "via": zero, "to": "west_est"}]), "Did you mean \"west_east\"?"),
        ("roads in a 0.3 file", "FR", lambda p: p.update(places3d="0.3"), "says 0.3 but uses"),
        ("a class that does not exist", "FR", lambda p: p["ways"][0].update({"class": "primary"}), "must be one of"),
    ]
    code, said = run("validate", cross("FR"))
    check("a plain crossroads has nothing wrong", code == 0 and "0 warnings" in said, said)
    code, said = run("validate", cross("FR", lambda p: p["ways"].append(ring(False))))
    check("a ring that turns the right way is fine", code == 0 and "this ring" not in said, said)
    for name, country, change, words in WRONG:
        said = run("validate", cross(country, change))[1]
        check("seen: " + name, words in said, said)

    # a fact wins over a guess
    area = lambda *points: {"id": "roadway", "kind": "road", "geometry": {"type": "Polygon", "coordinates": [[degrees(*p) for p in points + points[:1]]]}}
    trees = lambda *points: {"id": "trees", "object": "tree", "repeat": [degrees(*p) for p in points]}
    road = lambda net, name="west_east": next(r for r in net["roads"] if r["id"].startswith(name))

    def guessed(*more):  # the same street, whose width nobody wrote: 2 x 3.25 m
        def change(place):
            place["ways"][0].pop("width")
            for key, item in more:
                place.setdefault(key, []).append(item)
        return change
    net = network(cross("FR", guessed()))
    check("no width: lanes times the usual width, and it says so", road(net)["width"] == 6.5 and road(net)["widthFrom"] == "lanes", str(road(net)))
    net = network(cross("FR", guessed(("areas", area((-100, -5), (100, -5), (100, 3), (-100, 3))))))
    check("the outline of the roadway gives the width", abs(road(net)["width"] - 8) < 0.1 and road(net)["widthFrom"] == "outline", str(road(net)))
    check("and the true middle, for the road and for its lanes", all(abs(z + 1) < 0.1 for _, z in road(net)["line"]) and sorted(round(l["line"][0][1]) for l in net["lanes"] if l["road"] == road(net)["id"]) == [-3, 1], str(road(net)["line"]))
    net = network(cross("FR", lambda p: p.setdefault("areas", []).append(area((-100, -4), (100, -4), (100, 3), (-100, 3)))))
    check("a width that someone wrote is kept, only the middle moves", road(net)["width"] == 6.5 and road(net)["widthFrom"] == "file" and all(abs(z + 0.5) < 0.1 for _, z in road(net)["line"]), str(road(net)))
    net = network(cross("FR", guessed(("areas", area((-60, -40), (60, -40), (60, 40), (-60, 40))))))
    check("a big square that the street crosses is not its outline", road(net)["width"] == 6.5 and road(net)["widthFrom"] == "lanes", str(road(net)))
    net = network(cross("FR", guessed(("objects", trees((-50, 2.9), (50, 2.9))))))
    check("a tree pushes back the edge of a road whose width is a guess", road(net)["widthFrom"] == "beside" and abs(road(net)["width"] - 5.75) < 0.1 and all(abs(z + 0.375) < 0.1 for _, z in road(net)["line"]), str(road(net)))
    planted = cross("FR", lambda p: p.setdefault("objects", []).append(trees((-50, 2), (50, 2), (60, 9))))
    check("not of a road that someone measured", road(network(planted))["width"] == 6.5)
    said = run("validate", planted)[1]
    check("seen: trees where cars drive", "WARNING west_east" in said and "2 things stand where cars drive" in said, said)
    said = run("validate", cross("FR", guessed(("objects", trees((-50, 2.9), (50, 2.9), (60, 9))))))[1]
    check("no word when the trees stand beside", "where cars drive" not in said, said)
    lines = lambda **more: run("draw", cross("FR", lambda p: p["ways"][0].update(more)), "-o", made("lines.svg")) and read(made("lines.svg"))
    check("no painted line where the file says there is none", lines(lanes=4, width=13) != lines(lanes=4, width=13, laneMarkings=False))

    etoile = network(paris)
    circle_ = [r for r in etoile["roads"] if r.get("ring") and r["name"] == "Place Charles de Gaulle"]
    check("the Étoile: 26 to 28 m wide, as its outline", circle_ and all(26 < r["width"] < 28 and r["widthFrom"] == "outline" and r["laneMarkings"] is False for r in circle_), str(circle_)[:300])
    check("the ground of a ring does not count its island: about 11,800 m²", bool(re.search(r"Chaussée \| 167 × 165 m \| 11.7\d\d m²", run("measure", paris, "--lang", "fr")[1])), str(re.findall(r"\| Chaussée.*", run("measure", paris, "--lang", "fr")[1])))
    check("the Étoile: eight lanes, as the City of Paris says", {sum(1 for l in etoile["lanes"] if l["road"] == r["id"]) for r in circle_} == {8})
    for name in ("9-paris-etoile", "10-london-trafalgar"):
        hit = [i["id"] for i, _, _ in tool.RoadNet(tool.Place(example(name))).on_the_road() if i["object"] in ("tree", "street_lamp")]
        check(f"{name}: no tree and no lamp on a road", not hit, str(hit))

    # 6
    spot = lambda x, z: dict(zip(("lon", "lat"), degrees(x, z)))
    way = lambda number, points, **tags: {"type": "way", "id": number, "nodes": [n for n, _ in points], "tags": {k.replace("__", ":"): v for k, v in tags.items()}, "geometry": [spot(*p) for _, p in points]}
    circle = [(100 + k, (12 * math.cos(-k * math.pi / 6), 12 * math.sin(-k * math.pi / 6))) for k in range(12)]
    osm = {"elements": [
        way(1, [(1, (-100, 0)), (2, (-60, 0)), (106, circle[6][1])], highway="primary", name="High Street", maxspeed="30 mph", lanes="2", ref="A1", lane_markings="no"),
        way(2, circle + [circle[0]], highway="primary", junction="roundabout"),
        way(3, [(100, circle[0][1]), (3, (100, 0))], highway="residential", name="Mill Lane"),
        way(4, [(2, (-60, 0)), (4, (-60, -80))], highway="residential", oneway="-1"),
        {"type": "node", "id": 5, **spot(-66, 0), "tags": {"highway": "traffic_signals"}},
        way(6, [(60, (-100, -5)), (61, (-60, -5)), (62, (-60, 5)), (63, (-100, 5)), (60, (-100, -5))], area__highway="primary"),
    ]}
    osm["elements"][0]["nodes"].insert(1, 5)
    osm["elements"][0]["geometry"].insert(1, spot(-66, 0))
    with open(made("osm.json"), "w", encoding="utf-8") as handle:
        json.dump(osm, handle)
    code, said = run("from-osm", made("osm.json"), "--country", "FR", "--built-up", "yes", "--name", "Test", "--repository", "https://example.org", "-o", made("places3d.json"))
    ways = {w.get("name", w["id"]): w for w in json.loads(read(made("places3d.json")))["properties"]["ways"]} if code == 0 else {}
    high = ways.get("High Street", {})
    check("from the map: class, number, limit", code == 0 and high.get("class") == "main" and high.get("ref") == "A1" and abs(high.get("maxspeed", 0) - 48.28) < 0.01 and high.get("maxspeedFrom", "sign") == "sign", said + json.dumps(high))
    check("from the map: the light faces the junction", [(c["kind"], c.get("direction"), c.get("inferred")) for c in high.get("controls", [])] == [("traffic_light", "forward", True)], json.dumps(high.get("controls")))
    check("from the map: painted lines or not", high.get("laneMarkings") is False, json.dumps(high))
    check("from the map: the outline of the roadway", code == 0 and [a["kind"] for a in json.loads(read(made("places3d.json")))["properties"].get("areas", [])] == ["road"], said)
    check("from the map: a roundabout", any(w.get("ring") == "roundabout" and w.get("oneway") for w in ways.values()), json.dumps(list(ways.values()))[:400])
    back = [w for w in ways.values() if w.get("oneway") and not w.get("ring")]
    check("from the map: a one-way street written backwards is turned over", len(back) == 1 and back[0]["geometry"]["coordinates"][0][1] > back[0]["geometry"]["coordinates"][-1][1], json.dumps(back))

    # 7
    LATE = []
    for folder_name in sorted(os.listdir(os.path.join(ROOT, "examples"))):
        path = example(folder_name)
        if not os.path.exists(path):
            continue
        for file, args in (("plan.svg", ("draw",)), ("plan.fr.svg", ("draw", "--lang", "fr")), ("measures.md", ("measure",)), ("measures.fr.md", ("measure", "--lang", "fr"))):
            if os.path.exists(example(folder_name, file)):
                run(args[0], path, *args[1:], "-o", made("now"))
                if read(made("now")) != read(example(folder_name, file)):
                    LATE.append(f"{folder_name}/{file}")
    check("the plans and the sizes of the examples are up to date", not LATE, ", ".join(LATE))

print(f"\n{len(failures)} failures" if failures else "\nAll good")
sys.exit(1 if failures else 0)
