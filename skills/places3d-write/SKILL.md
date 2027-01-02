---
name: places3d-write
description: Write or complete a places3d.json file (Across Places 3D) that describes a real place in 3D - its streets, ground, buildings, trees and street furniture, then if needed its floors, rooms and doors, and the .glb files to share. Use it when someone wants to rebuild, describe, share, publish or document a real street, square, district, building or interior, make their 3D models reusable by others, start a real place from OpenStreetMap, or furnish a described room.
license: MIT
compatibility: Needs Python 3.9 or later. Internet only to start from OpenStreetMap.
metadata:
  version: "0.8"
---

# Write a places3d.json

One JSON file, a GeoJSON `Feature`, named `places3d.json` at the root of the project. It describes a real place and points to its `.glb` files.

## Three rules

1. **Never invent.** No position, size, number, licence or author that you do not know. Leave the field out. If you estimate a size, write `"basis": "estimated"` on the building and tell the user. Say what is known and what is made up with `measured` and `illustrated`; put a word there only if the project or the user says it.
   **Designing is different.** When the user asks you to furnish or imagine, you choose places and sizes: that is the work. Say in `description` that the furniture is a design, not a survey, and do not touch what was measured.
2. **The user chooses the licence.** Ask when none is written in the project. Data from OpenStreetMap is `ODbL-1.0`, with "OpenStreetMap contributors" in the credits. Several sources: `CC-BY-4.0 AND ODbL-1.0`. No 3D file but open data (GeoJSON): link it in `downloads`.
3. **Private places stay private.** Do not describe the inside of a home unless the user confirms that the people who live there agree. No e-mail address, no resident.

## How to work

`scripts/places3d.py` is in the folder of this skill: give its full path when you work elsewhere.

1. **Choose the step.** Card (position and link), shared models, described place, interior. Go only as far as the request. For a described place, **the outdoors comes first**, in this order: country and frame, roads, ground, buildings, trees and lamps, models of the landmarks. Do the inside only when the user asks for it.
2. **Start from what exists**: a `places3d.json` already there, the models of the project, or OpenStreetMap:

   ```sh
   python3 scripts/places3d.py from-osm area.osm.json --download --bbox SOUTH,WEST,NORTH,EAST --country FR --built-up yes --name "NAME" --repository URL -o places3d.json
   python3 scripts/places3d.py from-osm area.osm.json --building way/123 --name "NAME" --repository URL -o places3d.json
   ```

   Keep the box under one kilometre. `--country` gives the side of the road and the units, `--built-up` the usual speed limit: ask when you do not know. Rooms come too, where they were mapped. When you change an existing file, keep the fields you do not know.
3. **Find the words**: `python3 scripts/places3d.py words armchair` (English or French). All of them are in [references/VOCABULARY.md](references/VOCABULARY.md). If nothing fits, write a new word in `lower_case`, and say so.
4. **Look fields up** in [references/FIELDS.md](references/FIELDS.md). Do not write a field that is not there: an unknown field is an error, except `x-…` in `properties`.
5. **Validate, then look**:

   ```sh
   python3 scripts/places3d.py validate places3d.json
   python3 scripts/places3d.py draw places3d.json -o plan.svg
   python3 scripts/places3d.py draw places3d.json --level ID -o level.svg
   ```

   Correct every error. Correct each warning or explain it to the user. Open the plan: a room in the wrong place is seen at once. The names of things show when you point at them, and are in the `<title>` tags of the SVG. In 3D: `python3 scripts/places3d.py build places3d.json --cars -o place.glb`, seen from eye height, 1.6 m, and next to a photo when there is one. With the walls cut: `build places3d.json --inside --cut 1.2 -o open.glb`. Things are boxes, and `text` is not drawn.
6. **Tell the user** what is measured, what is estimated and what is missing.

## The smallest file

```json
{
  "type": "Feature",
  "geometry": { "type": "Point", "coordinates": [2.1744, 41.4036] },
  "properties": {
    "places3d": "0.8",
    "name": "My town in 3D",
    "level": "city",
    "url": "https://example.org"
  }
}
```

## A street

```json
"country": "FR",
"traffic": { "builtUp": true },
"ways": [{
  "id": "rue_haute", "kind": "street", "name": "Rue Haute", "class": "local", "width": 6, "lanes": 2,
  "sidewalk": { "left": 1.8, "right": 1.8 },
  "geometry": { "type": "LineString", "coordinates": [[6.1830, 48.6931], [6.1838, 48.6936]] },
  "controls": [{ "kind": "stop", "anchor": { "lat": 48.69355, "lon": 6.18372 }, "direction": "forward" }]
}]
```

Roads that meet share a point. `width` goes from kerb to kerb. `maxspeed` is in km/h everywhere. For lanes, roundabouts and traffic, use the skill places3d-roads; for plans with sizes, places3d-measure.

**A photo of the place** goes in `image`, with its `url`, `license`, `credit` and `alt`. Take it from the user or from Wikimedia Commons, and check its licence on its own page. Never from Google.

## A slope

A place that climbs needs its ground. Get it once the outline is written, then build with `--terrain`:

