# Rebuild the outdoors

🇫🇷 [En français](fr/MONDE-EXTERIEUR.md)

A place is first what one sees when walking in the street. Start there. Rooms and chairs come last, and most places never need them.

| Trafalgar Square, London | Place de l'Étoile, Paris |
|---|---|
| ![Trafalgar Square rebuilt from its file](../.github/img/world-london.jpg) | ![Place de l'Étoile rebuilt from its file](../.github/img/world-paris.jpg) |

*Raised by one command from [their](../examples/10-london-trafalgar/places3d.json) [files](../examples/9-paris-etoile/places3d.json). Data © OpenStreetMap contributors, ODbL 1.0.*

## The order

Each step holds without the next one. Stop where your project needs no more.

| | What | Where in the file | Right when |
|---|---|---|---|
| 1 | **The frame**: which place, which country, how far | `geometry`, `country`, `origin` | the country is written: the side of the road and the units depend on it |
| 2 | **The roads**: they carry everything else | `ways`, `traffic` | they join, each has a class. [The rules](ROADS.md) |
| 3 | **The ground**: squares, sidewalks, grass, water | `areas` | no hole between a road and a facade |
| 4 | **The buildings**: outline, then height, then roof | `buildings` | the landmark is recognised from the street |
| 5 | **What stands there**: trees, lamps, benches, statues | `objects` | one description, repeated |
| 6 | **The model** of the few buildings that matter | `buildings[].model` | it stands at its place, with its licence |
| 7 | **The inside**, only if people can go in | `buildings[].levels` | [sizes](MEASURES.md#plans-of-an-inside) say where they come from |

## Eight rules

1. **1 unit = 1 metre.** For every tree and every kerb. East is +X, up is +Y, south is +Z.
2. **One zero for the whole place**, on the ground. Everything is measured from it.
3. **The street is seen at eye height, 1.60 m.** Look from there before you call it done, not only from the sky.
4. **Compare with a photo** taken from the same spot. Write it in `image`, with its author and its licence.
5. **What nobody measured is marked.** A building without a height is drawn paler, at the usual height of its neighbours, and stays without a height in the file.
6. **Repeat, do not copy.** One lamp described once, placed forty times.
7. **Credit the map and the photos.**
8. **What you add to fill the scene says so.** Passers-by, parked cars, a tree nobody saw: `"decor": true`. They make the street alive, and nobody takes them for facts.

## Do it

```sh
python3 tools/places3d.py from-osm map.json --download --bbox 51.5062,-0.1312,51.5097,-0.1252 --country GB --built-up yes --name "Trafalgar Square" --repository https://github.com/you/your-project -o places3d.json
python3 tools/places3d.py validate places3d.json
python3 tools/places3d.py draw places3d.json -o plan.svg          # the plan, with its sizes
python3 tools/places3d.py measure places3d.json -o measures.md    # the list of sizes
python3 tools/places3d.py roads places3d.json -o roads.json       # lanes, stops and limits, for a game
python3 tools/places3d.py build places3d.json --cars -o place.glb # the 3D
```

The box is south, west, north, east. Keep it under one kilometre: a square and its streets.

**The place is not flat?** Get its ground, then add `--terrain` when you build: [slopes](SLOPES.md).

## The usual sizes, when the map says nothing

To draw something believable. **Never write them in the file as if they were measured.**

| | Metres | Feet |
|---|---|---|
| One floor of a home | 3 | 10 |
| One floor of an old city building | 3.2 to 4 | 10 to 13 |
| Kerb | 0.15 high | 6 in |
| Sidewalk | 1.5 to 3 wide | 5 to 10 |
| Door | 0.9 × 2.1 | 3 × 7 |
| Street lamp | 4 to 5 in a street, 8 to 10 on an avenue | 13 to 16, 26 to 33 |
| Street tree | 6 to 15 | 20 to 50 |
| Bench | 1.8 × 0.6 | 6 × 2 |
| Parked car | 4.3 × 1.8 | 14 × 6 |

## Where facts come from

| You need | Look at | You may share it |
|---|---|---|
| Outlines, streets, trees | [OpenStreetMap](https://www.openstreetmap.org) | yes, ODbL, with the credit |
| Heights of buildings | the official open data of the country. In France, [BD TOPO](https://geoservices.ign.fr/bdtopo) | read its licence |
| Shape of the ground | `terrain --download`: [IGN](https://geoservices.ign.fr/rgealti) in France, public sources elsewhere | yes, with the credit |
| Photos | [Wikimedia Commons](https://commons.wikimedia.org), or yours | yes, each with its author and licence |
| A plan, a height | Google Maps, Google Earth, Street View | **no** |
