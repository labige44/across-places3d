# Slopes

🇫🇷 [En français](fr/PENTES.md)

**A real town is not flat.** Without the slope, stairs lead nowhere and the Sacré-Cœur stands as low as the boulevard.

| Montmartre, on flat ground | The same file, with its slope |
|---|---|
| ![Montmartre, flat](../.github/img/slope-paris-flat.jpg) | ![Montmartre with its hill](../.github/img/slope-paris.jpg) |

*[Example 13](../examples/13-paris-montmartre/places3d.json): 66 m between the boulevard and the top. Map © OpenStreetMap contributors, ODbL 1.0. Heights: IGN, RGE ALTI, Licence Ouverte 2.0.*

1. [Get the shape of the ground](#1-get-the-shape-of-the-ground)
2. [Three ways to stand on a slope](#2-three-ways-to-stand-on-a-slope)
3. [See what is wrong](#3-see-what-is-wrong)
4. [Make the 3D](#4-make-the-3d)
5. [Export a building for a slope](#5-export-a-building-for-a-slope)
6. [In a game](#6-in-a-game)
7. [What it is worth](#7-what-it-is-worth)

## 1. Get the shape of the ground

```sh
python3 tools/places3d.py terrain places3d.json --download ign      # France, sharp
python3 tools/places3d.py terrain places3d.json --download world    # everywhere, less sharp
```

One small image is written beside the file: the lighter a pixel, the higher the ground. The licence and the credit are written too. Use `--size WIDTH DEPTH` when the place is only a point, and `--step 2` for a finer ground.

You have your own? Write it in `terrain.heightmap`: a grey PNG of **16 bits**, north at the top, centred on the origin of the place. With 8 bits, the ground looks like stairs.

## 2. Three ways to stand on a slope

![Two houses and a covered bridge on a hillside](../.github/img/slope-three.jpg)

*[Example 14](../examples/14-slope/places3d.json), an invented hillside. From left to right: `keep`, `level`, `over`.*

| `ground.fit` | What happens to the ground | When |
|---|---|---|
| `keep`, or nothing | it stays as it is. A base fills the gap on the low side, the high side goes into the hill | nearly every house in a town |
| `level` | it is made flat under the building, and comes back to the slope around it | a stadium, a station, a building on its own platform |
| `over` | it is not touched, nothing is filled | a bridge, a viaduct |

```json
{ "id": "town_hall", "anchor": { "lat": 48.8866, "lon": 2.3431 }, "ground": { "fit": "keep", "depth": 6 } }
```

- **The height is that of the ground at the `anchor`.** Not at the lowest corner.
- `depth`: how far the walls of the model go down below y = 0. With enough depth, no base is added.
- `outline`: what touches the ground, when it is more than the outline of the building, with its steps and terraces.
- A bridge says the height of its zero in `anchor.altitude`.

**The rest follows by itself**: streets lie on the slope, trees stay upright, cars lean, stairs get real steps, still water stays flat, bridges go straight from one bank to the other.

| Rue Foyatier, 43 % |
|---|
| ![Steps going up between two rows of trees](../.github/img/slope-steps.jpg) |

## 3. See what is wrong

```sh
python3 tools/places3d.py terrain places3d.json
```

It gives the lowest and the highest point, the buildings that would leave a gap and by how much, and the steepest streets and stairs. `validate` warns when an altitude does not agree with the ground, or when `level` would dig a cliff.

[Plans](../examples/13-paris-montmartre/plan.svg) show the slope with contour lines: along each one, the altitude is the same. Where they are close, it is steep.

## 4. Make the 3D

```sh
python3 tools/places3d.py assemble places3d.json --ground --terrain -o place.glb   # with the models
python3 tools/places3d.py build places3d.json --terrain -o place.glb               # plain volumes only
```

Without `--terrain`, everything stands on flat ground, as before.

## 5. Export a building for a slope

- y = 0 is the ground **at the anchor**, often the main door.
- **Make the walls go down below zero**: 2 to 6 m is enough nearly everywhere. Nobody sees what is in the ground, and your building fits on any slope.
- Say it: `"ground": { "depth": 4 }`. The tool measures your file and tells you if it is not true.
- Do not put the hill in your model. It would be there twice.

## 6. In a game

Your game has its own ground. Give its height to the loader:

```js
const { world } = await loadPlace(address, loader, { groundAt: (x, z) => myGround.heightAt(x, z) });
```

In Godot, `loader.ground_at = func(x, z): return my_ground.height_at(x, z)`. For Unity, Unreal or your own engine, `placements --terrain` lists every thing with its height, and says by how much the ground falls under each building.

## 7. What it is worth

- **IGN, France**: made from surveys by plane, a point every metre or every five. Buildings and trees are taken away.
- **World**: a mix of public sources, from a few metres to thirty between two real points. Good for a hill, not for a pavement. [Its sources, to credit](https://github.com/tilezen/joerd/blob/master/docs/attribution.md).
- **A retaining wall becomes a steep bank**: between two points, the ground goes evenly.
- A street on the side of a hill leans sideways a little. In reality it is flatter.
