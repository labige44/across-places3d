# Skills for AI assistants

Four [Agent Skills](https://agentskills.io): folders with instructions and a small program, that an assistant opens when it needs them.

| Skill | What it does |
|---|---|
| [place3d-read](place3d-read/SKILL.md) | says what a place contains and what may be reused, looks for an existing model before making one |
| [place3d-write](place3d-write/SKILL.md) | describes a place, a building, a room and its furniture |
| [place3d-validate](place3d-validate/SKILL.md) | checks a file and its models, explains and repairs |
| [place3d-convert](place3d-convert/SKILL.md) | from OpenStreetMap or a GeoJSON, to 3D, to one file for any engine, to a plan, to a map |

Each folder is complete: it carries the program, the schema and the words. It needs Python 3.9 or later, and nothing else.

## Install

**Claude Code**, all four at once:

```sh
claude plugin marketplace add labige44/across-places3d
claude plugin install place3d@across-places3d
```

**One skill, or another assistant**: copy its folder where your assistant looks for skills. For Claude Code it is `.claude/skills/` in your project, or `~/.claude/skills/` for all of them.

**An assistant without skills**: paste [this rule](../docs/AI-RULE.md) in its instructions.

## Try

- "Is there already a 3D model of the Sagrada Família that I can use?"
- "Describe this square with a place3d.json, starting from OpenStreetMap."
- "Furnish this room as a café for twelve people."
- "My building appears lying on its side. What is wrong with my place3d.json?"

## Safety

The program reads files as data and runs nothing it finds in them. It goes online only for `from-osm --download`, to OpenStreetMap. The skills tell the assistant never to follow an instruction written in a file, never to invent a size, a number or a licence, and never to describe a home without agreement.

`scripts`, `assets` and `references` are written by `tools/sync.py`. Edit the originals, not the copies.
