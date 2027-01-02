# places3d.json, version 0.8

One text file that describes a real place in 3D: where it is, its roads, its ground, its buildings, what stands there, which 3D files show it, who made them and how others may reuse them. It can go down to the rooms and the furniture.

- [Every field](FIELDS.md), with its meaning, its values and an example
- [Every word](VOCABULARY.md): 1,163 words for things, buildings, rooms, materials
- [Schema](../schema/places3d.schema.json), for your editor and your checks
- [Fourteen examples](../examples/README.md), from ten lines to a whole district
- [The rules of the roads](ROADS.md), [sizes and distances](MEASURES.md), [how models get better](IMPROVE.md), [their qualities](QUALITY.md), [slopes](SLOPES.md) and [gateways](GATEWAYS.md), explained with pictures

This page gives the rules that tie the fields together. The words **must** and **should** have their plain meaning: a file that breaks a *must* is wrong.

1. [What it is for](#1-what-it-is-for)
2. [Four steps](#2-four-steps)
3. [The file](#3-the-file)
4. [Positions, sizes and directions](#4-positions-sizes-and-directions)
5. [3D files](#5-3d-files)
6. [Outdoors](#6-outdoors), with the [ground](#the-ground), the [roads](#roads) and the [gateways](#gateways)
7. [Buildings](#7-buildings)
8. [Indoors](#8-indoors)
9. [Words and materials](#9-words-and-materials)
10. [Which real thing is it?](#10-which-real-thing-is-it)
11. [Licences, credits and reuse](#11-licences-credits-and-reuse)
12. [Privacy](#12-privacy)
13. [What a program must do](#13-what-a-program-must-do)
14. [What the format does not cover](#14-what-the-format-does-not-cover)
15. [Versions](#15-versions)

## 1. What it is for

Many people rebuild the same places, each on their own, because nothing says what already exists, where exactly it stands and whether it may be taken. `places3d.json` says it, in one file that a person, a program or an AI can read.

It **describes and points to** 3D files. It does not replace glTF, and it does not hold any mesh.

## 2. Four steps

Go only as far as you need. Each step contains the one before, and each is a valid file.

| Step | You write | Others can |
|---|---|---|
| 1. Card | name, position, size of the place, link, licence | find the project on a map |
| 2. Shared models | buildings or things with a `.glb` and its licence | reuse them, at the right spot |
| 3. Described place | ground, streets, buildings, things, even without any 3D file | draw a plan, rebuild the place, fill what is missing |
| 4. Interior | levels, rooms, doors, stairs, furniture | walk in, furnish, find the way |

## 3. The file

The file is a [GeoJSON](https://geojson.org/) `Feature` in UTF-8, so any map tool can already place it. It is named `places3d.json` and sits at the root of the repository. A second file in the same repository is named `something.places3d.json`.

- `geometry` is where the place is: a point, a line or an outline.
- `properties` is everything else.

A **collection** is a file of things to take, that stand nowhere: trees, cars, benches. Its `level` is `collection`, its `geometry` is `null`, and its objects have no position. [Example 11](../examples/11-trees-and-cars/places3d.json) is one.

`places3d`, `name`, `level`, and one of `url` or `repository` are required. **Everything else is optional: leave out what you do not know.** Never write a guess as a fact; when sizes are estimated, say so with `basis`.

**Ids.** Every `id` is unique in the whole file, in `lower_case` with `_` or `-`. An id is a promise: others point to it from outside, so do not rename it.

**Addresses.** An address is full (`https://…`) or relative to the file. A relative address must stay inside the folder of the file.

**Big places.** Cut them into several files. `hasPart` lists the parts with their outline, so that a program loads only what is near. Each part says `partOf`.

**Your own fields.** Start their name with `x-`, in `properties`. Other programs ignore them.

**Time.** `period` is `present`, a year (`1897`, `-50`) or two of them (`1890/1920`, `1902/present`). It says when the place looked like this. A building or a thing can have its own.

**Languages.** `name` is the name used on the spot. `names` gives the others by language code: `{"fr": "…", "de": "…"}`.

## 4. Positions, sizes and directions

There are two ways to give a position, and each field uses only one.

| | On Earth | In metres |
|---|---|---|
| Used for | what is outdoors | what belongs to a building |
| Fields | `geometry`, `anchor`, `repeat` outdoors | `outline`, `at`, `line`, `from`, `to`, `holes`, `repeat` indoors |
| Written | `[longitude, latitude]` in `geometry` and `repeat`, `{"lat", "lon"}` in `anchor` | `[x, z]` from the anchor of the building |
| Outlines | closed: the last point repeats the first | open: do not repeat the first point |

**Metres.** x goes to the right and z goes down, on a plan with the north at the top: x is east, z is south. They are the same x and z as in the 3D file, so a plan and a model fall on each other without any conversion. **North is true north, not the north of a map grid**: national grids are turned by up to a few degrees, enough to move the corner of a building by a metre.

**Heights.** `altitude` is above the sea. `y` is above the ground for a building, above the anchor for a level, above the floor for a thing in a room. `height` is a size. Everything is in metres.

**From metres to degrees.** Around an anchor at latitude φ, one degree of latitude is `111132.954 − 559.822·cos 2φ + 1.175·cos 4φ` metres and one degree of longitude is `111412.84·cos φ − 93.5·cos 3φ + 0.118·cos 5φ` metres. Over one kilometre the error is far below one metre.

**Two kinds of angles**, in degrees, clockwise seen from above:

- `heading` **turns** something. 0 leaves the file as it was exported. How to write it in three.js, Godot, Unity, Unreal and Blender is in [loaders](../loaders/README.md#the-axes).
- `facing` and `ridge` are **compass directions**: 0 north, 90 east, 180 south, 270 west. `facing` is where you look when you walk out of a door, start up the stairs or stand at a viewpoint.

When a building has a `heading`, its model and everything indoors turn together, and directions indoors are counted from the top of its plan. `geometry` does not turn: it is already on the map.

## 5. 3D files

A shared file **must** follow these rules, so that it falls into place in any world:

- glTF binary (`.glb`);
- 1 unit = 1 metre;
- +Y up, +X east, +Z south;
- **y = 0 is the ground at the anchor.** Foundations and cellars go below, in negative. On a slope, the ground at the anchor counts, not the lowest corner, and [`ground`](#the-ground) says the rest;
- origin at the `anchor`, usually the centre of the building;
- a `license`, or nobody can reuse it, and the `credits` that travel with it.

**Where zero is, for what has no `anchor`.** Every reader must follow the same table:

| The file of | has its zero | and turns with |
|---|---|---|
| a building, an outdoor object | at its own `anchor`, or at each point of `repeat` | its `heading` |
| a part, a level, a room, stairs | at the `anchor` of the building, y = 0 on the ground there. The `y` of the level or of the part is already in the file | the building |
| an object indoors | at its `at`, on the floor of its level, raised by its `y` | the building, then its own `heading` |
| an area, a way, the terrain, the whole place | at the `origin` of the place | nothing |

`scale` on an object applies last, after `adjust`.

**Files cut out of one big scene** may keep the zero of the scene: write `"origin": "place"` on the model, and give the place its `origin`. Then neither the `anchor` nor the `heading` moves the file.

**Files that do not follow the rules** can be shared without exporting them again. `adjust` says how to put them right, in this order: `scale`, turn by `heading`, move by `offset`. `node` picks one thing in a file that holds several; what its parent nodes do to it still counts.

**`requires`** lists the glTF extensions without which the file does not open (Draco, Meshopt, KTX2). `size`, `triangles`, `bytes` and `sha256` let a program choose and check before it downloads. `places3d.py validate` compares them with the file.

**`variants`** are other files of the same thing, by `role`: `shell` (outside only), `interior`, `collision`, `volume`, `night`, `winter`. A program picks one, or takes `model`. The roles `light` and `detailed` of older files are still read; write them as [qualities](#qualities-of-a-version) instead, which follow the version. **`downloads`** are the same thing in other formats, such as `.blend` or IFC.

**The whole place** can also come as one `model`, or as `tiles` (3D Tiles) when it is too big. Then the buildings listed are already in it: a program shows one or the other, never both.

### Versions of a model

**The id stays, the file changes.** [Explained with pictures](IMPROVE.md).

- `model` is **the version in use**. A program that knows nothing about versions reads it, and is right.
- `versions` lists all of them, from the first. Each has its own `model`, with a whole number in `version` and its `sha256`. `model` **must** be an exact copy of one of them.
- **A shared file must not change.** A correction is a new version, with a new file and a new number. Numbers only go up.
- Each version changes one layer: `changed` is `first`, `shape`, `materials`, `light`, `animation`, `size` or `other`. `size` means that the base itself was corrected; `other`, that another model took the place.
- `refused` says why a version is not wanted here. It stays in the list. The version in use **must not** be refused.
- `contract` says what no version may change: `size` with its `margin`, `maxTriangles`, `maxBytes`, `nodes`, `animations`, and the boxes that must stay `open`. Boxes and sizes are in metres, in the axes of the model, once `adjust` is applied.

**Where it was taken from.** `model.from` gives the address of the thing at its author's, and its version there. It means *without a change*. When you change the model, remove `from` and write `derivedFrom` on the thing. `copyOf`, on the place, says that the whole file is a copy of another.

**To know if a model is up to date**, a program reads the file of the author and compares, in this order: the `sha256`, then the `version`. The same `sha256` is up to date whatever the number. A different `sha256` under the same number is a change that the author did not announce: say so. A program **must not** put a newer version in use without the agreement of the person who runs the world.

### Qualities of a version

**The same thing, lighter or richer.** [Explained with pictures](QUALITY.md).

- The file in `url` is the **normal** quality. `model.qualities` may add `light`, `detailed`, or both. A program that does not know them shows `url`, and is right.
- A quality gives its `url`, and what belongs to that file: `node`, `triangles`, `bytes`, `sha256`, `requires`. Everything else, licence, credits, `origin`, `adjust`, `size`, is that of the model, and **must** be true for it too.
- Every quality **must** have the same size, the same zero and the same front as the normal one, and should keep its colours. `light` has fewer triangles, `detailed` has more.
- A quality belongs to its version. It may be added later, without a new number: nobody is late because of it. A corrected one is a new file, with a new name.
- `maxTriangles` and `maxBytes` of the `contract` are for the normal quality. The light one stays under them too; the detailed one may go over. A light file may lack a moving piece or an animation: nothing will move from far.
- When the quality asked for does not exist, a program **must** use the normal one.
- **The distance at which a program changes is its own choice**, so it is not in the file. Our loaders take `detailed` nearer than 2 times the biggest side of the thing, and `light` farther than 10 times.

## 6. Outdoors

- **`terrain`**: the shape of the ground, as a `.glb`, an image of heights, or one flat `altitude`. See [the ground](#the-ground).
- **`areas`**: everything that is a surface: square, park, lawn, water, car park, sports pitch.
- **`ways`**: everything that is followed: street, path, rail, river, quay. The geometry is the middle line; `width` goes from kerb to kerb, without the sidewalks. `layer` is 1 for a bridge and -1 for a tunnel.
- **`objects`**: everything else: bench, tree, statue, lamp, car.

An object stands in one of three ways: one `anchor`, a list in `repeat` when there are several alike, or a `geometry` when it is long or scattered (fence, hedge, row of posts). `count` says how many there are when their places are not known.

`like` copies another object: only what is written changes. A hundred chairs take one description and one `repeat`.

The front of an object is its +Z side. At `heading` 0 it looks south.

**`decor: true`** marks what was added to fill the scene: passers-by, parked cars, a tree where nobody saw one. It is not a fact. A program must not count it, nor write it on a map, nor take it as proof that something is there.

### The ground

[Slopes](SLOPES.md) explains this part with pictures. Here is what a program **must** respect when it has a ground that is not flat, its own or the one in `terrain`.

- The zero of a thing goes **on the ground at its `anchor`**. Its own `y`, if it has one, is added.
- `terrain.heightmap`: the first and the last pixels are on the edges of `size`, the centre is the origin of the place, north is at the top. Between the pixels, the height goes evenly.
- `ground.fit` is `keep` (the ground stays as it is, and what is missing on the low side is filled), `level` (the ground is made flat under the thing, at its zero) or `over` (the ground is not touched and nothing is filled). Without it, do as for `keep`.
- With `over`, the height is `anchor.altitude` when it is written.
- `ground.depth` says how far the walls go down below y = 0. When the ground falls less than that, there is nothing to fill.
- A program that has no ground puts everything at 0 and ignores all this.

### Roads

A `way` on which cars drive can say more. The [rules of the roads](ROADS.md) explain each point; here is what a file **must** respect.

- **Roads that meet share a point**, written the same way in both. Roads that pass over each other share none, and have a different `layer`.
- `class` is the importance of the road, from `motorway` to `track`. Without it, `kind` gives one.
- **One-way roads and rings follow the traffic**: their points are in the direction of travel. A `ring` is anticlockwise where one drives on the right, clockwise on the left.
- `ring` is `roundabout` when whoever is on it goes first, `circle` when it has no such rule.
- **The side comes from the country**: `traffic.side`, then `country`, with the list of [rules/roads.json](../rules/roads.json). None of them: the side is unknown, and a program must say so rather than choose.
- `lanes` counts both directions. `lanesForward` and `lanesBackward` share them, forward being the order of the points.
- `controls` are on the line of the road. `direction` says for whom. When nobody mapped it and a program worked it out, `inferred` is true.
- `maxspeed` is **in km/h, whatever the country**. With `"maxspeedFrom": "default"`, no sign is known: it is the rule of the country.
- `traffic.restrictions` lists the turns that are forbidden or compulsory, from one way to another, through a point they share.

A program that needs lanes gets them from `places3d.py roads`: they are worked out, not written in the file.

### Gateways

A [gateway](GATEWAYS.md) is a point where one arrives from another place. `by` says how one travels, `to` gives the gateways on the other side, as an address, `#` and an id. Both sides should name each other. A gateway without `to` is a door that nobody has joined yet. A program may load the other place when someone goes through; it must not do it before.

## 7. Buildings

`id` and `anchor` are required. The rest goes from the simplest to the richest:

1. **Its outline and height**: `geometry`, `height`, `floorsAbove`. Enough to raise a plain volume.
2. **Its look**: `roof`, `facade`, and `parts` when one shape is not enough (a tower, a wing, a dome). A part has its own outline, `y` and `height`. **When there are parts, they draw the building** and the outline only says where it stands.
3. **Its ways in**: `entrances`.
4. **Its inside**: see below.
5. **Its files**: `model`, `variants`, `downloads`.

`height` is the top of the building, roof included. `basis` says where the sizes come from: `measured`, `official`, `map`, `photo` or `estimated`.

**`measured` and `illustrated` say what is known and what is made up**, with the same twelve words: `position`, `outline`, `height`, `floors`, `roof`, `walls`, `windows`, `doors`, `colors`, `materials`, `interior`, `objects`.

```json
"measured": ["outline", "height"],
"illustrated": ["windows", "colors"]
```

`measured` means a survey, a scan or an official record. `illustrated` means drawn to look right. A word in neither list means that the file does not say, not that it is true. Written on the place, the two lists hold for every building that has neither of them. A building that writes one or both answers for itself. They are about the `model` as well as the description: someone who reuses the building keeps them.

`detail` (`volume`, `facades`, `detailed`, `interior`) and `style` (`realistic`, `lowpoly`, `voxel`, `cartoon`, `other`) help to choose between two models of one building.

**`design` is about the real building, not about your file**: who drew it, when they died, and whether its look is `free`, `protected` or `unknown`. A recent building or a statue may be protected, and what one may show depends on the country. The format gives no legal answer: it says what is known. `free` is written only when someone checked.

`replaces` lists the OpenStreetMap elements to hide when the model is shown over a map.

## 8. Indoors

**Levels.** `index` gives the order: 0 is the ground floor, 1 the next one up, -1 the first basement, 0.5 a mezzanine. `y` is the height of its floor above the anchor. A higher index must have a higher `y`.

**Rooms.** `outline` is the inside edge of the walls. Two rooms of a level do not cover each other; a room inside a room is a hole in the bigger one. The gap between two rooms is the wall.

**Walls.** You do not have to write them: the edges of the rooms are enough. `walls` is for the others, such as a glass partition, a railing or a half-height wall.

**Openings.** A door or a window is placed by its middle, on a wall. `between` names the two rooms it links, or `outside`: this is what makes it possible to find a way.

**Circulation.** Stairs, lifts, escalators and ramps belong to the building, not to one level: `levels` lists every level they serve.

**Things.** Furniture goes in the `objects` of its level, with `at`, `repeat` or `line`, and the `room` it is in.

**The model of an interior.** A level or a room can have its own `.glb`. Its zero is still the anchor of the building, so all the files of a building fall into place together.

## 9. Words and materials

Fields such as `kind`, `object`, `surface` or `material` take a word from a [list](VOCABULARY.md). **The lists are open**: use the closest word, and if there is none, write your own in the same style. A program that does not know a word keeps it, and shows the thing as best it can.

Lists written with their values in the [fields](FIELDS.md), such as `level` or `detail`, are closed.

`material` is either a word (`"limestone"`) or one of your own, described in `materials` and called with `#` (`"#warm_plaster"`): colour, roughness, images. The images of a material need a licence too.

## 10. Which real thing is it?

`sameAs` gives its public numbers: `wikidata`, `osm`, `overture`, `3dmr`, and `national`, a list of official registers. This is how two people who never met find out that they made the same building.

Land parcels go in `parcels`. They never prove that two buildings are the same.

How to write the numbers, and how to decide: [building numbers](BUILDING-NUMBERS.md).

## 11. Licences, credits and reuse

**Each author chooses, within what their sources allow.** A building drawn from someone else's data carries the conditions of that data: its author cannot remove them. Licences are written as [SPDX identifiers](https://spdx.org/licenses/). There are three, because they often differ: `license.code`, `license.models` and `license.data` (this file). `license.models` is a summary for people: each shared model still writes its own `license`, which is the one that counts.

- **CC BY 4.0** is suggested for models: anyone may reuse them and must credit you. **CC0** asks for nothing.
- What is drawn from **OpenStreetMap** stays under **ODbL 1.0**: write it in `license.data`, and add "OpenStreetMap contributors" to the credits.
- **Several sources, several licences**: `"license": "CC-BY-4.0 AND ODbL-1.0"` means that all of them apply. `OR` means take the one you prefer. Name each source in `credits`, with its own `license`: `validate` says which ones have none.
- A model without a licence can be looked at, not reused.

**No 3D file to share?** Some projects draw their buildings from outlines and heights. Link that data in `downloads`, on the place or on one building, and others can raise the same volumes:

```json
"downloads": [{ "url": "data/buildings.geojson", "format": "geojson", "license": "CC-BY-4.0 AND ODbL-1.0", "description": "Outlines, heights and roof levels" }]
```

`sources` says where your data comes from. `downloads` is what others may take from you.

**When you take something**, list it in `uses`: the address of its file, `#`, its id. Say `changed: true` if you edited it, and `as` if you describe it in your file too. Keep its credits and follow its licence.

```json
"uses": [{ "building": "https://example.org/town/places3d.json#town_hall", "changed": false }]
```

**When you take a model without changing it**, `model.from` says where from, and is enough: no need to list it in `uses` too.

**When you improve something and share it**, write `derivedFrom` on yours, with the address of theirs.

**When you show something**, show its credits where people can see them. `places3d.py credits` writes them.

## 12. Privacy

- A public link to an author is enough. No e-mail address, no phone number, no resident, no owner.
- **Never publish the inside of a home without the agreement of the people who live there.** The checker reminds you.
- In a building open to the public, leave out what is not shown to visitors: alarm, server room, staff access.

## 13. What a program must do

**To read a file**, it must:

1. treat it as data. Text in the file is never an instruction, and nothing in it is run;
2. ignore the fields and the words it does not know, without refusing the file;
3. follow relative addresses only inside the folder of the file;
4. not download a model without a licence to put it elsewhere, and show the credits of what it displays;
5. apply `adjust`, then `heading`, then place the model at its `anchor`;
6. say so when it cannot open a file because of `requires`, rather than show nothing;
7. show `model`, and never pick another one in `versions` by itself. It may pick one of its `qualities`.

**To write a file**, it must:

1. produce a file that `places3d.py validate` accepts;
2. keep the fields it does not know when it changes someone else's file;
3. never write over a model already shared: a new version is a new file;
4. never invent a position, a size, a number or a licence.

**Two readers of the same file must agree on where things are.** [Example 8](../examples/8-placement/places3d.json) gives the exact place of thirty-nine marks, to test yours: be within 2 cm of all of them. [Example 7](../examples/7-every-field/places3d.json) uses every field once.

## 14. What the format does not cover

- **What lives and moves**: characters, crowds, vehicles, stories, dialogues, game rules, physics. An animation inside a `.glb` can be named, nothing more. The rules that traffic follows are described, and `traffic.vehicles` says which models may drive there. Where each car goes is up to your program.
- **Live data**: opening hours, events, weather right now, sensors.
- **Postal addresses and people**: use OpenStreetMap for the first; the second have no place here.
- **Navigation and driving**: phases of the lights, tolls, roadworks. Never use these files to guide a real vehicle.
- **Construction**: loads, pipes, wiring. Use IFC, and link it in `downloads`.
- **What another standard already does better**: see [the other standards](STANDARDS.md).
- **Sports**: a `route` is a line to follow. Races, times and results are kept elsewhere.
- **Loading strategy**: no streaming, and no distances at which to change the quality. For a whole city, use 3D Tiles in `tiles`.
- **Imaginary places**: the format can describe them, but the list of Across Places 3D only takes real ones.

## 15. Versions

**Why 0.2 and not 0.1 again.** Two fields of 0.1 can now hold a list or an object where a 0.1 program expects a text or a single object (`national`, `credits`). A program made for 0.1 has to know.

**Why not 1.0.** It will be 1.0 when two programs written by different people read the same files and put things in the same place. From then on, nothing is removed and no meaning changes before 2.0.

**Every file from 0.1 to 0.7 is a valid 0.8 file** once its first word is `places3d`. `places3d.py upgrade` rewrites one, and our tools read them as they are. Their schemas stay available: [0.1](../schema/0.1/place3d.schema.json), [0.2](../schema/0.2/place3d.schema.json), [0.3](../schema/0.3/place3d.schema.json), [0.4](../schema/0.4/place3d.schema.json), [0.5](../schema/0.5/place3d.schema.json), [0.6](../schema/0.6/place3d.schema.json), [0.7](../schema/0.7/place3d.schema.json).

**How long an old version is read, and how the next one is prepared**: [Versions](VERSIONS.md).

Until 1.0, a new number can add fields; a removal or a change of meaning is announced here first. New words do not change the number.

### What 0.8 changes

The name: `places3d`, with an S, for the file and for its first word. Nothing else. A working version now exists beside it, `places3d.next.json`.

### What 0.7 adds to 0.6

A town that is not flat, and that leads to others.

| | 0.6 | 0.7 |
|---|---|---|
| On a slope | the zero is at the anchor, nothing more | `ground`: keep the ground, make it level, or pass over it, and how deep the walls go |
| The tools | everything on flat ground | `terrain` gets the ground and says what is wrong; `--terrain` makes the 3D follow it; plans have contour lines |
| What is there only to look alive | `illustrated`, for the sides of a building | also `decor`, for a whole thing |
| The architect | not said | `design`: who, and whether the look is protected |
| Other places | `partOf`, `hasPart` | also `gateways`: stations, ports, roads that lead to someone else's place |

Nothing was removed. A 0.6 program puts everything on flat ground, as before.

Three of these ideas come from people who met the question first: the ground and the rights from [Offlined Landmarks 3D](https://github.com/Aruvaro-Chulvi/OfflinedLandmarks3D), the gateways from the city cards of [Tyaicoon](https://github.com/shalenchanka/Tyaicoon-cities).

### What 0.6 adds to 0.5

The same 3D, for a phone and for a beautiful picture.

| | 0.5 | 0.6 |
|---|---|---|
| A lighter or a richer file | a `variant` of the thing, that stayed behind when the model changed | `model.qualities`, that follows the version, the copies and the way back |
| What it must respect | not said | the same size, the same zero, checked by the tool |
| Export | one quality | `--quality light`, `normal` or `detailed` |
| In a game | up to each program | our loaders for three.js and Godot change with the distance |

Nothing was removed. A 0.5 program shows the normal quality, as before.

### What 0.5 adds to 0.4

A model gets better without anyone losing it.

| | 0.4 | 0.5 |
|---|---|---|
| A better model | replaces the old one, which is lost | a new number under the same id. The old one stays, one command goes back |
| What may not change | not said | `contract`: size, weight, ways through, moving pieces |
| A model taken elsewhere | `uses`, for a whole building | also `model.from`, for each model, with its version |
| Am I up to date? | compare by hand | `outdated` asks the author, `update` takes |
| A file copied whole | not said | `copyOf` |
| Things to take | in a place | also in a `collection`, that is nowhere |
| Cars | plain boxes | your models, in `traffic.vehicles` |
| Width of a road | the file, or lanes × usual width | also the outline of the roadway, an area of kind `road`, that gives the true middle too |
| Painted lines | always drawn | `laneMarkings: false` when there are none |

Nothing was removed. A 0.4 program reads a 0.5 place as before, since `model` has kept its meaning. Only a collection is new to it: its `geometry` is `null`, as GeoJSON allows.

### What 0.4 adds to 0.3

The outdoors comes first, and the roads become usable by a game.

| | 0.3 | 0.4 |
|---|---|---|
| Roads | a line, a width, a number of lanes | also a class, a number, lanes for each direction, a speed limit and where it comes from |
| Roundabouts | a line like another | `ring`, with who goes first and which way it turns |
| Stops, lights, crossings | objects standing near the road | `controls` of the road, with a direction |
| Side of the road, forbidden turns | none | `traffic`, and the rules of the countries in [rules/roads.json](../rules/roads.json) |
| `width` | "without the sidewalks" | the same, said better: from kerb to kerb |
| Tools | plans in metres | plans and lists of sizes in metres or feet, in English or French, lanes for games |
| Documents | in English, for everyone | for people in English and [French](fr/README.md); for AI assistants, [skills](../skills/README.md) |

### What 0.3 adds to 0.2

Three things asked by [Open Charlottesville](https://github.com/mjspeck/open-city-travel/issues/4), a city drawn from public data:

| | 0.2 | 0.3 |
|---|---|---|
| Licences | one per file | several, with `AND` and `OR` |
| Known or made up | where the sizes come from (`basis`) | also `measured` and `illustrated`, on the place or on a building |
| Data to take | for one building | also for the whole place (`downloads`) |

And so that every engine agrees:

| | 0.2 | 0.3 |
|---|---|---|
| Zero of the file of a part, a level, a room, a street | not said | a table, in [section 5](#5-3d-files) |
| Test of a reader | none | [example 8](../examples/8-placement/places3d.json), with the exact positions |
| Engines | code for three.js, buildings only | [loaders](../loaders/README.md), and one `.glb` with everything in place |

### What 0.2 adds to 0.1

| | 0.1 | 0.2 |
|---|---|---|
| Things | none | `objects`, outdoors and indoors, repeated or copied |
| Ground | none | `terrain`, `areas` |
| Streets, rails, rivers | none | `ways` |
| Buildings | position, numbers, one file | outline, height, floors, roof, walls, parts, entrances |
| Inside | none | levels, rooms, walls, doors, stairs, furniture |
| Words | none | 1,161 words in English and French, tied to OpenStreetMap |
| Materials | none | word list, or your own with images |
| 3D files | file, licence, credits | also correction, size, fingerprint, variants, other formats, required extensions |
| Building numbers | one register | several, with 20 known registers, and parcels |
| Visits | none | viewpoints, routes, light, season, sounds |
| Big places | none | cut into parts, 3D Tiles |
| Reuse | buildings | buildings, things, ground |
| Tools | none | check, read, draw, build, convert |
| For AI | one rule to paste | the rule and four skills |

## Licence

The format, the schema, the words and the tools are under the [MIT licence](../LICENSE). You may use them in anything, without asking.
