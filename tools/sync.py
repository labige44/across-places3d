#!/usr/bin/env python3
"""Writes everything that is made from something else. Run it after changing the schema, the words, the registers or the tool.

  python3 tools/sync.py           docs/FIELDS.md, docs/VOCABULARY.md and the files each skill carries
  python3 tools/sync.py --check   change nothing, fail when something is out of date
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = ("place3d-read", "place3d-write", "place3d-validate", "place3d-convert")
CARRIED = {
    "scripts/place3d.py": "tools/place3d.py",
    "assets/place3d.schema.json": "schema/place3d.schema.json",
    "assets/vocabulary.json": "vocabulary/vocabulary.json",
    "assets/registers.csv": "sources/registers.csv",
}
REFERENCES = {"place3d-write": ("docs/FIELDS.md", "docs/VOCABULARY.md"), "place3d-read": ("docs/FIELDS.md",), "place3d-validate": ("docs/FIELDS.md",)}
SECTIONS = [
    ("The place", ["file", "place", "anchor", "sameAs", "registerNumber", "credit", "source", "image"]),
    ("3D files", ["model", "variant", "download"]),
    ("Ground and ways", ["terrain", "area", "way", "trees"]),
    ("Buildings", ["building", "roof", "facade", "buildingPart", "entrance"]),
    ("Inside", ["level", "room", "wall", "opening", "circulation"]),
    ("Things and materials", ["object", "material"]),
    ("Visiting and mood", ["viewpoint", "route", "ambience", "sound"]),
    ("Reuse", ["reuse"]),
]
TITLES = {"file": "The file", "place": "properties (the place)", "buildingPart": "parts of a building", "registerNumber": "number in a register", "reuse": "uses", "sameAs": "sameAs"}


def read(path):
    with open(os.path.join(ROOT, path), encoding="utf-8") as handle:
        return handle.read()


def cell(text):
    return str(text).replace("|", "\\|").replace("\n", " ")


def fields(schema):
    defs = schema["$defs"]
    tables = {**defs, "file": {**schema, "description": "A GeoJSON `Feature`."}, "place": {"description": "Everything about the place is in `properties`. Names starting with `x-` are yours.", **schema["properties"]["properties"]}}
    listed = {name for _, names in SECTIONS for name in names}

    def objects(node):
        return [n for n in [node, *node.get("oneOf", []), *node.get("anyOf", [])] if n.get("properties") and "coordinates" not in n["properties"]]

    def link(name):
        return f"[{TITLES.get(name, name)}](#{name.lower()})"

    def kind(node):
        if "$ref" in node:
            name = node["$ref"].split("/")[-1]
            return link(name) if name in listed else {"localPoint": "`[x, z]` metres", "localOutline": "list of `[x, z]` metres", "id": "id", "color": "`#rrggbb`", "materialRef": "word or `#id`", "translations": "language: text", "period": "years", "spdx": "SPDX licence", "itemRef": "address`#id`", "credits": "list of " + link("credit")}.get(name, f"GeoJSON {name[0].upper() + name[1:]}" if "coordinates" in defs[name].get("properties", {}) else kind(defs[name]))
        if "enum" in node:
            return " \\| ".join(f"`{json.dumps(v) if not isinstance(v, str) else v}`" for v in node["enum"])
        if "const" in node:
            return f"`{node['const']}`"
        for key in ("oneOf", "anyOf"):
            if key in node and "type" not in node:
                return " or ".join(dict.fromkeys(kind(n) for n in node[key]))
        if node.get("type") == "array":
            return "list of " + kind(node["items"]) if isinstance(node.get("items"), dict) else "list"
        if "vocabulary:" in node.get("$comment", ""):
            word = node["$comment"].split(":")[1].strip()
            return f"[{word} word](VOCABULARY.md#{word})"
        name = node.get("type", "anything")
        return " or ".join({"string": "text", "boolean": "yes/no", "integer": "whole number"}.get(n, n) for n in ([name] if isinstance(name, str) else name))

    def limits(node):
        out = []
        for key, sign in (("minimum", "≥"), ("exclusiveMinimum", ">"), ("maximum", "≤"), ("exclusiveMaximum", "<")):
            if key in node:
                out.append(f"{sign} {node[key]}")
        return f" ({', '.join(out)})" if out else ""

    def rows(node, before=""):
        for name, item in node["properties"].items():
            must = "yes" if name in node.get("required", []) else ""
            example = item.get("examples", [None])[0]
            shown = f"`{cell(json.dumps(example, ensure_ascii=False))}`" if example is not None else ""
            if len(shown) > 130:
                shown = ""
            yield f"| `{before}{name}` | {must} | {kind(item)}{limits(item)} | {cell(item.get('description') or defs.get(item.get('$ref', '').split('/')[-1], {}).get('description', ''))} | {shown} |"
            inside = item.get("items", item) if isinstance(item.get("items", item), dict) else item
            if "$ref" not in inside:
                for one in objects(inside):
                    if not (before == "" and name == "properties"):
                        yield from rows(one, f"{before}{name}{'[]' if 'items' in item else ''}.")

    out = ["# Every field", "", "Written by `tools/sync.py` from the [schema](../schema/place3d.schema.json): do not edit by hand. The rules that link fields together are in the [specification](SPEC.md).", "",
           "Lengths are in metres, angles in degrees clockwise. `geometry` and `anchor` are positions on Earth; `outline`, `at` and `line` are metres from the anchor of the building, x to its right and z towards its front.", ""]
    for title, names in SECTIONS:
        out += [f"- **{title}**: " + ", ".join(link(n) for n in names)]
    for title, names in SECTIONS:
        out += ["", f"## {title}"]
        for name in names:
            node = tables[name]
            out += ["", f'<a id="{name.lower()}"></a>', "", f"### {TITLES.get(name, name)}", ""]
            if node.get("description"):
                out += [node["description"], ""]
            if node.get("anyOf") and all("required" in n for n in node["anyOf"]):
                out += ["At least one of: " + ", ".join(" + ".join(f"`{r}`" for r in n["required"]) for n in node["anyOf"]) + ".", ""]
            if any("type" in n and n["type"] == "string" for n in node.get("oneOf", [])):
                out += ["Can also be a plain text.", ""]
            out += ["| Field | Required | Value | Meaning | Example |", "|---|---|---|---|---|"]
            for one in objects(node):
                out += rows(one)
    lost = [n for n, d in defs.items() if objects(d) and n not in listed]
    if lost:
        raise SystemExit("Not in any section of FIELDS.md: " + ", ".join(lost))
    return "\n".join(out) + "\n"


def vocabulary(data):
    total = sum(len(g["words"]) for l in data["lists"] for g in l["groups"])
    out = ["# Every word", "", f"Written by `tools/sync.py` from [vocabulary.json](../vocabulary/vocabulary.json): do not edit by hand. {total} words in {len(data['lists'])} lists, in English and French.", "",
           "**The lists are open.** Use the closest word. If none fits, write your own in the same style (`lower_case_with_underscores`): the file stays valid, the checker only says that other tools may not know it. Then [open an issue](CONTRIBUTING.md#add-a-word) so that it joins the list.", "",
           "Search from the command line: `python3 tools/place3d.py words bench`.", "",
           "Neighbour lists are accepted where it makes sense: an object may take a building or area word (a small kiosk, a flower bed), a place may take a building or area word (a castle, a park), a material may take a surface word (grass, asphalt).", "",
           "The last column is the OpenStreetMap tag with the same meaning, when there is one.", ""]
    for one in data["lists"]:
        out.append(f"- [{one['key']}](#{one['key']}): {one['en'][0].lower() + one['en'][1:]} (`{one['field']}`), {sum(len(g['words']) for g in one['groups'])} words")
    for one in data["lists"]:
        out += ["", f"## {one['key']}", "", f"{one['en']}. Field: `{one['field']}`."]
        for group in one["groups"]:
            if len(one["groups"]) > 1:
                out += ["", f"### {one['key']}: {group['en'][0].lower() + group['en'][1:]}"]
            out += ["", "| Word | English | French | OpenStreetMap |", "|---|---|---|---|"]
            for w in group["words"]:
                osm = w.get("osm", "")
                osm = ", ".join(f"`{cell(o)}`" for o in ([osm] if isinstance(osm, str) else osm) if o)
                out.append(f"| `{w['key']}` | {cell(w['en'])} | {cell(w['fr'])} | {osm} |")
    return "\n".join(out) + "\n"


def main():
    made = {"docs/FIELDS.md": fields(json.loads(read("schema/place3d.schema.json"))), "docs/VOCABULARY.md": vocabulary(json.loads(read("vocabulary/vocabulary.json")))}
    for skill in SKILLS:
        for target, source in CARRIED.items():
            made[f"skills/{skill}/{target}"] = read(source)
        for source in REFERENCES.get(skill, ()):
            # inside a skill, a link that leaves the folder becomes an address
            text = re.sub(r"\]\((?!https?:|#|FIELDS\.md|VOCABULARY\.md)(?:\.\./)?([^)#]+)(#[^)]*)?\)", lambda m: f"](https://github.com/labige44/across-places3d/blob/master/{m[1] if '/' in m[1] else 'docs/' + m[1]}{m[2] or ''})", made[source])
            made[f"skills/{skill}/references/{os.path.basename(source)}"] = text if "docs/VOCABULARY.md" in REFERENCES[skill] else text.replace("](VOCABULARY.md", "](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md")
    late = []
    for path, text in made.items():
        full = os.path.join(ROOT, path)
        if os.path.exists(full) and read(path) == text:
            continue
        late.append(path)
        if "--check" not in sys.argv:
            os.makedirs(os.path.dirname(full), exist_ok=True)
            with open(full, "w", encoding="utf-8", newline="\n") as handle:
                handle.write(text)
    print("\n".join(("out of date: " if "--check" in sys.argv else "written: ") + p for p in late) or "Everything is up to date")
    return 1 if late and "--check" in sys.argv else 0


if __name__ == "__main__":
    sys.exit(main())