```sh
python3 scripts/places3d.py terrain places3d.json --download ign     # France. Elsewhere: --download world
python3 scripts/places3d.py terrain places3d.json                    # altitudes, gaps, steepest streets
python3 scripts/places3d.py build places3d.json --terrain -o place.glb
```

- The height of a thing is that of the ground at its `anchor`. Do not write altitudes by hand.
- Nearly every building needs nothing. `"ground": {"fit": "level"}` only when the real one stands on a platform, `{"fit": "over"}` for a bridge, with `anchor.altitude` for its deck.
- `ground.depth` is a fact about the `.glb`: measure it, never guess.

## A station, an airport, a port

Only in the working version, 0.9-next: write it in `places3d.next.json` and keep a `places3d.json` beside it. Take a draft with `from-osm … --next`.

- On the platform (an area of kind `platform`) or the stop (an object): `"quay": { "type": "railPlatform", "number": "6", "height": 0.38, "length": 192, "along": ["track_6"] }`. The words are those of NeTEx, the European standard; use them in every country. `height` is above the rail, above the ground for a bus.
- On a track: `gauge` in metres (1.435) and `trackNumber`.
- Official numbers in `sameAs.national`: `INT-IFOPT` for a platform, `INT-UIC` for a station, `INT-IATA` or `INT-ICAO` for an airport, `INT-UNLOCODE` for a port. The number of a station goes on its gateway; on its building, add `"relation": "part"`.
- Two sources of the same station: join them by this number, never by distance.
- **Never guess a height.** Look for the railway company's open data; if it says nothing, leave `height` out.

## Decor, architects, doors

- **`"decor": true`** on what you add to fill the scene and that nobody saw there. Never with `sameAs`. When unsure whether a thing is real, it is decor or it is left out.
- **`design`** on a building or a statue: who drew it, year of death, `rights`. Write `free` only if every author died more than 70 years ago and you found it in a source; otherwise `unknown`. Give no legal advice: say that it depends on the country.
- **`gateways`**: real stations, ports, airports, roads that go on. `to` is the address of another `places3d.json`, `#`, and the id of its gateway. Never invent one: check with `gateways FILE`.

## Where mistakes happen

- `geometry` and outdoor `repeat` are `[longitude, latitude]`; `anchor` is `{"lat", "lon"}`.
- Outdoors, an outline repeats its first point at the end. Indoors it does not.
- Indoors, everything is `[x, z]` in metres from the anchor of the building: x to the right, z **down** on a plan with the north at the top.
- `heading` turns a thing, clockwise. `facing` is a compass direction, for doors, stairs and viewpoints.
- The front of an object is +Z: at `heading` 0 it looks down the plan. A chair at the top of a table (smaller z) keeps 0; at the bottom it takes 180.
- `y` of a level is above the anchor; `y` of a thing is above its floor.
- Stairs and lifts go in `circulation` of the building, not in the rooms.
- Every `id` is unique in the whole file.
- Things outdoors go in `properties.objects`, with an `anchor`. From metres to degrees, around the anchor of the building: `lat = lat0 - z / 111200`, `lon = lon0 + x / (111320 * cos(lat0))`. Plans and `.glb` of one level do not show them.
- A building without `geometry` is only a dot on the plan of the place: give it its outline.

## A room with furniture

```json
"levels": [{
  "id": "ground", "index": 0, "y": 0, "height": 3,
  "rooms": [{ "id": "cafe", "kind": "cafe", "outline": [[-5, -4], [5, -4], [5, 4], [-5, 4]] }],
  "openings": [{ "kind": "door", "at": [0, 4], "width": 1.2, "height": 2.2, "between": ["cafe", "outside"] }],
  "objects": [
    { "id": "table", "object": "table", "room": "cafe", "repeat": [[-3, 0], [0, 0], [3, 0]], "size": [0.8, 0.75, 0.8] },
    { "id": "chair", "object": "chair", "room": "cafe", "repeat": [[-3, -0.7], [-3, 0.7, 180], [0, -0.7], [0, 0.7, 180]], "size": [0.45, 0.9, 0.5] }
  ]
}]
```

Usual sizes, width x height x depth in metres: chair 0.45 x 0.9 x 0.5, bar stool 0.4 x 0.75 x 0.4, table for two 0.7 x 0.75 x 0.7, for four 1.2 x 0.75 x 0.8, counter 1.1 high and 0.6 deep, double bed 1.6 x 0.5 x 2, sofa 2 x 0.8 x 0.9, bench 1.5 x 0.45 x 0.5. Always write `size`: without it, a small box is drawn.

The third number of `repeat` is the heading. Leave 0.9 m to walk between things, and nothing in front of a door.

## Share a model

`.glb`, 1 unit = 1 metre, +Y up, +X east, +Z south, y = 0 on the ground, zero at the `anchor`. `license` is required. A file that cannot be exported again takes `adjust`. No model yet: `python3 scripts/places3d.py build places3d.json --building ID -o models/ID.glb` makes plain volumes. That is version 1: `add FILE ID --model FILE.glb --changed shape` brings the next ones, under the same id.
