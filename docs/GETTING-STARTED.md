# Getting started

🇫🇷 [En français](fr/DEMARRER.md)

You need [Python](https://www.python.org/downloads/) 3.9 or later. Nothing else to install. On Windows, write `py` instead of `python3`.

```sh
git clone https://github.com/labige44/across-places3d
cd across-places3d
```

**You work with an AI assistant?** Install the [skills](../skills/README.md) and tell it: "describe the main square of my town in a places3d.json". It does what follows.

## 1. Start from the map: 1 minute

OpenStreetMap already knows the outlines, the streets, the trees, and often the stops and the speed limits.

```sh
python3 tools/places3d.py from-osm square.osm.json --download --bbox 48.6927,6.1818,48.6947,6.1846 --country FR --built-up yes --name "Place Stanislas" --repository https://github.com/you/your-project -o places3d.json
python3 tools/places3d.py draw places3d.json -o plan.svg
python3 tools/places3d.py measure places3d.json -o measures.md
python3 tools/places3d.py build places3d.json --cars -o place.glb
```

You get a description, a plan with its sizes in feet and metres, a list of sizes and plain volumes in 3D. The box is south, west, north, east; keep it under one kilometre.

`--country` gives the side of the road and the units of the signs. `--built-up yes` says that it is inside a town.

![Place Stanislas, drawn from its file](../examples/4-square/plan.svg)

Is it for a game? Add the lanes, the stops and the speeds:

```sh
python3 tools/places3d.py roads places3d.json -o roads.json
```

Then read [rebuild the outdoors](OUTDOORS.md) and [the rules of the roads](ROADS.md). To put the result in three.js, Godot, Blender, Unity or Unreal, see [loaders](../loaders/README.md).

You have your own outlines and heights? [`from-geojson`](GUIDE-AUTHORS.md#i-have-a-whole-city-without-a-model-for-each-building) reads them.

## 2. Put your project on the map: 2 minutes

Copy this into a file named `places3d.json`, at the root of your repository, and change the values.

```json
{
  "type": "Feature",
  "geometry": { "type": "Point", "coordinates": [2.1744, 41.4036] },
  "properties": {
    "places3d": "0.8",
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
python3 tools/places3d.py validate path/to/places3d.json
```

Then [add your project to the list](CONTRIBUTING.md#add-a-project).

## 3. Share a building: 10 minutes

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

## Next

- You make places: [guide for authors](GUIDE-AUTHORS.md)
- You want to use them in a game or a site: [guide for users](GUIDE-USERS.md)
- You want the rules: [specification](SPEC.md)
