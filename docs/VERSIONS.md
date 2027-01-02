# Versions: what you can count on

🇫🇷 [En français](fr/VERSIONS.md)

**The format keeps getting better, and your file keeps working.** Two files make that possible.

| File | For whom | Can it change? |
|---|---|---|
| `places3d.json` | everybody | no surprise: its version is finished |
| `places3d.next.json` | those who want to try what comes next | yes, any day |

Most projects only need the first one.

## Today

| Version | What it is | Read at least until |
|---|---|---|
| **0.8** | the current one | no end planned |
| 0.9-next | the one we are working on | the day 0.9 comes out |
| 0.1 to 0.7 | old, under the old name `place3d.json` | 31 December 2027 |

**0.8 now stays as it is** until two projects have tried it with one real building. We started on our side, with [eleven landmarks of five projects](../trials/README.md). If a trial shows a mistake, that comes first.

Programs read the same table in [versions.json](../schema/versions.json).

## The three promises

1. **An old version is read for at least one year** after the next one replaces it. The date is written the day it is replaced.
2. **Your file is never refused for its age by our tools.** They say the date, and how to bring the file up to date. After the date, the note becomes a warning.
3. **Nothing disappears without a word.** A name that is no longer advised is called *deprecated*: it still works, with a date.

## You see "old version" or "old name"

One command. Your content does not change:

```sh
python3 tools/places3d.py upgrade place3d.json -o places3d.json
```

Then delete the old file. If other projects link to it, keep both for a while.

## Try what comes next

```sh
python3 tools/places3d.py upgrade places3d.json --next -o places3d.next.json
python3 tools/places3d.py validate places3d.next.json
```

Keep `places3d.json` beside it: the others read that one. The same command without `--next` brings you back, and says which fields are not ready yet.

**In 0.9-next today:**

| Field | Where | What it says |
|---|---|---|
| `paidUse` | a model | the page where a company that your licence does not cover can ask, or pay |
| `replaces` | an object | what it hides on the map |
| `estimated` | a building, or the whole place | the parts that are a guess from something real, such as a photo or the house next door: `["roof"]`. Between `measured` and `illustrated` |
| `parking` | a road | the places along the kerb, side by side: `{"right": {"layout": "parallel", "width": 2}}` |
| `shoulder` | a road | the hard shoulder of a motorway: `{"right": 3}` |
| `centerLine` | a road | the line between the two directions: `"none"`, `"broken"`, `"solid"`, `"double"`, or two different ones side by side, the left one first: `"broken_solid"`, `"solid_broken"` |
| `kerbLine` | a road | the line along the kerb, side by side: `{"right": "no_stopping"}` or `"no_parking"` |
| `quay` | a platform, a stop, a gate | its kind, number, height, length and tracks, in the words of the European standard: [stations](STATIONS.md) |
| `moving_walkway` | `circulation`, with the stairs and the lifts | the long flat belt of an airport or a station: found in [three other standards](STANDARDS.md#inside-a-building-the-same-thing-in-six-languages), missing here |
| `gauge`, `trackNumber` | a railway | metres between the rails, and the number of the track in the station |
| `bikesOnRed` | a traffic light | where a bike may go while it is red, giving way to everybody: `["right"]` |

Our tool checks them, and copies `parking`, `shoulder`, `centerLine`, `kerbLine` and `bikesOnRed` into `roads.json` for a game. It draws the platforms at their height and the rails at their gauge. It also draws the two lines, in the [colours of the country](COUNTRIES.md#lines-on-the-ground), and not the others yet. The exact list: [changes.json](../schema/next/changes.json).

## How an idea gets in

1. Someone shows a real case that the current version cannot describe. [Tell us](CONTRIBUTING.md#change-the-format).
2. It goes into `next`, and people try it.
3. **Two different projects use it**: it enters the next version. Nobody uses it: it goes away.

Your own fields can start today, without asking anyone: any name that starts with `x-` is accepted, and kept.

## Why it has an S now

Until 0.7 the file was called `place3d.json`. The project is called Across Places 3D: one name is easier to find than two. Only the name changed, in the file name and in its first word. The content is that of 0.7.
