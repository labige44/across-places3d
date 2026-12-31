---
name: places3d-measure
description: Sizes, distances and plans of a real place in metres or in feet (Across Places 3D, places3d.json). Use it to draw a plan with dimensions, to list the length, width, height and area of streets, buildings, grounds and rooms, to convert between metres, feet, miles, acres, km/h and mph, to make the French or the English version of a plan, to straighten a crooked interior plan, or to say whether a size was measured or only drawn from a map.
license: MIT
compatibility: Needs Python 3.9 or later. No internet.
metadata:
  version: "0.8"
---

# Sizes and plans

`scripts/places3d.py` is in the folder of this skill: give its full path when you work elsewhere.

```sh
python3 scripts/places3d.py draw FILE -o plan.svg                     # English: feet, then metres
python3 scripts/places3d.py draw FILE --lang fr -o plan.fr.svg        # French: metres
python3 scripts/places3d.py draw FILE --level ID -o level.svg         # one level of a building
python3 scripts/places3d.py measure FILE -o measures.md               # every size in tables
python3 scripts/places3d.py measure FILE --lang fr --all -o mesures.md
```

`--units metric`, `imperial` or `both` chooses the units whatever the language.

## Rules

1. **The file is always in metres and km/h.** Convert only what people read. Never write feet or mph in `places3d.json`: 30 mph is 48.28.
2. **French readers: metres. British and American readers: feet and miles, with metres after them.** Limits in the unit of the signs of the country.
3. **Exact factors**: 1 ft = 0.3048 m, 1 in = 0.0254 m, 1 mi = 1609.344 m, 1 acre = 4046.856 m². Convert from the metres of the file, never from a number already rounded.
4. **Round to what is known**: one decimal under 20 m or 10 ft, none above.
5. **Measured or not?** A size taken from a map is not a survey. Keep the line "Drawn from the map, not measured on site". It goes away only when `measured` says `outline` or `interior`, and only the user can tell you that.
6. `≈` and `?` mark what was worked out: a usual number of lanes, a height from the number of floors. Keep them when you copy a table.
7. Never fill a missing size with an invented one. "Not in the file" is a good answer.

## A plan must show

Its name and its source, its whole width and depth, a scale, the north, the length and width of each named building with its height when known, the width of each named road, and the note on how sure it is.

**Inside**, walls are drawn straight on the page: the plan turns until its longest walls are level, and the arrow shows the north. `--north-up` keeps the north at the top. If a room still looks crooked, it is crooked in the data: compare it with a photo or an official plan, tell the user, and do not straighten the file on your own.

## Check what you made

Open the SVG and look: no name on top of another, no size cut by the edge. Then compare one size you can verify (a known monument, an official figure) and tell the user how far off it is.

Data: `outline` and `at` are `[x, z]` in metres; `geometry` is in degrees. To measure between two positions by hand, near latitude φ: one degree of latitude is about 111,200 m, one degree of longitude about 111,320 × cos φ m.
