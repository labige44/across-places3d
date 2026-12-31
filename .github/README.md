![Across Places 3D: build a real place once, every 3D world can use it](img/banner.png)

**An open format for real places rebuilt in 3D.** One text file says where a place is, what stands there down to the rooms and the chairs, which 3D files show it, who made them and how others may reuse them.

[Get started](../docs/GETTING-STARTED.md) · [Examples](../examples/README.md) · [Specification](../docs/SPEC.md) · [Skills for AI](../skills/README.md) · [Add your project](#add-your-project)

## What you can do with it

| | |
|---|---|
| **Share your buildings** | A stranger puts your model in their world, at the right spot, with your name on it. [Guide for authors](../docs/GUIDE-AUTHORS.md) |
| **Use what others made** | Find a place, see what you may take, load it in a few lines. [Guide for users](../docs/GUIDE-USERS.md) |
| **Any engine** | three.js, Godot and Blender, tried; Unity and Unreal, written but not tried yet. Or one `.glb` with everything in place. [Loaders](../loaders/README.md) |
| **Start from the map** | One command turns OpenStreetMap into a described place, a plan and plain volumes in 3D. |
| **Work with an AI** | Four skills teach it to read, write, check and convert these files. |

![Ground floor of the castle of Chenonceau, drawn from its file](../examples/5-interior/level-l0.svg)

*The ground floor of Chenonceau, drawn from [its file](../examples/5-interior/place3d.json). Data © OpenStreetMap contributors, ODbL 1.0.*

## The sharing rules

![Build it once, add one small file, everyone reuses it](img/rule.png)

1. **Look before you build.** Someone may already have made this building.
2. **Same size, same direction.** 1 unit = 1 metre, Y up, X east, Z south, origin on the ground.
3. **Say which real building it is**, with its Wikidata, OpenStreetMap or national number.
4. **Choose a licence.** Without one, people can look but not reuse.
5. **Keep the credit.** The author's name travels with the file.
6. **Give back.** If you improve a building, share your version and link the original.

## Add your project

Put a `place3d.json` at the root of your repository:

```json
{
  "type": "Feature",
  "geometry": { "type": "Point", "coordinates": [6.931, 46.99] },
  "properties": {
    "place3d": "0.3",
    "name": "My town in 3D",
    "level": "city",
    "url": "https://example.org"
  }
}
```

Then open an "Add a project" issue. Your project gets its point on the map and its link.

**To correct or remove an entry**, open an issue. A project that asks to be removed is removed, without discussion.

## What is in here

| | |
|---|---|
| [docs](../docs) | [specification](../docs/SPEC.md), [every field](../docs/FIELDS.md), [every word](../docs/VOCABULARY.md), guides, [building numbers](../docs/BUILDING-NUMBERS.md) |
| [schema](../schema/place3d.schema.json) | the rules a program can check |
| [vocabulary](../vocabulary/vocabulary.json) | 1,161 words in English and French |
| [tools](../tools/place3d.py) | one Python file, nothing to install: check, read, draw, build, assemble, convert |
| [loaders](../loaders/README.md) | code to copy for each engine, and what was really tried |
| [examples](../examples/README.md) | eight files, from ten lines to a whole castle |
| [skills](../skills/README.md) | for Claude and other assistants |
| [list](../list/places.geojson) | the projects known so far |

## Good to know

- The first entries of the list come from public repositories, before their authors were asked. Listed projects are not affiliated with this one and keep all their rights.
- The format, the schema, the words and the tools are under the [MIT licence](../docs/LICENSE.md), the list under [CC BY 4.0](../list/LICENSE.md), the examples under [their own](../examples/README.md#licences).
- Many entries were found through [Roam Here](https://roamhere.org), which publishes its data under CC0. Thank you. See also [Open City Travel](https://github.com/mjspeck/open-city-travel) and [3DMR](https://wiki.openstreetmap.org/wiki/3DMR).

## Who makes it

Created by [Kévin Bigeard](https://github.com/labige44), founder of **[Across The Line](https://www.acrosstheline.fr/)**, a sports platform for clubs, races and athletes.

Version 0.3, a draft: [tell us what is missing](../docs/CONTRIBUTING.md#change-the-format).
