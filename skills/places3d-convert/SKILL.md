---
name: places3d-convert
description: Convert to and from places3d.json (Across Places 3D). Use it to turn OpenStreetMap data into a described 3D place, describe a city from a GeoJSON of outlines and heights, put all the shared models of a place in one .glb for Blender, Godot, Unity, Unreal or three.js, make a .glb of plain volumes or an open floor plan in 3D from outlines and heights, turn its roads into lanes for a game, draw a plan as SVG in metres or feet, export buildings and rooms as GeoJSON for a map, prepare the blocking (previs) of a film or a video shot in a real street, or bring an older file to the current version.
license: MIT
compatibility: Needs Python 3.9 or later. Internet only to download from OpenStreetMap.
metadata:
  version: "0.8"
---

# Convert a places3d.json

`scripts/places3d.py` is in the folder of this skill: give its full path when you work elsewhere.

| From | To | Command |
|---|---|---|
| OpenStreetMap, a small area | places3d.json | `python3 scripts/places3d.py from-osm data.json --download --bbox S,W,N,E --country FR --built-up yes --name NAME --repository URL -o places3d.json` |
| A file already downloaded (Overpass JSON with geometry, or `.osm`) | places3d.json | the same without `--download` |
| One building of it | places3d.json | add `--building way/123` |
| GeoJSON of outlines, WGS84 | places3d.json | `python3 scripts/places3d.py from-geojson map.geojson --name NAME --height PROPERTY --floors PROPERTY --license LICENCE --credit WHO -o places3d.json` |
| places3d.json | one `.glb`, every model in place, for any engine | `… assemble FILE -o all.glb`, with `--models FOLDER` when the models are online, `--ground` for the streets and trees, `--quality light` for a phone |
| places3d.json | list of positions in metres, for a loader | `… placements FILE -o list.json` |
| places3d.json | the same with its real slope | `… terrain FILE --download ign` (France) or `world`, then `--terrain` on `assemble`, `build` or `placements` |
| places3d.json | `.glb`, plain volumes | `python3 scripts/places3d.py build FILE -o place.glb`, with `--cars` to see which side one drives on |
| places3d.json | `roads.json`, lanes and stops in metres for a game | `… roads FILE -o roads.json` |
| places3d.json | tables of sizes | `… measure FILE -o measures.md`, with `--lang fr` for metres in French |
| One building | `.glb` ready to share, zero at its anchor | `… build FILE --building ID -o ID.glb` |
| Its inside, walls cut to look in | `.glb` | `… build FILE --building ID --inside --cut 1.4 -o open.glb` |
| One level | `.glb` | `… build FILE --level ID --cut 1.4 -o level.glb` |
| places3d.json | plan with sizes, SVG | `… draw FILE -o plan.svg`, with `--level ID` for one level, `--lang fr` for metres in French |
| places3d.json | GeoJSON for a map | `… to-geojson FILE --rooms -o map.geojson` |
| 0.1 to 0.7, or a `place3d.json` without the S | 0.8 | `… upgrade FILE -o places3d.json` |
| 0.8 | the working version, only if the user asks to try it | `… upgrade FILE --next -o places3d.next.json`, beside `places3d.json` |

## After a conversion

1. Validate: `python3 scripts/places3d.py validate FILE`.
2. Look at the plan or at the model. If you cannot open images, compare the sizes given by `read` with the real ones, and ask the user to look.
3. Tell the user **what was lost or estimated**:
   - from OpenStreetMap: a height missing there is worked out from the number of floors, or left out; heights of floors are estimated (`--level-height`); rooms exist only where someone mapped them. The number of lanes and the speed limits that nobody mapped are the usual ones, and the direction of a stop can be worked out;
   - to `.glb`: volumes without windows or textures. A building without a height is drawn paler, at the usual height of its neighbours. Things are simple boxes, `text` is not drawn, and the `.glb` of one level leaves the outdoors out;
   - from GeoJSON: what is measured and what is made up. Ask the user, then write `measured` and `illustrated`;
   - to one `.glb`: what the program lists as left out (no licence, online, Draco, KTX2), and the buildings raised as plain volumes for want of a model;
   - with a slope: the ground is known every 5 m, less often outside France. A retaining wall becomes a bank;
   - to GeoJSON: outlines and main facts, not the furniture.

## Licence

OpenStreetMap data is `ODbL-1.0`. `from-osm` writes it with the credit: keep both. `build` writes the credit inside the `.glb` (`asset.copyright`) and `draw` under the plan: show it where people see the model too.

Be kind to the public server: one small area at a time, and keep the downloaded file to try again without asking for it twice.

## Another format

- **IFC, CityGML, 3D Tiles, SketchUp**: this script does not read them. Export `.glb` from their own program and describe it, or link the original in `downloads`.
- **Several `.glb` in several folders, a licence to check before you share the result**: `assemble` prints what each licence asks. Read it to the user.
