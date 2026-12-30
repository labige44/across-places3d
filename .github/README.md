# Across Place 3D

An open list of places rebuilt in 3D, and one small file so that a building made once can serve everyone.

Created and maintained by [Kévin Bigeard](https://github.com/labige44), founder of [Across The Line](https://acrosstheline.fr).

- **The list**: [`list/places.geojson`](../list/places.geojson). GitHub shows it as a map.
- **The file**: each project puts a `place3d.json` at the root of its repository. See the [specification](../docs/SPEC.md), the [schema](../schema/place3d.schema.json) and an [example](../examples/invented.place3d.json).
- **The rule for AI assistants**: [`AI-RULE.md`](../docs/AI-RULE.md), so that your assistant looks for an existing building before modelling a new one.

Version 0.1, a draft: tell us what is missing.

## Why

- Do not rebuild what exists: hours and AI credits are kept for the rest.
- Worlds that fit together: same scale, same orientation, the same real building recognised.
- Be found: every project has its point on the map and its link.
- Keep the credit: the author's name travels with the file.
- Get improvements back when someone remakes your church tower better and shares it.
- Keep several periods of one street side by side.

It is mainly meant for open source projects. Closed projects can be listed too: the list only points to them.

## Add your project

1. Put a `place3d.json` at the root of your repository. The smallest valid one:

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

2. Open an "Add a project" issue, or a pull request that adds your entry to the list.

Buildings you want others to reuse go in the same file: see [the specification](../docs/SPEC.md#buildings).

## Remove or correct an entry

Open an issue. A project that asks to be removed is removed, without discussion.

## What is in the list

Facts only: a name, a place, a link and a licence. The first entries were added from public repositories, before their authors were asked. Listed projects are not affiliated with this one and keep all their rights.

## The map website

Across The Line will run a website that displays this list, with a few ads. That website is not open source. The list and the format are, and anyone can build another one on top of them.

## Related

[Roam Here](https://roamhere.org) lists hundreds of 3D places open in a browser. Many entries of our list were found through its data, which it publishes under CC0. Thank you.

[Open City Travel](https://github.com/mjspeck/open-city-travel) links city projects whose owners chose to join.

[3DMR](https://wiki.openstreetmap.org/wiki/3DMR), the OpenStreetMap 3D model repository, collects single models. Across Place 3D describes whole projects, which stay with their authors. Both use the same orientation, so a file can move from one to the other.

## Licences

| What | Licence |
|---|---|
| Format, schema, AI rule | MIT |
| The list | [CC BY 4.0](../list/LICENSE.md) |
| Shared buildings | chosen by each author, CC BY 4.0 suggested |
