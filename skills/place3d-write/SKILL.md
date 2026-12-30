---
name: place3d-write
description: Write or complete a place3d.json file (Across Places 3D) that describes a real place in 3D - its position, buildings, streets, objects, floors, rooms, doors and furniture, and the .glb files to share. Use it when someone wants to describe, share, publish or document a 3D city, building or interior, make their 3D models reusable by others, start a real place from OpenStreetMap, or furnish a described room.
license: MIT
compatibility: Needs Python 3.9 or later. Internet only to start from OpenStreetMap.
metadata:
  version: "0.2"
---

# Write a place3d.json

One JSON file, a GeoJSON `Feature`, named `place3d.json` at the root of the project. It describes a real place and points to its `.glb` files.

## Three rules

1. **Never invent.** No position, size, number, licence or author that you do not know. Leave the field out. If you estimate a size, write `"basis": "estimated"` on the building and tell the user.
2. **The user chooses the licence.** Ask when none is written in the project. Data from OpenStreetMap is `ODbL-1.0`, with "OpenStreetMap contributors" in the credits.
3. **Private places stay private.** Do not describe the inside of a home unless the user confirms that the people who live there agree. No e-mail address, no resident.

## How to work

Run the script from the folder of this skill.

1. **Choose the step.** Card (position and link), shared models, described place, interior. Go only as far as the request.
2. **Start from what exists**: a `place3d.json` already there, the models of the project, or OpenStreetMap:

   ```sh
   python3 scripts/place3d.py from-osm area.osm.json --download --bbox SOUTH,WEST,NORTH,EAST --name "NAME" --repository URL -o place3d.json
   python3 scripts/place3d.py from-osm area.osm.json --building way/123 --name "NAME" --repository URL -o place3d.json
   ```

   Keep the box under one kilometre. Rooms come too, where they were mapped. When you change an existing file, keep the fields you do not know.
3. **Find the words**: `python3 scripts/place3d.py words armchair` (English or French). All of them are in [references/VOCABULARY.md](references/VOCABULARY.md). If nothing fits, write a new word in `lower_case`, and say so.
4. **Look fields up** in [references/FIELDS.md](references/FIELDS.md). Do not write a field that is not there: an unknown field is an error, except `x-…` in `properties`.
5. **Validate, then look**:

   ```sh
   python3 scripts/place3d.py validate place3d.json
   python3 scripts/place3d.py draw place3d.json -o plan.svg
   python3 scripts/place3d.py draw place3d.json --level ID -o level.svg
   ```

   Correct every error. Correct each warning or explain it to the user. Open the plan: a room in the wrong place is seen at once.
6. **Tell the user** what is measured, what is estimated and what is missing.

## The smallest file

```json
{
  "type": "Feature",
  "geometry": { "type": "Point", "coordinates": [2.1744, 41.4036] },
  "properties": {
    "place3d": "0.2",
    "name": "My town in 3D",
    "level": "city",
    "url": "https://example.org"
  }
}
```

## Where mistakes happen

- `geometry` and outdoor `repeat` are `[longitude, latitude]`; `anchor` is `{"lat", "lon"}`.
- Outdoors, an outline repeats its first point at the end. Indoors it does not.
- Indoors, everything is `[x, z]` in metres from the anchor of the building: x to the right, z **down** on a plan with the north at the top.
- `heading` turns a thing, clockwise. `facing` is a compass direction, for doors, stairs and viewpoints.
- The front of an object is +Z: at `heading` 0 it looks down the plan. A chair at the top of a table (smaller z) keeps 0; at the bottom it takes 180.
- `y` of a level is above the anchor; `y` of a thing is above its floor.
- Stairs and lifts go in `circulation` of the building, not in the rooms.
- Every `id` is unique in the whole file.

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

The third number of `repeat` is the heading. Leave 0.9 m to walk between things, and nothing in front of a door.

## Share a model

`.glb`, 1 unit = 1 metre, +Y up, +X east, +Z south, y = 0 on the ground, zero at the `anchor`. `license` is required. A file that cannot be exported again takes `adjust`. No model yet: `python3 scripts/place3d.py build place3d.json --building ID -o models/ID.glb` makes plain volumes.
