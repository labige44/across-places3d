# Fourteen examples

The outdoors first, then the smallest files, then the inside. All are valid, and nine are real places.

## The outdoors

### [Place de l'Étoile, Paris](9-paris-etoile/places3d.json)

Twelve avenues, a ring with eight lanes and no painted line that gives way to whoever arrives, traffic on the right.

| The place | Its plan | Its 3D |
|---|---|---|
| ![From the sky](https://thumb.wikimedia.org/wikipedia/commons/thumb/7/79/Paris_-_Orthophotographie_-_2018_-_Place_Charles-de-Gaulle_01.jpg/960px-Paris_-_Orthophotographie_-_2018_-_Place_Charles-de-Gaulle_01.jpg) | ![Plan with sizes](9-paris-etoile/plan.svg) | ![In 3D](../.github/img/world-paris.jpg) |

[Sizes](9-paris-etoile/measures.md) · [Lanes for a game](9-paris-etoile/roads.json) · [Moving traffic](9-paris-etoile/traffic.svg) · in French: [plan](9-paris-etoile/plan.fr.svg), [sizes in metres](9-paris-etoile/measures.fr.md)

### [Trafalgar Square, London](10-london-trafalgar/places3d.json)

Traffic on the left, limits in miles per hour, a square with its statues, benches and lamps.

| The place | Its plan | Its 3D |
|---|---|---|
| ![From the air](https://thumb.wikimedia.org/wikipedia/commons/thumb/5/5b/Trafalgar_Square_-_panoramio_%281%29.jpg/960px-Trafalgar_Square_-_panoramio_%281%29.jpg) | ![Plan with sizes](10-london-trafalgar/plan.svg) | ![In 3D](../.github/img/world-london.jpg) |

[Sizes](10-london-trafalgar/measures.md) · [Lanes for a game](10-london-trafalgar/roads.json) · [Moving traffic](10-london-trafalgar/traffic.svg) · in French: [plan](10-london-trafalgar/plan.fr.svg), [sizes in metres](10-london-trafalgar/measures.fr.md)

### [Montmartre, Paris](13-paris-montmartre/places3d.json)

A hill: 66 m from the boulevard to the top, stairs at 43 %, houses held by their base. Its métro door leads to the Étoile.

| The place | Its plan, with contour lines | Its 3D |
|---|---|---|
| ![The Sacré-Cœur above its stairs](https://thumb.wikimedia.org/wikipedia/commons/thumb/c/c5/Le_sacre_coeur.jpg/960px-Le_sacre_coeur.jpg) | ![Plan with sizes](13-paris-montmartre/plan.svg) | ![In 3D](../.github/img/slope-paris.jpg) |

[Sizes and slopes](13-paris-montmartre/measures.md) · [How slopes work](../docs/SLOPES.md) · in French: [plan](13-paris-montmartre/plan.fr.svg), [sizes in metres](13-paris-montmartre/measures.fr.md)

### [Place Stanislas, Nancy](4-square/places3d.json)

A square for people on foot: ground, streets, buildings, trees, lamps.

| The place | Its plan |
|---|---|
| ![Place Stanislas](https://thumb.wikimedia.org/wikipedia/commons/thumb/c/cd/Nancy_Place_Stanislas_BW_2015-07-18_14-00-16.jpg/960px-Nancy_Place_Stanislas_BW_2015-07-18_14-00-16.jpg) | ![Plan with sizes](4-square/plan.svg) |

[Sizes](4-square/measures.md) · in French: [plan](4-square/plan.fr.svg), [sizes in metres](4-square/measures.fr.md)

## Models that get better

| The Arc, version 1 | Version 2 | Version 3 |
|---|---|---|
| ![A block with a square opening](../.github/img/version-arc-v1.jpg) | ![The Arc with its vaults and statues](../.github/img/version-arc-v2.jpg) | ![The Arc with its blocks of stone](../.github/img/version-arc-v3.jpg) |

- **[Place de l'Étoile](9-paris-etoile/places3d.json)** holds every version of its Arc, its trees and its cars. Look: `python3 tools/places3d.py versions examples/9-paris-etoile/places3d.json`.
- **[Trees and cars to take](11-trees-and-cars/places3d.json)** is a collection. The Étoile, Trafalgar Square and Archtown take theirs from it.
- **[Archtown](12-another-world/places3d.json)** is an invented town, **behind on purpose**: six things have a newer version at their author's, and two can also be had in light. Copy it, then try `outdated` and `update`.

The recipes are here too: [the Arc](9-paris-etoile/recipes/arc.py), [the trees](11-trees-and-cars/recipes/trees.py), [the cars](11-trees-and-cars/recipes/cars.py). They draw with [tools/shapes.py](../tools/shapes.py): boxes, vaults, trunks, wheels, and pictures made by numbers. Each can draw a [light or a detailed quality](../docs/QUALITY.md) of the same thing. Change one, run it, and `add` the next number. Or use Blender, or any other tool: the format does not care. [How it works](../docs/IMPROVE.md).

## All of them

| | What it shows | Real? |
|---|---|---|
| [1. A card](1-card/places3d.json) | The minimum: a project, its position, its link, its licence. Barcelona 3D | yes |
| [2. A building](2-building/places3d.json) | Outline, height, numbers in two countries, a `.glb` to share. Castle of Saint-Gingolph | yes |
| [3. Shared models](3-shared-models/places3d.json) | Seven files by someone else, described where they are and put right with `adjust`. Barcelona 3D | yes |
| [4. A square](4-square/places3d.json) | Ground, streets, buildings, trees, lamps. Made in one command. Place Stanislas, Nancy | yes |
| [5. An interior](5-interior/places3d.json) | Four levels, rooms, doors, stairs, and two `.glb`. Castle of Chenonceau | yes |
| [6. A castle in its gardens](6-complete/places3d.json) | The castle of example 5 reused in its gardens, with a visit, viewpoints and materials | yes |
| [7. Every field](7-every-field/places3d.json) | An invented hamlet in the ocean that uses every field once, to test a reader. Its addresses in `example.org` lead nowhere | **no** |
| [8. Placement](8-placement/places3d.json) | Figures in the ocean, turned and placed in every way, and [where each must stand](8-placement/expected.json), to test a loader | **no** |
| [9. A big roundabout](9-paris-etoile/places3d.json) | Roads, lanes, lights and limits, on the right. Place de l'Étoile, Paris | yes |
| [10. A district](10-london-trafalgar/places3d.json) | The same on the left, in miles per hour. Trafalgar Square, London | yes |
| [11. A collection](11-trees-and-cars/places3d.json) | Three trees and five cars to take, that stand nowhere, each with its versions and a light quality | **no** |
| [12. Another world](12-another-world/places3d.json) | A game world that took its arch, trees and cars elsewhere, and is not up to date | **no** |
| [13. A hill](13-paris-montmartre/places3d.json) | The real slope, streets, stairs and contour lines, an architect, a door to example 9. Montmartre, Paris | yes |
| [14. Three ways to stand](14-slope/places3d.json) | The same house on a slope and on ground made flat, and a bridge that passes over | **no** |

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
- **Montmartre**: a point of the ground every 5 m, from IGN. Between two points it goes evenly, so a retaining wall becomes a steep bank. The pond, mapped flat, is dug at its lowest side. Its cars are `decor`.
- In Chenonceau, the heights of the floors are **estimated**, and there is no furniture.
- **The Arc de Triomphe**: its outside comes from the map, its two vaults from published sizes ([Wikipedia](https://fr.wikipedia.org/wiki/Arc_de_triomphe_de_l%27%C3%89toile)). Its statues, its reliefs and its stones are drawn to suggest them, not copied.
- **The trees and the cars** are the same everywhere: the place says where a tree stands, not what this one looks like. The cars have no brand.
- The other buildings are plain volumes, by `places3d.py build`. They show the format, not the beauty of the places.

## Licences

| Example | Licence | Credit |
|---|---|---|
| 1, 7, 8, 11, 12, 14 | CC0 1.0, except the arch of 12: ODbL 1.0 | none needed; for the arch, © OpenStreetMap contributors |
| 2, 4, 5, 6, 9, 10, 13 | [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/); the ground of 13: [Licence Ouverte 2.0](https://www.etalab.gouv.fr/licence-ouverte-open-licence) | © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright); for the ground, [IGN, RGE ALTI](https://geoservices.ign.fr/rgealti) |
| 3 | the description: ODbL 1.0; the models: [MIT](https://github.com/orbitaloop/barcelona-3d) | © OpenStreetMap contributors; Simple AI Studio (Barcelona 3D) |

Example 3 only points to the models: none is copied here. Barcelona 3D is not affiliated with this project.

**Photos**, shown from Wikimedia Commons, not copied here:

| Photo | Author | Licence |
|---|---|---|
| [Place de l'Étoile](https://commons.wikimedia.org/wiki/File:Paris_-_Orthophotographie_-_2018_-_Place_Charles-de-Gaulle_01.jpg) | IGN, BD ORTHO 2018 | [Licence Ouverte](https://www.etalab.gouv.fr/licence-ouverte-open-licence) |
| [Trafalgar Square](https://commons.wikimedia.org/wiki/File:Trafalgar_Square_-_panoramio_(1).jpg) | Ed Parsons | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| [Sacré-Cœur](https://commons.wikimedia.org/wiki/File:Le_sacre_coeur.jpg) | Tonchino | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| [Place Stanislas](https://commons.wikimedia.org/wiki/File:Nancy_Place_Stanislas_BW_2015-07-18_14-00-16.jpg) | Berthold Werner | [CC BY-SA 3.0](https://creativecommons.org/licenses/by-sa/3.0/) |
| [Chenonceau](https://commons.wikimedia.org/wiki/File:Chateau_de_Chenonceau_-_Long_Exposure.jpg) | Eric Kilby | [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
