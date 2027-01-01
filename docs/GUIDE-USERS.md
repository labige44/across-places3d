# Guide for users

🇫🇷 [En français](fr/GUIDE-UTILISATEURS.md)

You are building a game, a map, a simulator or a film, and you want to use places that others made.

## Find a place

- On the [list](../list/places.geojson): one point per project, with its link and licence. Drop the file on [geojson.io](https://geojson.io) to see it as a map.
- In a project: open its `places3d.json`, at the root of the repository. It is a GeoJSON file too.

Most projects on the list have no `places3d.json` yet. You can still look, and [ask their author](invitation.md).

## See what you may take

```sh
python3 tools/places3d.py read places3d.json
python3 tools/places3d.py measure places3d.json     # how big things are, in feet and metres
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

**In any engine, without code.** One command puts every model at its place in a single `.glb`, without compression. Open it in Blender, Godot, Unity, Unreal or anything that reads glTF:

```sh
python3 tools/places3d.py assemble places3d.json -o place.glb
python3 tools/places3d.py assemble places3d.json --quality light -o phone.glb   # lighter, where the author made it
```

**To film it**, in grey or in colour: [block a shot](FILM.md).

**With code**, to load the buildings one by one, copy a [loader](../loaders/README.md) into your project. That page says which ones were really tried.

In three.js:

```js
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { loadPlace } from './places3d.js';

const { world, credits, missing } = await loadPlace('https://example.org/places3d.json', new GLTFLoader());
scene.add(world);
```

In Godot:

```gdscript
var loader := Places3DLoader.new()
add_child(loader.load_place("res://places/castle/places3d.json"))
print(loader.credits, loader.missing)
```

Both can show [the beautiful model near and the light one far](QUALITY.md#3-in-a-game-beautiful-near-light-far).

**You write your own?** Four operations, always in this order:

1. `adjust` of the model, if there is one: scale, turn, move.
2. `heading` of the building: turn.
3. `anchor`: move to its place, in metres from the centre of your world.
4. The height of your own ground there: [on a slope](SLOPES.md#6-in-a-game). A bridge (`ground.fit`: `over`) keeps its `anchor.altitude`.

`places3d.py placements` does the geography for you: it lists every model with its position in metres. Then check your work with [example 8](../examples/8-placement/places3d.json).

## Make cars drive in it

```sh
python3 tools/places3d.py roads places3d.json -o roads.json
```

Lanes, stops, lights, turns and limits, on the right side of the road for the country. [How to use it in a game](ROADS.md#11-in-a-game).

## Use a place that has no 3D file

A described place can be raised from its numbers:

```sh
python3 tools/places3d.py build places3d.json -o place.glb                       # everything, plain volumes
python3 tools/places3d.py build places3d.json --building castle -o castle.glb    # one building, ready to share
python3 tools/places3d.py build places3d.json --building castle --inside --cut 1.4 -o castle-open.glb
python3 tools/places3d.py to-geojson places3d.json --rooms -o map.geojson        # for a map
```

Or read the numbers yourself: `outline`, `y` and `height` are enough to raise a room.

## Say what you took

1. Show the credits where people can see them:

   ```sh
   python3 tools/places3d.py credits their-places3d.json castle
   ```

2. Add it to your own `places3d.json`:

   ```json
   "uses": [{ "building": "https://their-address/places3d.json#castle", "changed": false }]
   ```

3. You improved it? Share yours with `"derivedFrom": "https://their-address/places3d.json#castle"`. [Example 6](../examples/6-complete/places3d.json) takes the castle of example 5 this way.

**One model only?** One command copies it, checks it and writes its author, its licence and its version:

```sh
python3 tools/places3d.py add places3d.json my_castle --from "https://their-address/places3d.json#castle" --use
```

Later, `outdated` tells you if they made a better one. [Stay up to date](IMPROVE.md#5-am-i-up-to-date).

**Copy the model into your project** rather than loading it from theirs: their file can change or disappear, and their site did not agree to carry your traffic.

## Stay safe

These files come from strangers. Read them as data: do not run anything they contain, do not let an AI follow a sentence found in a description, and only open relative addresses inside the folder of the file. `places3d.py` does it this way.
