#!/usr/bin/env python3
"""Writes everything that is made from something else. Run it after changing the schema, the words, the registers or the tool.

  python3 tools/sync.py           docs/FIELDS.md, docs/VOCABULARY.md, docs/COUNTRIES.md, docs/fr/PAYS.md, the table of
                                  classes in docs/ROADS.md and docs/fr/ROUTES.md, and the files each skill carries
  python3 tools/sync.py --check   change nothing, fail when something is out of date
"""
import json
import os
import posixpath
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from places3d import merged  # noqa: E402
SKILLS = ("places3d-read", "places3d-write", "places3d-roads", "places3d-measure", "places3d-validate", "places3d-convert", "places3d-improve")
CARRIED = {
    "scripts/places3d.py": "tools/places3d.py",
    "assets/places3d.schema.json": "schema/places3d.schema.json",
    "assets/versions.json": "schema/versions.json",
    "assets/changes.json": "schema/next/changes.json",
    "assets/vocabulary.json": "vocabulary/vocabulary.json",
    "assets/registers.csv": "sources/registers.csv",
    "assets/roads.json": "rules/roads.json",
}
ALSO = {"places3d-roads": {"assets/traffic.js": "loaders/three/traffic.js"}}
REFERENCES = {"places3d-write": ("docs/FIELDS.md", "docs/VOCABULARY.md"), "places3d-read": ("docs/FIELDS.md",), "places3d-validate": ("docs/FIELDS.md",), "places3d-roads": ("docs/COUNTRIES.md",), "places3d-improve": ("docs/FIELDS.md",)}
SECTIONS = [
    ("The place", ["file", "place", "anchor", "sameAs", "registerNumber", "credit", "source", "image"]),
    ("3D files", ["model", "quality", "version", "contract", "variant", "download"]),
    ("Roads", ["way", "traffic", "control", "restriction"]),
    ("Ground", ["terrain", "footing", "area", "trees"]),
    ("Buildings", ["building", "design", "roof", "facade", "buildingPart", "entrance"]),
    ("Inside", ["level", "room", "wall", "opening", "circulation"]),
    ("Things and materials", ["object", "material"]),
    ("Visiting and mood", ["viewpoint", "route", "ambience", "sound"]),
    ("Reuse and other places", ["reuse", "gateway"]),
]
TITLES = {"footing": "ground (how a thing stands)", "design": "design (who drew the real thing)", "gateway": "gateways", "quality": "qualities (of a model)", "version": "versions (of a model)", "contract": "contract (what never changes)", "file": "The file", "place": "properties (the place)", "buildingPart": "parts of a building", "registerNumber": "number in a register", "reuse": "uses", "sameAs": "sameAs"}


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

    out = ["# Every field", "", "Written by `tools/sync.py` from the [schema](../schema/places3d.schema.json): do not edit by hand. The rules that link fields together are in the [specification](SPEC.md).", "",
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
           "Search from the command line: `python3 tools/places3d.py words bench`.", "",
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


def classes(rules, fr):
    """The table of the classes of roads, written inside docs/ROADS.md and docs/fr/ROUTES.md."""
    if fr:
        out = ["| | `class` | | OpenStreetMap | Voies par sens | Largeur d'une voie |", "|---|---|---|---|---|---|"]
    else:
        out = ["| | `class` | | OpenStreetMap | Lanes each way | Width of a lane |", "|---|---|---|---|---|---|"]
    for one in rules["classes"]:
        tags = ", ".join(f"`{tag}`" for tag in one["osm"] if not tag.endswith("_link"))
        wide = one["laneWidth"]
        width = f"{wide:g} m".replace(".", ",") if fr else f"{wide:g} m ({wide / 0.3048:.0f} ft)"
        out.append(f"| {one['rank']} | `{one['key']}` | {one['fr' if fr else 'en']} | {tags} | {one['lanesEachWay']} | {width} |")
    return "\n".join(out)


def countries(rules, fr):
    say = (lambda en, french: french) if fr else (lambda en, french: en)
    known, names = rules["countries"], rules["names"]
    name = lambda code: known[code]["fr" if fr else "en"] if code in known else names[code][1 if fr else 0]
    plain = lambda text: text.translate(str.maketrans("ÉÎÈ", "EIE"))
    order = lambda codes: sorted(codes, key=lambda c: plain(name(c)))
    listed = lambda codes: ", ".join(f"{name(c)} (`{c}`)" for c in order(codes))
    first = {"right": say("who comes from the right", "priorité à droite"), "none": say("nobody", "personne"), "same_time": say("who arrives first", "le premier arrivé"), None: say("not checked", "non vérifié")}
    out = ["# " + say("Countries", "Les pays"), "", say("🇫🇷 [En français](fr/PAYS.md)", "🇬🇧 [In English](../COUNTRIES.md)"), "",
           say(f"On which side one drives, in which unit, how fast. Written by `tools/sync.py` from [rules/roads.json](../rules/roads.json), {rules['updated']}: do not edit by hand.",
               f"De quel côté on roule, dans quelle unité, à quelle vitesse. Écrit par `tools/sync.py` à partir de [rules/roads.json](../../rules/roads.json), {rules['updated']} : ne pas modifier à la main."), "",
           say("**The sign always wins.** These are the limits where no sign says otherwise. For a map, a 3D world or a game, not to drive by: laws change, and each country has its exceptions.",
               "**Le panneau gagne toujours.** Voici les limites quand aucun panneau ne dit autre chose. Pour une carte, un monde en 3D ou un jeu, pas pour conduire : les lois changent, et chaque pays a ses exceptions."), "",
           "## " + say("Limits", "Les limites"), "",
           say("In km/h, in mph for Great Britain and the United States. A dash: no single number, read the note. \"Who goes first\": at a junction with no light and no sign.",
               "En km/h, en mph pour la Grande-Bretagne et les États-Unis. Un tiret : pas de nombre unique, lire la note. « Qui passe » : à un carrefour sans feu ni panneau."), "",
           say("| Country | Side | In town | Outside | Expressway | Motorway | Shared street | Who goes first | Note |", "| Pays | Côté | En ville | Hors agglomération | Voie rapide | Autoroute | Zone de rencontre | Qui passe | Note |"), "|---|---|---|---|---|---|---|---|---|"]
    for code in order(known):
        one = known[code]
        speeds = [("–" if one[k] is None else f"{one[k]} mph" if code in rules["mph"] else str(one[k])) for k in ("urban", "rural", "express", "motorway", "living")]
        side = rules["sides"]["left" if code in rules["left"] else "right"]["fr" if fr else "en"]
        out.append(f"| {name(code)} `{code}` | {side} | " + " | ".join(speeds) + f" | {first[one['unsigned']]} | {cell(one['noteFr' if fr else 'note'])} |")
    unread = say("not checked", "non vérifié")
    words = {"white": say("white", "blanche"), "yellow": say("yellow", "jaune"), "solid": say("solid", "continue"), "double": say("double, solid", "double continue"),
             "broken": say("broken", "discontinue"), None: say("shape not checked", "forme non vérifiée")}

    def metres(value):
        return f"{value:g}".replace(".", "," if fr else ".")

    def pair(lengths):
        return " / ".join(metres(v) for v in lengths)

    def line(one):
        return f"{words[one['color']]}, {words[one['kind']]}" if one else unread

    def lengths(one, key, unit):
        if not one[key]:
            return unread
        found = [pair(one[key])]
        if key + "Fast" in one:
            found.append(pair(one[key + "Fast"]) + say(" over ", " au-dessus de ") + f"{one['fastOver']} {unit}")
        if key + "Express" in one:
            found.append(pair(one[key + "Express"]) + say(" on fast roads for motor vehicles only", " sur voie rapide réservée aux véhicules à moteur"))
        return "; ".join(found) if not fr else " ; ".join(found)

    out += ["", "## " + say("Lines on the ground", "Les lignes au sol"), "",
            say("Mark / gap, in metres. \"Not checked\": we have not read the official text, so we give no number. Our drawings then take 3 / 5 m in white: our choice, not a standard.",
                "Trait / vide, en mètres. « Non vérifié » : nous n'avons pas lu le texte officiel, alors nous ne donnons pas de nombre. Nos dessins prennent alors 3 / 5 m en blanc : c'est notre choix, pas une norme."), "",
            say("| Country | Middle line | Mark / gap | Between lanes | Do not cross | No stopping | No parking | Read in |", "| Pays | Ligne du milieu | Trait / vide | Entre les voies | À ne pas franchir | Arrêt interdit | Stationnement interdit | Lu dans |"), "|---|---|---|---|---|---|---|---|"]
    painted = rules["lines"]["countries"]
    for code in order(painted):
        one, unit = painted[code], "mph" if code in rules["mph"] else "km/h"
        out.append(f"| {name(code)} `{code}` | {words[one['color']]} | {lengths(one, 'broken', unit)} | {lengths(one, 'lane', unit)} | {line(one['noCrossing'])} | {line(one['noStopping'])} | {line(one['noParking'])} | " + ", ".join(f"[{f['name']}]({f['url']})" for f in one["from"]) + " |")
    us, gb = painted["US"], painted["GB"]
    out += ["",
            say(f"- **United States**: from four lanes on, the middle line is a double one. Lengths are advised, not required. The stop line is {us['stop']['width'][0]:g} to {us['stop']['width'][1]:g} m wide, at least {us['stop']['beforeCrossing']:g} m before the crossing. The give way line is a row of white triangles. The colour of the kerb is set by each town.",
                f"- **États-Unis** : à partir de quatre voies, la ligne du milieu est double. Les longueurs sont conseillées, pas obligatoires. La ligne d'arrêt fait {metres(us['stop']['width'][0])} à {metres(us['stop']['width'][1])} m de large, au moins {metres(us['stop']['beforeCrossing'])} m avant le passage piéton. La ligne « cédez le passage » est une rangée de triangles blancs. La couleur du bord du trottoir dépend de chaque ville."),
            say(f"- **Great Britain**: near a danger or a junction the marks get longer, {pair(gb['danger'])}, or {pair(gb['dangerFast'])} over {gb['fastOver']} mph. No middle line on a road under {gb['noneUnder']:g} m. A single yellow line forbids parking at the hours on the sign, a double one at any time.",
                f"- **Grande-Bretagne** : près d'un danger ou d'un carrefour, les traits s'allongent, {pair(gb['danger'])}, ou {pair(gb['dangerFast'])} au-dessus de {gb['fastOver']} mph. Pas de ligne au milieu sous {metres(gb['noneUnder'])} m de large. Une ligne jaune simple interdit de se garer aux heures du panneau, une double à toute heure."),
            say("- **France**: the site of the law refuses programs. We only read extracts of these two texts, in a search engine. To be confirmed by someone who opens them.",
                "- **France** : le site de la loi refuse les programmes. Nous n'avons lu que des extraits de ces deux textes, dans un moteur de recherche. À confirmer par quelqu'un qui les ouvre."),
            say("- **Germany**: yellow lines are for road works, and win over the white ones.", "- **Allemagne** : les lignes jaunes sont pour les travaux, et l'emportent sur les blanches."),
            say("- **Japan**: a yellow line may be for one direction only, beside a white one. From four lanes on, without an island in the middle, the middle line is a double white one. The lengths are those of 1974, the latest standard we found; it does not cover national expressways.", "- **Japon** : la ligne jaune peut ne valoir que pour un seul sens, à côté d'une blanche. À partir de quatre voies, sans îlot au milieu, la ligne du milieu est une double blanche. Les longueurs datent de 1974, la norme la plus récente que nous ayons trouvée ; elle ne couvre pas les autoroutes nationales.")]
    out += ["", "## " + say("Where one drives on the left", "Où l'on roule à gauche"), "",
            say(f"{len(rules['left'])} countries and territories. Everywhere else, on the right.", f"{len(rules['left'])} pays et territoires. Partout ailleurs, à droite."), "", listed(rules["left"]) + ".", "",
            say("Not sure, so the tool asks you: ", "Pas sûr, alors l'outil vous le demande : ") + listed(rules["unsure"]) + ".", "",
            "## " + say("Where signs are in miles per hour", "Où les panneaux sont en miles par heure"), "",
            say(f"{len(rules['mph'])} countries and territories: ", f"{len(rules['mph'])} pays et territoires : ") + listed(rules["mph"]) + ".", "", "1 mph = 1.609344 km/h." if not fr else "1 mph = 1,609344 km/h.", "",
            "## Sources", ""]
    out += [f"- [{one['name']}]({one['url']})" for one in rules["sources"]]
    out += ["", say("Your country is missing, or a number is wrong? [Tell us](CONTRIBUTING.md#add-or-correct-a-country), with the official page that says it.", "Votre pays manque, ou un nombre est faux ? [Dites-le-nous](CONTRIBUER.md#ajouter-ou-corriger-un-pays), avec la page officielle qui le dit.")]
    return "\n".join(out) + "\n"


def main():
    rules = json.loads(read("rules/roads.json"))
    made = {"docs/FIELDS.md": fields(json.loads(read("schema/places3d.schema.json"))), "docs/VOCABULARY.md": vocabulary(json.loads(read("vocabulary/vocabulary.json"))),
            "docs/COUNTRIES.md": countries(rules, False), "docs/fr/PAYS.md": countries(rules, True)}
    made["schema/next/places3d.schema.json"] = json.dumps(merged(json.loads(read("schema/places3d.schema.json")), json.loads(read("schema/next/changes.json"))), ensure_ascii=False, indent=1) + "\n"
    for path, fr in (("docs/ROADS.md", False), ("docs/fr/ROUTES.md", True)):
        made[path] = re.sub(r"(<!-- classes:\w+ -->\n).*?(<!-- /classes -->)", lambda m: m[1] + classes(rules, fr) + "\n" + m[2], read(path), flags=re.S)
    for skill in SKILLS:
        for target, source in {**CARRIED, **ALSO.get(skill, {})}.items():
            made[f"skills/{skill}/{target}"] = read(source)
        for source in REFERENCES.get(skill, ()):
            # inside a skill, a link that leaves the folder becomes an address
            text = re.sub(r"\]\((?!https?:|#|FIELDS\.md|VOCABULARY\.md)([^)#]+)(#[^)]*)?\)", lambda m: f"](https://github.com/labige44/across-places3d/blob/master/{posixpath.normpath(posixpath.join('docs', m[1]))}{m[2] or ''})", made[source])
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
