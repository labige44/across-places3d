# The other standards, and what we take from them

🇫🇷 [En français](fr/NORMES.md)

**A large part of what we describe already has words somewhere else.** This page keeps the list, by the organisation that publishes them, so that we stop inventing what exists. We read them at their source on 1 and 2 January 2027; where we read only a part, it says so. "Not found" means that we did not find it there, not that it does not exist.

## In short

| Subject | Already described by | So we |
|---|---|---|
| Buildings, roofs, heights | CityGML, CityJSON, INSPIRE, OpenStreetMap, Overture | keep the words of OpenStreetMap, which most free maps use |
| [**Inside**](#inside-a-building-the-same-thing-in-six-languages): levels, rooms, doors, stairs | IMDF, IndoorGML, CityGML, IFC, OpenStreetMap | take the words of IMDF, which fit public places best, and add the heights it does not have |
| Roads, lanes, lines on the ground, priorities | OpenDRIVE, Lanelet2, OpenStreetMap | keep our short file, and check that nothing important is missing |
| Stations, platforms | NeTEx, GTFS | [already took the words of NeTEx](STATIONS.md) |
| Airports, ports | AMXM, X-Plane, S-131 | will take them when we try a real one |
| A whole city in 3D, in pieces | 3D Tiles | already link to it, in `tiles` |
| The 3D file itself | glTF, OpenUSD | already use glTF (`.glb`) |
| [**Who made a model, and under which licence**](#who-made-a-model-and-under-which-licence) | 3DMR, glTF, schema.org | compare our words with theirs, before adding any more |
| Where a model stands, and which way it faces | GeoPose, KML, 3DMR | compare `anchor` with GeoPose |

**Corrected on 2 January 2027.** This page said that none of them gives the author and the licence of each model, its versions, or what is measured and guessed. That was wrong. [3DMR](https://3dmr.eu) keeps the author, the licence and every revision of a model; glTF can carry the author and the rights inside the 3D file; CityGML and INSPIRE say whether a height is measured or estimated.

**What we still have not found in one place**: all of that together, for a whole place and not for one model, in one short file that a person can write by hand.

## OGC, the world organisation for maps

| Standard | Licence | What it covers | For us |
|---|---|---|---|
| [CityGML 3.0](https://docs.ogc.org/is/20-010/20-010.html), 2021 | free to use | a whole city: buildings, rooms, storeys, furniture, roads down to one lane, railways, trees, bridges, and its history. Four levels of detail, outside and inside: LOD0 to LOD3. Each height says if it is `measured` or `estimated` | the most complete one. Large files, meant for cities and programs |
| [CityJSON 2.0](https://github.com/cityjson/specs), 2026 | text in CC0 | the main part of CityGML in JSON | the first one to **convert from**: whole cities are given in it |
| [3D Tiles 1.1](https://docs.ogc.org/cs/22-025r4/22-025r4.html), 2023, by Cesium | free of charge | a very large 3D scene, cut in pieces | `tiles` |
| [IMDF 1.0](https://docs.ogc.org/cs/20-094/index.html), 2021, by Apple | free of charge; Apple has its own page of conditions, stricter, to read before any use of the files | the map of the inside of an airport, a station, a shopping centre: levels, rooms, doors, lifts, shops | **our words for interiors.** It has no height at all |
| [IndoorGML 2.0](https://docs.ogc.org/is/22-045r5/22-045r5.html), 2025 | free to use | finding one's way inside: which room leads to which | for guiding people. We only read its introduction |
| [GeoPose 1.0](https://docs.ogc.org/is/21-056r11/21-056r11.html), 2023 | free of charge | where a thing stands and which way it faces, in a few lines of JSON | the one to compare with our `anchor` |
| [KML 2.3](https://docs.ogc.org/is/12-007r2/12-007r2.html), 2015 | free of charge | places on a globe. Its `Model` puts a 3D file at a place, with its `Location`, `Orientation` and `Scale`; it can also name an author (`atom:author`) | an easy way to show a place in a globe program |

## CEN, ISO and the European Union

| Standard | Licence | What it covers | For us |
|---|---|---|---|
| [NeTEx](https://github.com/NeTEx-CEN/NeTEx), with IFOPT (EN 28701) | files in GPL 3.0 | stops, stations, platforms, timetables | our words for [stations](STATIONS.md). The only one where we found the height of a platform |
| [INSPIRE, buildings](https://inspire-mif.github.io/technical-guidelines/data/bu/dataspecification_bu.html) and [transport](https://inspire-mif.github.io/technical-guidelines/data/tn/dataspecification_tn.html), 2024 | CC BY 4.0 | what public services must share: buildings, roads, railways, runways, ports | where to look first for official data in Europe |

## buildingSMART, for building sites

| Standard | Licence | What it covers | For us |
|---|---|---|---|
| [IFC 4.3](https://ifc43-docs.standards.buildingsmart.org/) | CC BY-ND 4.0 | everything needed to build: rooms, doors, windows, stairs, pipes, and since 4.3 roads and railways | when an architect gives a file: turn it into a `.glb`, and link the original in `downloads` |

## OpenStreetMap and Overture

| Standard | Licence | What it covers | For us |
|---|---|---|---|
| [Simple 3D Buildings](https://wiki.openstreetmap.org/wiki/Simple_3D_Buildings) | data in ODbL | parts of a building, height, shape and colour of the roof | read by `from-osm` |
| [Simple Indoor Tagging](https://wiki.openstreetmap.org/wiki/Simple_Indoor_Tagging) | data in ODbL | levels, rooms, corridors, walls, doors, lifts | read by `from-osm` |
| [Lanes](https://wiki.openstreetmap.org/wiki/Key:lanes) | data in ODbL | number of lanes, width, arrows, speed | read by `from-osm` |
| [Overture](https://docs.overturemaps.org/schema/), every month | data in ODbL for buildings and roads | the buildings of the world, with height, roof, façade colour, number of floors | another source of outlines, where OpenStreetMap has little |

## Roads and self-driving cars

| Standard | By | Licence | What it covers | For us |
|---|---|---|---|---|
| [OpenDRIVE 1.9](https://publications.pages.asam.net/standards/ASAM_OpenDRIVE/ASAM_OpenDRIVE_Specification/v1.9.0/specification/index.html), 2026 | ASAM | free of charge | the closest to our [roads](ROADS.md): lanes, painted lines, side of the road, speed, priorities, crossings, bridges, parking, and rails | compare field by field. It writes a road as a curve, we write points |
| [Lanelet2](https://github.com/fzi-forschungszentrum-informatik/Lanelet2) | FZI | BSD-3 | lanes one by one, and who goes first | the same idea as our `traffic` |

## Railways and public transport

| Standard | By | Licence | What it covers | For us |
|---|---|---|---|---|
| [GTFS](https://gtfs.org/documentation/schedule/reference/), 2026 | open, used worldwide | open | timetables, and the way inside a station: stairs, lifts, moving walkways, ticket gates, with width and number of steps | how to go from the street to the platform |
| [railML 3.4](https://www.railml.org/), 2026 | railML.org | free of charge | tracks, signals, timetables for the railway companies. We only read its presentation | not needed to draw a station |
| [RailTopoModel](https://en.wikipedia.org/wiki/RailTopoModel) | UIC | to check | which track leads to which. Only read about on Wikipedia | not needed to draw a station |

## Airports and ports

| Standard | By | What it covers | For us |
|---|---|---|---|
| [AMXM](https://amxm.aero/) | EUROCAE and RTCA | runways, taxiways, aircraft stands. We only read its presentation | for the day we try an airport |
| [apt.dat](https://developer.x-plane.com/article/airport-data-apt-dat-12-00-file-format-specification/) | X-Plane | the same, in a text file anyone can read | the easiest to read |
| [S-131](https://iho.int/en/s-100-based-product-specifications) | IHO | the plan of a port and its services | we have not read how it describes a berth |

## The 3D file

| Standard | By | For us |
|---|---|---|
| [glTF 2.0](https://github.com/KhronosGroup/glTF), also ISO/IEC 12113 | Khronos | the models we link to, in `.glb` |
| [OpenUSD](https://openusd.org/release/index.html) | Alliance for OpenUSD | large scenes, for films. Useful to send a place to a studio |
| [glTF 2.1](https://www.khronos.org/blog/introducing-gltf-2.1-with-complex-scenes), **a draft**, no release date found | Khronos | one file that calls others, and a package that holds them all. To follow: it may replace a part of what we do by hand |

## Who made a model, and under which licence

| Already written by | What it keeps | For us |
|---|---|---|
| [3DMR](https://3dmr.eu), the 3D Model Repository linked to OpenStreetMap ([code](https://github.com/fossgis/3dmr) in CC0) | `.glb` models with author, licence, every revision, source, place, rotation, scale and OpenStreetMap tags. Two licences only: CC0, or CC BY 4.0 with attribution to "3D Model Repository". 143 models on 2 January 2027, 140 of them with a place | the closest to what we do for a single building. We already write its number, in `sameAs` (`3dmr`) |
| [glTF, `KHR_xmp_json_ld`](https://github.com/KhronosGroup/glTF/blob/main/extensions/2.0/Khronos/KHR_xmp_json_ld/README.md), ratified by Khronos | author (`dc:creator`), rights (`dc:rights`), date, title, for the whole file or for one object in it | the credit travels inside the `.glb`. Plain glTF 2.0 also has one line for it: `asset.copyright` |
| [schema.org, `3DModel`](https://schema.org/3DModel) | `author`, `license`, `version`, `contentLocation`, the words search engines read | for the web page of a place |

We have not checked how 3DMR treats two models of the same building made by two people.

## Inside a building: the same thing in six languages

| Here | IMDF | CityGML 3 | IFC 4.3 | OpenStreetMap | GTFS |
|---|---|---|---|---|---|
| a level: `index`, `y`, `height` | `Level`: `ordinal`, no height | `Storey` | `IfcBuildingStorey` | `level` | `level_index` |
| `rooms` | `Unit`, and its `category` | `BuildingRoom` | `IfcSpace` | `indoor=room`, `area`, `corridor` | |
| `openings`: door, window | `Opening`, with `door` | `Door`, `Window` | `IfcDoor`, `IfcWindow` | `door`, `window` | |
| `walls` | | `InteriorWallSurface` | `IfcWall` | `indoor=wall` | |
| `circulation`: stair | `stairs`, `steps` | | `IfcStair` | `stairs` | `pathway_mode` 2 |
| `elevator`, `escalator` | same words | | `ELEVATOR`, `ESCALATOR` | `highway=elevator` | 5 and 4 |
| `moving_walkway` | `movingwalkway` | | `MOVINGWALKWAY` | | 3 |
| `objects` | `Fixture`, `Amenity` | `BuildingFurniture` | `IfcFurniture` | | |
| who is in the room | `Occupant`: shop, hours | | | `shop`, `opening_hours` | |

An empty box means: not looked for, or not found.

**What the comparison already gave.** The moving walkway was missing here, and three standards have it: it is in the [working version](VERSIONS.md#try-what-comes-next).

**Words that IMDF has and we do not yet**: passport control, check-in desk, boarding gate, ticket gate, information desk, arrivals hall, first aid room, baby changing. They come with the first station or airport whose inside we describe.

## Still to do

- **Read a CityJSON file**, and turn a building into ours. It would open many cities at once.
- **Read and write IMDF**, for the inside of stations.
- Compare with OpenDRIVE, field by field.
- Compare with 3DMR, GeoPose and schema.org, field by field, and drop what we invented for nothing.
- Read: the inside of IndoorGML, the berths of S-131, the indoor maps of the Japanese state (GSI), whose site refused our program.

Do you know another one, or is something wrong here? [Tell us](CONTRIBUTING.md). These names belong to their owners. This project is not affiliated with any of them, and copies none of their files.
