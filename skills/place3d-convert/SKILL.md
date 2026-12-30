---
name: place3d-convert
description: Convert to and from place3d.json (Across Places 3D). Use it to turn OpenStreetMap data into a described 3D place, make a .glb of plain volumes or an open floor plan in 3D from outlines and heights, draw a plan as SVG, export buildings and rooms as GeoJSON for a map, or bring a 0.1 file to 0.2.
license: MIT
compatibility: Needs Python 3.9 or later. Internet only to download from OpenStreetMap.
metadata:
  version: "0.3"
---

# Convert a place3d.json

`scripts/place3d.py` is in the folder of this skill: give its full path when you work elsewhere.

| From | To | Command |
|---|---|---|
| OpenStreetMap, a small area | place3d.json | `python3 scripts/place3d.py from-osm data.json --download --bbox S,W,N,E --name NAME --repository URL -o place3d.json` |
| A file already downloaded (Overpass JSON with geometry, or `.osm`) | place3d.json | the same without `--download` |
| One building of it | place3d.json | add `--building way/123` |
| place3d.json | `.glb`, plain volumes | `python3 scripts/place3d.py build FILE -o place.glb` |
| One building | `.glb` ready to share, zero at its anchor | `… build FILE --building ID -o ID.glb` |
| Its inside, walls cut to look in | `.glb` | `… build FILE --building ID --inside --cut 1.4 -o open.glb` |
| One level | `.glb` | `… build FILE --level ID --cut 1.4 -o level.glb` |
| place3d.json | plan, SVG | `… draw FILE -o plan.svg`, with `--level ID` for one level |
| place3d.json | GeoJSON for a map | `… to-geojson FILE --rooms -o map.geojson` |
| 0.1, 0.2 | 0.3 | `… upgrade FILE -o FILE` |

## After a conversion

1. Validate: `python3 scripts/place3d.py validate FILE`.
2. Look at the plan or at the model. If you cannot open images, compare the sizes given by `read` with the real ones, and ask the user to look.
3. Tell the user **what was lost or estimated**:
   - from OpenStreetMap: a height missing there is worked out from the number of floors, or left out; heights of floors are estimated (`--level-height`); rooms exist only where someone mapped them;
   - to `.glb`: volumes without windows or textures. Things are simple boxes, `text` is not drawn, and the `.glb` of one level leaves the outdoors out;
   - to GeoJSON: outlines and main facts, not the furniture.

## Licence

OpenStreetMap data is `ODbL-1.0`. `from-osm` writes it with the credit: keep both. `build` writes the credit inside the `.glb` (`asset.copyright`) and `draw` under the plan: show it where people see the model too.

Be kind to the public server: one small area at a time, and keep the downloaded file to try again without asking for it twice.

## Another format

- **IFC, CityGML, 3D Tiles, SketchUp**: this script does not read them. Export `.glb` from their own program and describe it, or link the original in `downloads`.
- **A GeoJSON of buildings**: write a short program that makes one `building` per outline, with `anchor` at its centre. Copy only what the source says, then validate.
