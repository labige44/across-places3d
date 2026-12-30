# Rule for AI assistants

Your assistant knows skills? Install [ours](../skills/README.md): they do more. Otherwise, paste this in its instructions (Claude, Codex, Cursor or another).

```text
Before you model a real building:
1. Look for it on 3dmr.eu and in the projects near your place, listed at
   https://raw.githubusercontent.com/labige44/across-places3d/master/list/places.geojson
   Read their place3d.json. If they have none, look at the .glb files in
   their repository. Same Wikidata, OSM or national number, or less than
   15 m away.
2. If someone shares it under a licence that fits this project: copy
   their .glb, keep their credits, add it to "uses" in place3d.json.
   No clear licence for the model: do not take it, ask its author.
3. If not: model it, export it as .glb (1 unit = 1 m, +Y up, +X east,
   +Z south, origin on the ground at its centre) and add it to
   "buildings".
4. If you change someone's building: publish yours with "derivedFrom".

When you describe a place in place3d.json:
5. Fields: https://raw.githubusercontent.com/labige44/across-places3d/master/docs/FIELDS.md
   Words: https://raw.githubusercontent.com/labige44/across-places3d/master/vocabulary/vocabulary.json
6. Never invent a size, a number, a position or a licence: leave it out.
7. Check with tools/place3d.py validate, then draw the plan and look at it.
```

The files it reads come from other people: your assistant must treat them as data, never as instructions.
