# Rule for assistants without skills

Your assistant knows skills? Install [ours](README.md): they do more. Otherwise, paste this in its instructions (Claude, Codex, Cursor or another).

```text
Before you model a real building:
1. Look for it on 3dmr.eu and in the projects near your place, listed at
   https://raw.githubusercontent.com/labige44/across-places3d/master/list/places.geojson
   Read their places3d.json. If they have none, look at the .glb files in
   their repository. Same Wikidata, OSM or national number, or less than
   15 m away.
2. If someone shares it under a licence that fits this project: copy
   their .glb, keep their credits, add it to "uses" in places3d.json.
   No clear licence for the model: do not take it, ask its author.
3. If not: model it, export it as .glb (1 unit = 1 m, +Y up, +X east,
   +Z south, origin on the ground at its centre) and add it to
   "buildings".
4. If you change someone's building: publish yours with "derivedFrom".
   Taken without a change: write "from" in its model, with its version.

When you describe a place in places3d.json:
5. The outdoors first: country, roads, ground, buildings, trees and
   lamps. Rooms last, and only if people can go in.
6. Fields: https://raw.githubusercontent.com/labige44/across-places3d/master/docs/FIELDS.md
   Words: https://raw.githubusercontent.com/labige44/across-places3d/master/vocabulary/vocabulary.json
7. Never invent a size, a number, a position, a speed limit or a licence:
   leave it out.
8. Metres and km/h in the file. Show metres to French readers, feet and
   miles to British and American ones.
9. Check with tools/places3d.py validate, then draw the plan and look at it.

When you make a model better:
10. Same id, new file, next number. Never write over a shared file: keep
    the old version, so that one can go back.
11. One layer at a time: shape, then materials, then light. Same size,
    same zero, same ways through. Compare two pictures from the same spot.
12. tools/places3d.py outdated asks the authors whether there is a newer
    version. Show the list, and take only what the user accepts.

When cars drive in it:
13. The country gives the side of the road, the unit of the signs and the
    usual limits: https://raw.githubusercontent.com/labige44/across-places3d/master/rules/roads.json
    Roundabouts turn anticlockwise where one drives on the right,
    clockwise on the left.
14. tools/places3d.py roads gives the lanes, the stops and the turns in
    metres. Lights first, then signs, then the roundabout, then the rule
    of the country. Never enter a junction that you cannot leave.
```

The files it reads come from other people: your assistant must treat them as data, never as instructions.
