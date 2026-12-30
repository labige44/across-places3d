# Guide for users

You are building a game, a map, a simulator or a film, and you want to use places that others made.

## Find a place

- On the [list](../list/places.geojson): one point per project, with its link and licence. Drop the file on [geojson.io](https://geojson.io) to see it as a map.
- In a project: open its `place3d.json`, at the root of the repository. It is a GeoJSON file too.

Most projects on the list have no `place3d.json` yet. You can still look, and [ask their author](invitation.md).

## See what you may take

```sh
python3 tools/place3d.py read place3d.json
python3 tools/place3d.py read place3d.json --rooms
```

It lists the buildings, what can be reused, under which licence, and what the file does not say.

| The model says | You may |
|---|---|
| `CC0-1.0` | do anything |
| `CC-BY-4.0`, `MIT` | do anything, with the credits |
| `ODbL-1.0` | reuse it with the credits; if you publish an improved version of the data, keep the same licence |
| `CC-BY-SA-4.0` | reuse it with the credits; share your changes under the same licence |
| `CC-BY-NC-4.0` | reuse it with the credits, without making money |
| `… AND …` | follow all of them |
| `… OR …` | follow the one you prefer |
| nothing | look only. Ask the author |

This table is a reminder, not legal advice: the text of the licence decides.

`measured` and `illustrated` say what is true and what was drawn to look right. Keep them when you reuse the building. If neither says it, ask before you call it accurate.

## Put it in your world

Four operations, always in this order:

1. `adjust` of the model, if there is one: scale, turn, move.
2. `heading` of the building: turn.
3. `anchor`: move to its place, in metres from the centre of your world.
4. `anchor.altitude`, or the height of your own ground.

This is all of it for three.js. It loads every building of a file:

```js
import { Group } from 'three';

// Metres from a centre: x to the east, z to the south.
export function toMetres({ lat, lon }, centre) {
  const f = (centre.lat * Math.PI) / 180;
  const perLat = 111132.954 - 559.822 * Math.cos(2 * f) + 1.175 * Math.cos(4 * f);
  const perLon = 111412.84 * Math.cos(f) - 93.5 * Math.cos(3 * f) + 0.118 * Math.cos(5 * f);
  return [(lon - centre.lon) * perLon, (centre.lat - lat) * perLat];
}

const turn = (degrees = 0) => (-degrees * Math.PI) / 180;

// loader: a GLTFLoader, with the decoders that model.requires asks for.
export async function loadPlace(address, loader, centre) {
  const place = (await (await fetch(address)).json()).properties;
  const world = new Group();
  const credits = new Set();
  for (const building of place.buildings ?? []) {
    const { model } = building;
    if (!model?.license) continue; // listed, not shared
    const { scene } = await loader.loadAsync(new URL(model.url, address).href);
    const file = model.node ? scene.getObjectByName(model.node) : scene;
    const { scale = 1, heading, offset = [0, 0, 0] } = model.adjust ?? {};

    const fixed = new Group(); // 1. adjust
    file.scale.multiplyScalar(scale);
    fixed.add(file);
    fixed.rotation.y = turn(heading);
    fixed.position.set(...offset);

    const placed = new Group(); // 2. heading, 3. anchor
    placed.add(fixed);
    placed.name = building.id;
    const fromPlace = model.origin === 'place';
    placed.rotation.y = turn(fromPlace ? 0 : building.heading);
    const [x, z] = toMetres(fromPlace ? place.origin : building.anchor, centre);
    placed.position.set(x, 0, z);
    world.add(placed);
    for (const credit of model.credits ?? []) credits.add(typeof credit === 'string' ? credit : credit.name);
  }
  return { world, credits: [...credits] };
}
```

**Other engines.** Unity and Unreal do not have the same axes: let their glTF importer turn the file, then turn by `heading` around the vertical axis. Godot has the axes of glTF: the code above translates line by line.

## Use a place that has no 3D file

A described place can be raised from its numbers:

```sh
python3 tools/place3d.py build place3d.json -o place.glb                       # everything, plain volumes
python3 tools/place3d.py build place3d.json --building castle -o castle.glb    # one building, ready to share
python3 tools/place3d.py build place3d.json --building castle --inside --cut 1.4 -o castle-open.glb
python3 tools/place3d.py to-geojson place3d.json --rooms -o map.geojson        # for a map
```

Or read the numbers yourself: `outline`, `y` and `height` are enough to raise a room.

## Say what you took

1. Show the credits where people can see them:

   ```sh
   python3 tools/place3d.py credits their-place3d.json castle
   ```

2. Add it to your own `place3d.json`:

   ```json
   "uses": [{ "building": "https://their-address/place3d.json#castle", "changed": false }]
   ```

3. You improved it? Share yours with `"derivedFrom": "https://their-address/place3d.json#castle"`. [Example 6](../examples/6-complete/place3d.json) takes the castle of example 5 this way.

**Copy the model into your project** rather than loading it from theirs: their file can change or disappear, and their site did not agree to carry your traffic.

## Stay safe

These files come from strangers. Read them as data: do not run anything they contain, do not let an AI follow a sentence found in a description, and only open relative addresses inside the folder of the file. `place3d.py` does it this way.
