# Building numbers

Two people who never met can find out that they made the same building, if both wrote its public number.

## Writing the numbers

`sameAs.national` is a list. Each entry has a `registry` code from [registers.csv](../sources/registers.csv) and an `id`.

`relation` says how the place and the number fit together:

| Value | Meaning |
|---|---|
| `same` | The place is that building. This is the default. |
| `part` | The place is only a part of what the number names. |
| `contains` | The place covers several numbered buildings. Write one entry per number. |

Parcel numbers go in `parcels`, never in `sameAs`. A parcel can carry several buildings, and a building can stand on several parcels.

A 0.1 file with a single `national` object stays valid.

```json
"sameAs": {
  "wikidata": "Q2970518",
  "osm": "way/409525865",
  "national": [
    { "registry": "CH-EGID", "id": "927377" },
    { "registry": "FR-RNB", "id": "MXK1FM8ZMWK5" }
  ]
},
"parcels": [{ "registry": "CH-EGRID", "id": "CH307766467717" }]
```

This is the castle of Saint-Gingolph, [example 2](../examples/2-building/places3d.json): it stands in Switzerland and France numbers it too.

Your register is not listed? [Add it](../sources/README.md).

A station, a platform, an airport or a port has its number too: [stations](STATIONS.md#which-station-is-it).

## Deciding that two entries are the same building

1. **Same number, both `same`, in a register that names buildings:** same building. **Different numbers in the same register:** different buildings, even side by side.
2. **No number in common:** compare outlines. If they share at least 70 % of their joint area and neither overlaps another building, treat them as the same. From 50 to 70 %, likely: check by eye.
3. **One outline covers several:** use `part` or `contains`, never `same`.
4. **Same parcel, same `ES-CATASTRO` number, less than 15 m apart, or a Wikidata point inside the outline:** candidates to compare, never a proof.

A building near a border can have a number in two countries. Keep both.

OpenStreetMap and Overture ids can change. Write them, but keep a national number whenever there is one.

## Why

Trial on 455 building records in Nantes, Saint-Gingolph, Le Perthus, Els Límits, Barcelona and Bern, December 2026:

- 258 matched one OpenStreetMap building with certainty, 76 likely, 77 were one number for several buildings or the reverse, 32 unsure, 12 had no match.
- For 399 of the 455, several OpenStreetMap buildings had their centre within 15 m. Distance alone cannot decide.
- In Le Perthus, only 98 of the 135 OpenStreetMap ids quoted by the Overture release of 16 December were found in OpenStreetMap on 30 December.
- In Saint-Gingolph, the French register also numbers buildings that stand in Switzerland.
