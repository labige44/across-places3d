# Guide for authors

🇫🇷 [En français](fr/GUIDE-AUTEURS.md)

You rebuilt a real place in 3D and want others to find it, reuse it and name you. Read [getting started](GETTING-STARTED.md) first.

## What do I gain?

- Your project has its point on the map of Across Places 3D, with your link.
- People who reuse your building carry your name with it: the credits are in the file.
- You can take what others made next to your place, instead of modelling it.

You keep all your rights, and you decide building by building what is shared.

## Choose a licence

| You want | Write |
|---|---|
| To be named, and nothing else | `CC-BY-4.0` |
| To let everyone do anything | `CC0-1.0` |
| Improvements to stay open | `CC-BY-SA-4.0` |
| No commercial use | `CC-BY-NC-4.0`: many projects will not be able to use it |
| To show, not to share | leave out `model`: the building is listed, not offered |

**Did you use someone else's data?** It decides with you. Outlines or heights taken from OpenStreetMap are under `ODbL-1.0`, with "OpenStreetMap contributors" in the credits. A model bought or downloaded somewhere can only be shared if its own licence says so. Anything drawn from Google Maps, Google Earth or Street View cannot be shared here.

**Several sources?** Write them all: `CC-BY-4.0 AND ODbL-1.0`. Name each one in `credits`, with its own licence.

**No 3D file, only outlines and heights?** Share that data: put its address in [`downloads`](SPEC.md#11-licences-credits-and-reuse), and others can raise the same buildings.

**And the architect?** Your licence covers your 3D file. The look of a recent building, or of a statue, may belong to the person who designed it. Say what you know:

```json
"design": { "by": [{ "name": "Paul Abadie", "died": 1884 }], "rights": "unknown", "note": "Others finished it: nobody looked into their rights." }
```

`free`, `protected` or `unknown`. What one may show depends on the country: [Wikimedia Commons keeps a list](https://commons.wikimedia.org/wiki/Commons:Freedom_of_panorama). This is not legal advice; when in doubt, ask.

## Export a building

1. Alone, without the ground or the neighbours.
2. Centre of the building at zero, y = 0 on the ground.
3. North at -Z. In Blender, north is +Y: the glTF export with "+Y Up" does the rest.
4. In metres, with scale and rotation applied.
5. As `.glb`, images inside.
6. Walls that go down 2 to 6 m below zero, so that it fits on [a slope](SLOPES.md#5-export-a-building-for-a-slope).

Then give its `anchor`: the point on Earth where the zero of the file stands. Take it from the map, seven decimals.

Compression is welcome (Draco, Meshopt, KTX2): write the extensions in `requires`.

`validate` compares the file and what you wrote:

```sh
python3 tools/places3d.py validate places3d.json
```

### My files do not follow the rules

Do not export everything again: say how to put them right. [Example 3](../examples/3-shared-models/places3d.json) does it for seven buildings of Barcelona.

- Everything is in centimetres: `"adjust": { "scale": 0.01 }`
- The building is turned: `"adjust": { "heading": 45 }` turns it by 45° clockwise seen from above
- It floats 3 m too high: `"adjust": { "offset": [0, -3, 0] }`
- All your buildings are in one file: `"node": "TownHall"` takes one of them, where its parent nodes put it
- Your files keep the zero of the whole scene: `"origin": "place"`, and give `origin` to the place

## I have a whole city, without a model for each building

Outlines and heights are enough. If you have them as GeoJSON, in longitude and latitude, one command describes the city:

```sh
python3 tools/places3d.py from-geojson buildings.geojson --name "My city" --height height_m --floors floors --title name --license "CC-BY-4.0 AND ODbL-1.0" --credit "City of Example, OpenStreetMap contributors" -o places3d.json
```

`--height`, `--floors` and `--title` are the names of the properties in your file. Then say what is measured and what is drawn, with `measured` and `illustrated`. Anyone can turn the result into volumes with `build`, or open it on a map with `to-geojson`.

## Say which building it is

Two projects must be able to find out that they made the same one. Give at least one public number:

- **OpenStreetMap**: click the building on [openstreetmap.org](https://www.openstreetmap.org) with "Query features": `"osm": "way/123456"`
- **Wikidata**: for a known building: `"wikidata": "Q48435"`
- **A national number**: 20 registers are [listed](../sources/registers.csv)

The details are in [building numbers](BUILDING-NUMBERS.md).

## Describe more than a file

A 3D file shows a door. It does not say that it is a door. Describing is what lets another world open it, a car stop at the stop sign, or a program draw a plan.

**Outdoors first**: `ways`, `areas`, `objects`. Start from OpenStreetMap with `from-osm`, then correct. [In which order](OUTDOORS.md), [the roads](ROADS.md).

**Indoors, if people can go in**: work level by level, on a plan with the north at the top, in metres from the anchor.

1. The levels: `index` and `y`.
2. The rooms: walk around the inside of the walls and note `[x, z]`.
3. The doors, with the two rooms each one links.
4. The stairs, with every level they serve.
5. The furniture: describe one chair, repeat it with `repeat`.

Draw it as you go: a mistake is seen at once.

```sh
python3 tools/places3d.py draw places3d.json -o plan.svg                      # the whole place, with sizes
python3 tools/places3d.py draw places3d.json --level ground -o ground.svg     # one level
python3 tools/places3d.py measure places3d.json -o measures.md                # every size in a table
```

![Trafalgar Square, drawn from its file](../examples/10-london-trafalgar/plan.svg)

**Which word?** Ask, in English or in French:

```sh
python3 tools/places3d.py words armchair
```

**What if I do not know a size?** Leave it out, or write your estimate with `"basis": "estimated"`. An estimate is useful; an estimate that looks measured is not.

**Did you make up the windows or the colours?** Nobody minds, if you say so: `"measured": ["outline", "height"], "illustrated": ["windows", "colors"]`. Write it once on the place if it is true of all your buildings.

## Before you publish

- [ ] `validate` finds no error, and you have read its warnings
- [ ] Every model has its licence and its credits, and every source has its own licence
- [ ] The plan looks like the real place, and its sizes are credible
- [ ] The street looks right at eye height, next to a photo
- [ ] No home, no person, no e-mail address
- [ ] The addresses still work once the file is online

## Keep it alive

Do not rename an `id`: others point to it. **A better model is a new version, not another file under the same name**: `add` checks it, numbers it and keeps the old one, and those who took yours can see that there is a new one. [How to](IMPROVE.md). When someone improves your building, they write `derivedFrom`: you can take their version back.

## Check it by itself

In a GitHub Action, on every change:

```yaml
- uses: actions/checkout@v4
- run: curl -sfLO https://raw.githubusercontent.com/labige44/across-places3d/master/skills/places3d-validate/scripts/places3d.py --create-dirs --output-dir .places3d/scripts
- run: for f in places3d.schema.json vocabulary.json registers.csv roads.json; do curl -sfLO "https://raw.githubusercontent.com/labige44/across-places3d/master/skills/places3d-validate/assets/$f" --create-dirs --output-dir .places3d/assets; done
- run: python3 .places3d/scripts/places3d.py validate places3d.json
```
