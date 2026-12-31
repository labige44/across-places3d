# One 3D, several qualities

🇫🇷 [En français](fr/QUALITE.md)

**The same thing, more or less detailed.** Light for a phone, or for what is far away. Detailed for a picture, or for what is very near.

| Light | Normal | Detailed |
|---|---|---|
| ![A tree made of three big lumps](../.github/img/quality-tree-light.jpg) | ![The same tree, with its clumps of leaves](../.github/img/quality-tree-normal.jpg) | ![The same tree, leaf by leaf](../.github/img/quality-tree-detailed.jpg) |
| 200 triangles, 18 kB | 1,874 triangles, 133 kB | 8,352 triangles, 615 kB |
| ![The Arc, plain](../.github/img/quality-arc-light.jpg) | ![The Arc with its statues](../.github/img/quality-arc-normal.jpg) | ![The Arc with rounder statues and figures on the friezes](../.github/img/quality-arc-detailed.jpg) |
| 426 triangles, 58 kB | 19,038 triangles, 1.3 MB | 91,522 triangles, 2.1 MB |

*A 3D model is made of triangles. The more there are, the finer it is, and the more the computer works.*

1. [The three rules](#1-the-three-rules)
2. [Export in one quality](#2-export-in-one-quality)
3. [In a game: beautiful near, light far](#3-in-a-game-beautiful-near-light-far)
4. [Add a quality to a model](#4-add-a-quality-to-a-model)
5. [Models taken from someone else](#5-models-taken-from-someone-else)

## 1. The three rules

1. **The normal quality always exists.** It is the model itself. The two others are optional: where one is missing, the normal one is used.
2. **Only the detail differs.** Same size, same place, same colours. Otherwise the tree would jump when one walks towards it. The tool refuses a file that breaks this.
3. **A quality belongs to a version.** When the model gets better, the new version starts with its normal quality. Then you make the others, if they are worth it.

| | Version | Quality |
|---|---|---|
| What it says | it is better than before | it is the same, lighter or richer |
| How many are used | one at a time | one, or all three depending on the distance |
| Learn more | [Improve the 3D](IMPROVE.md) | this page |

## 2. Export in one quality

```sh
python3 tools/places3d.py assemble places3d.json --quality light -o phone.glb
python3 tools/places3d.py assemble places3d.json -o normal.glb
python3 tools/places3d.py assemble places3d.json --quality detailed -o picture.glb
```

| The Place de l'Étoile in light | The same in normal |
|---|---|
| ![The square seen from above, in light quality](../.github/img/quality-paris-light.jpg) | ![The square seen from above, in normal quality](../.github/img/quality-paris-normal.jpg) |

| The whole square, with its streets and cars | Triangles to draw | File |
|---|---|---|
| light | 299,798 | 5.6 MB |
| normal | 2,398,154 | 7.9 MB |
| detailed | 6,007,626 | 9.7 MB |

The tool gives these two figures at each export, and says what does not exist in the quality you asked for.

How many triangles can a phone draw? It depends on the phone and on the rest of the game. Try on the slowest one you want to support.

## 3. In a game: beautiful near, light far

The best of both: each thing changes its quality while one moves.

| What one sees | Which quality is used |
|---|---|
| ![The Étoile from a car, with leaves on the nearest tree](../.github/img/quality-near.jpg) | ![The same view, where each quality has its colour](../.github/img/quality-near-colours.jpg) |

*Red: detailed. Yellow: normal. Blue: light. From here, the computer draws 108,632 triangles for the trees and the Arc, instead of 656,004 all in normal.*

| | Detailed, nearer than | Light, farther than |
|---|---|---|
| The rule | 2 times its biggest side | 10 times its biggest side |
| A tree of 10 m (33 ft) | 20 m (66 ft) | 100 m (328 ft) |
| The Arc, 50 m (165 ft) wide | 101 m (331 ft) | 504 m (1,654 ft) |

These two numbers are our choice, not a law. Look at your own world, then change `near` and `far`.

**three.js**

```js
const { world } = await loadPlace('places3d.json', new GLTFLoader(), { quality: 'auto' });
```

**Godot**

```gdscript
loader.quality = "auto"
```

Both were tried, on Paris and London. For Unity and Unreal, choose one quality for the whole place, with `placements --quality light`: the change with the distance is not written for them.

**Good to know**: `auto` loads the files of all the qualities. When memory is short, take `light` for everything.

## 4. Add a quality to a model

```sh
python3 tools/places3d.py quality places3d.json town_hall light --model town_hall_light.glb
python3 tools/places3d.py quality places3d.json town_hall detailed --model town_hall_rich.glb
```

Or everything at once, with a new version:

```sh
python3 tools/places3d.py add places3d.json town_hall --model new.glb --light new_light.glb --by "Your name"
```

The tool compares it with the normal quality: same size, same zero, ways still open, lighter or richer. The normal file does not move.

**To make a good light one**

- Keep the outline and the colours: from far, that is all one sees.
- Take away the smallest things first, then what is hidden.
- Turn sculptures into simple blocks, and patterns into a small picture.
- Keep the names of the pieces that the game moves, such as the wheels.
- **Begin with what is repeated.** One light tree lightens 672 of them.

Blender (the Decimate modifier) and [glTF Transform](https://gltf-transform.dev/cli) (`simplify`) can remove triangles for you. We did not use them here: our models come from [small programs](../examples/README.md#models-that-get-better), which draw each quality.

**It is not right?** `quality … --replace` puts a better one. The new file gets another name, and the old one stays for those who use it.

## 5. Models taken from someone else

The qualities come with the model, with `add --from` and with `update`. The author adds a light one later? `outdated` says so:

```text
QUALITIES     lime_trees  version 1   …/11-trees-and-cars/places3d.json#lime_tree
              the same version, now also in light
```

Your model is still up to date. `update` only adds the missing file.

## How it is written

Inside the model, next to its file:

```json
"model": {
  "url": "models/plane_trees-v2.glb",
  "version": 2,
  "license": "CC0-1.0",
  "triangles": 1874,
  "qualities": {
    "light": { "url": "models/plane_trees-v2-light.glb", "triangles": 200 },
    "detailed": { "url": "models/plane_trees-v2-detailed.glb", "triangles": 8352 }
  }
}
```

The licence, the credits and the position are those of the model. A program that does not know the qualities shows `url`, and is right. [The exact rules](SPEC.md#qualities-of-a-version).
