# Eight examples

From the simplest to the richest. All are valid, and all but the last two are real places.

| | What it shows | Real? |
|---|---|---|
| [1. A card](1-card/place3d.json) | The minimum: a project, its position, its link, its licence. Barcelona 3D | yes |
| [2. A building](2-building/place3d.json) | Outline, height, numbers in two countries, a `.glb` to share. Castle of Saint-Gingolph | yes |
| [3. Shared models](3-shared-models/place3d.json) | Seven files by someone else, described where they are and put right with `adjust`. Barcelona 3D | yes |
| [4. A square](4-square/place3d.json) | Ground, streets, buildings, trees, lamps. Made in one command. Place Stanislas, Nancy | yes |
| [5. An interior](5-interior/place3d.json) | Four levels, rooms, doors, stairs, and two `.glb`. Castle of Chenonceau | yes |
| [6. A whole place](6-complete/place3d.json) | The castle of example 5 reused in its gardens, with a visit, viewpoints and materials | yes |
| [7. Every field](7-every-field/place3d.json) | An invented hamlet in the ocean that uses every field once, to test a reader. Its addresses in `example.org` lead nowhere | **no** |
| [8. Placement](8-placement/place3d.json) | Figures in the ocean, turned and placed in every way, and [where each must stand](8-placement/expected.json), to test a loader | **no** |

| Place Stanislas | Chenonceau and its gardens |
|---|---|
| ![Plan of Place Stanislas](4-square/plan.svg) | ![Plan of Chenonceau](6-complete/plan.svg) |

## What is exact and what is not

- Positions, outlines, streets and rooms are those of OpenStreetMap in December 2026. Nobody measured them on site.
- In Chenonceau, the heights of the floors are **estimated**. The rooms and the doors were mapped by visitors; the furniture was not.
- Around Place Stanislas, most buildings have a number of floors and no height: the height is worked out from it, or missing.
- The `.glb` of examples 2, 5 and 7 are plain volumes, made by `place3d.py build`. They show the format, not the beauty of the places.

## Licences

| Example | Licence | Credit |
|---|---|---|
| 1, 7, 8 | CC0 1.0 | none needed |
| 2, 4, 5, 6 | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) | © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) |
| 3 | the description: ODbL 1.0; the models: [MIT](https://github.com/orbitaloop/barcelona-3d) | © OpenStreetMap contributors; Simple AI Studio (Barcelona 3D) |

Example 3 only points to the models: none is copied here. Barcelona 3D is not affiliated with this project.
