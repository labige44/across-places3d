# Sizes and distances

🇫🇷 [En français](fr/MESURES.md)

A plan without sizes is a drawing. Every plan of Across Places 3D says how big things are, in feet for those who think in feet, in metres for the others.

![Trafalgar Square, with its sizes](../examples/10-london-trafalgar/plan.svg)

## One file, two ways to read it

- **In the file, always metres and km/h.** One number, no doubt, whatever the country.
- **For people, their own units.** The tool converts when it writes.

| | `--lang en` | `--lang fr` | Choose yourself |
|---|---|---|---|
| Lengths | feet, then metres: `162 ft (49 m)` | metres: `49 m` | `--units imperial`, `metric` or `both` |
| Long distances | miles and km | km | |
| Areas | square feet or acres, then m² or ha | m² or ha | |
| Speed limits | as on the signs of the country | as on the signs of the country | |

Rounding: one decimal under 20 m or 10 ft, none above. A sharper number would claim more than the map knows.

| To convert | |
|---|---|
| 1 foot | 0.3048 m, exactly |
| 1 mile | 1.609344 km, exactly |
| 1 m | 3.281 ft |
| 1 km | 0.6214 mi |
| 1 acre | 0.4047 ha |
| 20, 30, 40, 50, 60, 70 mph | 32, 48, 64, 80, 97, 113 km/h |

## What a plan must show

1. Its name, and where the data comes from.
2. **Its whole width and depth**, on two sides of the drawing.
3. A scale and the north.
4. The size of each named building, length × width, and its height `h` when known.
5. The width of each named road, from kerb to kerb.
6. **"Drawn from the map, not measured on site"**, unless someone really measured.

```sh
python3 tools/places3d.py draw places3d.json -o plan.svg                    # feet and metres
python3 tools/places3d.py draw places3d.json --lang fr -o plan.fr.svg       # metres, in French
python3 tools/places3d.py draw places3d.json --units metric -o plan.svg     # metres, in English
```

## The list of sizes

The same thing as a table, to read or to print: roads, roundabouts, lights, buildings, grounds and rooms.

```sh
python3 tools/places3d.py measure places3d.json -o measures.md
```

See [Trafalgar Square](../examples/10-london-trafalgar/measures.md) and [Place de l'Étoile](../examples/9-paris-etoile/measures.md).

**How a size is taken**: the length and width of the smallest box that holds the outline, turned the best way. The area is the one of the outline itself, not of the box.

## Plans of an inside

- **The walls are straight on the page**: the plan turns until its longest walls are level, and the arrow shows where the north went. `--north-up` keeps the north at the top.
- Each room has its name, its length × width and its area.
- Doors are orange, windows are blue, entrances are pink.

![Ground floor of the castle of Chenonceau](../examples/5-interior/level-l0.svg)

**Where does this plan come from?** From [OpenStreetMap](https://www.openstreetmap.org/way/694211490). Volunteers drew the castle room by room there, from their visit. It is not the plan of an architect, and nobody took a tape measure: walls are a little crooked and some rooms have no name. The gallery shows what it is worth: 64 × 8.1 m on this plan, 60 × 6 m according to [Wikipedia](https://fr.wikipedia.org/wiki/Ch%C3%A2teau_de_Chenonceau). It shows what the format can hold, not what the castle exactly is.

## Really measured?

Write it, and the note under the plan goes away:

```json
"measured": ["outline", "height", "interior"]
```

Only for a survey, a scan or an official record. The [specification](SPEC.md#7-buildings) gives the whole list.
