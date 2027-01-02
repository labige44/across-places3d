# The rules of the roads

🇫🇷 [En français](fr/ROUTES.md)

Where a road is, how big it is, on which side cars drive, where they stop, how fast they go. The same rules serve a map, a 3D world and a video game.

| Paris: on the right | London: on the left |
|---|---|
| ![Avenue des Champs-Élysées, seen from a car](../.github/img/street-paris.jpg) | ![Whitehall, seen from a car](../.github/img/street-london.jpg) |

*Both pictures come from the same program. Only the country in the file changes: `"country": "FR"` and `"country": "GB"`.*

1. [Where the road is](#1-where-the-road-is)
2. [Big road or small road](#2-big-road-or-small-road)
3. [Width and lanes](#3-width-and-lanes)
4. [Left or right](#4-left-or-right)
5. [Roundabouts](#5-roundabouts)
6. [Stops, lights, crossings](#6-stops-lights-crossings)
7. [Forbidden turns](#7-forbidden-turns)
8. [Speed](#8-speed)
9. [Who goes first](#9-who-goes-first)
10. [What nobody knows](#10-what-nobody-knows)
11. [In a game](#11-in-a-game)

![A small road network with everything on it](../examples/7-every-field/plan.svg)

*An invented hamlet that shows every rule once: two lanes, a stop, a light, a crossing, a small roundabout, a tram line to cross.*

## 1. Where the road is

- The line of a road is **the middle of the part where cars drive**, between the two kerbs. Sidewalks are apart.
- **Two roads that cross share a point.** A bridge over a road shares none: it has `"layer": 1`.
- On a one-way road, the points follow the traffic.
- A big avenue with a central strip is two roads, one for each direction.

## 2. Big road or small road

One word, `class`, from the biggest to the smallest. It is about the role of the road, not about its width.

<!-- classes:en -->
| | `class` | | OpenStreetMap | Lanes each way | Width of a lane |
|---|---|---|---|---|---|
| 1 | `motorway` | Motorway | `motorway` | 2 | 3.5 m (11 ft) |
| 2 | `express` | Expressway | `trunk` | 1 | 3.5 m (11 ft) |
| 3 | `main` | Main road | `primary` | 1 | 3.25 m (11 ft) |
| 4 | `secondary` | Secondary road | `secondary` | 1 | 3.25 m (11 ft) |
| 5 | `collector` | Collector road | `tertiary` | 1 | 3 m (10 ft) |
| 6 | `local` | Local street | `unclassified`, `residential`, `road` | 1 | 3 m (10 ft) |
| 7 | `shared` | Shared street | `living_street` | 1 | 2.75 m (9 ft) |
| 8 | `service` | Service road | `service` | 1 | 2.75 m (9 ft) |
| 9 | `track` | Track | `track` | 1 | 1.5 m (5 ft) |
<!-- /classes -->

A road may have no class: `kind` is then enough to guess one (a `street` is a local street).

## 3. Width and lanes

- `width` goes **from kerb to kerb**, without the sidewalks. Sidewalks have their own width in `sidewalk`.
- `lanes` counts both directions together. `lanesForward` and `lanesBackward` say how they are shared, forward being the order of the points.
- `laneWidth` when you know it.
- `laneMarkings: false` when no line is painted between the lanes, as on the ring of the Étoile. The lanes are still there for the cars, but nothing is drawn on the ground. Driveways, tracks and the aisles of car parks have no middle line unless you write `true`.

**A fact wins over a guess.** The width of a road is worked out in this order:

1. the `width` of the file;
2. the **outline of the roadway**, an area of kind `road` (`area:highway` in OpenStreetMap). It also gives the true middle: the line of a road says where it goes, not always where its middle is;
3. the number of lanes times the usual width;
4. the usual road of this class.

In the last two cases the width is a guess, so a tree, a lamp, a bench, a statue or a fountain that stands inside pushes the edge back, by a quarter of the width at most. When that is not enough, `validate` says what stands where cars drive.

`roads.json` says where each value comes from: `widthFrom` is `file`, `outline`, `beside` (pushed back), `lanes` or `default`.

> **An example, the Étoile.** The map said twelve lanes and gave no width: 12 × 3.25 = 39 m, drawn around a line that is not in the middle. The road covered 47 trees. The outline of the roadway says 27.4 m, and [the City of Paris](https://cdn.paris.fr/paris/2023/12/12/apcq-11-23-triangle-d-or-brFp.pdf) says that the ring went from twelve lanes to eight in early 2024: 27.4 ÷ 8 = 3.4 m each. The two agree, and no tree is on the road.

## 4. Left or right

The country decides. Write `"country"` once on the place: 70 countries and territories drive on the left, the others on the right. [The list](COUNTRIES.md).

Lanes are counted **from the kerb**: lane 1 is the slowest one, on the right in France, on the left in Great Britain. Everything else follows: where the lights stand, where the stop line is painted, how a roundabout turns.

An exception, or a place without a country? `"traffic": { "side": "left" }`.

## 5. Roundabouts

| Traffic on the | Roundabouts turn |
|---|---|
| right | anticlockwise, seen from above |
| left | clockwise |

Two things look alike and do not work alike:

- `"ring": "roundabout"`: **who is on the ring goes first**, who arrives gives way.
- `"ring": "circle"`: a ring without that rule. At the Place de l'Étoile in Paris, the ring gives way to whoever comes from the right.

The points of a ring follow the traffic. The checker warns you when a ring turns the wrong way for its country.

## 6. Stops, lights, crossings

They are points **of a road**, in its `controls`, never things standing somewhere near it.

```json
"controls": [
  { "kind": "stop", "anchor": { "lat": 39.9998244, "lon": -29.9999532 }, "direction": "backward" },
  { "kind": "crossing", "anchor": { "lat": 39.9998649, "lon": -29.9998595 } }
]
```

- `kind`: `stop`, `give_way`, `traffic_light`, `crossing`, `speed_bump`, `level_crossing`.
- `anchor`: where the driver stops, on the line of the road.
- `direction`: who it is for. `forward` follows the order of the points, `backward` goes against it.

A map often knows that there is a stop without saying for whom. The tool takes the direction of the nearest junction, and writes `"inferred": true`.

## 7. Forbidden turns

```json
"traffic": { "restrictions": [{ "kind": "no_left_turn", "from": "main_street", "via": { "lat": 39.9998649, "lon": -29.9999532 }, "to": "church_lane" }] }
```

`no_…` forbids one way. `only_…` leaves a single one.

## 8. Speed

The first answer found is the right one:

1. **The sign**: `maxspeed`, with `"maxspeedFrom": "sign"`.
2. **The rule of the country** for this class of road, in town or outside: `"traffic": { "builtUp": true }`. [The table](COUNTRIES.md).
3. **Nothing.** The speed stays empty.

`maxspeed` is **always in km/h** in the file, even in London: 20 mph is written 32.19, 30 mph 48.28. People see it as on their signs: `20 mph`.

## 9. Who goes first

A driver who arrives at a junction asks, in this order:

1. A light? It decides.
2. A stop sign? Stop completely, then give way. A give-way sign? Give way.
3. A roundabout? Who is on the ring goes first.
4. Nothing? The rule of the country: whoever comes from the right almost everywhere, no one in particular in Great Britain, the first to arrive in the United States.

And always: do not enter a junction that you cannot leave.

## 10. What nobody knows

Lane widths, the exact line where one stops and many speed limits are on no open map. The rule is the same as for a building: **never write a guess as a fact.**

| In the results | It means |
|---|---|
| `"lanesFrom": "file"` | the number of lanes is in the file |
| `"lanesFrom": "default"`, or `≈` and `?` in a table | the usual number for this class of road |
| `"speedFrom": "default"`, or `*` | the rule of the country, no sign is known |
| `"inferred": true` | worked out from the junction |

Enough for a game or a drawing. **Not for driving a real car, nor for building a road.**

## 11. In a game

One command turns the roads into lanes, in metres:

```sh
python3 tools/places3d.py from-osm map.json --download --bbox 48.8716,2.2917,48.8760,2.2984 --country FR --built-up yes --name "Place de l'Étoile" --repository https://github.com/you/your-game -o places3d.json
python3 tools/places3d.py roads places3d.json -o roads.json
python3 tools/places3d.py build places3d.json --cars -o world.glb      # the world, and parked cars to look at
```

`roads.json` holds three lists. Ready-made ones: [Paris](../examples/9-paris-etoile/roads.json), [London](../examples/10-london-trafalgar/roads.json).

| List | What is in it |
|---|---|
| `roads` | each piece between two junctions: class, `rank` from 1 (motorway) to 9 (track), width, speed |
| `lanes` | each lane: its line **in the direction of travel**, its `stops` with their distance, and `next`: the lanes one can go on to, with the turn and the curve |
| `junctions` | where it is, and its `rule`: `lights`, `signs`, `roundabout`, `circle` or `unsigned` |

**A car that drives itself:** follow `line`, slow down before each of the `stops`, choose one of `next`, follow its `curve`, start again. That is all. [traffic.js](../loaders/three/traffic.js) does it in one file, for any JavaScript game: lanes, distance to the car in front, lights, stops, priority.

```js
import { Traffic } from './traffic.js';
const traffic = new Traffic(await (await fetch('roads.json')).json(), { cars: 80 });
// at each frame
traffic.step(seconds);
for (const car of traffic.cars) { mesh.position.set(car.x, 0, car.z); mesh.rotation.y = -car.heading * Math.PI / 180; }
```

![Traffic at the Place de l'Étoile, seen from above](../examples/9-paris-etoile/traffic.svg)

*A moving plan made with it, by [traffic_picture.mjs](../tools/traffic_picture.mjs). Lines across the road are the lights.*

How good is it? Five times ten minutes with 120 cars at the Place de l'Étoile and 80 at Trafalgar Square: nobody stayed stuck, and the longest wait was 34 seconds in Paris, 97 in London. In the tests, no car runs a red light or a stop sign. Cars still brush against each other now and then, in less than one look out of a thousand. The phases of the lights are invented: no map gives them. It does not overtake, does not choose its lane in advance, and knows no pedestrians.

**Other engines**: the same file. Positions are `[east, south]`: in Unity and Unreal, see [the axes](../loaders/README.md#the-axes).

**For the look**: the painted lines depend on the country. The middle line is yellow in the United States, white in Europe, and the marks are not the same length. `roads.json` gives those of your country in `lines`; the table is in [countries](COUNTRIES.md#lines-on-the-ground), with the official text of each. A stop line goes across the lanes it is for, and lights stand on the kerb side. `build` already draws all this.

In the [working version](VERSIONS.md), a road can also say what is really painted on it: `centerLine` for the middle, `kerbLine` along the kerb.

## Sources

The side of the road, the units and the limits: [countries](COUNTRIES.md#sources). The roads of the examples: © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright), ODbL 1.0.
