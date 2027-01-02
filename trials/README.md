# Trials: the format on other people's worlds

🇫🇷 [En français](../docs/fr/ESSAIS.md)

The format gets better when it meets buildings we did not make. We took **eleven landmarks from five public projects**, put each one in a neighbourhood that our tool made from the map, and looked.

| | |
|---|---|
| ![Big Ben and the London Eye](../.github/img/trial-london.jpg) | ![The Great Wheel of Seattle](../.github/img/trial-seattle.jpg) |
| **London.** Elizabeth Tower and the London Eye, by [Open 3D London](https://github.com/maxharrison/open-3d-london), CC BY-SA 4.0. [File](london/places3d.json) | **Seattle.** The Great Wheel, by [Open Seattle](https://github.com/mjspeck/open-seattle), MIT. [File](seattle/places3d.json) |
| ![The Jefferson Memorial](../.github/img/trial-washington.jpg) | ![The Ascension Cathedral](../.github/img/trial-almaty.jpg) |
| **Washington.** The Jefferson Memorial, by [Open DC](https://github.com/gregmiller00/open-dc), MIT. [File](washington/places3d.json) | **Almaty.** The Ascension Cathedral, by [Almaty 3D](https://github.com/Talentless-Studio/almaty-3d), MIT. [File](almaty/places3d.json) |
| ![The cathedral of Puebla](../.github/img/trial-puebla.jpg) | |
| **Puebla.** The cathedral and the town hall, by [Puebla Centro 3D](https://github.com/zach-is-my-name/puebla-centro-3d), MIT. [File](puebla/places3d.json) | |

The monuments are theirs. The plain buildings, the streets and the trees around are ours, from © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). These projects are not affiliated with this one.

## A station

![The station of Saarbrücken](../.github/img/trial-saarbruecken.jpg)

**Saarbrücken, Germany.** Ten platforms: their shape from the map, their height and length from [DB InfraGO](https://github.com/dbinfrago/openstation-docs) (CC0), joined by their official number. [File](saarbruecken/places3d.json), [working version](saarbruecken/places3d.next.json), [what it taught](../docs/STATIONS.md#tried-for-real-saarbr%C3%BCcken).

![The station of Couëron](../.github/img/trial-coueron.jpg)

**Couëron, France.** A small station, where nobody publishes the height of the platforms: measured in the laser survey of [IGN](https://geoservices.ign.fr/lidarhd) (etalab-2.0), with the tracks of [SNCF](https://ressources.data.sncf.com/explore/dataset/liste-des-quais/) (ODbL). [File](coueron/places3d.json), [working version](coueron/places3d.next.json), [what it taught](../docs/STATIONS.md#tried-for-real-cou%C3%ABron-a-small-station).

## What was done

- **London, Almaty, Puebla**: nothing is copied here. The file links to the models of the authors, at a fixed version, with their checksum.
- **Seattle**: the wheel is drawn by a program. We drew it again from its figures, into a [`.glb`](seattle/models/great_wheel.glb) of 0.3 MB.
- **Washington**: the memorial is kept as data, in three qualities. We turned two of them into [`.glb`](washington/models/jefferson.glb) files, and put the zero on the ground: the authors have it on the floor of the memorial, 7 m higher.

Ten stand on the outline of the real building in OpenStreetMap. The Great Wheel is 7 m from the outline drawn there, and 2.5 m from its point: its authors placed it from laser measures, so we kept their place. No code of these projects was run.

## What the trials taught

| Seen | Answer |
|---|---|
| Every project has its own north: turned by hand in Almaty, the British grid in London (1.5° off), the grid of the State in Seattle (1.1° off) | `adjust.heading` is enough |
| Two or three files for the same building, for near and far | `model.qualities` is enough |
| In London, the code is MIT but the models are CC BY-SA | `model.license`, one for each model |
| A tower takes the place of 83 pieces of the map | `replaces` is enough |
| **A wheel is an object, and it also hides things on the map**: 439 pieces in London, the canopy in Seattle | missing. Two projects need it: `replaces` on an object is now in the [working version](../docs/VERSIONS.md), tried in [London](london/places3d.next.json) and [Seattle](seattle/places3d.next.json) |
| In Puebla, every model is called `lod1.glb` | our tool mixed them up. Repaired |
| No word for a memorial one can walk in | `memorial` added |
| The bay of Seattle is drawn as land | our tool does not draw the sea yet |
| Seven projects in Mexico write the same small file for each landmark, 223 in all | nothing reads it yet: a converter would be useful |

## Add a trial

Your own project is the best one: [add a `places3d.json`](../docs/GUIDE-AUTHORS.md), then [tell us what it could not say](../docs/CONTRIBUTING.md#change-the-format). To describe someone else's, read [before writing](../docs/invitation.md#before-writing) first. An author who does not want to be here only has to say so.

## Licences

The descriptions are under the [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/). The models keep the licence of their authors:

- `seattle/models`: MIT, © 2026 Open Seattle contributors ([text](seattle/models/LICENSE)). Measures: U.S. Geological Survey.
- `washington/models`: MIT, © 2026 Open DC contributors ([text](washington/models/LICENSE)). Many outlines: DC Open Data.
- `coueron/terrain`: Licence Ouverte 2.0 (etalab-2.0), IGN, RGE ALTI.
- The picture of London shows CC BY-SA 4.0 models: it is under the same licence.
