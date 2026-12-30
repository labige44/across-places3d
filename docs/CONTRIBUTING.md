# Contributing

## Add a project

Add one `Feature` to `list/places.geojson`, or open an "Add a project" issue and we do it.

- The place is real.
- Facts only: name, place, link, licence.
- An image only if your `place3d.json` declares it, with its licence and credit.
- No personal data beyond the public link to the project.
- No project that copies someone else's work: it is removed as soon as it is reported.
- One entry per project, sorted by the place's name.

## Fix or remove an entry

Open an issue. A removal asked by the author is done without discussion, and the project is not added again.

## Change the format

Open an issue with a real case the current version cannot describe.

## Check your files

```sh
pipx run check-jsonschema --schemafile schema/place3d.schema.json examples/*.json
pipx run check-jsonschema --schemafile schema/list.schema.json list/places.geojson
```
