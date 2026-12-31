#!/usr/bin/env python3
"""Tests of the versions and the qualities: the same id with a better model, going back, lighter or richer, and what is new at the author's. No network."""
import contextlib
import io
import json
import os
import shutil
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import places3d as tool  # noqa: E402
from shapes import Model, box  # noqa: E402

failed = 0
DAY = "2026-12-31"
FAR = "https://author.example/town/"


def check(name, good, detail=""):
    global failed
    print(("ok    " if good else "FAIL  ") + name + ("" if good else f"  {detail}"))
    failed += not good


def run(*words):
    """What the command prints, errors included, and its code."""
    out, code = io.StringIO(), 0
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(out):
        try:
            code = tool.main([str(w) for w in words]) or 0
        except SystemExit as stop:
            code = stop.code if isinstance(stop.code, int) else 1
            if isinstance(stop.code, str):
                print(stop.code)
    return code, out.getvalue()


def load(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def write(path, data):
    with open(path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(tool.pretty(data) + "\n")


def raw(path):
    with open(path, "rb") as handle:
        return handle.read()


def gate(path, wide=10, high=8, gap=4, up=0, aside=0, color="#cccccc", lamp=(0, 6, 1), extra=0):
    """Two piers and a lintel, with a way through, and a lamp on the front."""
    model = Model()
    model.material("stone", color)
    side = (wide - gap) / 2
    for x in (-1, 1):
        model.add("piers", "stone", box((aside + x * (gap + side) / 2, up, 0), (side, high - 2, 2)))
    model.add("lintel", "stone", box((aside, up + high - 2, 0), (wide, 2, 2)))
    if lamp:
        model.add("lamp", "stone", box((aside + lamp[0], up + lamp[1], lamp[2]), (0.4, 0.4, 0.4)))
    for n in range(extra):
        model.add("grain", "stone", box((aside, up + high - 1, 0), (0.1 + n / 1000, 0.1, 0.1)))
    with contextlib.redirect_stdout(io.StringIO()):
        model.write(path, "gate", "Test (CC0-1.0)")
    return path


def world(folder, thing, **more):
    path = os.path.join(folder, "places3d.json")
    write(path, {"type": "Feature", "geometry": {"type": "Point", "coordinates": [2, 48]}, "properties": {
        "places3d": "0.8", "name": "Test", "level": "street", "url": "https://example.org", "license": {"data": "CC0-1.0"}, "updated": "2026-01-01", **more,
        "objects": [{"id": "gate", "object": "gate", "anchor": {"lat": 48, "lon": 2}, **thing}]}})
    return path


def thing(path, name="gate"):
    return tool.things(tool.Place(path))[name]


CONTRACT = {"size": [10, 8, 2.2], "margin": 0.3, "maxTriangles": 100, "maxBytes": 20000, "nodes": ["lamp"], "open": [[-1.8, 0.1, -1, 1.8, 5.8, 1]]}


def contract_and_back(folder):
    here = os.path.join(folder, "one")
    os.mkdir(here)
    new = lambda name, **how: gate(os.path.join(folder, name + ".glb"), **how)
    path = world(here, {"contract": CONTRACT})
    add = lambda file, *words: run("add", path, "gate", "--model", file, "--license", "CC0-1.0", "--by", "Test", "--date", DAY, *words)
    code, text = add(new("plain"), "--note", "Plain", "--use")
    check("the first version goes in", code == 0 and thing(path)["model"]["version"] == 1 and thing(path)["versions"][0]["changed"] == "first", text)
    check("its file has the id and the number for a name", thing(path)["model"]["url"] == "models/gate-v1.glb" and os.path.exists(os.path.join(here, "models", "gate-v1.glb")))
    before = raw(path)
    for name, how, word in (("too wide", {"wide": 12}, "its size"), ("too high", {"up": 3}, "its zero"), ("aside", {"aside": 2}, "its zero"), ("way blocked", {"gap": 2}, "blocked"),
                            ("lamp gone", {"lamp": None}, "missing"), ("front behind", {"lamp": (0, 6, -1)}, "moved"), ("too heavy", {"extra": 9}, "triangles")):
        code, text = add(new("bad", **how), "--changed", "shape")
        check(f"refused: {name}", code == 1 and "REFUSED" in text and word in text and raw(path) == before, text)
    check("refused: too many bytes", tool.against({"contract": {"maxBytes": 100}}, raw(os.path.join(folder, "plain.glb")), {})[0][0].startswith("its weight"))
    with open(os.path.join(folder, "broken.glb"), "wb") as handle:
        handle.write(raw(os.path.join(folder, "plain.glb"))[:200])
    code, text = add(os.path.join(folder, "broken.glb"), "--changed", "shape")
    check("refused: a damaged file", code == 1 and raw(path) == before, text)
    code, text = add(new("red", color="#aa2222"))
    check("the layer must be said", code == 1 and "--changed" in text, text)
    code, text = add(new("red", color="#aa2222"), "--changed", "materials", "--note", "Red")
    check("ready, not in use", code == 0 and thing(path)["model"]["version"] == 1 and len(thing(path)["versions"]) == 2, text)
    code, text = add(new("red", color="#aa2222"), "--changed", "materials")
    check("the same file twice is seen", code == 1 and "already its version 2" in text, text)
    at_one = raw(path)
    run("use", path, "gate", 2, "--date", DAY)
    check("forward", thing(path)["model"] == thing(path)["versions"][1]["model"] and run("validate", path)[0] == 0)
    run("use", path, "gate", 1, "--date", DAY)
    check("and back, the same to the byte", raw(path) == at_one)
    code, _ = run("refuse", path, "gate", 1, "--why", "No")
    check("the one in use cannot be refused", code == 1)
    run("refuse", path, "gate", 2, "--why", "Too red", "--date", DAY)
    code, text = run("use", path, "gate", 2)
    check("a refused one is not put in use, and says why", code == 1 and "Too red" in text, text)
    run("use", path, "gate", 0, "--date", DAY)
    check("no model: the list stays", "model" not in thing(path) and len(thing(path)["versions"]) == 2 and run("validate", path)[0] == 0)
    run("use", path, "gate", 1, "--date", DAY)
    code, text = add(new("bigger", wide=11, lamp=(0, 6, 1)), "--changed", "size", "--use", "--note", "Measured again")
    check("a corrected size corrects the contract", code == 0 and thing(path)["contract"]["size"][0] == 11, text)
    os.remove(os.path.join(here, "models", "gate-v1.glb"))
    code, text = run("use", path, "gate", 1)
    check("a version whose file is gone is not put in use", code == 1 and "is not there" in text, text)
    shutil.copy(os.path.join(folder, "red.glb"), os.path.join(here, "models", "gate-v1.glb"))
    code, text = run("use", path, "gate", 1)
    check("nor one whose file was changed", code == 1 and "sha256 differs" in text, text)
    shutil.copy(os.path.join(folder, "plain.glb"), os.path.join(here, "models", "gate-v4.glb"))
    code, text = add(new("green", wide=11, color="#22aa22"), "--changed", "materials")
    check("nothing is written over", code == 1 and "nothing is overwritten" in text, text)
    check("no way out of the folder", all(refused(lambda: tool.beside(tool.Place(path), url)) for url in ("../x.glb", "%2e%2e/x.glb", "https://a.b/x.glb", "a/../../x.glb")))


def refused(action):
    try:
        action()
    except ValueError:
        return True
    return False


def wrong_files(folder):
    here = os.path.join(folder, "wrong")
    shutil.copytree(os.path.join(ROOT, "examples", "12-another-world"), here)
    path = os.path.join(here, "places3d.json")
    good = load(path)

    def says(change, word):
        data = json.loads(json.dumps(good))
        change(data["properties"], next(o for o in data["properties"]["objects"] if o["id"] == "avenue_trees"))
        write(path, data)
        code, text = run("validate", path)
        return code == 1 and word in text
    check("wrong: model is not one of its versions", says(lambda p, t: t["model"].update(version=9), "is not in versions"))
    check("wrong: model differs from its version", says(lambda p, t: t["model"].update(triangles=5), "is not the same as version"))
    check("wrong: a refused version in use", says(lambda p, t: t["versions"][0].update(refused="No"), "is refused, yet in use"))
    check("wrong: two versions with one number", says(lambda p, t: t["versions"].append(t["versions"][0]), "have the number"))
    check("wrong: the contract is broken", says(lambda p, t: t.update(contract={"size": [1, 1, 1]}), "is broken by the model in use"))
    check("wrong: a vehicle that does not exist", says(lambda p, t: p["traffic"]["vehicles"].append("bus"), "no object has the id"))
    data = json.loads(json.dumps(good))
    data["geometry"] = None
    write(path, data)
    code, text = run("validate", path)
    check("wrong: a place that is nowhere", code == 1 and "only a collection" in text, text)


def origin(folder):
    """The author makes new versions, goes back, changes the licence, disappears."""
    there, here = os.path.join(folder, "author"), os.path.join(folder, "mine")
    os.mkdir(there), os.mkdir(here)
    theirs, mine = world(there, {"contract": CONTRACT}), world(here, {})
    new = lambda name, **how: gate(os.path.join(folder, name + ".glb"), **how)
    mirror = ("--mirror", f"{FAR}={there}")
    link = FAR + "places3d.json#gate"
    give = lambda file, *words: run("add", theirs, "gate", "--model", file, "--license", "CC-BY-4.0", "--credit", "The author", "--by", "The author", "--use", *words)

    def state(*words):
        code, text = run("outdated", mine, "--json", *mirror, *words)
        return json.loads(text)["models"][0]
    give(new("o1"), "--note", "First")
    code, text = run("add", mine, "gate", "--from", link, "--use", *mirror)
    model = thing(mine).get("model", {})
    check("taken from its author", code == 0 and model.get("from") == {"thing": link, "version": 1} and model["license"] == "CC-BY-4.0" and model["credits"] == [{"name": "The author"}], text)
    check("the copy is the same file", raw(os.path.join(here, "models", "gate-v1.glb")) == raw(os.path.join(there, "models", "gate-v1.glb")))
    check("up to date", state()["state"] == "current" and run("outdated", mine, "--strict", *mirror)[0] == 0)
    give(new("o2", color="#aa9977"), "--changed", "materials", "--note", "Stone")
    was = raw(mine)
    one = state()
    check("newer, with what changed", one["state"] == "newer" and one["there"] == 2 and [w["note"] for w in one["what"]] == ["Stone"], one)
    check("--strict fails when one is behind", run("outdated", mine, "--strict", *mirror)[0] == 1)
    code, text = run("update", mine, "gate", "--look", *mirror)
    check("asking and looking change nothing", raw(mine) == was and code == 0, text)
    run("update", mine, "gate", "--wait", *mirror)
    check("brought back, not in use", thing(mine)["model"]["version"] == 1 and len(thing(mine)["versions"]) == 2)
    code, text = run("update", mine, "--all", *mirror)
    check("then in use, without a second copy", thing(mine)["model"]["version"] == 2 and thing(mine)["model"]["from"]["version"] == 2 and len(thing(mine)["versions"]) == 2, text)
    run("use", mine, "gate", 1)
    run("refuse", mine, "gate", 2, "--why", "Too dark")
    check("refused here is not offered again", state()["state"] == "refused")
    data = load(mine)
    data["properties"]["objects"][0]["versions"][1].pop("refused")
    write(mine, data)
    run("use", mine, "gate", 2)
    run("use", theirs, "gate", 1)
    check("the author went back", state()["state"] == "older")
    run("use", theirs, "gate", 2)
    # the same number, another file
    data = load(theirs)
    shutil.copy(new("o3", color="#112233"), os.path.join(there, "models", "gate-v2.glb"))
    for one in (data["properties"]["objects"][0]["model"], data["properties"]["objects"][0]["versions"][1]["model"]):
        one["sha256"] = tool.fingerprint(raw(os.path.join(folder, "o3.glb")))
    write(theirs, data)
    check("changed under the same number", state()["state"] == "changed")
    # another licence
    for one in (data["properties"]["objects"][0]["model"], data["properties"]["objects"][0]["versions"][1]["model"]):
        one["license"] = "CC-BY-NC-4.0"
    write(theirs, data)
    was = raw(mine)
    code, text = run("update", mine, "gate", *mirror)
    check("another licence is not taken in silence", code == 1 and "licence changed" in text and raw(mine) == was, text)
    code, text = run("update", mine, "gate", "--new-licence", *mirror)
    check("unless one says yes", code == 0 and thing(mine)["model"]["license"] == "CC-BY-NC-4.0", text)
    # a file that is not the one described, no licence, too big for the contract
    shutil.copy(os.path.join(folder, "o1.glb"), os.path.join(there, "models", "gate-v2.glb"))
    code, text = run("add", mine, "gate", "--from", link, *mirror)
    check("a file that is not the one described is not taken", code == 1 and "sha256 differs" in text, text)
    for one in (data["properties"]["objects"][0]["model"], data["properties"]["objects"][0]["versions"][1]["model"]):
        one.pop("license")
    write(theirs, data)
    code, text = run("add", mine, "gate", "--from", link, *mirror)
    check("nor a model without a licence", code == 1 and "no licence" in text, text)
    data["properties"]["objects"][0]["id"] = "door"
    write(theirs, data)
    check("gone at its author's", state()["state"] == "gone")
    os.remove(theirs)
    code, text = run("validate", mine)
    check("no answer is said, and breaks nothing", state()["state"] == "unreachable" and code == 0, text)
    check("only https", refused(lambda: tool.Web().read("http://127.0.0.1/places3d.json")) and refused(lambda: tool.Web().read("file:///etc/passwd")))
    check("no way out of a mirror", refused(lambda: tool.Web([f"{FAR}={there}"]).read(FAR + "../mine/places3d.json")))


def copied(folder):
    """A whole file copied from another."""
    there, here = os.path.join(folder, "town"), os.path.join(folder, "copy")
    shutil.copytree(os.path.join(ROOT, "examples", "11-trees-and-cars"), there)
    shutil.copytree(there, here)
    path, source = os.path.join(here, "places3d.json"), os.path.join(there, "places3d.json")
    data = load(path)
    data["properties"]["copyOf"] = FAR + "places3d.json"
    data["properties"]["objects"] = data["properties"]["objects"][:-1]
    write(path, data)
    run("use", path, "plane_tree", 1)
    run("add", path, "car_red", "--model", os.path.join(there, "models", "car_blue-v2.glb"), "--changed", "materials", "--license", "CC0-1.0", "--use")
    author = load(source)
    author["properties"]["objects"][1]["name"] = "Tall lime tree"
    write(source, author)
    code, text = run("outdated", path, "--json", "--mirror", f"{FAR}={there}")
    found = json.loads(text)
    states = {m["id"]: m["state"] for m in found["models"]}
    check("a copy: what is behind, what is mine", states["plane_tree"] == "newer" and states["car_red"] == "yours" and states["car_white"] == "current", states)
    check("a copy: added and described otherwise there", found["copy"]["added"] == ["taxi"] and found["copy"]["described"] == ["lime_tree"], found["copy"])


def qualities(folder):
    """The same version, lighter or richer: given, refused, taken from its author, chosen when one exports."""
    there, here = os.path.join(folder, "author"), os.path.join(folder, "mine")
    os.mkdir(there), os.mkdir(here)
    three = {"contract": {**CONTRACT, "maxTriangles": 200}, "repeat": [[2, 48], [2, 48.001, 90], [2, 48.002]]}
    theirs, mine = world(there, three), world(here, three)
    for path in (theirs, mine):
        data = load(path)
        del data["properties"]["objects"][0]["anchor"]
        write(path, data)
    new = lambda name, **how: gate(os.path.join(folder, name + ".glb"), **how)
    normal, light, detailed = new("normal", extra=5), new("light"), new("detailed", extra=40)
    give = lambda quality, file, *words: run("quality", theirs, "gate", quality, "--model", file, "--date", DAY, *words)
    code, text = run("add", theirs, "gate", "--model", normal, "--light", light, "--license", "CC0-1.0", "--credit", "Test", "--by", "Test", "--use", "--date", DAY)
    one = thing(theirs)
    check("a version comes in with its light quality", code == 0 and list(one["model"]["qualities"]) == ["light"] and one["model"] == one["versions"][0]["model"], text)
    check("the file says which quality it is", one["model"]["qualities"]["light"]["url"] == "models/gate-v1-light.glb" and raw(os.path.join(there, "models", "gate-v1-light.glb")) == raw(light))
    was = raw(theirs)
    for name, how, word in (("too wide", {"wide": 12, "extra": 40}, "its size"), ("way blocked", {"gap": 2, "extra": 40}, "blocked"), ("no lamp", {"lamp": None, "extra": 40}, "missing"), ("no more detail", {}, "no more detail")):
        code, text = give("detailed", new("bad", **how))
        check(f"wrong: a detailed one, {name}", code == 1 and word in text and raw(theirs) == was, text)
    code, text = give("light", new("other", color="#112233"))
    check("wrong: another light one, once there is one", code == 1 and "--replace" in text and raw(theirs) == was, text)
    code, text = give("detailed", detailed)
    check("the detailed one may go over the limits of the normal one", code == 0 and thing(theirs)["model"]["qualities"]["detailed"]["triangles"] > 200 and list(thing(theirs)["model"]["qualities"]) == ["light", "detailed"], text)
    check("all of it is valid", run("validate", "--strict", theirs)[0] == 0, run("validate", "--strict", theirs)[1])
    check("read says which ones can be had", "version 1, also in light and detailed" in run("read", theirs)[1], run("read", theirs)[1])
    check("the versions list them", all(f"{q}: " in run("versions", theirs, "gate")[1] for q in ("light", "detailed")))

    def weigh(quality, *words):
        code, text = run("assemble", theirs, "--quality", quality, "-o", os.path.join(folder, "all.glb"), *words)
        return tool.Glb(os.path.join(folder, "all.glb")).triangles(), text
    each = {q: tool.Glb(file).triangles() for q, file in (("light", light), ("normal", normal), ("detailed", detailed))}
    said = {q: weigh(q)[1] for q in each}
    check("exported in each quality, every copy counted", all(f"Quality {q}: {3 * n:,} triangles" in said[q] for q, n in each.items()), said)
    plain = run("assemble", theirs, "-o", os.path.join(folder, "plain.glb"))
    weigh("normal")
    check("nothing asked: the normal quality, to the byte", plain[0] == 0 and raw(os.path.join(folder, "plain.glb")) == raw(os.path.join(folder, "all.glb")))
    spots = [json.loads(run("placements", theirs, "--quality", q)[1]) for q in each]
    rows = [next(v for v in s.values() if isinstance(v, list) and v and isinstance(v[0], dict)) for s in spots]
    check("each engine gets the file of the quality, at the same place", [r[0]["url"][-12:] for r in rows] == ["v1-light.glb", "/gate-v1.glb", "detailed.glb"] and rows[0][1]["position"] == rows[2][1]["position"] and [r[0]["quality"] for r in rows] == list(each), rows)
    kept = raw(theirs)
    code, text = give("light", os.path.join(folder, "other.glb"), "--replace")
    check("a light one that is corrected gets another name, the old file stays", code == 0 and thing(theirs)["model"]["qualities"]["light"]["url"] == "models/gate-v1-light-2.glb" and raw(os.path.join(there, "models", "gate-v1-light.glb")) == raw(light), text)
    with open(theirs, "wb") as handle:
        handle.write(kept)
    # they travel with the version
    mirror, link = ("--mirror", f"{FAR}={there}"), FAR + "places3d.json#gate"
    code, text = run("add", mine, "gate", "--from", link, "--use", *mirror)
    check("taken from its author, with its qualities", code == 0 and list(thing(mine)["model"]["qualities"]) == ["light", "detailed"] and raw(os.path.join(here, "models", "gate-v1-detailed.glb")) == raw(detailed), text)
    run("add", theirs, "gate", "--model", new("stone", extra=5, color="#aa9977"), "--license", "CC0-1.0", "--by", "Test", "--changed", "materials", "--note", "Stone", "--use")
    check("a new version starts with its normal quality alone", "qualities" not in thing(theirs)["model"] and "qualities" in thing(theirs)["versions"][0]["model"])
    run("update", mine, "--all", *mirror)
    text = weigh("light")[1]
    check("what was not made in light comes in normal, and it is said", f"{3 * each['normal']:,} triangles" in text and "not made in light, so taken in normal: gate" in text, text)
    give("light", new("stone_light", color="#aa9977"))
    code, text = run("outdated", mine, "--json", *mirror)
    found = json.loads(text)["models"][0]
    check("the author adds a quality: it is said, and nobody is late", found["state"] == "qualities" and found["qualities"] == ["light"] and run("outdated", mine, "--strict", *mirror)[0] == 0, found)
    was = raw(mine)
    run("update", mine, "gate", "--look", *mirror)
    check("looking changes nothing", raw(mine) == was)
    code, text = run("update", mine, "gate", *mirror)
    check("it comes, for the version in use and in the list", code == 0 and thing(mine)["model"]["version"] == 2 and "light" in thing(mine)["model"]["qualities"] and thing(mine)["versions"][1]["model"] == thing(mine)["model"] and run("outdated", mine, "--json", *mirror)[1].count('"current"') == 1, text)
    run("use", mine, "gate", 1)
    check("going back brings the qualities of that version", thing(mine)["model"]["qualities"]["detailed"]["url"] == "models/gate-v1-detailed.glb")
    # a quality that arrives broken
    shutil.copy(light, os.path.join(there, "models", "gate-v2-light.glb"))
    shutil.rmtree(here)
    os.mkdir(here)
    write(mine, data)
    code, text = run("add", mine, "gate", "--from", link, "--use", *mirror)
    check("a quality that is not the one described stays there, the rest comes", code == 0 and "light quality not taken" in text and "qualities" not in thing(mine)["model"], text)
    # what validate says
    good = load(theirs)
    good["properties"]["objects"][0]["versions"][1]["model"].pop("qualities"), good["properties"]["objects"][0]["model"].pop("qualities")
    run("use", theirs, "gate", 1)
    good = load(theirs)

    def says(change, word):
        data = json.loads(json.dumps(good))
        change(data["properties"], data["properties"]["objects"][0])
        write(theirs, data)
        code, text = run("validate", theirs)
        return word in text

    def both(change):
        def apply(place, item):
            change(item["model"]), change(item["versions"][0]["model"])
        return apply
    check("wrong: a quality with the file of the normal one", says(both(lambda m: m["qualities"]["light"].update(url=m["url"], sha256=m["sha256"], bytes=m["bytes"], triangles=m["triangles"])), "is the file of the normal quality"))
    check("wrong: light and detailed the other way round", says(both(lambda m: m.update(qualities={"light": m["qualities"]["detailed"], "detailed": m["qualities"]["light"]})), "is not lighter"))
    check("wrong: a quality called otherwise", says(both(lambda m: m["qualities"].update(ultra=m["qualities"]["light"])), "ultra"))
    check("wrong: a fingerprint that is not that of the file", says(both(lambda m: m["qualities"]["light"].update(sha256="0" * 64)), "sha256"))
    check("an older number of the format is said", says(lambda p, t: p.update(places3d="0.5"), "qualities"))

    def as_before(place, item):
        item["variants"] = [{"role": "light", "model": {"url": "models/gate-v1-light.glb", "license": "CC0-1.0", "credits": ["Test"]}}]
        item["model"].pop("qualities"), item["versions"][0]["model"].pop("qualities")
    check("light written as a variant, as before: still read, and where to write it", says(as_before, "write it in model.qualities") and weigh("light")[0] > 0 and f"{3 * each['light']:,} triangles" in weigh("light")[1])


def worlds(folder):
    """The examples themselves: the Étoile goes back and returns, the other world catches up."""
    here = os.path.join(folder, "world")
    shutil.copytree(os.path.join(ROOT, "examples", "12-another-world"), here)
    path = os.path.join(here, "places3d.json")
    mirror = ("--mirror", f"https://raw.githubusercontent.com/labige44/across-places3d/master/={ROOT}")
    show = lambda name: (run("assemble", path, "--ground", "--cars", "-o", os.path.join(folder, name)), raw(os.path.join(folder, name)))[1]
    before, file = show("a.glb"), raw(path)
    code, text = run("outdated", path, "--json", *mirror)
    states = [m["state"] for m in json.loads(text)["models"]]
    check("example 12 is behind, on purpose", states.count("newer") == 6 and states.count("qualities") == 2, states)
    used = {name: one["model"]["version"] for name, one in tool.things(tool.Place(path)).items() if "model" in one}
    code, text = run("update", path, "--all", *mirror)
    check("it catches up", code == 0 and "8 taken, 0 not" in text and run("outdated", path, "--strict", *mirror)[0] == 0 and run("validate", "--strict", path)[0] == 0, text)
    check("and it shows", show("b.glb") != before)
    for name, number in used.items():
        run("use", path, name, number, "--date", DAY)
    check("then goes back: the same world, to the byte", show("c.glb") == before)
    check("the cars follow the lanes in both", json.loads(file)["properties"]["traffic"] == load(path)["properties"]["traffic"])
    etoile = os.path.join(folder, "etoile")
    shutil.copytree(os.path.join(ROOT, "examples", "9-paris-etoile"), etoile)
    path = os.path.join(etoile, "places3d.json")
    file, used = raw(path), {name: one["model"]["version"] for name, one in tool.things(tool.Place(path)).items() if "versions" in one}
    for number in (1, None):
        for name in used:
            run("use", path, name, number or used[name], "--date", load(os.path.join(ROOT, "examples", "9-paris-etoile", "places3d.json"))["properties"]["updated"])
        if number:
            check("the Étoile in version 1 is valid", raw(path) != file and run("validate", path)[0] == 0)
    check("and comes back, the same to the byte", raw(path) == file and used["arc_de_triomphe"] == 3)
    arc = tool.things(tool.Place(path))["arc_de_triomphe"]
    files = [raw(os.path.join(etoile, v["model"]["url"])) for v in arc["versions"]]
    for number, layer in ((1, "shape"), (2, "materials")):
        stops, _ = tool.against(arc, files[number], arc["versions"][number]["model"], (files[number - 1], arc["versions"][number - 1]["model"]), layer)
        check(f"version {number + 1} of the Arc keeps its contract", not stops, stops)
    shape = [[p for face in tool.faces_of(tool.Glb(data), {}) for p in face] for data in files[1:]]
    check("from 2 to 3 only the materials change, not one point of the shape", sorted(shape[0]) == sorted(shape[1]))


def recipes(folder):
    """The programs that made the models still make them."""
    for script, words, made in (("9-paris-etoile/recipes/arc.py", ["3"], "9-paris-etoile/models/arc_de_triomphe-v3.glb"),
                                ("9-paris-etoile/recipes/arc.py", ["3", "light"], "9-paris-etoile/models/arc_de_triomphe-v3-light.glb"),
                                ("11-trees-and-cars/recipes/trees.py", ["plane_tree", "2", "detailed"], "11-trees-and-cars/models/plane_tree-v2-detailed.glb"),
                                ("11-trees-and-cars/recipes/cars.py", ["taxi", "2", "light"], "11-trees-and-cars/models/taxi-v2-light.glb"),
                                ("11-trees-and-cars/recipes/trees.py", ["plane_tree", "2"], "11-trees-and-cars/models/plane_tree-v2.glb"),
                                ("11-trees-and-cars/recipes/cars.py", ["taxi", "2"], "11-trees-and-cars/models/taxi-v2.glb")):
        again = os.path.join(folder, "again.glb")
        subprocess.run([sys.executable, os.path.join(ROOT, "examples", script), *[w for w in words if w not in tool.QUALITIES], again, *[w for w in words if w in tool.QUALITIES]], check=True, stdout=subprocess.DEVNULL)
        new, old = tool.Glb(again), tool.Glb(os.path.join(ROOT, "examples", made))
        same = all(abs(a - b) < 0.001 for x, y in zip(new.box(), old.box()) for a, b in zip(x, y))
        check(f"{script} still makes {os.path.basename(made)}", new.triangles() == old.triangles() and same)


PARTS = (contract_and_back, recipes, wrong_files, origin, copied, qualities, worlds)
with tempfile.TemporaryDirectory() as temporary:
    for part in [p for p in PARTS if not sys.argv[1:] or p.__name__ in sys.argv[1:]]:  # names: only these parts, to run several at once
        inside = os.path.join(temporary, part.__name__)
        os.mkdir(inside)
        part(inside)
print("All good" if not failed else f"{failed} failed")
sys.exit(1 if failed else 0)
