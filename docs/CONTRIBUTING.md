# Contributing

🇫🇷 [En français](fr/CONTRIBUER.md)

## Add a project

Add one `Feature` to `list/places.geojson`, or open an "Add a project" issue and we do it.

- The place is real.
- Facts only: name, place, link, licence.
- An image only if your `places3d.json` declares it, with its licence and credit.
- No personal data beyond the public link to the project.
- No project that copies someone else's work: it is removed as soon as it is reported.
- One entry per project, sorted by the place's name.

## Fix or remove an entry

Open an issue. A removal asked by the author is done without discussion, and the project is not added again.

## Add or correct a country

The rules of the roads are in `rules/roads.json`. Give **the official page** that says it: highway code, ministry, road safety agency. A limit without a source does not go in.

## Add a word

Open a "Change the format" issue, or add a line to `vocabulary/vocabulary.json`: the word in English, `lower_case_with_underscores`, its name in English and French, and the OpenStreetMap tag if there is one.

- A thing you met in a real place, and that no word of the list describes.
- The general word before the precise one: `lamp` before a brand of lamp.
- No brand names.

A word is never removed: files already use it.

## Add a register of buildings

See [sources](../sources/README.md).

## Change the format

Open a "Change the format" issue with **a real case that the current version cannot describe**: the place, what you want to say, who will read it. It first goes into the [working version](VERSIONS.md#how-an-idea-gets-in), and enters the format when it serves two different projects.

## Try an engine

Unity and Unreal are written but not tried. Load [example 8](../examples/8-placement/places3d.json) with the [loader](../loaders/README.md), compare with [expected.json](../examples/8-placement/expected.json), and open an issue with the version of your engine and what you saw. A picture is enough.

## Check your changes

```sh
python3 tools/sync.py          # writes again the pages and the skills made from the schema, the words, the rules and the tool
python3 tools/test.py          # examples, wrong files, conversions
python3 tools/test_roads.py    # roads, countries, feet and metres, plans
python3 tools/test_versions.py # better versions, going back, what is new at the author's
node tools/test_traffic.mjs    # cars that drive, needs Node.js
```

Do not edit `docs/FIELDS.md`, `docs/VOCABULARY.md`, `docs/COUNTRIES.md`, `docs/fr/PAYS.md`, or the `assets`, `scripts` and `references` of the skills: `sync.py` writes them. The other pages exist in English and in French: change both.

By contributing, you agree to share your work under the licence of the part you change.
