# Every field

Written by `tools/sync.py` from the [schema](https://github.com/labige44/across-places3d/blob/master/schema/places3d.schema.json): do not edit by hand. The rules that link fields together are in the [specification](https://github.com/labige44/across-places3d/blob/master/docs/SPEC.md).

Lengths are in metres, angles in degrees clockwise. `geometry` and `anchor` are positions on Earth; `outline`, `at` and `line` are metres from the anchor of the building, x to its right and z towards its front.

- **The place**: [The file](#file), [properties (the place)](#place), [anchor](#anchor), [sameAs](#sameas), [number in a register](#registernumber), [credit](#credit), [source](#source), [image](#image)
- **3D files**: [model](#model), [qualities (of a model)](#quality), [versions (of a model)](#version), [contract (what never changes)](#contract), [variant](#variant), [download](#download)
- **Roads**: [way](#way), [traffic](#traffic), [control](#control), [restriction](#restriction)
- **Ground**: [terrain](#terrain), [ground (how a thing stands)](#footing), [area](#area), [trees](#trees)
- **Buildings**: [building](#building), [design (who drew the real thing)](#design), [roof](#roof), [facade](#facade), [parts of a building](#buildingpart), [entrance](#entrance)
- **Inside**: [level](#level), [room](#room), [wall](#wall), [opening](#opening), [circulation](#circulation)
- **Things and materials**: [object](#object), [material](#material)
- **Visiting and mood**: [viewpoint](#viewpoint), [route](#route), [ambience](#ambience), [sound](#sound)
- **Reuse and other places**: [uses](#reuse), [gateways](#gateway)

## The place

<a id="file"></a>

### The file

A GeoJSON `Feature`.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `$schema` |  | text | Address of this schema, so that your editor helps you. | `"https://raw.githubusercontent.com/labige44/across-places3d/master/schema/places3d.schema.json"` |
| `type` | yes | `Feature` |  |  |
| `bbox` |  | list of number | Bounding box (GeoJSON). | `[6.8, 46.38, 6.81, 46.4]` |
| `geometry` | yes | GeoJSON Point or GeoJSON LineString or GeoJSON Polygon or GeoJSON MultiPolygon or null | Where the place is: a point, a line or an outline, longitude first (GeoJSON, WGS84). null for a collection, which is nowhere. |  |
| `properties` | yes | object |  |  |

<a id="place"></a>

### properties (the place)

Everything about the place is in `properties`. Names starting with `x-` are yours.

At least one of: `url`, `repository`.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `places3d` | yes | `0.1` \| `0.2` \| `0.3` \| `0.4` \| `0.5` \| `0.6` \| `0.7` \| `0.8` | Version of the format. | `"0.8"` |
| `name` | yes | text | Name of the project or of the place it shows. | `"Saint-Gingolph in 3D"` |
| `names` |  | language: text | The name in other languages. | `{"fr": "Mairie", "de": "Rathaus"}` |
| `alternateNames` |  | list of text | Other names of the place. | `["San Gingolfo"]` |
| `description` |  | text | One line about the place. | `"The village on both sides of the border."` |
| `country` |  | text | Country, as an ISO 3166-1 alpha-2 code. | `"CH"` |
| `level` | yes | `world` \| `region` \| `city` \| `district` \| `street` \| `building` \| `floor` \| `room` \| `collection` | How big the place is. A collection is not a place: things to take, such as trees and cars, without a position. | `"district"` |
| `kind` |  | [place word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#place) | What sort of place it is: a word of the place list, or of the building or area list when the place is a single building or ground. | `"village"` |
| `period` |  | years | The time shown. | `"present"` |
| `url` |  | text | Where to see it. | `"https://example.org/village"` |
| `repository` |  | text | Where its files live. | `"https://github.com/example/village"` |
| `license` |  | object | Licences of the project. |  |
| `license.code` |  | SPDX licence | Licence of the code. | `"MIT"` |
| `license.models` |  | SPDX licence | Licence most of the models have, for people. Each shared model still writes its own. | `"CC-BY-4.0"` |
| `license.data` |  | SPDX licence | Licence of this file and of the data. | `"ODbL-1.0"` |
| `authors` |  | list of object | Who made it. |  |
| `authors[].name` | yes | text | Name to credit. | `"Marie Example"` |
| `authors[].url` |  | text | Their page. | `"https://example.org"` |
| `updated` |  | text | Date of the last change. | `"2026-12-31"` |
| `image` |  | [image](#image) | The picture to show for this place. |  |
| `sources` |  | list of [source](#source) | Data the project is built from. |  |
| `downloads` |  | list of [download](#download) | Files of the whole place that others may take: the data its buildings are drawn from, or other formats. |  |
| `measured` |  | list of `position` \| `outline` \| `height` \| `floors` \| `roof` \| `walls` \| `windows` \| `doors` \| `colors` \| `materials` \| `interior` \| `objects` | What is measured on every building that does not say it itself. | `["outline", "height"]` |
| `illustrated` |  | list of `position` \| `outline` \| `height` \| `floors` \| `roof` \| `walls` \| `windows` \| `doors` \| `colors` \| `materials` \| `interior` \| `objects` | What is made up on every building that does not say it itself. | `["windows", "colors"]` |
| `sameAs` |  | [sameAs](#sameas) | Which real place this is. | `{"wikidata": "Q68136"}` |
| `copyOf` |  | text | Address of the places3d.json this file is a copy of. With it, one command says what changed there since. | `"https://example.org/village/places3d.json"` |
| `partOf` |  | text | Address of the places3d.json this one is a part of. | `"https://example.org/city/places3d.json"` |
| `hasPart` |  | list of object | Parts kept in their own files, for a big place. |  |
| `hasPart[].name` |  | text | Name people know it by. | `"Town hall"` |
| `hasPart[].url` | yes | text | Address of the places3d.json of the part, full or relative to this file. | `"districts/harbour.places3d.json"` |
| `hasPart[].geometry` |  | GeoJSON Point or GeoJSON Polygon or GeoJSON MultiPolygon | Where the part is, to load only what is near. |  |
| `origin` |  | [anchor](#anchor) | Zero of the files made for the whole place: ground, whole model, files with origin place. |  |
| `model` |  | [model](#model) | The whole place in one file. Its origin is the origin of the place. |  |
| `versions` |  | list of [versions (of a model)](#version) | Every version of the model, the one in use included. The id of the thing stays the same. model is a copy of the version in use, so that one goes forward or back by changing nothing else. |  |
| `contract` |  | [contract (what never changes)](#contract) | What no version may change. A new file that breaks it is refused. |  |
| `tiles` |  | object | The whole place as 3D Tiles, for a place too big for one file. |  |
| `tiles.url` | yes | text | Address of a 3D Tiles tileset.json. | `"tiles/tileset.json"` |
| `tiles.license` | yes | SPDX licence | Its licence. | `"CC-BY-4.0"` |
| `tiles.credits` |  | list of [credit](#credit) | Credits that travel with the file (author, data providers). |  |
| `terrain` |  | [terrain](#terrain) | Shape of the ground. |  |
| `areas` |  | list of [area](#area) | Pieces of ground, seen from above. |  |
| `traffic` |  | [traffic](#traffic) | Side of the road, and turns that are forbidden. |  |
| `ways` |  | list of [way](#way) | Streets, paths, rails and rivers. |  |
| `buildings` |  | list of [building](#building) | Buildings the project knows. |  |
| `objects` |  | list of [object](#object) | Things outdoors. |  |
| `materials` |  | list of [material](#material) | Materials of your own. Point to one with # and its id. |  |
| `gateways` |  | list of [gateways](#gateway) | Doors to other places: stations, ports, airports, roads that go on in another file. |  |
| `viewpoints` |  | list of [viewpoint](#viewpoint) | Places to look from. |  |
| `routes` |  | list of [route](#route) | Ways to go through the place. |  |
| `ambience` |  | [ambience](#ambience) | How the place feels when you arrive. A world may ignore it. |  |
| `uses` |  | list of [uses](#reuse) | Things taken from other projects. |  |

<a id="anchor"></a>

### anchor

A point on the ground. It is the origin of the model file.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `lat` | yes | number (≥ -90, ≤ 90) | Latitude in degrees (WGS84). | `46.38853` |
| `lon` | yes | number (≥ -180, ≤ 180) | Longitude in degrees (WGS84). | `6.80444` |
| `altitude` |  | number | Metres above sea level. Optional: a world may put the building on its own ground. | `384.2` |

<a id="sameas"></a>

### sameAs

Which real thing this is. Two entries sharing one of these numbers are the same thing.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `wikidata` |  | text | Wikidata item. | `"Q2970518"` |
| `osm` |  | text | OpenStreetMap element. | `"way/409525865"` |
| `national` |  | list of [number in a register](#registernumber) or [number in a register](#registernumber) | Numbers in official registers. A list; one single object is still read. | `[{"registry": "FR-RNB", "id": "MXK1FM8ZMWK5"}]` |
| `overture` |  | text | Overture Maps id. | `"a3d06c43-702f-4c44-b652-b298e1628b57"` |
| `3dmr` |  | whole number | 3D Model Repository number. | `42` |

<a id="registernumber"></a>

### number in a register

A number in an official register.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `registry` | yes | text | Code of the register, from sources/registers.csv. | `"FR-RNB"` |
| `id` | yes | text | The number, as the register writes it. | `"MXK1FM8ZMWK5"` |
| `relation` |  | `same` \| `part` \| `contains` | same: the number names this very thing (default). part: this is only a part of what the number names. contains: this covers several numbered things. | `"same"` |

<a id="credit"></a>

### credit

Someone to credit. Plain text is still read; the detailed form is better.

Can also be a plain text.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `name` | yes | text | Name to show. | `"OpenStreetMap contributors"` |
| `url` |  | text | Their page. | `"https://www.openstreetmap.org/copyright"` |
| `license` |  | SPDX licence | Licence of what they provided. | `"ODbL-1.0"` |
| `role` |  | text | What they did. | `"outline data"` |

<a id="source"></a>

### source

Data the project is built from.

Can also be a plain text.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `name` | yes | text | Name of the data. | `"OpenStreetMap"` |
| `url` |  | text | Where it was taken. | `"https://www.openstreetmap.org/way/409525865"` |
| `license` |  | SPDX licence | Its licence. | `"ODbL-1.0"` |
| `date` |  | text | When it was taken. | `"2026-12-30"` |
| `used` |  | text | What it was used for. | `"streets and outlines"` |

<a id="image"></a>

### image

A picture. A picture without a licence is not shown elsewhere.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `url` | yes | text | Address of the image, full or relative to this file. | `"images/cover.jpg"` |
| `license` | yes | SPDX licence | Its licence. | `"CC-BY-4.0"` |
| `credit` | yes | text | Who made it. | `"Marie Example"` |
| `alt` |  | text | What it shows, for people who cannot see it. | `"The square seen from the church"` |

## 3D files

<a id="model"></a>

### model

The shared file. glTF binary. 1 unit = 1 metre, +Y up, +X east, +Z south, y = 0 on the ground, origin at the anchor.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `url` | yes | text | glTF binary file, full address or relative to this file. | `"models/town_hall.glb"` |
| `license` | yes | SPDX licence | Licence of this file. Without it nobody can reuse the model. | `"CC-BY-4.0"` |
| `credits` |  | list of [credit](#credit) | Credits that travel with the file. | `[{"name": "Marie Example", "url": "https://example.org"}]` |
| `origin` |  | `anchor` \| `place` | Where the zero of the file stands. anchor (default): at the anchor of this thing, or of the building that holds it. place: at the origin of the whole place, for a file cut out of one big scene; anchor and heading do not move it. | `"anchor"` |
| `node` |  | text | Name of the glTF node to take, when one file holds several things. What its parent nodes do to it still counts. | `"Church_01"` |
| `adjust` |  | object | How to put right a file that does not follow the sharing rule, when it cannot be exported again. Applied in this order: scale, turn, move. A new file does not need it. |  |
| `adjust.scale` |  | number (> 0) | Multiply sizes by this to get metres. | `0.01` |
| `adjust.heading` |  | number | Turn the file by this, in degrees clockwise seen from above. | `45` |
| `adjust.offset` |  | list of number | Then move it by [x, y, z] metres. | `[0, -0.2, 0]` |
| `size` |  | list of number | Width (x), height (y) and depth (z) in metres, to check the file. | `[18.2, 14.5, 11]` |
| `triangles` |  | whole number (≥ 1) | Number of triangles. | `4200` |
| `bytes` |  | whole number (≥ 1) | Size of the file in bytes. | `812000` |
| `version` |  | whole number (≥ 1) | Number of this version. One more for each new file; the id of the thing never changes. | `2` |
| `from` |  | object | Where this file was taken from, without a change. With it, one command asks its author whether there is a newer version. |  |
| `from.thing` | yes | address`#id` | The thing in the file of its author. | `"https://example.org/places3d.json#plane_tree"` |
| `from.version` |  | whole number (≥ 1) | Its number there, on the day it was taken. | `2` |
| `sha256` |  | text | Fingerprint of the file, to know if it changed. | `"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"` |
| `qualities` |  | object | The same version, lighter or richer: same thing, same size, same zero. The file in url is the normal quality. A program that does not know this takes it, and is right. |  |
| `qualities.light` |  | [qualities (of a model)](#quality) | Few triangles, small images: for a phone, or for what stands far away. |  |
| `qualities.detailed` |  | [qualities (of a model)](#quality) | More detail: for a picture, or for what stands very near. |  |
| `requires` |  | list of text | glTF extensions without which the file cannot be opened. | `["KHR_mesh_quantization"]` |
| `animations` |  | list of object | Animations of the file worth knowing. | `[{"name": "doors_open", "loop": false}]` |
| `animations[].name` | yes | text | Name in the file. | `"doors_open"` |
| `animations[].description` |  | text | What moves. | `"The two doors slide open"` |
| `animations[].loop` |  | yes/no | Does it repeat without end? | `false` |

<a id="quality"></a>

### qualities (of a model)

One quality of a version. Only what belongs to its file is written: licence, credits, origin, node and adjust are those of the model.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `url` | yes | text | glTF binary file, full address or relative to this file. | `"models/town_hall-v2-light.glb"` |
| `node` |  | text | Name of the glTF node to take, when it is not the one of the model. | `"Church_far"` |
| `triangles` |  | whole number (≥ 1) | Number of triangles. | `300` |
| `bytes` |  | whole number (≥ 1) | Size of the file in bytes. | `24000` |
| `sha256` |  | text | Fingerprint of the file, to know if it changed. | `"e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"` |
| `requires` |  | list of text | glTF extensions without which this file cannot be opened. | `["KHR_mesh_quantization"]` |

<a id="version"></a>

### versions (of a model)

One version of the model. Once shared, its file never changes: a better one is a new version.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `date` |  | text | The day it was made. | `"2026-12-31"` |
| `by` |  | text | Who made it: a person, a project or an AI. | `"Marie Example"` |
| `note` |  | text | What is different, in one line for everyone. | `"Real arches instead of square openings"` |
| `changed` |  | `first` \| `shape` \| `materials` \| `light` \| `animation` \| `size` \| `other` | The one layer that changed. first: nothing before it. size: the base itself was corrected, with a better measurement. other: another model in its place, such as another tree. | `"shape"` |
| `refused` |  | text | Why this version is not wanted here. It stays in the list, so that nobody tries it again. | `"Too heavy: 434 trees"` |
| `model` | yes | [model](#model) | Its file, with version and sha256. |  |

<a id="contract"></a>

### contract (what never changes)

What no version may change. A new file that breaks it is refused.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `size` |  | list of number | Width (x), height (y) and depth (z) in metres. | `[45, 50, 22]` |
| `margin` |  | number (≥ 0) | How far the size, the zero and the named nodes may move, in metres. Default: 3 % of the largest size, 0.1 at least. | `0.5` |
| `maxTriangles` |  | whole number (≥ 1) | The most triangles, in normal quality. The light one has fewer, the detailed one may have more. | `15000` |
| `maxBytes` |  | whole number (≥ 1) | The heaviest file in normal quality, in bytes. | `3000000` |
| `nodes` |  | list of text | Names that must stay in the file, at the same place: what a game turns, opens or holds on to. They also prove that the front is still the front. | `["wheel_front_left", "headlights"]` |
| `animations` |  | list of text | Animations that must stay, under the same name. | `["doors_open"]` |
| `open` |  | list of list of number | Boxes that must stay empty, so that people and cars still go through: [x, y, z, x, y, z] of two opposite corners, in metres from the zero of the model. | `[[-6, 0.5, -11, 6, 18, 11]]` |

<a id="variant"></a>

### variant

Another file for the same thing.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `role` | yes | `light` \| `detailed` \| `shell` \| `interior` \| `collision` \| `volume` \| `night` \| `winter` | What this file is for. light and detailed are better written in model.qualities, where they follow the version. | `"interior"` |
| `model` | yes | [model](#model) | The shared 3D file. |  |

<a id="download"></a>

### download

The same thing in another format, or the data it is drawn from.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `url` | yes | text | Address of the file. | `"source/town_hall.blend"` |
| `format` | yes | text | File format. | `"blend"` |
| `license` | yes | SPDX licence | Its licence. | `"CC-BY-4.0"` |
| `description` |  | text | What is in it. | `"Source file with the modifiers kept"` |

## Roads

<a id="way"></a>

### way

Something long that is followed: street, path, rail, river.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `id` | yes | id | Short name of this thing, unique in the whole file. | `"town_hall"` |
| `name` |  | text | Name people know it by. | `"Town hall"` |
| `names` |  | language: text | The name in other languages. | `{"fr": "Mairie", "de": "Rathaus"}` |
| `description` |  | text | One or two sentences of plain text. | `"Built in 1897, rebuilt after the fire of 1954."` |
| `kind` | yes | [way word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#way) | What this way is. | `"street"` |
| `ref` |  | text | Number of the road, as on its signs. | `"D 723"` |
| `class` |  | `motorway` \| `express` \| `main` \| `secondary` \| `collector` \| `local` \| `shared` \| `service` \| `track` | How important the road is, from the biggest to the smallest. See the rules of the roads. | `"main"` |
| `ring` |  | `roundabout` \| `circle` | A loop where everyone turns the same way. roundabout: whoever is on it goes first. circle: the ring has no priority of its own. The points follow the traffic. | `"roundabout"` |
| `geometry` | yes | GeoJSON LineString or GeoJSON MultiLineString | Line in the middle of the way, longitude first. A third number is the altitude. |  |
| `width` |  | number (> 0) | Width in metres from kerb to kerb, sidewalks not included. | `12` |
| `lanes` |  | whole number (≥ 0) | Number of traffic lanes, both directions together. | `2` |
| `lanesForward` |  | whole number (≥ 0) | Lanes in the order of the points. | `2` |
| `lanesBackward` |  | whole number (≥ 0) | Lanes against the order of the points. On a one-way road: a lane kept for buses or bikes. | `1` |
| `laneWidth` |  | number (> 0) | Width of one lane, in metres. | `3.25` |
| `laneMarkings` |  | yes/no | Are the lanes painted on the ground? Default yes. false: cars share the width without lines, as on a big square. | `false` |
| `oneway` |  | yes/no | One way, in the order of the points? | `false` |
| `maxspeed` |  | number (> 0) | Speed limit, always in km/h. 20 mph is 32.19, 30 mph is 48.28. | `50` |
| `maxspeedFrom` |  | `sign` \| `default` | sign: read on a sign or a map that read it. default: the rule of the country where there is no sign. | `"sign"` |
| `controls` |  | list of [control](#control) | What stops or slows a driver on this road: stops, lights, crossings. |  |
| `surface` |  | [surface word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#surface) | What covers it. | `"asphalt"` |
| `material` |  | word or `#id` | Exact material. | `"#cobble_beige"` |
| `sidewalk` |  | object | Sidewalks. |  |
| `sidewalk.left` |  | number (≥ 0) | Width on the left, in metres, looking along the points. 0 = none. | `2.5` |
| `sidewalk.right` |  | number (≥ 0) | Width on the right. | `2.5` |
| `sidewalk.surface` |  | [surface word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#surface) | What covers them. | `"paving_stones"` |
| `cycleway` |  | `none` \| `lane` \| `track` \| `shared` | none, lane (painted), track (separated), shared (with walkers or buses). | `"track"` |
| `bridge` |  | yes/no | On a bridge? | `false` |
| `tunnel` |  | yes/no | In a tunnel? | `false` |
| `layer` |  | whole number | Order when ways cross: 0 on the ground, 1 above, -1 below. | `1` |
| `trees` |  | [trees](#trees) | Trees standing on this ground or along this way. |  |
| `color` |  | `#rrggbb` | Colour of the line, for a metro, tram or bus line. | `"#0055a4"` |
| `stops` |  | list of object | Stops of the line, in order. |  |
| `stops[].id` |  | id | Short name of this thing, unique in the whole file. | `"town_hall"` |
| `stops[].name` | yes | text | Name people know it by. | `"Town hall"` |
| `stops[].anchor` | yes | [anchor](#anchor) | A point on the ground. It is the origin of the model file. |  |
| `decor` |  | yes/no | Added to fill the scene. Nobody says that it is really there: never count it, never reuse it as a fact. | `true` |
| `access` |  | `public` \| `customers` \| `staff` \| `private` | Who may go in. | `"public"` |
| `period` |  | years | The time shown, when it differs from the place. | `"1900"` |
| `sameAs` |  | [sameAs](#sameas) | Which real thing this is, with its public numbers. | `{"wikidata": "Q48435"}` |
| `model` |  | [model](#model) | The shared 3D file. |  |
| `versions` |  | list of [versions (of a model)](#version) | Every version of the model, the one in use included. The id of the thing stays the same. model is a copy of the version in use, so that one goes forward or back by changing nothing else. |  |
| `contract` |  | [contract (what never changes)](#contract) | What no version may change. A new file that breaks it is refused. |  |
| `derivedFrom` |  | address`#id` | The version by someone else that this one was made from. | `"https://example.org/places3d.json#town_hall"` |

<a id="traffic"></a>

### traffic

The rules of the road here. The country gives most of them.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `side` |  | `right` \| `left` | Side one drives on. Only needed without a country, or where it differs from the country. | `"right"` |
| `builtUp` |  | yes/no | Inside a town, for the speed limit? Gives the limit where there is no sign. | `true` |
| `restrictions` |  | list of [restriction](#restriction) | Forbidden and compulsory turns. |  |
| `vehicles` |  | list of id | What drives here: ids of objects that have a model and no position. An id written twice comes twice as often. | `["car", "car", "taxi"]` |

<a id="control"></a>

### control

A point of a road where a driver has something to do.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `kind` | yes | `stop` \| `give_way` \| `traffic_light` \| `crossing` \| `speed_bump` \| `level_crossing` | What is there. | `"stop"` |
| `anchor` | yes | [anchor](#anchor) | Where the driver stops, on the line of the road. |  |
| `direction` |  | `forward` \| `backward` \| `both` | For whom: who follows the order of the points, who goes against it, or both. Default both. | `"forward"` |
| `inferred` |  | yes/no | The direction was worked out from the nearest junction, nobody mapped it. | `true` |
| `marked` |  | yes/no | For a crossing: are there stripes on the ground? Default yes. | `true` |

<a id="restriction"></a>

### restriction

A turn that is forbidden, or the only one allowed.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `kind` | yes | `no_left_turn` \| `no_right_turn` \| `no_straight_on` \| `no_u_turn` \| `only_left_turn` \| `only_right_turn` \| `only_straight_on` | What the sign says. | `"no_left_turn"` |
| `from` | yes | id | Id of the road one comes from. | `"main_street"` |
| `via` | yes | [anchor](#anchor) | The junction. |  |
| `to` | yes | id | Id of the road one would take. | `"church_lane"` |

## Ground

<a id="terrain"></a>

### terrain

Shape of the ground.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `model` |  | [model](#model) | The ground as a 3D file. Its origin is the origin of the place. |  |
| `versions` |  | list of [versions (of a model)](#version) | Every version of the model, the one in use included. The id of the thing stays the same. model is a copy of the version in use, so that one goes forward or back by changing nothing else. |  |
| `contract` |  | [contract (what never changes)](#contract) | What no version may change. A new file that breaks it is refused. |  |
| `heightmap` |  | object | The ground as an image of heights, centred on the origin of the place. The first and the last pixels are on the edges. Between the pixels, the height goes evenly. |  |
| `heightmap.url` | yes | text | Grey PNG image, 16 bits, north at the top. | `"terrain/height.png"` |
| `heightmap.size` | yes | list of number | Width (west to east) and depth (north to south) covered, in metres. | `[2000, 2000]` |
| `heightmap.min` | yes | number | Altitude of black, in metres. | `372` |
| `heightmap.max` | yes | number | Altitude of white, in metres. | `910` |
| `heightmap.license` | yes | SPDX licence | Its licence. | `"CC-BY-4.0"` |
| `heightmap.credits` |  | list of [credit](#credit) | Credits that travel with the file (author, data providers). |  |
| `altitude` |  | number | Usual altitude in metres, for flat ground. | `12` |
| `source` |  | [source](#source) | Where the heights come from. |  |

<a id="footing"></a>

### ground (how a thing stands)

How it meets the ground, on a slope above all. Without it, a program does as for keep.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `fit` |  | `keep` \| `level` \| `over` | keep: the ground stays as it is, and what is missing under the low side is filled. level: the ground is made flat under it, at y = 0. over: it passes over the ground, nothing is filled nor made flat, as for a bridge. | `"keep"` |
| `depth` |  | number (≥ 0) | How far its walls go down below y = 0, in metres. Enough depth, and nothing has to be filled. | `6` |
| `outline` |  | list of `[x, z]` metres | What touches the ground, when it is not the outline of the building: with its steps, its terraces. [x, z] in metres from its anchor. |  |

<a id="area"></a>

### area

A piece of ground seen from above: square, park, water, field, car park.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `id` | yes | id | Short name of this thing, unique in the whole file. | `"town_hall"` |
| `name` |  | text | Name people know it by. | `"Town hall"` |
| `names` |  | language: text | The name in other languages. | `{"fr": "Mairie", "de": "Rathaus"}` |
| `description` |  | text | One or two sentences of plain text. | `"Built in 1897, rebuilt after the fire of 1954."` |
| `kind` | yes | [area word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#area) | What this ground is. | `"square"` |
| `geometry` | yes | GeoJSON Polygon or GeoJSON MultiPolygon | Outline, longitude first. |  |
| `surface` |  | [surface word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#surface) | What covers the ground. | `"cobble"` |
| `material` |  | word or `#id` | Exact material, when the surface word is not enough. | `"#pink_granite"` |
| `color` |  | `#rrggbb` | Main colour. | `"#b9b2a6"` |
| `y` |  | number | Height in metres above (+) or below (-) the ground around it. | `-1.2` |
| `relief` |  | `level` \| `slope` \| `dunes` \| `peaks` \| `plateau` \| `terraces` | General shape. | `"level"` |
| `trees` |  | [trees](#trees) | Trees standing on this ground or along this way. |  |
| `sport` |  | [sport word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#sport) | Sport played there. | `"football"` |
| `water` |  | object | Details of a water area. |  |
| `water.edge` |  | `quay` \| `bank` \| `beach` \| `coping` \| `cliff` \| `reeds` | How the edge looks. | `"quay"` |
| `water.depth` |  | number (≥ 0) | Depth in metres. | `3` |
| `water.altitude` |  | number | Altitude of the surface in metres. | `0.4` |
| `water.salt` |  | yes/no | Sea water? | `true` |
| `water.frozen` |  | yes/no | Frozen? | `false` |
| `decor` |  | yes/no | Added to fill the scene. Nobody says that it is really there: never count it, never reuse it as a fact. | `true` |
| `access` |  | `public` \| `customers` \| `staff` \| `private` | Who may go in. | `"public"` |
| `period` |  | years | The time shown, when it differs from the place. | `"1900"` |
| `sameAs` |  | [sameAs](#sameas) | Which real thing this is, with its public numbers. | `{"wikidata": "Q48435"}` |
| `model` |  | [model](#model) | The shared 3D file. |  |
| `versions` |  | list of [versions (of a model)](#version) | Every version of the model, the one in use included. The id of the thing stays the same. model is a copy of the version in use, so that one goes forward or back by changing nothing else. |  |
| `contract` |  | [contract (what never changes)](#contract) | What no version may change. A new file that breaks it is refused. |  |
| `derivedFrom` |  | address`#id` | The version by someone else that this one was made from. | `"https://example.org/places3d.json#town_hall"` |

<a id="trees"></a>

### trees

Trees standing on this ground or along this way.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `density` |  | `none` \| `sparse` \| `dense` \| `screen` | none, sparse (a few), dense (a forest), screen (a hiding row on the edge). | `"dense"` |
| `species` |  | list of [species word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#species) | What grows there, the most common first. | `["oak", "pine"]` |
| `height` |  | number (> 0) | Usual height in metres. | `14` |
| `count` |  | whole number (≥ 0) | Number of trees, if known. | `120` |

## Buildings

<a id="building"></a>

### building

A building.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `id` | yes | id | Short name of this thing, unique in the whole file. | `"town_hall"` |
| `name` |  | text | Name people know it by. | `"Town hall"` |
| `names` |  | language: text | The name in other languages. | `{"fr": "Mairie", "de": "Rathaus"}` |
| `description` |  | text | One or two sentences of plain text. | `"Built in 1897, rebuilt after the fire of 1954."` |
| `kind` |  | [building word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#building) | What this building is. | `"church"` |
| `anchor` | yes | [anchor](#anchor) | Point on the ground at the centre of the building. It is the origin of the model file. |  |
| `heading` |  | number | Direction in degrees, clockwise seen from above. 0 = as exported. Turns the model and everything indoors together. | `0` |
| `geometry` |  | GeoJSON Polygon or GeoJSON MultiPolygon | Outline on the ground, longitude first. |  |
| `sameAs` |  | [sameAs](#sameas) | Which real building this is. Two entries sharing one of these numbers are the same building. |  |
| `parcels` |  | list of [number in a register](#registernumber) | Land parcels it stands on. Never a proof that two buildings are the same. | `[{"registry": "CH-EGRID", "id": "CH307766467717"}]` |
| `ground` |  | [ground (how a thing stands)](#footing) | How it meets the ground, on a slope above all. Without it, a program does as for keep. |  |
| `replaces` |  | list of text | OpenStreetMap elements to hide when this model is shown on a map. | `["way/409525865"]` |
| `height` |  | number (> 0) | Height of its highest point above the ground, in metres. | `21.5` |
| `y` |  | number | Height of its underside above the ground, in metres. Default 0. For a building over a street. | `4` |
| `floorsAbove` |  | whole number (≥ 0) | Number of floors from the ground floor up. | `4` |
| `floorsBelow` |  | whole number (≥ 0) | Number of basements. | `1` |
| `basis` |  | `measured` \| `official` \| `map` \| `photo` \| `estimated` | Where the sizes come from: measured on site, official data, a map, photos, or a guess. | `"official"` |
| `measured` |  | list of `position` \| `outline` \| `height` \| `floors` \| `roof` \| `walls` \| `windows` \| `doors` \| `colors` \| `materials` \| `interior` \| `objects` | What comes from a survey, a scan or an official record. | `["outline", "height"]` |
| `illustrated` |  | list of `position` \| `outline` \| `height` \| `floors` \| `roof` \| `walls` \| `windows` \| `doors` \| `colors` \| `materials` \| `interior` \| `objects` | What is drawn to look right, without knowing. | `["windows", "colors"]` |
| `form` |  | [form word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#form) | How it is laid out. | `"courtyard"` |
| `roof` |  | [roof](#roof) | The roof. |  |
| `facade` |  | [facade](#facade) | The outside walls. |  |
| `design` |  | [design (who drew the real thing)](#design) | Who designed the real thing, and whether its look is protected. This is not the licence of the 3D file. |  |
| `built` |  | years | When it was built. | `"1897"` |
| `period` |  | years | The time shown, when it differs from the place. | `"1900"` |
| `decor` |  | yes/no | Added to fill the scene. Nobody says that it is really there: never count it, never reuse it as a fact. | `true` |
| `access` |  | `public` \| `customers` \| `staff` \| `private` | Who may go in. | `"public"` |
| `wheelchair` |  | `yes` \| `limited` \| `no` | Can a wheelchair user get in and around? | `"yes"` |
| `parts` |  | list of [parts of a building](#buildingpart) | Its parts, when one shape is not enough. |  |
| `entrances` |  | list of [entrance](#entrance) | Ways in from outside. |  |
| `levels` |  | list of [level](#level) | Its floors. |  |
| `circulation` |  | list of [circulation](#circulation) | Stairs, lifts and ramps. |  |
| `detail` |  | `volume` \| `facades` \| `detailed` \| `interior` | What the model holds: volume (plain shape), facades (walls and windows), detailed (relief), interior (you can go in). | `"facades"` |
| `style` |  | `realistic` \| `lowpoly` \| `voxel` \| `cartoon` \| `other` | Look of the model. | `"realistic"` |
| `model` |  | [model](#model) | The shared file. Without this block the building is listed but cannot be reused. |  |
| `versions` |  | list of [versions (of a model)](#version) | Every version of the model, the one in use included. The id of the thing stays the same. model is a copy of the version in use, so that one goes forward or back by changing nothing else. |  |
| `contract` |  | [contract (what never changes)](#contract) | What no version may change. A new file that breaks it is refused. |  |
| `variants` |  | list of [variant](#variant) | Other files of the same building. |  |
| `downloads` |  | list of [download](#download) | The same building in other formats, or the data it is drawn from. |  |
| `derivedFrom` |  | address`#id` | The version by someone else that this one was made from. | `"https://example.org/places3d.json#town_hall"` |

<a id="design"></a>

### design (who drew the real thing)

Who designed the real thing, and whether its look is protected. This is not the licence of the 3D file.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `by` |  | list of object | Its architects or artists. |  |
| `by[].name` | yes | text | Name. | `"Paul Abadie"` |
| `by[].died` |  | whole number | Year of death, when it is public. | `1884` |
| `by[].wikidata` |  | text | Wikidata item. | `"Q367627"` |
| `rights` |  | `free` \| `protected` \| `unknown` | free: too old to be protected. protected: the author, or the heirs, may have a say. unknown: nobody looked. | `"free"` |
| `note` |  | text | How you know, in one line. | `"All died more than 70 years ago."` |

<a id="roof"></a>

### roof

The roof.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `shape` |  | [roof word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#roof) | Shape of the roof. | `"gabled"` |
| `height` |  | number (≥ 0) | Height of the roof alone, in metres. | `4.2` |
| `ridge` |  | number | Compass direction of the ridge, in degrees clockwise from north. | `90` |
| `material` |  | word or `#id` | What covers it. | `"slate"` |
| `color` |  | `#rrggbb` | Colour. | `"#4a4f57"` |
| `access` |  | `public` \| `customers` \| `staff` \| `private` | Who may go in. | `"public"` |

<a id="facade"></a>

### facade

The outside walls.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `material` |  | word or `#id` | Main material of the walls. | `"stone"` |
| `color` |  | `#rrggbb` | Main colour. | `"#e6dcc8"` |
| `description` |  | text | One or two sentences of plain text. | `"Built in 1897, rebuilt after the fire of 1954."` |

<a id="buildingpart"></a>

### parts of a building

A part with its own shape: tower, wing, dome, porch.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `id` | yes | id | Short name of this thing, unique in the whole file. | `"town_hall"` |
| `name` |  | text | Name people know it by. | `"Town hall"` |
| `part` | yes | [part word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#part) | What this part is. | `"bell_tower"` |
| `outline` |  | list of `[x, z]` metres | Shape seen from above. |  |
| `y` |  | number | Height of its underside above the ground, in metres. | `0` |
| `height` |  | number (> 0) | Height of its top above the ground, roof included, in metres. | `32` |
| `roof` |  | [roof](#roof) | The roof. |  |
| `facade` |  | [facade](#facade) | The outside walls. |  |
| `model` |  | [model](#model) | The shared 3D file. |  |
| `versions` |  | list of [versions (of a model)](#version) | Every version of the model, the one in use included. The id of the thing stays the same. model is a copy of the version in use, so that one goes forward or back by changing nothing else. |  |
| `contract` |  | [contract (what never changes)](#contract) | What no version may change. A new file that breaks it is refused. |  |

<a id="entrance"></a>

### entrance

A way in from outside.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `id` | yes | id | Short name of this thing, unique in the whole file. | `"town_hall"` |
| `name` |  | text | Name people know it by. | `"Town hall"` |
| `kind` |  | `main` \| `secondary` \| `service` \| `emergency` \| `garage` | What it is for. | `"main"` |
| `at` | yes | `[x, z]` metres | Middle of the door. | `[0, 6.4]` |
| `level` |  | id | Id of the level it opens on. | `"ground"` |
| `width` |  | number (> 0) | Width in metres. | `1.8` |
| `height` |  | number (> 0) | Height in metres. | `2.4` |
| `facing` |  | number | Compass direction you look at when you walk out, in degrees clockwise from the top of the plan (north when the heading of the building is 0). | `180` |
| `wheelchair` |  | `yes` \| `limited` \| `no` | Can a wheelchair user get in and around? | `"yes"` |
| `access` |  | `public` \| `customers` \| `staff` \| `private` | Who may go in. | `"public"` |

## Inside

<a id="level"></a>

### level

A floor of a building.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `id` | yes | id | Short name of this thing, unique in the whole file. | `"town_hall"` |
| `name` |  | text | Name people know it by. | `"Town hall"` |
| `names` |  | language: text | The name in other languages. | `{"fr": "Mairie", "de": "Rathaus"}` |
| `index` | yes | number | Order of the level: 0 = ground floor, 1 = first floor above, -1 = first basement. 0.5 = mezzanine. | `0` |
| `y` | yes | number | Height of its floor above the anchor, in metres. | `4.5` |
| `height` |  | number (> 0) | From this floor to the next one, in metres. | `3.2` |
| `outline` |  | list of `[x, z]` metres | Edge of the floor, when it is not the outline of the building. |  |
| `holes` |  | list of list of `[x, z]` metres | Openings in the floor: atrium, double height. |  |
| `rooms` |  | list of [room](#room) | Rooms of this level. |  |
| `walls` |  | list of [wall](#wall) | Walls that are not simply the edge of a room. |  |
| `openings` |  | list of [opening](#opening) | Doors and windows. |  |
| `objects` |  | list of [object](#object) | Furniture and things on this level, placed with at. |  |
| `model` |  | [model](#model) | This level alone, as a 3D file. Same origin as the building. |  |
| `versions` |  | list of [versions (of a model)](#version) | Every version of the model, the one in use included. The id of the thing stays the same. model is a copy of the version in use, so that one goes forward or back by changing nothing else. |  |
| `contract` |  | [contract (what never changes)](#contract) | What no version may change. A new file that breaks it is refused. |  |

<a id="room"></a>

### room

A room.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `id` | yes | id | Short name of this thing, unique in the whole file. | `"town_hall"` |
| `name` |  | text | Name people know it by. | `"Town hall"` |
| `names` |  | language: text | The name in other languages. | `{"fr": "Mairie", "de": "Rathaus"}` |
| `description` |  | text | One or two sentences of plain text. | `"Built in 1897, rebuilt after the fire of 1954."` |
| `kind` | yes | [room word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#room) | What this room is for. | `"classroom"` |
| `number` |  | text | Number on the door. | `"A204"` |
| `outline` |  | list of `[x, z]` metres | Inside edge of the room. |  |
| `holes` |  | list of list of `[x, z]` metres | Parts to take away: a patio, a pillar. |  |
| `y` |  | number | Height of its floor above the floor of the level, in metres. Default 0. | `0.4` |
| `height` |  | number (> 0) | Height from floor to ceiling, in metres. | `2.7` |
| `floor` |  | word or `#id` | Floor. | `"parquet"` |
| `walls` |  | word or `#id` | Walls. | `"plaster"` |
| `ceiling` |  | word or `#id` | Ceiling. | `"plaster"` |
| `access` |  | `public` \| `customers` \| `staff` \| `private` | Who may go in. | `"public"` |
| `wheelchair` |  | `yes` \| `limited` \| `no` | Can a wheelchair user get in and around? | `"yes"` |
| `sameAs` |  | [sameAs](#sameas) | Which real thing this is, with its public numbers. | `{"wikidata": "Q48435"}` |
| `model` |  | [model](#model) | The shared 3D file. |  |
| `versions` |  | list of [versions (of a model)](#version) | Every version of the model, the one in use included. The id of the thing stays the same. model is a copy of the version in use, so that one goes forward or back by changing nothing else. |  |
| `contract` |  | [contract (what never changes)](#contract) | What no version may change. A new file that breaks it is refused. |  |

<a id="wall"></a>

### wall

A wall, by its middle line.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `from` | yes | `[x, z]` metres | One end. | `[0, 0]` |
| `to` | yes | `[x, z]` metres | Other end. | `[4.2, 0]` |
| `kind` |  | `wall` \| `partition` \| `glazing` \| `railing` \| `curtain` | wall (carries), partition (light), glazing, railing (low), curtain. | `"partition"` |
| `thickness` |  | number (> 0) | Thickness in metres. | `0.1` |
| `height` |  | number (> 0) | Height in metres. Default: up to the ceiling. | `1.1` |
| `material` |  | word or `#id` | Material. | `"glass"` |

<a id="opening"></a>

### opening

A door or a window.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `id` |  | id | Short name of this thing, unique in the whole file. | `"town_hall"` |
| `kind` | yes | [opening word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#opening) | What it is. | `"door"` |
| `at` | yes | `[x, z]` metres | Middle of the opening, on the wall. | `[2.1, 0]` |
| `width` |  | number (> 0) | Width in metres. | `0.9` |
| `height` |  | number (> 0) | Height in metres. | `2.1` |
| `sill` |  | number (≥ 0) | Height of its lower edge above the floor, in metres. Default 0. | `0.9` |
| `between` |  | list of text | The two rooms it links, by id, or 'outside'. | `["hall", "outside"]` |
| `material` |  | word or `#id` | Material. | `"glass"` |
| `access` |  | `public` \| `customers` \| `staff` \| `private` | Who may go in. | `"public"` |

<a id="circulation"></a>

### circulation

Something that links levels.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `id` | yes | id | Short name of this thing, unique in the whole file. | `"town_hall"` |
| `name` |  | text | Name people know it by. | `"Town hall"` |
| `kind` | yes | `stair` \| `elevator` \| `escalator` \| `ramp` \| `ladder` \| `shaft` | What goes up and down. shaft: pipes and cables, nobody inside. | `"stair"` |
| `levels` | yes | list of id | Ids of the levels it serves. | `["ground", "first"]` |
| `outline` |  | list of `[x, z]` metres | Shape seen from above. The same on every level it serves. |  |
| `shape` |  | `straight` \| `l` \| `u` \| `spiral` \| `curved` \| `scissor` | Shape of the stairs. | `"u"` |
| `width` |  | number (> 0) | Width of the steps or of the door, in metres. | `1.2` |
| `riser` |  | number (> 0) | Height of one step, in metres. | `0.17` |
| `tread` |  | number (> 0) | Depth of one step, in metres. | `0.28` |
| `facing` |  | number | Compass direction you look at when you start to go up, in degrees clockwise from the top of the plan. | `90` |
| `direction` |  | `up` \| `down` \| `both` | For an escalator. | `"up"` |
| `access` |  | `public` \| `customers` \| `staff` \| `private` | Who may go in. | `"public"` |
| `model` |  | [model](#model) | The shared 3D file. |  |
| `versions` |  | list of [versions (of a model)](#version) | Every version of the model, the one in use included. The id of the thing stays the same. model is a copy of the version in use, so that one goes forward or back by changing nothing else. |  |
| `contract` |  | [contract (what never changes)](#contract) | What no version may change. A new file that breaks it is refused. |  |

## Things and materials

<a id="object"></a>

### object

A thing: bench, tree, statue, car, table. Say what it is with object, or copy another one with like.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `id` | yes | id | Short name of this thing, unique in the whole file. | `"town_hall"` |
| `object` |  | [object word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#object) | What it is. | `"bench"` |
| `name` |  | text | Name people know it by. | `"Town hall"` |
| `names` |  | language: text | The name in other languages. | `{"fr": "Mairie", "de": "Rathaus"}` |
| `description` |  | text | One or two sentences of plain text. | `"Built in 1897, rebuilt after the fire of 1954."` |
| `anchor` |  | [anchor](#anchor) | Where it stands, outdoors. |  |
| `at` |  | `[x, z]` metres | Where it stands, indoors. | `[2.4, -1]` |
| `repeat` |  | list of list of number | The same thing several times: [longitude, latitude] outdoors or [x, z] indoors, then its heading if needed. Used instead of anchor or at. | `[[1.2, 0.5, 0], [1.2, 1.5, 0]]` |
| `geometry` |  | GeoJSON LineString or GeoJSON Polygon or GeoJSON MultiPoint | For something long or wide outdoors: fence, hedge, wall, painted line. |  |
| `line` |  | list of `[x, z]` metres | For something long indoors: counter, rail, rope. | `[[0, 0], [3, 0]]` |
| `like` |  | id | Id of another object to copy. Only what is written here changes. | `"chair"` |
| `room` |  | id | Id of the room it is in. | `"living"` |
| `y` |  | number | Height in metres above the ground outdoors, above the floor indoors. Default 0. | `2.4` |
| `heading` |  | number | Direction in degrees, clockwise seen from above. 0 = as exported. The front of an object is its +Z side, so it looks south at 0. | `90` |
| `ground` |  | [ground (how a thing stands)](#footing) | How it meets the ground, on a slope above all. Without it, a program does as for keep. |  |
| `scale` |  | number (> 0) | Size compared with the file, applied after adjust. Default 1. | `1.1` |
| `size` |  | list of number | Width (x), height (y) and depth (z) in metres. | `[1.8, 0.85, 0.6]` |
| `count` |  | whole number (≥ 1) | How many there are, when their places are not known. | `40` |
| `material` |  | word or `#id` | Main material. | `"wood"` |
| `color` |  | `#rrggbb` | Main colour. | `"#7a5230"` |
| `text` |  | text | What is written on it. | `"Place du Marché"` |
| `species` |  | [species word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#species) | For a plant. | `"plane"` |
| `light` |  | object | The light it gives. |  |
| `light.color` |  | `#rrggbb` | Colour of the light. | `"#ffd9a0"` |
| `light.lumens` |  | number (≥ 0) | Brightness in lumens. A bedside lamp gives 400, a street lamp 8000. | `800` |
| `light.range` |  | number (> 0) | How far it lights, in metres. | `12` |
| `light.angle` |  | number (> 0, ≤ 360) | Width of the beam in degrees. 360 = all around. | `120` |
| `light.on` |  | `always` \| `night` \| `never` | When it is on. | `"night"` |
| `design` |  | [design (who drew the real thing)](#design) | Who designed the real thing, and whether its look is protected. This is not the licence of the 3D file. |  |
| `period` |  | years | The time shown, when it differs from the place. | `"1900"` |
| `decor` |  | yes/no | Added to fill the scene. Nobody says that it is really there: never count it, never reuse it as a fact. | `true` |
| `sameAs` |  | [sameAs](#sameas) | Which real thing this is, with its public numbers. | `{"wikidata": "Q48435"}` |
| `model` |  | [model](#model) | The shared 3D file. |  |
| `versions` |  | list of [versions (of a model)](#version) | Every version of the model, the one in use included. The id of the thing stays the same. model is a copy of the version in use, so that one goes forward or back by changing nothing else. |  |
| `contract` |  | [contract (what never changes)](#contract) | What no version may change. A new file that breaks it is refused. |  |
| `variants` |  | list of [variant](#variant) | Other files of the same thing. |  |
| `derivedFrom` |  | address`#id` | The version by someone else that this one was made from. | `"https://example.org/places3d.json#town_hall"` |

<a id="material"></a>

### material

A material of your own.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `id` | yes | id | Short name of this thing, unique in the whole file. | `"town_hall"` |
| `name` |  | text | Name people know it by. | `"Town hall"` |
| `material` |  | [material word](https://github.com/labige44/across-places3d/blob/master/docs/VOCABULARY.md#material) | The closest word of the list. | `"brick"` |
| `color` |  | `#rrggbb` | Main colour. | `"#a4553a"` |
| `roughness` |  | number (≥ 0, ≤ 1) | 0 = mirror, 1 = matt. | `0.9` |
| `metalness` |  | number (≥ 0, ≤ 1) | 0 = not metal, 1 = metal. | `0` |
| `opacity` |  | number (≥ 0, ≤ 1) | 0 = invisible, 1 = solid. | `1` |
| `emissive` |  | `#rrggbb` | Colour of the light it gives off. | `"#ffd9a0"` |
| `textures` |  | object | Images laid on the surface. |  |
| `textures.color` |  | text | Colour image. | `"textures/brick_color.jpg"` |
| `textures.normal` |  | text | Relief image (OpenGL, green up). | `"textures/brick_normal.jpg"` |
| `textures.roughness` |  | text | Roughness image. | `"textures/brick_roughness.jpg"` |
| `textures.metalness` |  | text | Metalness image. | `"textures/brick_metalness.jpg"` |
| `textures.occlusion` |  | text | Shadow image. | `"textures/brick_occlusion.jpg"` |
| `size` |  | list of number | Real width and height covered by the images, in metres. | `[2, 2]` |
| `license` |  | SPDX licence | Licence of the images. | `"CC0-1.0"` |
| `credits` |  | list of [credit](#credit) | Who made the images. |  |

## Visiting and mood

<a id="viewpoint"></a>

### viewpoint

A place to look from.

At least one of: `anchor`, `building` + `at`.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `id` | yes | id | Short name of this thing, unique in the whole file. | `"town_hall"` |
| `name` |  | text | Name people know it by. | `"Town hall"` |
| `kind` |  | `start` \| `photo` \| `panorama` \| `overview` | start (where a visitor arrives), photo (a nice view), panorama (look all around), overview (from above). | `"start"` |
| `anchor` |  | [anchor](#anchor) | Where the viewer stands, outdoors. |  |
| `building` |  | id | Id of the building, indoors. | `"town_hall"` |
| `level` |  | id | Id of the level, indoors. | `"ground"` |
| `at` |  | `[x, z]` metres | Where the viewer stands, indoors. | `[0, 3]` |
| `y` |  | number | Height of the eyes above the ground or the floor, in metres. Default 1.6. | `1.6` |
| `facing` |  | number | Compass direction looked at, in degrees clockwise from north; indoors, from the top of the plan. | `45` |
| `pitch` |  | number (≥ -90, ≤ 90) | Look up (+) or down (-), in degrees. | `-10` |
| `fov` |  | number (> 0, ≤ 180) | Vertical angle seen, in degrees. | `50` |
| `image` |  | [image](#image) | What is seen from there. |  |

<a id="route"></a>

### route

A way to go through the place.

At least one of: `geometry`, `stops`.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `id` | yes | id | Short name of this thing, unique in the whole file. | `"town_hall"` |
| `name` |  | text | Name people know it by. | `"Town hall"` |
| `description` |  | text | One or two sentences of plain text. | `"Built in 1897, rebuilt after the fire of 1954."` |
| `kind` | yes | `walk` \| `run` \| `ride` \| `drive` \| `rail` \| `boat` \| `fly` \| `visit` | How people move. visit: from one thing to the next. | `"walk"` |
| `geometry` |  | GeoJSON LineString | The line followed, longitude first. A third number is the altitude. |  |
| `stops` |  | list of id | Ids of the viewpoints, buildings, rooms or objects to stop at, in order. | `["station", "town_hall"]` |
| `loop` |  | yes/no | Does it come back to its start? | `true` |
| `length` |  | number (> 0) | Length in metres. | `4200` |
| `climb` |  | number (≥ 0) | Total climb in metres. | `85` |
| `wheelchair` |  | `yes` \| `limited` \| `no` | Can a wheelchair user get in and around? | `"yes"` |

<a id="ambience"></a>

### ambience

How the place feels when you arrive. A world may ignore it.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `time` |  | text | Local time shown. | `"18:30"` |
| `season` |  | `spring` \| `summer` \| `autumn` \| `winter` | Season shown. | `"summer"` |
| `weather` |  | `clear` \| `cloudy` \| `overcast` \| `rain` \| `snow` \| `fog` \| `storm` | Weather shown. | `"clear"` |
| `sky` |  | object | Image of the sky. |  |
| `sky.url` | yes | text | Panorama image of the sky. | `"sky/evening.hdr"` |
| `sky.license` | yes | SPDX licence | Its licence. | `"CC0-1.0"` |
| `sky.credits` |  | list of [credit](#credit) | Credits that travel with the file (author, data providers). |  |
| `sounds` |  | list of [sound](#sound) | Sounds of the place. |  |

<a id="sound"></a>

### sound

A sound of the place.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `id` |  | id | Short name of this thing, unique in the whole file. | `"town_hall"` |
| `name` |  | text | Name people know it by. | `"Town hall"` |
| `url` | yes | text | Audio file. | `"sounds/bells.ogg"` |
| `license` | yes | SPDX licence | Its licence. | `"CC0-1.0"` |
| `credits` |  | list of [credit](#credit) | Credits that travel with the file (author, data providers). |  |
| `anchor` |  | [anchor](#anchor) | A point on the ground. It is the origin of the model file. |  |
| `building` |  | id | Id of the building it is heard in. | `"church"` |
| `radius` |  | number (> 0) | Distance at which it is no longer heard, in metres. | `120` |
| `loop` |  | yes/no | Does it repeat? | `true` |

## Reuse and other places

<a id="reuse"></a>

### uses

Something taken from another project.

At least one of: `building`, `object`, `area`.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `building` |  | address`#id` | A building taken from another project. | `"https://example.org/places3d.json#town_hall"` |
| `object` |  | address`#id` | An object taken from another project. | `"https://example.org/places3d.json#bench"` |
| `area` |  | address`#id` | A piece of ground taken from another project. | `"https://example.org/places3d.json#market_square"` |
| `as` |  | id | Id it has in this file, if it is described here too. | `"town_hall"` |
| `changed` |  | yes/no | Did you change the file? | `false` |

<a id="gateway"></a>

### gateways

A door to another place. One arrives and leaves through it.

| Field | Required | Value | Meaning | Example |
|---|---|---|---|---|
| `id` | yes | id | Short name of this thing, unique in the whole file. | `"north_station"` |
| `name` |  | text | Name people know it by. | `"North station"` |
| `names` |  | language: text | The name in other languages. | `{"fr": "Gare du Nord"}` |
| `by` | yes | list of `foot` \| `road` \| `bus` \| `tram` \| `metro` \| `train` \| `cable` \| `ship` \| `plane` | How one travels. cable: funicular or cable car. | `["train"]` |
| `anchor` | yes | [anchor](#anchor) | Where one arrives, on the ground. |  |
| `facing` |  | number | Where one looks when arriving: 0 north, 90 east. | `180` |
| `lines` |  | list of text | Lines or roads, as written on the signs. | `["2"]` |
| `code` |  | text | Its public code, such as the three letters of an airport. | `"CDG"` |
| `sameAs` |  | [sameAs](#sameas) | Which real thing this is. Two entries sharing one of these numbers are the same thing. |  |
| `to` |  | list of address`#id` | The gateways one can reach in other files: address of their places3d.json, # and the id of the gateway. | `["https://example.org/harbour/places3d.json#ferry"]` |
