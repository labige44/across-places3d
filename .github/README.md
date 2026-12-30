![Across Places 3D: build a real place once, every 3D world can use it](img/banner.png)

**A simple sharing rule for real places rebuilt in 3D.** One small file says where a building is, who made it, and how others may reuse it.

[Add your project](#add-your-project) · [Read the rules](../docs/SPEC.md)

## The sharing rules

![Build it once, add one small file, everyone reuses it](img/rule.png)

1. **Look before you build.** Someone may already have made this building.
2. **Same size, same direction.** 1 unit = 1 metre, Y up, X east, Z south, origin on the ground.
3. **Say which real building it is**, with its Wikidata, OpenStreetMap or national number.
4. **Choose a licence.** Without one, people can look but not reuse.
5. **Keep the credit.** The author's name travels with the file.
6. **Give back.** If you improve a building, share your version and link the original.

The details are in the [specification](../docs/SPEC.md). Working with an AI assistant? Give it [this rule](../docs/AI-RULE.md): it will look for an existing building before modelling a new one.

## Add your project

Put a `place3d.json` at the root of your repository:

```json
{
  "type": "Feature",
  "geometry": { "type": "Point", "coordinates": [6.931, 46.99] },
  "properties": {
    "place3d": "0.1",
    "name": "My town in 3D",
    "level": "city",
    "url": "https://example.org"
  }
}
```

Then open an "Add a project" issue. Your project gets its point on the map and its link.

**To correct or remove an entry**, open an issue. A project that asks to be removed is removed, without discussion.

## Good to know

- The first entries come from public repositories, before their authors were asked. Listed projects are not affiliated with this one and keep all their rights.
- The rules and the schema are open (MIT), the [list](../list/places.geojson) too ([CC BY 4.0](../list/LICENSE.md)).
- Many entries were found through [Roam Here](https://roamhere.org), which publishes its data under CC0. Thank you. See also [Open City Travel](https://github.com/mjspeck/open-city-travel) and [3DMR](https://wiki.openstreetmap.org/wiki/3DMR).

## Who makes it

Created by [Kévin Bigeard](https://github.com/labige44), founder of **[Across The Line](https://www.acrosstheline.fr/)**, a sports platform for clubs, races and athletes.

Version 0.1, a draft: tell us what is missing.
