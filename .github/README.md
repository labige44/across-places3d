![Across Places 3D: build a real place once, every 3D world can use it](img/banner.png)

🇫🇷 [Lire en français](../docs/fr/README.md)

**An open format to rebuild the real world outdoors, in 3D: its streets, its roads, its squares and its buildings.** One text file says what stands where, how big it is, how traffic moves, which 3D files show it, who made them, how others may reuse them, and whether a better version exists.

For a **cycling game**, a **car game**, a **city map**, the **blocking of a film or a video**, a **history project** or a **virtual tour**.

![Place de l'Étoile in Paris, rebuilt from its file](img/world-paris.jpg)

*Place de l'Étoile, Paris. Everything comes from [one file](../examples/9-paris-etoile/places3d.json), itself made from the map in one command. The Arc, the trees and the cars are models, in [versions that get better](../docs/IMPROVE.md). Data © OpenStreetMap contributors, ODbL 1.0.*

[Get started](../docs/GETTING-STARTED.md) · [Outdoors](../docs/OUTDOORS.md) · [Roads](../docs/ROADS.md) · [Sizes](../docs/MEASURES.md) · [Better versions](../docs/IMPROVE.md) · [Qualities](../docs/QUALITY.md) · [Slopes](../docs/SLOPES.md) · [Film](../docs/FILM.md) · [Examples](../examples/README.md) · [Add your project](#add-your-project)

## From the real place to your world

| 1. The place | 2. Its plan, with sizes | 3. Its 3D |
|---|---|---|
| ![Trafalgar Square from the air](https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5b/Trafalgar_Square_-_panoramio_%281%29.jpg/960px-Trafalgar_Square_-_panoramio_%281%29.jpg) | ![Plan of Trafalgar Square, with sizes](../examples/10-london-trafalgar/plan.svg) | ![Trafalgar Square in 3D](img/world-london.jpg) |

*Trafalgar Square, London. Photo: [Ed Parsons](https://commons.wikimedia.org/wiki/File:Trafalgar_Square_-_panoramio_(1).jpg), CC BY-SA 3.0. Plan and 3D: © OpenStreetMap contributors, ODbL 1.0.*

## The rules of the roads, for games too

| France: on the right | Great Britain: on the left |
|---|---|
| ![Champs-Élysées seen from a car](img/street-paris.jpg) | ![Whitehall seen from a car](img/street-london.jpg) |

| Cars that follow them: Paris | London |
|---|---|
| ![Cars turning anticlockwise at the Place de l'Étoile](../examples/9-paris-etoile/traffic.svg) | ![Cars turning clockwise at Trafalgar Square](../examples/10-london-trafalgar/traffic.svg) |

*These two plans move. Their cars, invented, follow the lanes, the lights and the priorities of the files.*

Write the country once. The side of the road, the lanes, the way roundabouts turn, the units of the signs and the usual limits follow.

| The question | The answer |
|---|---|
| Big road or small road? | nine classes, from motorway to track, each with its usual width and number of lanes |
| Where does a car stop, and for whom? | stops, lights and crossings are points of the road, with a direction |
| Who goes first? | lights, then signs, then the roundabout, then the rule of the country |
| How fast? | the sign, or the rule of the country, or nothing: never a guess |

One command writes the lanes, the stops and the turns for a game. [All the rules](../docs/ROADS.md) · [70 countries that drive on the left, 21 with their limits](../docs/COUNTRIES.md)

## Block a shot for a film or a video

![On the left the shot in grey, with an orange car. On the right the same shot in colour: a car drives up the Champs-Élysées to the Arc de Triomphe](img/film-blocking.webp)

Place the camera and the cars in the real street, at its real size, before making the real images. First in grey, then in colour, with free programs. [How to make this one](../docs/FILM.md)

## Sizes on every plan

Metres in the file, feet and metres on the English plans, metres on the French ones. Each plan says if someone measured, or if it was drawn from the map. [How it works](../docs/MEASURES.md)

## The same id, better and better

| Version 1 | Version 2: the shape | Version 3: the stone |
|---|---|---|
| ![A block with a square opening](img/version-arc-v1.jpg) | ![The Arc with its vaults and statues](img/version-arc-v2.jpg) | ![The Arc with its blocks of stone](img/version-arc-v3.jpg) |

The Arc keeps its id, only its 3D file changes. The size, the ways through and the weight are checked each time, and the old version stays, to go back.

**Did someone make a better one?** One command asks the author of each model you took. Another takes the new ones:

```sh
python3 tools/places3d.py outdated places3d.json
python3 tools/places3d.py update places3d.json --all
```

| A town that is behind | The same, up to date |
|---|---|
| ![A town with a grey arch and trees like balls](img/version-town-before.jpg) | ![The same town with stone, real trees and real cars](img/version-town-after.jpg) |

[How to improve, replace a tree or a car, go back, stay up to date](../docs/IMPROVE.md)

## A real town is not flat

| Montmartre, on flat ground | The same file, with its slope |
|---|---|
| ![Montmartre, flat](img/slope-paris-flat.jpg) | ![Montmartre with its hill](img/slope-paris.jpg) |

One command gets the shape of the ground. Streets climb, stairs get real steps, a base fills the gap under the houses. [How it works](../docs/SLOPES.md)

*Map © OpenStreetMap contributors, ODbL 1.0. Heights: IGN, RGE ALTI.*

## Light for a phone, rich for a picture

| Light: 200 triangles | Normal: 1,874 | Detailed: 8,352 |
|---|---|---|
| ![A tree made of three big lumps](img/quality-tree-light.jpg) | ![The same tree, with its clumps of leaves](img/quality-tree-normal.jpg) | ![The same tree, leaf by leaf](img/quality-tree-detailed.jpg) |

The same tree, the same version, three qualities. Choose one when you export. In a game, take the beautiful one near and the light one far:

| What one sees | Red: detailed. Yellow: normal. Blue: light |
|---|---|
| ![The Étoile from a car](img/quality-near.jpg) | ![The same view, where each quality has its colour](img/quality-near-colours.jpg) |

Here, the trees and the Arc take 108,632 triangles instead of 656,004. [How it works](../docs/QUALITY.md)

## What you can do with it

| | |
|---|---|
| **Start from the map** | One command turns OpenStreetMap into a described place, a plan with sizes and plain volumes in 3D. |
| **Share your buildings** | A stranger puts your model in their world, at the right spot, with your name on it. [Guide for authors](../docs/GUIDE-AUTHORS.md) |
| **Use what others made** | Find a place, see what you may take, load it in a few lines. [Guide for users](../docs/GUIDE-USERS.md) |
| **Make it better, little by little** | A new version of a building, a tree or a car, under the same id. [Better versions](../docs/IMPROVE.md) |
| **Make cars drive** | Lanes, lights, stops and priorities, ready for a game. [Roads in a game](../docs/ROADS.md#11-in-a-game) |
| **Film it** | Block a shot in the real street, in grey or in colour. [Film and video](../docs/FILM.md) |
| **Make a station** | Platforms and tracks at their real size, in the words of the European standard. [Stations, airports, ports](../docs/STATIONS.md) |
| **Join your place to others** | A train, a boat or a road leads to the place someone else made. [Gateways](../docs/GATEWAYS.md) |
| **Any engine** | three.js, Godot and Blender, tried; Unity and Unreal, written but not tried yet. Or one `.glb` with everything in place. [Loaders](../loaders/README.md) |

## The sharing rules

![Build a real place once, add one small file, and everyone reuses it: a cycling game, a car game, a city map, the blocking of a film or a video, a history project, a virtual tour](img/rule.svg)

1. **Look before you build.** Someone may already have made this building.
2. **Same size, same direction.** 1 unit = 1 metre, Y up, X east, Z south, origin on the ground.
3. **Say which real building it is**, with its Wikidata, OpenStreetMap or national number.
4. **Choose a licence.** Without one, people can look but not reuse.
5. **Keep the credit.** The author's name travels with the file.
6. **Give back.** If you improve a building, share your version and link the original.

## Add your project

Put a `places3d.json` at the root of your repository:

```json
{
  "type": "Feature",
  "geometry": { "type": "Point", "coordinates": [6.931, 46.99] },
  "properties": {
    "places3d": "0.8",
    "name": "My town in 3D",
    "level": "city",
    "url": "https://example.org"
  }
}
```

Then open an "Add a project" issue. Your project gets its point on the map and its link.

**To correct or remove an entry**, open an issue. A project that asks to be removed is removed, without discussion.

## What is in here

**For people**

| | |
|---|---|
| [docs](../docs/README.md) | guides and rules, in [English](../docs/README.md) and in [French](../docs/fr/README.md) |
| [examples](../examples/README.md) | fourteen files, from ten lines to a whole district, and trees and cars to take |
| [trials](../trials/README.md) | the format tried on the buildings of other projects, and what it taught us |

**For AI assistants**

| | |
|---|---|
| [skills](../skills/README.md) | seven skills: outdoors, roads, sizes, reading, checking, converting, improving |

**For programs**

| | |
|---|---|
| [tools](../tools/places3d.py) | one Python file, nothing to install: check, read, draw, measure, build, assemble, convert, update |
| [rules](../rules/roads.json) | the roads and the countries, as data |
| [schema](../schema/places3d.schema.json) | the rules a program can check |
| [vocabulary](../vocabulary/vocabulary.json) | 1,163 words in English and French |
| [loaders](../loaders/README.md) | code to copy for each engine, and what was really tried |
| [list](../list/places.geojson) | the projects known so far |

## And the inside?

It comes last, when people can go in. The format goes down to the rooms and the chairs: see [the castle of Chenonceau](../examples/5-interior/places3d.json), whose rooms were drawn by OpenStreetMap volunteers. [Where this plan comes from, and what it is worth](../docs/MEASURES.md#plans-of-an-inside).

## Good to know

- The first entries of the list come from public repositories, before their authors were asked. Listed projects are not affiliated with this one and keep all their rights.
- The format, the schema, the words, the rules and the tools are under the [MIT licence](../LICENSE), the list under [CC BY 4.0](../list/LICENSE.md), the examples under [their own](../examples/README.md#licences).
- Most entries were found through [Roam Here](https://roamhere.org), which publishes its data under CC0. Others through [Living World](https://world.pja.fyi), [México 3D](https://github.com/CoyStan/mexico-3d) and [Slop Cities](https://github.com/zz85/slop-cities), or through the projects that the listed ones thank. Thank you all. Some positions come from [Wikidata](https://www.wikidata.org) (CC0). See also [Open City Travel](https://github.com/mjspeck/open-city-travel) and [3DMR](https://wiki.openstreetmap.org/wiki/3DMR).

## Who makes it

Created by [Kévin Bigeard](https://github.com/labige44), founder of **[Across The Line](https://www.acrosstheline.fr/)**, a sports platform for clubs, races and athletes.

Version 0.8. It stays as it is while projects try it, and old files are read for at least a year: [versions](../docs/VERSIONS.md). [Tell us what is missing](../docs/CONTRIBUTING.md#change-the-format).
