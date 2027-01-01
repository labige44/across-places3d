# Loaders

The format belongs to no engine. A place described once stands at the same spot, turned the same way, in all of them.

| | How | Tried? |
|---|---|---|
| **three.js** | [three/places3d.js](three/places3d.js) reads the file and loads the models | yes, r186 |
| **Godot 4** | [godot/places3d_loader.gd](godot/places3d_loader.gd) reads the file and loads the models | yes, 4.8 |
| **Blender** | `assemble`, then File > Import > glTF | yes, 5.2 |
| **Unity** | [unity/Places3DLoader.cs](unity/Places3DLoader.cs), with the package glTFast | **not in Unity yet**. It compiles and its positions are right against a stand-in |
| **Unreal Engine 5** | [unreal/places3d_unreal.py](unreal/places3d_unreal.py), in the editor | **not in Unreal yet**. Only its positions are checked |
| **Anything that opens glTF** | `assemble` | not tried one by one |

You tried one that is not marked "yes"? [Tell us](https://github.com/labige44/across-places3d/issues), even when it works.

## One file for everything

The simplest way, for any engine. No code: one `.glb`, every model at its place, nothing compressed.

```sh
python3 tools/places3d.py assemble places3d.json -o place.glb
python3 tools/places3d.py assemble places3d.json --models downloaded/ -o place.glb   # the models are online: put them in a folder first
python3 tools/places3d.py assemble places3d.json --ground -o place.glb               # with the ground, the streets and the trees, as plain volumes
python3 tools/places3d.py assemble places3d.json --quality light -o phone.glb        # or detailed, where the authors made it
```

Buildings that have no model become plain volumes, from their outline and height. The credits are printed, and written in the file. A model without a licence is left out.

It undoes Meshopt and quantization. It cannot undo Draco: open the file in Blender and export it again. Nor KTX2 images, which Blender does not open either: use `ktxdecompress` of [glTF Transform](https://gltf-transform.dev/cli) first.

## One list for your own loader

```sh
python3 tools/places3d.py placements places3d.json -o placements.json
```

One line for each model: its file, its position in metres, its heading, its scale, its correction, its licence and its credits. The loaders for Unity and Unreal read this list, so they hold no geography. `--quality light` lists the light files.

## Beautiful near, light far

| | |
|---|---|
| **three.js** | `loadPlace(address, loader, { quality: 'auto' })` |
| **Godot 4** | `loader.quality = "auto"` |
| **Unity, Unreal** | not written. Choose one quality for the whole place, with `placements --quality` |

`light`, `normal` and `detailed` are the other choices; `normal` is the default. With `auto`, a thing is detailed nearer than 2 times its biggest side, light farther than 10 times: `near` and `far` change these numbers. What exists in one quality only does not change.

Tried on the Place de l'Étoile, from the same far spot: both engines draw 134,826 triangles instead of 1,268,286. [Explained with pictures](../docs/QUALITY.md).

## On a slope

Your world has hills? Give the height of your ground, and every thing stands on it:

| | |
|---|---|
| **three.js** | `loadPlace(address, loader, { groundAt: (x, z) => height })` |
| **Godot 4** | `loader.ground_at = func(x, z): return height` |
| **Unity, Unreal** | `placements --terrain`: the heights are in the list, from the ground of the file |
| **One file** | `assemble --ground --terrain`: the hill, its streets and its stairs are in the `.glb` |

A house on a slope may leave a gap on its low side. `assemble` fills it. Elsewhere, `thing.ground` in three.js, and `ground.falls` in the list, help you to do it. [Slopes](../docs/SLOPES.md).

## Cars

```sh
python3 tools/places3d.py roads places3d.json -o roads.json
```

The lanes, the stops and the turns, in metres. [three/traffic.js](three/traffic.js) makes cars follow them, without any engine: it gives positions, you move your own cars. Tried on Paris and London, in Node.js and in a moving plan; put your own three.js cars on it. For Unity, Godot or Unreal, read the same file: [what is in it](../docs/ROADS.md#11-in-a-game).

## A camera

[godot/film.gd](godot/film.gd) films a car that follows the lanes, and writes the video by itself. Tried in Godot 4.8. [How to use it](../docs/FILM.md).

## The axes

Positions are in metres `[east, up, south]`. Headings are in degrees, clockwise seen from above.

| | East | North | Up | One metre | A heading of `h` |
|---|---|---|---|---|---|
| glTF, three.js, Godot | +X | -Z | +Y | 1 | `rotation.y = -h`, in radians |
| Unity | +X | +Z | +Y | 1 | `Quaternion.Euler(0, h, 0)` |
| Unreal | +X | -Y | +Z | 100 | yaw `h` |
| Blender | +X | +Y | +Z | 1 | `rotation_euler.z = -h`, in radians |

- **Unity**: glTFast (4 and later) turns +X into -X. Give each model half a turn around Y, under the heading, and the east is on +X again.
- **Unreal**: the importer writes (x, y, z) as (x, z, y), 100 times bigger. This comes from its known behaviour, not from a trial.

## Test yours

[Example 8](../examples/8-placement/places3d.json) is made for it: figures with a red cube to the east, a green one above and a blue one to the south, turned, scaled, repaired, copied, taken out of a bigger file, on a part, in a room and on a floor upstairs. For the inside, use `--inside`, or `inside` in the loader. [expected.json](../examples/8-placement/expected.json) gives the middle of each cube, to the millimetre. A correct loader is within 2 cm everywhere.

![What a correct reader shows](../examples/8-placement/expected.png)
