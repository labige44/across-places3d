# Improve the 3D, version after version

🇫🇷 [En français](fr/AMELIORER.md)

**The id never changes. The 3D file does.** Publish early, with a simple model. Then make it better, as many times as you like, without breaking anything for those who use it.

| Version 1 | Version 2 | Version 3 |
|---|---|---|
| ![A block with a square opening](../.github/img/version-arc-v1.jpg) | ![The Arc with its vaults and statues, in one colour](../.github/img/version-arc-v2.jpg) | ![The Arc with its blocks of stone](../.github/img/version-arc-v3.jpg) |
| the volume of the map | **the shape**: vaults, cornice, statues | **the materials**: the stone. The shape does not move |

*The Arc de Triomphe, `arc_de_triomphe` in [example 9](../examples/9-paris-etoile/places3d.json). Three files, one id. The statues and the reliefs are suggested, not copied.*

1. [The rule in six steps](#1-the-rule-in-six-steps)
2. [What never changes](#2-what-never-changes)
3. [Make a new version](#3-make-a-new-version)
4. [Replace a tree or a car](#4-replace-a-tree-or-a-car)
5. [Am I up to date?](#5-am-i-up-to-date)
6. [Take someone's world](#6-take-someones-world)
7. [In a game](#7-in-a-game)

## 1. The rule in six steps

1. **Read.** Which version is in place, what was tried, what was refused.
2. **Try.** One layer at a time: the shape, **or** the materials, **or** the light. Otherwise nobody knows what helped and what hurt.
3. **Check.** The size, the zero, the ways through, the weight. The tool refuses what would break.
4. **Compare.** Two pictures taken **from the same spot**, before and after, next to a photo of the real place. Not better? Refuse it.
5. **Replace.** The new file takes the place. The old one stays.
6. **Note.** One line: the date, what changed, and why.

**Before you embellish, rehearse with nothing at stake**: put another version, go back to the first, and make sure that everything came back the same. When the way back works, one can try without fear.

## 2. What never changes

Write it once in the file, under the name `contract`. A new version that breaks it is refused.

```json
"contract": {
  "size": [50.4, 50, 28.2],
  "maxTriangles": 30000,
  "open": [[-5.5, 0.1, -14, 5.5, 20, 14]]
}
```

| The word | What it protects |
|---|---|
| `size`, `margin` | width, height and depth in metres, and how far they may move |
| `maxTriangles`, `maxBytes` | the weight, so that it stays smooth |
| `open` | the ways that must stay free, such as the vault of the Arc |
| `nodes` | the pieces that a game moves: wheels, doors, headlights |
| `animations` | the movements that must stay |

Without a `contract`, the tool still compares the size and the zero with the version in place.

**The size was wrong?** Then it is the base that you correct, not the decoration. Make it a version of its own, with `--changed size` and the source of the new measurement. The decoration comes after.

## 3. Make a new version

```sh
python3 tools/places3d.py versions places3d.json arc_de_triomphe
```

```text
arc_de_triomphe  Arc de Triomphe
    1  2026-12-31  first      The plain volume of the map: square openings
    2  2026-12-31  shape      The two real vaults, the cornice, the shields and the statues
  > 3  2026-12-31  materials  Blocks of stone. The shape does not move
```

Your new model is ready:

```sh
python3 tools/places3d.py add places3d.json arc_de_triomphe --model try.glb --changed light --note "Lit at night" --by "Your name"
```

The tool checks it, stores it as `models/arc_de_triomphe-v4.glb` and adds it to the list. **Nothing is replaced yet.** Compare, then decide:

```sh
python3 tools/places3d.py use places3d.json arc_de_triomphe 4                          # take it
python3 tools/places3d.py use places3d.json arc_de_triomphe 3                          # go back
python3 tools/places3d.py refuse places3d.json arc_de_triomphe 4 --why "Too yellow"    # not wanted
```

A refused version stays in the list with its reason, so that nobody spends time on it again. A shared file is never overwritten: a correction, even a small one, is a new version.

## 4. Replace a tree or a car

A tree is described once and repeated everywhere. So one new file changes them all.

| Before | After | Another tree |
|---|---|---|
| ![A ball on a stick](../.github/img/version-tree-v1.jpg) | ![A trunk, branches, leaves](../.github/img/version-tree-v2.jpg) | ![A cherry tree in blossom](../.github/img/version-tree-cherry.jpg) |
| ![A car made of two boxes](../.github/img/version-car-v1.jpg) | ![A car with windows and wheels](../.github/img/version-car-v2.jpg) | ![A taxi](../.github/img/version-car-taxi.jpg) |

They come from [our collection](../examples/11-trees-and-cars/places3d.json), free to take. To take one:

```sh
C=https://raw.githubusercontent.com/labige44/across-places3d/master/examples/11-trees-and-cars/places3d.json
python3 tools/places3d.py add places3d.json plane_trees --from "$C#cherry_tree" --use
```

| Place de l'Étoile, everything in version 1 | Everything up to date | Cherry trees instead of plane trees |
|---|---|---|
| ![The square with trees like balls](../.github/img/version-paris-before.jpg) | ![The square with real trees](../.github/img/version-paris-after.jpg) | ![The square with pink trees](../.github/img/version-paris-cherry.jpg) |

The cherry trees are pretty, but not true: plane trees grow at the Étoile. So the file keeps them as a **refused version**, with that reason.

**Mind the weight.** Version 2 of the tree has 1,874 triangles instead of 112, and the square has 672 trees. On a phone, or for the trees far away, take its **light quality**: 200 triangles. [One 3D, several qualities](QUALITY.md).

**Cars**: describe each one without a position, then list them in `traffic.vehicles`. `assemble --cars` puts them on the right lanes, the right way round. An id written twice comes out twice as often.

## 5. Am I up to date?

Each model taken elsewhere keeps the address of its author, in `model.from`. One command goes and asks:

```sh
python3 tools/places3d.py outdated places3d.json
```

```text
NEWER         the_arch  2 -> 3   …/9-paris-etoile/places3d.json#arc_de_triomphe
              3  2026-12-31  Blocks of stone. The shape does not move
up to date    lime_trees  version 1   …/11-trees-and-cars/places3d.json#lime_tree
```

| The tool says | It means |
|---|---|
| `up to date` | you have the last one |
| `NEWER` | there is a more recent one, and what changed in it |
| `QUALITIES` | the same version now also exists [lighter or richer](QUALITY.md). You are up to date |
| `CHANGED` | the file changed without a new number: look before you take it |
| `the author went back` | the author returned to an older version |
| `refused here` | you already said no to that one |
| `GONE`, `NO ANSWER` | it no longer exists, or the site does not answer. Your copy still works |
| `LICENCE CHANGED` | the licence is not the same any more: read it before you take it |

To take the new ones:

```sh
python3 tools/places3d.py update places3d.json the_arch          # only one
python3 tools/places3d.py update places3d.json --all --look      # see what would pass, change nothing
python3 tools/places3d.py update places3d.json --all --wait      # bring them back, without putting them in place
python3 tools/places3d.py update places3d.json --all             # all of them
```

Each goes through the same checks, and the old one stays, to go back.

**"Newer" does not mean "more beautiful".** The tool says what is new, and whether it fits. To know if it looks better, one has to look.

## 6. Take someone's world

**A few models**: take them with `add --from`. **The whole place**: copy the folder, and write where it comes from:

```json
"copyOf": "https://example.org/town/places3d.json"
```

Then `outdated` also says what was added, removed or described differently over there. What you changed yourself is marked `yours`, and is never replaced.

| An invented town, behind | The same after `update --all` |
|---|---|
| ![A town with a grey arch, trees like balls and cars like boxes](../.github/img/version-town-before.jpg) | ![The same town with the stone, real trees and real cars](../.github/img/version-town-after.jpg) |

**Try**: [example 12](../examples/12-another-world/places3d.json) is behind on purpose: six models have a newer version, and two can also be had in light.

```sh
cp -r examples/12-another-world try
python3 tools/places3d.py outdated try/places3d.json
python3 tools/places3d.py update try/places3d.json --all
```

**You improved someone's model?** It is no longer their version, it is yours: write `derivedFrom` instead of `from`, and share it. They can take it back.

## 7. In a game

- **A game keeps its versions** until its author says yes. Nothing updates by itself, least of all while people play.
- **Copy the files into the game.** Do not load them from the site of their author.
- Find things by their **id**, never by the name of the file.
- After a replacement, play the important moments again: go through the Arc, open a door, drive a lap.

To know every night whether there is something new, `outdated --strict` fails as soon as a newer version exists. `--json` says the same to a program.
