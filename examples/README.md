# Ten examples

The outdoors first, then the smallest files, then the inside. All are valid, and all but two are real places.

## The outdoors

### [Place de l'Étoile, Paris](9-paris-etoile/place3d.json)

Twelve avenues, a ring with twelve lanes that gives way to whoever arrives, traffic on the right.

| The place | Its plan | Its 3D |
|---|---|---|
| ![From the sky](https://thumb.wikimedia.org/wikipedia/commons/thumb/7/79/Paris_-_Orthophotographie_-_2018_-_Place_Charles-de-Gaulle_01.jpg/960px-Paris_-_Orthophotographie_-_2018_-_Place_Charles-de-Gaulle_01.jpg) | ![Plan with sizes](9-paris-etoile/plan.svg) | ![In 3D](../.github/img/world-paris.jpg) |

[Sizes](9-paris-etoile/measures.md) · [Lanes for a game](9-paris-etoile/roads.json) · [Moving traffic](9-paris-etoile/traffic.svg) · in French: [plan](9-paris-etoile/plan.fr.svg), [sizes in metres](9-paris-etoile/measures.fr.md)

### [Trafalgar Square, London](10-london-trafalgar/place3d.json)

Traffic on the left, limits in miles per hour, a square with its statues, benches and lamps.

| The place | Its plan | Its 3D |
|---|---|---|
| ![From the air](https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5b/Trafalgar_Square_-_panoramio_%281%29.jpg/960px-Trafalgar_Square_-_panoramio_%281%29.jpg) | ![Plan with sizes](10-london-trafalgar/plan.svg) | ![In 3D](../.github/img/world-london.jpg) |

[Sizes](10-london-trafalgar/measures.md) · [Lanes for a game](10-london-trafalgar/roads.json) · [Moving traffic](10-london-trafalgar/traffic.svg) · in French: [plan](10-london-trafalgar/plan.fr.svg), [sizes in metres](10-london-trafalgar/measures.fr.md)

### [Place Stanislas, Nancy](4-square/place3d.json)

A square for people on foot: ground, streets, buildings, trees, lamps.

| The place | Its plan |
|---|---|
| ![Place Stanislas](https://thumb.wikimedia.org/wikipedia/commons/thumb/c/cd/Nancy_Place_Stanislas_BW_2015-07-18_14-00-16.jpg/960px-Nancy_Place_Stanislas_BW_2015-07-18_14-00-16.jpg) | ![Plan with sizes](4-square/plan.svg) |

[Sizes](4-square/measures.md) · in French: [plan](4-square/plan.fr.svg), [sizes in metres](4-square/measures.fr.md)

## All of them

| | What it shows | Real? |
|---|---|---|
| [1. A card](1-card/place3d.json) | The minimum: a project, its position, its link, its licence. Barcelona 3D | yes |
| [2. A building](2-building/place3d.json) | Outline, height, numbers in two countries, a `.glb` to share. Castle of Saint-Gingolph | yes |
| [3. Shared models](3-shared-models/place3d.json) | Seven files by someone else, described where they are and put right with `adjust`. Barcelona 3D | yes |
| [4. A square](4-square/place3d.json) | Ground, streets, buildings, trees, lamps. Made in one command. Place Stanislas, Nancy | yes |
| [5. An interior](5-interior/place3d.json) | Four levels, rooms, doors, stairs, and two `.glb`. Castle of Chenonceau | yes |
| [6. A castle in its gardens](6-complete/place3d.json) | The castle of example 5 reused in its gardens, with a visit, viewpoints and materials | yes |
| [7. Every field](7-every-field/place3d.json) | An invented hamlet in the ocean that uses every field once, to test a reader. Its addresses in `example.org` lead nowhere | **no** |
| [8. Placement](8-placement/place3d.json) | Figures in the ocean, turned and placed in every way, and [where each must stand](8-placement/expected.json), to test a loader | **no** |
| [9. A big roundabout](9-paris-etoile/place3d.json) | Roads, lanes, lights and limits, on the right. Place de l'Étoile, Paris | yes |
| [10. A district](10-london-trafalgar/place3d.json) | The same on the left, in miles per hour. Trafalgar Square, London | yes |

## The inside: Chenonceau

| The castle | Its gardens | Its ground floor |
|---|---|---|
| ![The castle of Chenonceau](https://thumb.wikimedia.org/wikipedia/commons/thumb/3/3d/Chateau_de_Chenonceau_-_Long_Exposure.jpg/960px-Chateau_de_Chenonceau_-_Long_Exposure.jpg) | ![Plan of the gardens](6-complete/plan.svg) | ![Plan of the ground floor](5-interior/level-l0.svg) |

The rooms were drawn by **volunteers of OpenStreetMap**, not by an architect. The gallery shows what it is worth: 64 × 8.1 m here, 60 × 6 m according to [Wikipedia](https://fr.wikipedia.org/wiki/Ch%C3%A2teau_de_Chenonceau). Good to find one's way, not to build. [How plans are made](../docs/MEASURES.md#plans-of-an-inside).

The other levels: [cellars](5-interior/level-b1.svg), [first floor](5-interior/level-l1.svg), [second floor](5-interior/level-l2.svg), [every size](5-interior/measures.md).

## What is exact and what is not

- Positions, outlines, streets and rooms are those of OpenStreetMap in December 2026. Nobody measured them on site.
- **Roads**: names, directions and most limits come from the map. The width of the lanes is the usual one, and the plans mark with `≈` what was worked out.
- **Buildings**: many have a number of floors and no height, which is then worked out. Others have neither: they are drawn paler, at the usual height of their neighbours.
- In Chenonceau, the heights of the floors are **estimated**, and there is no furniture.
- The 3D is made of plain volumes, by `place3d.py build`. It shows the format, not the beauty of the places.

## Licences

| Example | Licence | Credit |
|---|---|---|
| 1, 7, 8 | CC0 1.0 | none needed |
| 2, 4, 5, 6, 9, 10 | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) | © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) |
| 3 | the description: ODbL 1.0; the models: [MIT](https://github.com/orbitaloop/barcelona-3d) | © OpenStreetMap contributors; Simple AI Studio (Barcelona 3D) |

Example 3 only points to the models: none is copied here. Barcelona 3D is not affiliated with this project.

**Photos**, shown from Wikimedia Commons, not copied here:

| Photo | Author | Licence |
|---|---|---|
| [Place de l'Étoile](https://commons.wikimedia.org/wiki/File:Paris_-_Orthophotographie_-_2018_-_Place_Charles-de-Gaulle_01.jpg) | IGN, BD ORTHO 2018 | [Licence Ouverte](https://www.etalab.gouv.fr/licence-ouverte-open-licence) |
| [Trafalgar Square](https://commons.wikimedia.org/wiki/File:Trafalgar_Square_-_panoramio_(1).jpg) | Ed Parsons | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| [Place Stanislas](https://commons.wikimedia.org/wiki/File:Nancy_Place_Stanislas_BW_2015-07-18_14-00-16.jpg) | Berthold Werner | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| [Chenonceau](https://commons.wikimedia.org/wiki/File:Chateau_de_Chenonceau_-_Long_Exposure.jpg) | Eric Kilby | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
