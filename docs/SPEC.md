# place3d.json, version 0.1 (draft)

One file per 3D project, at the root of its repository. It says which real place the project shows, which buildings it knows, and which ones others may reuse.

The file is a [GeoJSON](https://geojson.org/) `Feature`, so any map tool can open it. The [JSON Schema](../schema/place3d.schema.json) is the reference; this page explains it.

## The place

`geometry` is a point or an outline, longitude first (WGS84).

| Property | Required | Meaning |
|---|---|---|
| `place3d` | yes | Format version, `"0.1"` |
| `name` | yes | Name of the project |
| `level` | yes | `world`, `region`, `city`, `district`, `street`, `building`, `floor` or `room` |
| `url` or `repository` | one of them | Where to see it, where it lives |
| `alternateNames`, `description` | no | Other names, one line about the place |
| `country` | no | Country of the place, as an ISO 3166-1 alpha-2 code (`IT`, `US`) |
| `period` | no | The time shown: `present` or a year |
| `license` | no | `code` and `models`, as [SPDX identifiers](https://spdx.org/licenses/) |
| `image` | no | `url`, `license` and `credit`, all three |
| `sources` | no | Data the project is built from |
| `buildings` | no | Buildings the project knows |
| `uses` | no | Buildings taken from other projects |

Extra properties start with `x-`.

Only real places are listed.

## Buildings

Each building has an `id` and an `anchor`: the point on the ground at its centre (`lat`, `lon`, optional `altitude` in metres).

`sameAs` says which real building it is, with one or more of `wikidata`, `osm`, `national` (register and number), `overture` or `3dmr`. Two entries are the same building when they share one of these numbers. Without any, anchors less than 15 m apart are a likely match, to be checked by eye.

`model` is the shared file:

- glTF binary (`.glb`);
- 1 unit = 1 metre;
- +Y up, +X east, +Z south;
- origin at the anchor;
- `license` is required, `credits` travel with the file.

A building without `model` is listed but cannot be reused.

`detail` (`volume`, `facades`, `detailed`, `interior`), `style` (`realistic`, `lowpoly`, `voxel`, `cartoon`, `other`) and `period` help choose between two models of one building.

## Reuse

- `uses` lists the buildings you took, as `address-of-their-place3d.json#building-id`, with `changed: true` if you edited the file.
- If you rework someone's building and share your version, set `derivedFrom` to theirs.
- Respect the model licence: keep its credits, and its conditions.

## Licences

Each author chooses. **CC BY 4.0** is suggested: anyone may reuse the building, and must credit its author. A model without a licence can be seen, not reused. A model under a non-commercial licence is only linked from the map website, never displayed there.
