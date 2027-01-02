# Gateways: go from one place to another

🇫🇷 [En français](fr/PORTES.md)

**A station, a port, an airport or a road can lead to someone else's place.** Paris made by one person, Lyon by another: a train joins them.

```json
"gateways": [{
  "id": "metro_anvers", "name": "Anvers", "by": ["metro"], "lines": ["2"],
  "anchor": { "lat": 48.88288, "lon": 2.34406 },
  "to": ["https://raw.githubusercontent.com/labige44/across-places3d/master/examples/9-paris-etoile/places3d.json#metro_etoile"]
}]
```

*A real one: line 2 joins Montmartre ([example 13](../examples/13-paris-montmartre/places3d.json)) and the Étoile ([example 9](../examples/9-paris-etoile/places3d.json)).*

| Field | What it says |
|---|---|
| `by` | how one travels: `foot`, `road`, `bus`, `tram`, `metro`, `train`, `cable`, `ship`, `plane` |
| `anchor`, `facing` | where one arrives, and where one looks |
| `lines`, `code` | what the signs say: line 2, `CDG` |
| `sameAs` | the official number of the station: [which one is it?](STATIONS.md#which-station-is-it) |
| `to` | the other door: address of their file, `#`, its id. Several if there are several |

## Four rules

1. **A door has two sides.** Yours leads to theirs, theirs leads to yours. Ask them to add it.
2. **No `to`? The door is still useful.** It says: one can leave from here. Someone will join it.
3. **The id never changes.** Others wrote it in their file.
4. **Only what is real.** Two towns with no train between them have no train door. In an invented world, you decide.

## Check the doors

```sh
python3 tools/places3d.py gateways places3d.json
```

It opens the other file, looks for the door, gives the distance, and says if it leads back. Nothing is changed.

In a game: when the player takes the train, read the address in `to`, load that place, and put the player at the `anchor` of the other door.
