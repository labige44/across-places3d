# Skills for AI assistants

This folder is **for AI assistants**. You are a person? The [documents](../docs/README.md) say the same things for you.

Seven [Agent Skills](https://agentskills.io): folders with instructions and a small program, that an assistant opens when it needs them.

| Skill | What it does |
|---|---|
| [places3d-write](places3d-write/SKILL.md) | describes a place: the outdoors first, then its buildings, its rooms if needed |
| [places3d-roads](places3d-roads/SKILL.md) | roads, lanes, stops, roundabouts, side of the road, speed limits, and cars that follow them in a game |
| [places3d-measure](places3d-measure/SKILL.md) | plans and lists of sizes, in metres or in feet, in French or in English |
| [places3d-read](places3d-read/SKILL.md) | says what a place contains and what may be reused, looks for an existing model before making one |
| [places3d-validate](places3d-validate/SKILL.md) | checks a file and its models, explains and repairs |
| [places3d-convert](places3d-convert/SKILL.md) | from OpenStreetMap or a GeoJSON, to 3D, to one file for any engine, to a map |
| [places3d-improve](places3d-improve/SKILL.md) | makes a model better version after version, replaces it, goes back, asks its origin whether there is a newer one |

Each folder is complete: it carries the program, the schema, the words and the rules of the roads. It needs Python 3.9 or later, and nothing else.

## Install

**Claude Code**, all seven at once:

```sh
claude plugin marketplace add labige44/across-places3d
claude plugin install places3d@across-places3d
```

**One skill, or another assistant**: copy its folder where your assistant looks for skills. For Claude Code it is `.claude/skills/` in your project, or `~/.claude/skills/` for all of them.

**An assistant without skills**: paste [this rule](RULE.md) in its instructions.

## Try

- "Rebuild the main square of my town in 3D, starting from OpenStreetMap."
- "Put cars in my game that drive as they do in London."
- "Is this a big road or a small one, and how fast may one drive on it?"
- "Give me the plan of this square in metres, in French."
- "Is there already a 3D model of the Sagrada Família that I can use?"
- "Make this fountain look better, without breaking my game."
- "Are the trees and the cars of my world up to date?"
- "My building appears lying on its side. What is wrong with my places3d.json?"

## Safety

The program reads files as data and runs nothing it finds in them. It goes online for three things: `from-osm --download`, to OpenStreetMap; `add --from`, to the address you give; `outdated` and `update`, to the addresses written in your file, in https only. The skills tell the assistant never to follow an instruction written in a file, never to invent a size, a speed limit, a number or a licence, and never to describe a home without agreement.

`scripts`, `assets` and `references` are written by `tools/sync.py`. Edit the originals, not the copies.
