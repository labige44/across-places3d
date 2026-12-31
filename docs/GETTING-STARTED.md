# Getting started

You need [Python](https://www.python.org/downloads/) 3.9 or later. Nothing else to install.

```sh
git clone https://github.com/labige44/across-places3d
cd across-places3d
```

**You work with an AI assistant?** Install the [skills](../skills/README.md) and tell it: "describe my project with a place3d.json". It does what follows.

## 1. Put your project on the map: 2 minutes

Copy this into a file named `place3d.json`, at the root of your repository, and change the values.

```json
{
  "type": "Feature",
  "geometry": { "type": "Point", "coordinates": [2.1744, 41.4036] },
  "properties": {
    "place3d": "0.3",
    "name": "My town in 3D",
    "level": "city",
    "url": "https://example.org",
    "license": { "code": "MIT", "models": "CC-BY-4.0" }
  }
}
```

`coordinates` is longitude, then latitude. On most maps, a right click gives latitude first: swap them.

Check it:

```sh
python3 tools/place3d.py validate path/to/place3d.json
```

Then [add your project to the list](CONTRIBUTING.md#add-a-project).

## 2. Share a building: 10 minutes

Export one building as a `.glb`: 1 unit = 1 metre, +Y up, +X east, +Z south, its centre at zero, y = 0 on the ground. Add it to `properties`:

```json
"buildings": [
  {
    "id": "town_hall",
    "name": "Town hall",
    "anchor": { "lat": 41.4036, "lon": 2.1744 },
    "sameAs": { "osm": "way/123456" },
    "model": { "url": "models/town_hall.glb", "license": "CC-BY-4.0", "credits": ["Your name"] }
  }
]
```

`validate` opens the `.glb` and tells you if it is lying down, floating, or measured in centimetres. The file cannot be exported again? See [`adjust`](GUIDE-AUTHORS.md#my-files-do-not-follow-the-rules).

## 3. Start from the map: 1 minute

No model yet? OpenStreetMap already knows the outlines, the streets, the trees and sometimes the rooms.

```sh
python3 tools/place3d.py from-osm square.osm.json --download --bbox 48.6927,6.1818,48.6947,6.1846 --name "Place Stanislas" --repository https://github.com/you/your-project -o place3d.json
python3 tools/place3d.py draw place3d.json -o plan.svg
python3 tools/place3d.py build place3d.json -o place.glb
```

You get a description, a plan and plain volumes in 3D. The box is south, west, north, east; keep it under one kilometre.

You have your own outlines and heights? [`from-geojson`](GUIDE-AUTHORS.md#i-have-a-whole-city-without-a-model-for-each-building) reads them. To put the result in three.js, Godot, Blender, Unity or Unreal, see [loaders](../loaders/README.md).

![Place Stanislas, drawn from its file](../examples/4-square/plan.svg)

## Next

- You make places: [guide for authors](GUIDE-AUTHORS.md)
- You want to use them in a game or a site: [guide for users](GUIDE-USERS.md)
- You want the rules: [specification](SPEC.md)
