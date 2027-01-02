# Stations, airports, ports

🇫🇷 [En français](fr/GARES.md)

**A train, a bus, a boat, a plane: one always leaves from a quay.** Same word, same fields, in every country. We did not invent them: they are those of [NeTEx](https://github.com/NeTEx-CEN/NeTEx), the European standard for public transport (CEN/TS 16614), and they work outside Europe too.

These fields are in the [working version](VERSIONS.md#try-what-comes-next), 0.9-next: tell us what is missing before they are fixed.

```json
"areas": [{
  "id": "platform_6", "kind": "platform", "geometry": { "…": "its outline" },
  "quay": { "type": "railPlatform", "number": "6", "height": 0.38, "length": 192, "along": ["track_6"] },
  "sameAs": { "national": [{ "registry": "INT-IFOPT", "id": "de:10041:8000323:4:800032306" }] }
}],
"ways": [{ "id": "track_6", "kind": "rail", "gauge": 1.435, "trackNumber": "6", "geometry": { "…": "its line" } }]
```

| Field | What it says | In NeTEx |
|---|---|---|
| `type` | `railPlatform`, `railIslandPlatform` (a track on both sides), `metroPlatform`, `tramPlatform`, `busPlatform`, `busStop`, `coachStop`, `boatQuay`, `ferryLanding`, `airlineGate`, `telecabinPlatform`, `taxiStand` | `QuayType` |
| `number` | what the sign says: 6, B, 24 | `PublicCode` |
| `height` | metres above the rail; above the ground for a bus | `PlatformHeight` |
| `length` | metres that a train can use | `Length` |
| `along` | the tracks one boards from it | ours |
| `gauge`, `trackNumber` | on a track: metres between the rails, and its number | ours |

The outline, the tracks and the canopies are what 3D adds: in the German file we read, NeTEx gives sizes and no shape.

## Which station is it?

As for [buildings](BUILDING-NUMBERS.md): write the official number, and two people who never met find out that they made the same station.

| What | Number | Example |
|---|---|---|
| a station | `INT-UIC`, 7 digits | `8025391`, Saarbrücken |
| a stop or **one platform** | `INT-IFOPT`, European standard EN 28701 | `de:10041:8000323:4:800032306`, its platform 6 |
| a stop in Great Britain | `GB-NAPTAN` | |
| an airport | `INT-IATA`, `INT-ICAO` | `CDG`, `LFPG` |
| a port | `INT-UNLOCODE` | `NLRTM`, Rotterdam |

The number of a station goes on its [gateway](GATEWAYS.md). On its building, add `"relation": "part"`: a station is more than its hall.

Mind the trap in Germany: Saarbrücken is `8025391` for UIC and `8000323` for the German timetables. Two numbers, one station.

## Tried for real: Saarbrücken

![The tracks and the platforms of Saarbrücken, seen from above](../.github/img/trial-saarbruecken.jpg)

[The file](../trials/saarbruecken/places3d.next.json). The shape of the platforms comes from OpenStreetMap, their height and length from the German railways. **The ten platforms were joined by their number alone**, and the lengths agree within 20 m:

| Platform | 1 | 2 | 3 | 5 | 6 | 8 | 11 | 12 | 14 | 16 |
|---|---|---|---|---|---|---|---|---|---|---|
| Height, m | 0.76 | 0.76 | 0.76 | 0.76 | **0.38** | 0.76 | 0.76 | 0.76 | 0.76 | 0.76 |
| Length, railway | 280 | 95 | 323 | 415 | 192 | 155 | 190 | 550 | 400 | 400 |
| Longest side, map | 277 | 104 | 315 | 408 | 208 | 175 | 194 | 561 | 399 | 397 |

Neither source was enough: OpenStreetMap knows the height of 5 % of the platforms in the world ([taginfo](https://taginfo.openstreetmap.org/tags/railway=platform), 2 January 2027).

## Tried for real: Couëron, a small station

![The station of Couëron, its two tracks and its footbridge](../.github/img/trial-coueron.jpg)

[The file](../trials/coueron/places3d.next.json). Couëron, near Nantes in France, has two platforms, and **nobody publishes their height**. We measured it in the laser survey of the country, [LiDAR HD](https://geoservices.ign.fr/lidarhd) of IGN, over the whole length:

| | Platform A | Platform B |
|---|---|---|
| Length, railway (SNCF) | 216 m | 214 m |
| Length of the raised part, laser | 220 m | 217 m |
| Length of the line on the map | 177 m | 172 m |
| Top above the ground between the rails, laser | 0.44 m | 0.41 m |
| **Height above the rail** | **about 0.25 m** | **about 0.25 m** |

The rail itself is taken as 0.17 m high: that is a supposition, so the file says `"basis": "estimated"`. Our usual 0.55 m would have been twice too high.

**No source was right alone**, and only the aerial photo told us:

- The railway gives the right length, but puts both platforms 60 to 80 m too far west.
- The map has the footbridge and its 33 steps. The laser surface does not show it.
- The map gives no height for any building here. The laser gives them all, except under the trees.

So: take the length from the railway, the place and the heights from the laser, the streets and the names from the map, then look at a photo.

## Make yours

```sh
python3 tools/places3d.py from-osm station.json --next --country DE -o places3d.next.json
python3 tools/places3d.py validate places3d.next.json
python3 tools/places3d.py build places3d.next.json -o station.glb
```

The first line keeps the platforms, their numbers, the tracks and their gauge. Add the heights from the railway company. **Height unknown? Leave it out**: the drawing then takes 0.55 m, and the file claims nothing.

Usual heights above the rail: 0.55 or 0.76 m for new platforms in the European Union (regulation 1299/2014), 0.915 in Great Britain, 1.25 for the Shinkansen, 0.203 or 1.219 in the United States ([Wikipedia](https://en.wikipedia.org/wiki/Railway_platform_height)).

## Who gives what

| Country | Open data | Licence |
|---|---|---|
| France | SNCF: [every track](https://ressources.data.sncf.com/explore/dataset/fichier-de-formes-des-voies-du-reseau-ferre-national/), [length of the platforms](https://ressources.data.sncf.com/explore/dataset/liste-des-quais/); no height | ODbL |
| Germany | DB InfraGO: [every station in NeTEx](https://github.com/dbinfrago/openstation-docs), height, length, lifts, stairs | CC0 |
| Netherlands | ProRail: [tracks](https://data.overheid.nl/en/dataset/prorail-spoorgeometrie), [platforms, canopies, stairs](https://data.overheid.nl/en/dataset/prorail-transfer) | CC BY 4.0 |
| Belgium | Infrabel: [tracks](https://opendata.infrabel.be/explore/dataset/geosporen/) | CC0 |
| Switzerland | swisstopo: [tracks in 3D](https://opendata.swiss/en/dataset/swisstlm3d-eisenbahn) | free, name the source |
| Spain | Adif: [the network](https://datos.gob.es/en/catalogo/e0dat0002-rail-transport-networks-of-adif1) | CC BY 4.0 |
| Japan | MLIT: [lines and stations](https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N02-2025.html) | CC BY 4.0 since 2020 |
| New Zealand | KiwiRail: [tracks](https://data-kiwirail.opendata.arcgis.com/datasets/13d266cb6dd141879daa76d993e2b0cc_0) | CC BY 4.0 |
| Airports, world | [OurAirports](https://ourairports.com/data/): runways, length, width, heading | public domain |

Each one was read at its source. Another country? [Tell us](CONTRIBUTING.md).

## The other standards

GTFS for the way inside, IMDF for the plan of the halls, AMXM for airports, S-131 for ports: they are all in [the other standards](STANDARDS.md), with what we take from each. NeTEx is the only one where we found the height of a platform.

NeTEx is © CEN, and its files are under the GPL 3.0. We use its words, not its files. This project is not affiliated with CEN nor with any railway.

## Still to do

- Italy, the United States, China, Korea: what is open there, and under which licence.
- Airports and ports: one real trial of each, before we say that it works.
- Overhead wires, signals, and the way from the street to the platform.
